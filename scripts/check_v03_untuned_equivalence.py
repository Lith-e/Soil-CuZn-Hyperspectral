"""v0.3 check: is the untuned TorchModel fit unchanged by the v0.3 refactor (models_deep.py T1/T2)?

Trains one (model, repeat, fold) unit three times on the real data: once with the v0.2 fit() (copied verbatim
below from hv2bench 0.2.0, building Net with its v0.2 defaults), twice with the v0.3 fit(). If the two v0.3 fits
agree with each other but not with v0.2, the refactor changed the model; if all three differ, the difference is
GPU run-to-run non-determinism.

    .venv\\Scripts\\python.exe scripts/check_v03_untuned_equivalence.py --model sformer --repeat 0 --fold 1
"""
from __future__ import annotations

import argparse
import copy
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "hv2bench"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hv2bench.cv import inner_split, make_groups, repeated_folds  # noqa: E402
from hv2bench.data import load_bundle  # noqa: E402
from hv2bench.metrics import element_metrics  # noqa: E402
from hv2bench.models_deep import Net, TorchModel  # noqa: E402
from runlog import Run  # noqa: E402


class TorchModelV02(TorchModel):
    def fit(self, b, idx, Y, groups):  # verbatim v0.2.0 body
        torch.manual_seed(self.seed)
        np.random.seed(self.seed)
        X, A = self._arrays(b, idx)
        self.xm, self.xs = X.mean(0), X.std(0) + 1e-8
        if A is not None:
            self.am, self.as_ = A.mean(0), A.std(0) + 1e-8
        Z = self.tt.fit(Y).transform(Y)
        tr, va = inner_split(groups, 0.1, self.seed)
        Xn = (X - self.xm) / self.xs
        An = None if A is None else (A - self.am) / self.as_
        evid = self.arch == "edl"
        self.net = Net(self.arch, X.shape[1], 0 if A is None else A.shape[1], Z.shape[1], evid).to(self.device)
        opt = torch.optim.AdamW(self.net.parameters(), lr=self.lr, weight_decay=self.wd)
        sched = torch.optim.lr_scheduler.ReduceLROnPlateau(opt, factor=0.5, patience=self.patience // 3)
        Xt, Zt, At = self._t(Xn), self._t(Z), self._t(An)
        best, best_state, bad = np.inf, copy.deepcopy(self.net.state_dict()), 0
        rng = np.random.default_rng(self.seed)
        for ep in range(self.epochs):
            self.net.train()
            perm = rng.permutation(tr)
            for s in range(0, len(perm), self.batch):
                bi = torch.as_tensor(perm[s:s + self.batch], device=self.device)
                if len(bi) < 2:
                    continue
                out = self.net(Xt[bi], None if At is None else At[bi])
                loss = self._loss(out, Zt[bi])
                opt.zero_grad()
                loss.backward()
                nn.utils.clip_grad_norm_(self.net.parameters(), 5.0)
                opt.step()
            vl = self._val_loss(Xt, At, Zt, va)
            sched.step(vl)
            if vl < best - 1e-5:
                best, best_state, bad = vl, copy.deepcopy(self.net.state_dict()), 0
            else:
                bad += 1
                if bad >= self.patience:
                    break
        self.net.load_state_dict(best_state)
        self.epochs_run = ep + 1
        return self


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="sformer")
    ap.add_argument("--repeat", type=int, default=0)
    ap.add_argument("--fold", type=int, default=1)
    ap.add_argument("--data-dir", default="data/HYPERVIEW2")
    ap.add_argument("--cache-dir", default="data/features/hv2bench")
    a = ap.parse_args()
    with Run("v03_untuned_equivalence", config=vars(a), purpose="v0.3: untuned fit v0.2 code vs v0.3 code (x2), one unit") as run:
        b = load_bundle(str(ROOT / a.data_dir), "train", cache_dir=str(ROOT / a.cache_dir), prisma_policy="masked")
        Y = b.y
        groups = make_groups(Y, b.patch["prisma"])
        folds = repeated_folds(groups, 5, 3, 0, grouped=True)
        idx = np.arange(b.n)
        te, tr = idx[folds[a.repeat] == a.fold], idx[folds[a.repeat] != a.fold]
        res = {}
        for name, cls in [("v0.2", TorchModelV02), ("v0.3_a", TorchModel), ("v0.3_b", TorchModel)]:
            m = cls(a.model, inputs="prisma+s2", seed=a.repeat).fit(b, tr, Y[tr], groups[tr])
            P = m.predict(b, te)
            sc = element_metrics(Y[te], P, Y[tr].mean(0))["score"]
            res[name] = {"score": sc, "epochs_run": m.epochs_run, "pred_sum": float(P.sum())}
            print(f"{name}: score {sc:.10f}, epochs {m.epochs_run}", flush=True)
        res["v0.3_a == v0.3_b"] = res["v0.3_a"]["score"] == res["v0.3_b"]["score"]
        res["v0.2 == v0.3_a"] = res["v0.2"]["score"] == res["v0.3_a"]["score"]
        run.save_json("metrics.json", res)
        run.summary = (f"{a.model} r{a.repeat}f{a.fold}: v0.2 {res['v0.2']['score']:.6f}, v0.3 {res['v0.3_a']['score']:.6f} / "
                       f"{res['v0.3_b']['score']:.6f}")


if __name__ == "__main__":
    main()
