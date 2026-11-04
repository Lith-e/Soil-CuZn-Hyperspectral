"""Deep spectral regressors (PyTorch). Plot-level inputs: PRISMA mean spectrum as a band
sequence plus Sentinel-2 bands as an auxiliary vector. All six elements are predicted jointly.

Architectures (spectral branches only: a PRISMA plot has 0-2 pixels, so spatial modules of the
source papers cannot be applied; this is stated in the paper as a benchmark finding):
  cnn1d      multitask 1D-CNN with per-task ECA attention        (Zhao et al. 2023, GRSL) [4]
  rnn        bidirectional GRU over bands                         (RNNPlus, Zelenka et al. 2022) [9]
  sformer    SpectralFormer-style group-wise band tokens + Transformer encoder (Hong et al. 2022)
  s2mamba    bidirectional spectral selective-SSM scanning        (S2Mamba BSS branch, Wang et al. 2025)
  gmamba     grouped intra/inter-group spectral Mamba             (improved MambaHSI, Tao et al. 2025) [3]
  edl        multi-order aggregation + deep evidential regression (HyperEDL-style [5]; Amini et al. 2020)

The selective scan is implemented in plain PyTorch (no mamba_ssm/CUDA kernels), so it runs on CPU
or GPU; it is slower than the fused kernel but numerically equivalent in form.
"""
from __future__ import annotations

import copy
import math
import time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from .cv import inner_split
from .data import Bundle
from .features import sensor_block
from .models_classical import TargetTransform, LOG_TARGETS


# ----------------------------------------------------------------------------- building blocks
class ECA(nn.Module):
    def __init__(self, k=3):
        super().__init__()
        self.conv = nn.Conv1d(1, 1, k, padding=k // 2, bias=False)

    def forward(self, x):  # (B,C,L)
        w = torch.sigmoid(self.conv(x.mean(-1, keepdim=True).transpose(1, 2))).transpose(1, 2)
        return x * w


_SCAN = {"kind": "ref"}  # v0.2 (A3): "ref" = loop below, "fast" = mamba_ssm CUDA kernel (same maths)


def selective_scan_fast(u, dt, A, Bm, Cm, D):
    """Same contract as selective_scan, computed by mamba_ssm's fused kernel (Linux + CUDA only).
    Layout mapping: u, dt (b,l,d) -> (b,d,l); Bm, Cm (b,l,n) -> (b,n,l); A (d,n) and D (d) unchanged.
    delta_softplus=False because softplus is already applied to dt in MambaBlock.forward."""
    from mamba_ssm.ops.selective_scan_interface import selective_scan_fn
    y = selective_scan_fn(u.transpose(1, 2).contiguous(), dt.transpose(1, 2).contiguous(), A.contiguous(),
                          Bm.transpose(1, 2).contiguous(), Cm.transpose(1, 2).contiguous(), D.float(),
                          z=None, delta_bias=None, delta_softplus=False)
    return y.transpose(1, 2)


def scan(u, dt, A, Bm, Cm, D):
    return (selective_scan_fast if _SCAN["kind"] == "fast" else selective_scan)(u, dt, A, Bm, Cm, D)


def selective_scan(u, dt, A, Bm, Cm, D):
    """u, dt: (b,l,d); A: (d,n); Bm, Cm: (b,l,n). Returns (b,l,d)."""
    b, l, d = u.shape
    dA = torch.exp(dt.unsqueeze(-1) * A)                       # (b,l,d,n)
    dBu = dt.unsqueeze(-1) * Bm.unsqueeze(2) * u.unsqueeze(-1)  # (b,l,d,n)
    h = u.new_zeros(b, d, A.shape[1])
    ys = []
    for t in range(l):
        h = dA[:, t] * h + dBu[:, t]
        ys.append((h * Cm[:, t].unsqueeze(1)).sum(-1))
    return torch.stack(ys, 1) + u * D


class MambaBlock(nn.Module):
    """Selective SSM block (Gu & Dao 2023), steps over token INDEX (the baseline behaviour)."""

    def __init__(self, d_model, d_state=16, expand=2, d_conv=4):
        super().__init__()
        di = expand * d_model
        self.dt_rank = math.ceil(d_model / 16)
        self.norm = nn.LayerNorm(d_model)
        self.in_proj = nn.Linear(d_model, 2 * di)
        self.conv = nn.Conv1d(di, di, d_conv, groups=di, padding=d_conv - 1)
        self.x_proj = nn.Linear(di, self.dt_rank + 2 * d_state, bias=False)
        self.dt_proj = nn.Linear(self.dt_rank, di)
        A = torch.arange(1, d_state + 1, dtype=torch.float32).repeat(di, 1)
        self.A_log = nn.Parameter(torch.log(A))
        self.D = nn.Parameter(torch.ones(di))
        self.out_proj = nn.Linear(di, d_model)
        self.d_state = d_state
        with torch.no_grad():  # dt init in [1e-3, 1e-1] as in Mamba
            dt = torch.exp(torch.rand(di) * (math.log(0.1) - math.log(1e-3)) + math.log(1e-3))
            self.dt_proj.bias.copy_(dt + torch.log(-torch.expm1(-dt)))

    def forward(self, x):  # (B,L,D) -> (B,L,D), residual
        L = x.shape[1]
        xz = self.in_proj(self.norm(x))
        u, z = xz.chunk(2, -1)
        u = F.silu(self.conv(u.transpose(1, 2))[..., :L].transpose(1, 2))
        dbc = self.x_proj(u)
        dt, Bm, Cm = torch.split(dbc, [self.dt_rank, self.d_state, self.d_state], -1)
        dt = F.softplus(self.dt_proj(dt))
        y = scan(u, dt, -torch.exp(self.A_log), Bm, Cm, self.D)
        return x + self.out_proj(y * F.silu(z))


class BiMamba(nn.Module):
    """Bidirectional scanning: forward and reversed band order, summed (S2Mamba BSS)."""

    def __init__(self, d, **kw):
        super().__init__()
        self.f, self.b = MambaBlock(d, **kw), MambaBlock(d, **kw)

    def forward(self, x):
        return 0.5 * (self.f(x) + self.b(x.flip(1)).flip(1))


# ----------------------------------------------------------------------------- spectral backbones
class CNN1D(nn.Module):
    def __init__(self, L, d=64, n_tasks=6):
        super().__init__()
        ch = [1, 32, 64, d]
        layers = []
        for a, c in zip(ch[:-1], ch[1:]):
            layers += [nn.Conv1d(a, c, 7, padding=3), nn.BatchNorm1d(c), nn.ReLU(), nn.MaxPool1d(2)]
        self.trunk = nn.Sequential(*layers)
        self.task_eca = nn.ModuleList([ECA(3) for _ in range(n_tasks)])
        self.out_dim, self.multi = d, True

    def forward(self, x):  # (B,L) -> (B,T,d) task-specific features
        h = self.trunk(x.unsqueeze(1))
        return torch.stack([e(h).mean(-1) for e in self.task_eca], 1)


class RNN(nn.Module):
    def __init__(self, L, d=64, dropout=0.1):
        super().__init__()
        self.emb = nn.Linear(1, d)
        self.gru = nn.GRU(d, d, num_layers=2, batch_first=True, bidirectional=True, dropout=dropout)
        self.out_dim, self.multi = 4 * d, False

    def forward(self, x):
        h, _ = self.gru(self.emb(x.unsqueeze(-1)))
        return torch.cat([h.mean(1), h.max(1).values], -1)


class GroupTokens(nn.Module):
    """Group-wise spectral embedding: each token sees `g` neighbouring bands (SpectralFormer GSE)."""

    def __init__(self, L, d, g=3):
        super().__init__()
        self.g = g
        self.proj = nn.Linear(g, d)
        self.pos = nn.Parameter(torch.zeros(1, L, d))
        nn.init.trunc_normal_(self.pos, std=0.02)

    def forward(self, x):  # (B,L) -> (B,L,d)
        p = self.g // 2
        xp = F.pad(x.unsqueeze(1), (p, p), mode="replicate").squeeze(1)
        win = xp.unfold(1, self.g, 1)  # (B,L,g)
        return self.proj(win) + self.pos


class SFormer(nn.Module):
    def __init__(self, L, d=64, depth=4, heads=4, g=3, dropout=0.1):
        super().__init__()
        self.tok = GroupTokens(L, d, g)
        self.cls = nn.Parameter(torch.zeros(1, 1, d))
        layer = nn.TransformerEncoderLayer(d, heads, 2 * d, dropout=dropout, batch_first=True, norm_first=True)
        self.enc = nn.TransformerEncoder(layer, depth)
        self.norm = nn.LayerNorm(d)
        self.out_dim, self.multi = d, False

    def forward(self, x):
        t = self.tok(x)
        t = torch.cat([self.cls.expand(len(t), -1, -1), t], 1)
        return self.norm(self.enc(t)[:, 0])


class S2MambaSpectral(nn.Module):
    def __init__(self, L, d=48, depth=2, d_state=16):
        super().__init__()
        self.tok = GroupTokens(L, d, g=3)
        self.blocks = nn.ModuleList([BiMamba(d, d_state=d_state) for _ in range(depth)])
        self.norm = nn.LayerNorm(d)
        self.out_dim, self.multi = d, False

    def forward(self, x):
        h = self.tok(x)
        for blk in self.blocks:
            h = blk(h)
        return self.norm(h.mean(1))


class GroupedMamba(nn.Module):
    """DualGroupMamba (spectral): contiguous band groups -> shared intra-group Mamba ->
    group summary tokens -> inter-group Mamba; fused with the intra features."""

    def __init__(self, L, d=48, G=4, d_state=16):
        super().__init__()
        self.G = G
        self.tok = GroupTokens(L, d, g=3)
        self.intra = BiMamba(d, d_state=d_state)
        self.inter = BiMamba(d, d_state=d_state)
        self.norm = nn.LayerNorm(2 * d)
        self.out_dim, self.multi = 2 * d, False

    def forward(self, x):
        h = self.tok(x)
        B, L, d = h.shape
        pad = (-L) % self.G
        if pad:
            h = torch.cat([h, h[:, -1:].expand(B, pad, d)], 1)
        hg = h.reshape(B * self.G, -1, d)
        hg = self.intra(hg)
        summary = hg.mean(1).reshape(B, self.G, d)
        inter = self.inter(summary).mean(1)
        intra = hg.reshape(B, -1, d)[:, :L].mean(1)
        return self.norm(torch.cat([intra, inter], -1))


class MultiOrder(nn.Module):
    """HyperEDL-style multi-order aggregation, spectral only: low (local conv), middle (dilated
    conv), high (global self-attention) orders, combined with learned gates."""

    def __init__(self, L, d=64):
        super().__init__()
        self.stem = nn.Sequential(nn.Conv1d(1, d, 5, padding=2), nn.BatchNorm1d(d), nn.GELU())
        self.low = nn.Conv1d(d, d, 3, padding=1)
        self.mid = nn.Conv1d(d, d, 3, padding=4, dilation=4)
        self.high = nn.MultiheadAttention(d, 4, batch_first=True)
        self.gate = nn.Linear(3 * d, 3)
        self.out_dim, self.multi = d, False

    def forward(self, x):
        h = self.stem(x.unsqueeze(1))                     # (B,d,L)
        lo = F.gelu(self.low(h)).mean(-1)
        mi = F.gelu(self.mid(h)).mean(-1)
        t = h.transpose(1, 2)
        hi = self.high(t, t, t, need_weights=False)[0].mean(1)
        w = torch.softmax(self.gate(torch.cat([lo, mi, hi], -1)), -1)
        return w[:, 0:1] * lo + w[:, 1:2] * mi + w[:, 2:3] * hi


BACKBONES = {"cnn1d": CNN1D, "rnn": RNN, "sformer": SFormer, "s2mamba": S2MambaSpectral,
             "gmamba": GroupedMamba, "edl": MultiOrder}


DROPOUT_IN_BACKBONE = {"rnn", "sformer"}  # v0.3: GRU / Transformer dropout is tuned together with the heads


class Net(nn.Module):
    def __init__(self, arch, L, aux_dim, n_tasks=6, evidential=False, width=None, dropout=None):
        """width = backbone main hidden size d (None = the architecture's default: 64, or 48 for the Mamba
        models); dropout = head dropout, plus GRU/Transformer dropout for rnn/sformer (None = 0.1, the
        v0.1/v0.2 value). With both None the network is identical to v0.2."""
        super().__init__()
        bk = {}
        if width is not None:
            bk["d"] = int(width)
        if dropout is not None and arch in DROPOUT_IN_BACKBONE:
            bk["dropout"] = float(dropout)
        p = 0.1 if dropout is None else float(dropout)
        self.backbone = BACKBONES[arch](L, **bk)
        d = self.backbone.out_dim
        self.aux = nn.Sequential(nn.Linear(aux_dim, 32), nn.GELU()) if aux_dim else None
        da = 32 if aux_dim else 0
        self.n_tasks, self.k = n_tasks, (4 if evidential else 1)
        if self.backbone.multi:  # task-specific features -> per-task heads
            self.heads = nn.ModuleList([nn.Sequential(nn.Linear(d + da, 64), nn.GELU(), nn.Dropout(p),
                                                      nn.Linear(64, self.k)) for _ in range(n_tasks)])
        else:
            self.head = nn.Sequential(nn.Linear(d + da, 128), nn.GELU(), nn.Dropout(p),
                                      nn.Linear(128, n_tasks * self.k))

    def forward(self, x, a=None):
        f = self.backbone(x)
        if self.backbone.multi:
            if self.aux is not None:
                af = self.aux(a).unsqueeze(1).expand(-1, f.shape[1], -1)
                f = torch.cat([f, af], -1)
            out = torch.stack([h(f[:, i]) for i, h in enumerate(self.heads)], 1)  # (B,T,k)
        else:
            if self.aux is not None:
                f = torch.cat([f, self.aux(a)], -1)
            out = self.head(f).view(len(x), self.n_tasks, self.k)
        return out


def nig_nll(y, gamma, nu, alpha, beta, lam=0.01):
    """Deep evidential regression loss (Amini et al., NeurIPS 2020)."""
    omega = 2 * beta * (1 + nu)
    nll = (0.5 * torch.log(math.pi / nu) - alpha * torch.log(omega)
           + (alpha + 0.5) * torch.log(nu * (y - gamma) ** 2 + omega)
           + torch.lgamma(alpha) - torch.lgamma(alpha + 0.5))
    reg = torch.abs(y - gamma) * (2 * nu + alpha)
    return (nll + lam * reg).mean()


# ----------------------------------------------------------------------------- estimator
DEFAULT_WIDTH = {"cnn1d": 64, "rnn": 64, "sformer": 64, "s2mamba": 48, "gmamba": 48, "edl": 64}

# v0.3: random-search space for --tune N (sampled per outer training fold, seeded by fold)
TUNE_SPACE = {"lr": (3e-4, 3e-3), "wd": (1e-5, 1e-3), "dropout": [0.0, 0.1, 0.2, 0.3],
              "batch": [32, 64, 128], "width": [32, 48, 64, 96]}
TUNE_VAL_FRAC = 0.15  # inner grouped split of the training fold used to choose the configuration


def sample_configs(n: int, seed: int) -> list[dict]:
    """n configurations from TUNE_SPACE; lr and wd log-uniform, the rest uniform over the listed values."""
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        lo, hi = TUNE_SPACE["lr"]
        lr = float(np.exp(rng.uniform(np.log(lo), np.log(hi))))
        lo, hi = TUNE_SPACE["wd"]
        wd = float(np.exp(rng.uniform(np.log(lo), np.log(hi))))
        out.append({"lr": lr, "wd": wd, "dropout": float(rng.choice(TUNE_SPACE["dropout"])),
                    "batch": int(rng.choice(TUNE_SPACE["batch"])), "width": int(rng.choice(TUNE_SPACE["width"]))})
    return out


class TorchModel:
    """Same interface as SkModel. Early stopping on a grouped 10% split of the training fold.

    v0.3 `tune=N`: N configurations from TUNE_SPACE (seeded by `tune_seed`, one per outer fold) are each
    trained on 85% of the training-fold groups with early stopping on the other 15% (inner_split); the
    one with the lowest validation MSE is refitted on the whole training fold exactly like an untuned
    model (grouped 10% early-stopping split). The test fold is never used. `width` / `dropout` set the
    architecture's hidden size and dropout directly; None keeps the v0.2 network."""

    def __init__(self, arch, inputs="prisma+s2", seed=0, epochs=300, patience=30, lr=1e-3, wd=1e-4,
                 batch=64, drop="audit", device=None, verbose=False, scan="ref", tune=0, tune_seed=None,
                 width=None, dropout=None, **_):
        if inputs not in ("prisma", "prisma+s2", "air"):
            raise ValueError("deep models need a hyperspectral sequence input: prisma, prisma+s2 or air")
        if scan not in ("ref", "fast"):
            raise ValueError("scan must be 'ref' or 'fast'")
        _SCAN["kind"] = self.scan = scan
        self.arch, self.inputs, self.seed = arch, inputs, seed
        self.epochs, self.patience, self.lr, self.wd, self.batch, self.drop = epochs, patience, lr, wd, batch, drop
        self.width, self.dropout = width, dropout
        self.tune, self.tune_seed = int(tune or 0), (seed if tune_seed is None else int(tune_seed))
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.verbose = verbose
        self.tt = TargetTransform(LOG_TARGETS, standardize=True)
        self.info = {}

    def _arrays(self, b: Bundle, idx):
        seq_sensor = "air" if self.inputs == "air" else "prisma"
        X, _ = sensor_block(b, seq_sensor, idx, self.drop)
        A = b.spectrum("s2")[idx] if self.inputs == "prisma+s2" else None
        return X, A

    def _t(self, a):
        return None if a is None else torch.as_tensor(a, dtype=torch.float32, device=self.device)

    def default_config(self) -> dict:
        return {"lr": self.lr, "wd": self.wd, "batch": self.batch,
                "dropout": 0.1 if self.dropout is None else self.dropout,
                "width": DEFAULT_WIDTH[self.arch] if self.width is None else self.width}

    def fit(self, b: Bundle, idx, Y, groups):
        torch.manual_seed(self.seed)
        np.random.seed(self.seed)
        X, A = self._arrays(b, idx)
        self.xm, self.xs = X.mean(0), X.std(0) + 1e-8
        if A is not None:
            self.am, self.as_ = A.mean(0), A.std(0) + 1e-8
        Z = self.tt.fit(Y).transform(Y)
        Xn = (X - self.xm) / self.xs
        An = None if A is None else (A - self.am) / self.as_
        Xt, Zt, At = self._t(Xn), self._t(Z), self._t(An)

        trials = []
        if self.tune > 0:  # v0.3: choose a configuration inside the training fold only
            itr, iva = inner_split(groups, TUNE_VAL_FRAC, self.tune_seed)
            for i, cfg in enumerate(sample_configs(self.tune, self.tune_seed)):
                t0 = time.time()
                net, val, ep = self._train(Xt, At, Zt, itr, iva, cfg)
                del net
                trials.append({**cfg, "val_mse": val, "epochs_run": ep, "seconds": round(time.time() - t0, 1)})
                print(f"    [{self.arch} tune {i + 1}/{self.tune}] lr {cfg['lr']:.2e} wd {cfg['wd']:.1e} "
                      f"drop {cfg['dropout']} batch {cfg['batch']} width {cfg['width']}: val {val:.4f} "
                      f"({ep} ep, {time.time() - t0:.0f}s)", flush=True)
            cfg = {k: v for k, v in min(trials, key=lambda t: t["val_mse"]).items() if k in TUNE_SPACE}
            if self.device == "cuda":
                torch.cuda.empty_cache()
        else:
            cfg = None  # v0.2 network and optimiser settings, unchanged

        tr, va = inner_split(groups, 0.1, self.seed)
        self.net, val, self.epochs_run = self._train(Xt, At, Zt, tr, va, cfg)
        self.info = {"tuned": self.tune > 0, "config": cfg or self.default_config(), "epochs_run": self.epochs_run,
                     "refit_val_mse": val, "max_epochs": self.epochs, "patience": self.patience}
        if trials:
            self.info |= {"tune_n": self.tune, "tune_seed": self.tune_seed, "inner_val_frac": TUNE_VAL_FRAC,
                          "trials": trials}
        return self

    def _train(self, Xt, At, Zt, tr, va, cfg=None):
        """Train one network with early stopping on `va`; returns (net with best weights, best val MSE, epochs).
        cfg None = the constructor's settings (identical to the v0.2 fit)."""
        torch.manual_seed(self.seed)  # same initialisation stream for every trial and for the refit
        if cfg is None:
            lr, wd, batch, width, dropout = self.lr, self.wd, self.batch, self.width, self.dropout
        else:
            lr, wd, batch, width, dropout = cfg["lr"], cfg["wd"], cfg["batch"], cfg["width"], cfg["dropout"]
        evid = self.arch == "edl"
        net = Net(self.arch, Xt.shape[1], 0 if At is None else At.shape[1], Zt.shape[1], evid,
                  width=width, dropout=dropout).to(self.device)
        self.net = net  # _val_loss uses self.net
        opt = torch.optim.AdamW(net.parameters(), lr=lr, weight_decay=wd)
        sched = torch.optim.lr_scheduler.ReduceLROnPlateau(opt, factor=0.5, patience=self.patience // 3)
        best, best_state, bad = np.inf, copy.deepcopy(net.state_dict()), 0
        rng = np.random.default_rng(self.seed)
        for ep in range(self.epochs):
            net.train()
            perm = rng.permutation(tr)
            for s in range(0, len(perm), batch):
                bi = torch.as_tensor(perm[s:s + batch], device=self.device)
                if len(bi) < 2:
                    continue
                out = net(Xt[bi], None if At is None else At[bi])
                loss = self._loss(out, Zt[bi])
                opt.zero_grad()
                loss.backward()
                nn.utils.clip_grad_norm_(net.parameters(), 5.0)
                opt.step()
            vl = self._val_loss(Xt, At, Zt, va)
            sched.step(vl)
            if vl < best - 1e-5:
                best, best_state, bad = vl, copy.deepcopy(net.state_dict()), 0
            else:
                bad += 1
                if bad >= self.patience:
                    break
            if self.verbose and ep % 20 == 0:
                print(f"  [{self.arch}] epoch {ep} val {vl:.4f}")
        net.load_state_dict(best_state)
        return net, float(best), ep + 1

    def _split_evid(self, out):
        g, lnu, la, lb = out.unbind(-1)
        return g, F.softplus(lnu) + 1e-6, F.softplus(la) + 1.0 + 1e-6, F.softplus(lb) + 1e-6

    def _loss(self, out, z):
        if self.arch == "edl":
            return nig_nll(z, *self._split_evid(out))
        return F.mse_loss(out[..., 0], z)

    @torch.no_grad()
    def _val_loss(self, Xt, At, Zt, va):
        self.net.eval()
        vi = torch.as_tensor(va, device=self.device)
        out = self.net(Xt[vi], None if At is None else At[vi])
        return float(F.mse_loss(out[..., 0], Zt[vi]))  # MSE on the mean for every arch

    @torch.no_grad()
    def predict(self, b: Bundle, idx, return_std=False):
        X, A = self._arrays(b, idx)
        self.net.eval()
        Xt = self._t((X - self.xm) / self.xs)
        At = None if A is None else self._t((A - self.am) / self.as_)
        out = torch.cat([self.net(Xt[s:s + 512], None if At is None else At[s:s + 512])
                         for s in range(0, len(Xt), 512)])
        Z = out[..., 0].cpu().numpy()
        P = self.tt.inverse(Z)
        if return_std and self.arch == "edl":
            g, nu, al, be = self._split_evid(out)
            var_z = (be / (nu * (al - 1))).cpu().numpy()  # epistemic variance in z-space
            return P, np.sqrt(var_z)
        return P
