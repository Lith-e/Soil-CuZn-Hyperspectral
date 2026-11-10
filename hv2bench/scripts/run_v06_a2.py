#!/usr/bin/env python
"""v0.6: amendment A2 runs (PREREGISTRATION.md, tag prereg-v1-a2): A2.3 zero-band ablation, A2.5 pilot, A2.8 curve.

    python run_v06_a2.py --stage fit --claim --out results/v0.6/a2 ...     (claiming workers share the units)
    python run_v06_a2.py --stage analyse --out results/v0.6/a2 ...         (-> results/v0.6/a2/analysis/<ts>/)

Units (one file per fit, units/<model>__r<r>f<f>.npz), claimed in this order:
  A  nozero r0-r2   "winner without zero bands" (A2.3): HypeSpectralInFold(drop_bands=epo.ZERO_BANDS), grouped
                    5x3 (cv.repeated_folds(groups, 5, 3, 0)). Repeat-0 units store predictions under every
                    perturbation below; repeats 1-2 store clean predictions only.
  B  pilot, r0      epo_aug (EPO + augmentation), epo_only (K_aug = 0), aug_only (no projection), all with k chosen
                    in-fold (A2.4); wet_seed = 60000 + 100 r + f. Baseline refits (A2.4): winner_raw (v0.4.1 winner,
                    with zero bands), winner_clr, winner_sgd1 (v0.4 Task 3 / v0.5 Task 7 definitions).
  C  lc<frac>, r0   A2.8 learning curve: nozero fitted on a nested grouped subset of the training fold, fractions
                    0.2-0.8 (1.0 = the A units). Groups of the training fold shuffled with default_rng(80000 + f);
                    whole groups taken in that order until >= ceil(frac * n_train) plots.
Perturbations (test inputs only; repeat-0 A and B units): clean; robustness.V04_TESTS (offset, gain, band drops);
MARMIT m1-m7 on PRISMA and S2 together (simulate.marmit, as Task 7); Kubelka-Munk k1-k4 on PRISMA and S2
together (simulate.km_wet, simulate.KM_LEVELS); window removal (proxies.WINDOWS).
Nothing here touches the test set of the challenge; all labels are training labels inside grouped CV.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import TARGETS, __version__  # noqa: E402
from hv2bench import simulate as S  # noqa: E402
from hv2bench.cv import make_groups, repeated_folds  # noqa: E402
from hv2bench.data import load_bundle  # noqa: E402
from hv2bench.epo import ZERO_BANDS, HypeSpectralInFoldEPO  # noqa: E402
from hv2bench.features_invariant import Transformed  # noqa: E402
from hv2bench.metrics import element_metrics  # noqa: E402
from hv2bench.models_classical import HypeSpectralInFold  # noqa: E402
from hv2bench.proxies import WINDOWS  # noqa: E402
from hv2bench.robustness import V04_TESTS, block_dropout  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_conformal import claim, git_info, load_unit, release, save_atomic  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
VARIANTS = ["epo_aug", "epo_only", "aug_only"]
BASELINES = ["winner_raw", "winner_clr", "winner_sgd1"]
FRACS = [0.2, 0.4, 0.6, 0.8]
LEVELS_A = ["m5", "m6"]                       # held-out test (a)
LEVELS_B = [n for n, _ in S.KM_LEVELS]       # held-out test (b)
CONFORMAL = ROOT / "results/v0.4/conformal"
TASK7 = ROOT / "results/v0.5/robustness/units"


# ============================================================================ perturbations
def _both(b, fn):
    nb = b.copy_with()
    for store in (nb.masked, nb.patch):
        for s in ("prisma", "s2"):
            if s in store:
                store[s] = fn(np.clip(store[s], 0, None), nb.wl[s])
    return nb


def perturbations():
    out = [("clean", "-", lambda b: b)] + list(V04_TESTS)
    for name, L, eps in S.MOISTURE_LEVELS[1:]:
        out.append(("moisture", name, lambda b, L=L, e=eps: _both(b, lambda X, wl: S.marmit(X, wl, L, e))))
    for name, w in S.KM_LEVELS:
        out.append(("km", name, lambda b, w=w: _both(b, lambda X, wl: S.km_wet(X, wl, w))))
    for w, (lo, hi) in WINDOWS.items():
        out.append(("window_removal", f"{w}_{lo}-{hi}", lambda b, lo=lo, hi=hi: block_dropout(b, lo, hi)))
    return out


# ============================================================================ units
def unit_list():
    U = [("nozero", 0, f) for f in range(5)] + [("nozero", r, f) for r in (1, 2) for f in range(5)]
    U += [(m, 0, f) for m in VARIANTS + BASELINES for f in range(5)]
    U += [(f"lc{fr:g}", 0, f) for fr in FRACS for f in range(5)]
    return U


def upath(out, m, r, f):
    return out / "units" / f"{m}__r{r}f{f}.npz"


def lc_rows(tr, groups, f, frac):
    """Nested grouped subset of the training rows tr (A2.8)."""
    g = groups[tr]
    ug, cnt = np.unique(g, return_counts=True)
    order = np.random.default_rng(80_000 + f).permutation(len(ug))
    need = math.ceil(frac * len(tr))
    take = order[:int(np.searchsorted(np.cumsum(cnt[order]), need) + 1)]
    return tr[np.isin(g, ug[take])]


def make_model(m, args, r, f):
    kw = dict(n_estimators=args.hs_trees, rfe_trees=args.hs_rfe_trees, n_jobs=args.n_jobs)
    seed = 60_000 + 100 * r + f
    if m == "nozero" or m.startswith("lc"):
        return HypeSpectralInFold(drop_bands=ZERO_BANDS, **kw)
    if m == "winner_raw":
        return HypeSpectralInFold(**kw)
    if m in ("winner_clr", "winner_sgd1"):
        return Transformed(HypeSpectralInFold(**kw), m.split("_")[1])
    if m == "epo_aug":
        return HypeSpectralInFoldEPO(use_epo=True, K_aug=3, wet_seed=seed, **kw)
    if m == "epo_only":
        return HypeSpectralInFoldEPO(use_epo=True, K_aug=0, wet_seed=seed, **kw)
    if m == "aug_only":
        return HypeSpectralInFoldEPO(use_epo=False, K_aug=3, wet_seed=seed, **kw)
    raise KeyError(m)


def run_unit(args, b, groups, folds, m, r, f):
    from joblib import parallel_config
    te, tr = np.where(folds[r] == f)[0], np.where(folds[r] != f)[0]
    fit_rows = lc_rows(tr, groups, f, float(m[2:])) if m.startswith("lc") else tr
    t0 = time.time()
    with parallel_config(backend=args.backend):
        model = make_model(m, args, r, f).fit(b, fit_rows, b.y[fit_rows], groups[fit_rows])
        t_fit = time.time() - t0
        arr = dict(te=te, fit_rows=fit_rows, t_fit=t_fit, info=json.dumps(getattr(model, "info", {}), default=str))
        full = r == 0 and not m.startswith("lc")
        for fam, lvl, fn in (perturbations() if full else perturbations()[:1]):
            arr[f"P@{fam}@{lvl}"] = model.predict(fn(b), te)
    arr["t_pred"] = time.time() - t0 - t_fit
    return arr


# ============================================================================ analysis helpers
def nb_stats(d, ratio=0.25):
    """Nadeau-Bengio corrected t over J fold differences: mean, SD, one-sided 95% upper bound, two-sided p."""
    from scipy import stats
    d = np.asarray(d, float)
    J = len(d)
    s2 = d.var(ddof=1)
    se = math.sqrt((1 / J + ratio) * s2)
    t = d.mean() / se if se > 0 else np.nan
    return dict(mean=d.mean(), sd=math.sqrt(s2), ub95=d.mean() + stats.t.ppf(0.95, J - 1) * se, t=t,
                p_nb=2 * stats.t.sf(abs(t), J - 1) if se > 0 else np.nan,
                p_wilcoxon=float(stats.wilcoxon(d).pvalue) if np.any(d != 0) else 1.0)


def holm(p):
    p = np.asarray(p, float)
    o = np.argsort(p)
    adj = np.empty_like(p)
    run = 0.0
    for i, j in enumerate(o):
        run = max(run, min(1.0, (len(p) - i) * p[j]))
        adj[j] = run
    return adj


def nmse(y, P, mu):
    return float(((P - y) ** 2).mean() / ((y - mu) ** 2).mean())


def md(df, fmt=".4f"):
    return df.to_markdown(index=False, floatfmt=fmt)


# ============================================================================ A2.3
def analyse_a23(out, an, b, groups, folds):
    acc = pd.read_csv(CONFORMAL / "accuracy.csv")
    acc = acc[(acc.base == "winner") & (acc.subset == "all")].set_index(["repeat", "fold", "target"]).nmse
    one_px = b.s2_single_pixel()
    rows, grp, checks = [], [], []
    for r in range(3):
        for f in range(5):
            te, tr = np.where(folds[r] == f)[0], np.where(folds[r] != f)[0]
            U = load_unit(upath(out, "nozero", r, f))
            W = load_unit(CONFORMAL / "units" / f"winner__r{r}f{f}__full.npz")
            assert np.array_equal(U["te"], te) and np.array_equal(W["te"], te), (r, f)
            P = U["P@clean@-"]
            Pw = np.stack([W[f"{t}__raw_te"] for t in TARGETS], 1)
            em = element_metrics(b.y[te], P, b.y[tr].mean(0))
            emw = element_metrics(b.y[te], Pw, b.y[tr].mean(0))
            checks.append(max(abs(emw[t]["nmse"] - acc[(r, f, t)]) for t in ("Cu", "Zn")))
            for t in ("Cu", "Zn", "score"):
                v = em["score"] if t == "score" else em[t]["nmse"]
                rows.append(dict(repeat=r, fold=f, target=t, nozero=v, winner=float(acc[(r, f, t)])))
            for gname, gm in (("S2 full-mask", ~one_px), ("S2 one-pixel", one_px)):
                gte, gtr = te[gm[te]], tr[gm[tr]]
                for t in ("Cu", "Zn"):
                    j = TARGETS.index(t)
                    for model, PP in (("nozero", P), ("winner", Pw)):
                        pg = PP[gm[te], j]
                        grp.append(dict(repeat=r, fold=f, group=gname, target=t, model=model,
                                        nmse_own_group_mean=nmse(b.y[gte, j], pg, b.y[gtr, j].mean()),
                                        nmse_overall_mean=nmse(b.y[gte, j], pg, b.y[tr, j].mean())))
    R = pd.DataFrame(rows)
    R["d"] = R.nozero - R.winner
    R.to_csv(an / "a23_folds.csv", index=False)
    G = pd.DataFrame(grp)
    G.to_csv(an / "a23_groups_folds.csv", index=False)
    st = {t: nb_stats(R[R.target == t].d) for t in ("Cu", "Zn", "score")}
    for key in ("p_nb", "p_wilcoxon"):
        adj = holm([st[t][key] for t in ("Cu", "Zn", "score")])
        for t, a in zip(("Cu", "Zn", "score"), adj):
            st[t][key + "_holm"] = float(a)
    T = pd.DataFrame([{"target": t, "nozero mean ± SD": f"{R[R.target == t].nozero.mean():.4f} ± {R[R.target == t].nozero.std():.4f}",
                       "winner mean ± SD": f"{R[R.target == t].winner.mean():.4f} ± {R[R.target == t].winner.std():.4f}",
                       "mean d (nozero − winner)": st[t]["mean"], "SD d": st[t]["sd"], "NB one-sided 95% UB": st[t]["ub95"],
                       "NB t": st[t]["t"], "p NB (Holm)": st[t]["p_nb_holm"], "p Wilcoxon (Holm)": st[t]["p_wilcoxon_holm"]}
                      for t in ("Cu", "Zn", "score")])
    Gs = (G.groupby(["group", "target", "model"])[["nmse_own_group_mean", "nmse_overall_mean"]]
          .agg(["mean", "std"]).round(4))
    Gs.columns = [f"{a} {b}" for a, b in Gs.columns]
    Gs = Gs.reset_index()
    both = st["Cu"]["mean"] > 0.02 or st["Zn"]["mean"] > 0.02
    decision = ("report the winner with AND without the zero bands in the main results and discuss the shortcut"
                if both else "main results keep the v0.4.1 winner; this analysis goes in the supplement")
    L = ["## A2.3 Zero-band sensitivity (grouped 5×3, 15 folds)", "",
         f"Winner fold-level nMSE from results/v0.4/conformal/accuracy.csv (recomputed from the saved full-unit "
         f"predictions, max |diff| {max(checks):.1e}). d = nozero − winner per fold; NB = Nadeau–Bengio corrected t "
         "(n_test/n_train = 0.25); Holm across Cu, Zn and the score.", "", md(T), "",
         f"**Decision (A2.3 rule: mean d > 0.02 for Cu or Zn):** mean d Cu {st['Cu']['mean']:+.4f}, Zn "
         f"{st['Zn']['mean']:+.4f} → **{decision}**.", "",
         "Per S2 group (mean and SD over 15 folds), against the group's own training-fold mean and against the "
         "overall training-fold mean:", "", md(Gs), ""]
    return L, {"mean_d": {t: st[t]["mean"] for t in st}, "ub95": {t: st[t]["ub95"] for t in st},
               "decision": "both" if both else "supplement", "stats": st}


# ============================================================================ pilot
def cz(y, P, mu):
    return 0.5 * (nmse(y[:, 1], P[:, 1], mu[1]) + nmse(y[:, 2], P[:, 2], mu[2]))  # TARGETS: B, Cu, Zn, ...


def analyse_pilot(out, an, b, groups, folds):
    assert list(TARGETS[1:3]) == ["Cu", "Zn"], TARGETS  # cz() indexes Cu, Zn as columns 1, 2
    models = {"comparator (winner without zero bands)": "nozero", **{v: v for v in VARIANTS + BASELINES}}
    rows, checks, ks = [], [], []
    for f in range(5):
        te, tr = np.where(folds[0] == f)[0], np.where(folds[0] != f)[0]
        y, mu = b.y[te], b.y[tr].mean(0)
        for lab, m in models.items():
            U = load_unit(upath(out, m, 0, f))
            assert np.array_equal(U["te"], te)
            c0 = cz(y, U["P@clean@-"], mu)
            rows.append(dict(model=m, fold=f, part="clean", level="-",
                             Cu=nmse(y[:, 1], U["P@clean@-"][:, 1], mu[1]),
                             Zn=nmse(y[:, 2], U["P@clean@-"][:, 2], mu[2]), cz=c0, dcz=0.0))
            for part, fam, levels in (("a", "moisture", LEVELS_A), ("b", "km", LEVELS_B)):
                for lv in levels:
                    c = cz(y, U[f"P@{fam}@{lv}"], mu)
                    rows.append(dict(model=m, fold=f, part=part, level=lv, cz=c, dcz=c - c0))
            if m in VARIANTS:
                info = json.loads(str(U["info"]))
                ks.append(dict(model=m, fold=f, k_p=info["epo"]["k_p"], k_s=info["epo"]["k_s"],
                               energy_p=info["epo"]["energy_p"], energy_s=info["epo"]["energy_s"],
                               n_train_rows=info["epo"]["n_train_rows"]))
            if m in BASELINES:  # refits vs the Task 7 units (same definitions, same folds)
                T7 = load_unit(TASK7 / f"{m}__f{f}.npz")
                for key in ("P@clean@-", "P@moisture@m5", "P@moisture@m6"):
                    checks.append(dict(model=m, fold=f, key=key, max_abs_diff=float(np.abs(U[key] - T7[key]).max())))
            if m == "winner_raw":
                W = load_unit(CONFORMAL / "units" / f"winner__r0f{f}__full.npz")
                Pw = np.stack([W[f"{t}__raw_te"] for t in TARGETS], 1)
                checks.append(dict(model=m, fold=f, key="v0.4 conformal full unit",
                                   max_abs_diff=float(np.abs(U["P@clean@-"] - Pw).max())))
    R = pd.DataFrame(rows)
    R.to_csv(an / "pilot_folds.csv", index=False)
    C = pd.DataFrame(checks)
    C.to_csv(an / "pilot_refit_checks.csv", index=False)
    K = pd.DataFrame(ks)
    K.to_csv(an / "pilot_k.csv", index=False)
    clean = R[R.part == "clean"].set_index(["model", "fold"])
    part = R[R.part != "clean"].groupby(["model", "part"]).dcz.mean().unstack()  # mean over levels and folds
    loss = (part["a"] + part["b"]) / 2
    comp = "nozero"
    lc = float(loss[comp])
    S_ = []
    for m in [comp] + VARIANTS + BASELINES:
        dCu = float((clean.loc[m].Cu - clean.loc[comp].Cu).mean())
        dZn = float((clean.loc[m].Zn - clean.loc[comp].Zn).mean())
        red = 1 - float(loss[m]) / lc if lc > 0.005 else np.nan
        S_.append(dict(model=m, Cu_clean=float(clean.loc[m].Cu.mean()), Zn_clean=float(clean.loc[m].Zn.mean()),
                       d_Cu=dCu, d_Zn=dZn, loss_a=float(part.loc[m, "a"]), loss_b=float(part.loc[m, "b"]),
                       loss=float(loss[m]), reduction=red, D_vs_clr=float(loss[m] - loss["winner_clr"])))
    S_ = pd.DataFrame(S_)
    V = S_[S_.model.isin(VARIANTS)].copy()
    elig = V[(V.d_Cu <= 0.02) & (V.d_Zn <= 0.02)]
    near = V[(V.d_Cu <= 0.04) & (V.d_Zn <= 0.04)]
    key = (lambda d: d.sort_values("loss")) if lc <= 0.005 else (lambda d: d.sort_values("reduction", ascending=False))
    if len(elig):
        step, prop = 2, key(elig).iloc[0]
    elif len(near):
        step, prop = 3, key(near).iloc[0]
    else:
        step, prop = 4, None
    if prop is None:
        success, why = False, "stop rule: no variant has both Δ within +0.04"
        desc = "stop rule; accuracy of every variant reported, no robustness description"
    else:
        ca = prop.d_Cu <= 0.02 and prop.d_Zn <= 0.02
        cb = bool(lc > 0.005 and prop.reduction >= 0.40)
        cc = prop.D_vs_clr < -0.02
        success = bool(ca and cb and cc)
        why = f"(a) accuracy {'met' if ca else 'NOT met'}; (b) reduction ≥ 40% {'met' if cb else 'NOT met'}; " \
              f"(c) D < −0.02 {'met' if cc else 'NOT met'}"
        D = prop.D_vs_clr
        if success:
            desc = "SUCCESS: improves robustness"
        elif abs(D) <= 0.02:
            desc = "matches a simple transform (winner + CLR)"
        elif D > 0.02:
            if np.isnan(prop.reduction):
                desc = "less robust than winner + CLR (reduction not defined: comparator loss ≤ 0.005)"
            elif prop.reduction <= 0:
                desc = "does not improve robustness over the winner"
            else:
                desc = "improves robustness over the winner, but less than a simple log-ratio transform (winner + CLR)"
        else:
            desc = "more robust than winner + CLR, but below the 40% reduction set for a clear improvement"
        if step == 3:
            desc += f" (accuracy cost Δ_Cu {prop.d_Cu:+.4f}, Δ_Zn {prop.d_Zn:+.4f})"
    S_.to_csv(an / "pilot_summary.csv", index=False)
    lv = (R[R.part != "clean"].groupby(["model", "part", "level"]).dcz.agg(["mean", "std"]).round(4)
          .unstack(["part", "level"]))
    lv.columns = [f"{p}:{l} {s}" for s, p, l in lv.columns]
    lv = lv.reset_index()
    names = {"nozero": "winner without zero bands (comparator)", "epo_aug": "EPO + augmentation",
             "epo_only": "EPO only", "aug_only": "augmentation only", "winner_raw": "winner with zero bands (v0.4.1)",
             "winner_clr": "winner + CLR", "winner_sgd1": "winner + SG derivative"}
    Sf = S_.assign(model=S_.model.map(names))
    verdict = "SUCCESS" if success else "NOT SUCCESS: the supervisor's alternative direction applies (plan's fallback)"
    L = ["## A2.5 Pilot (repeat 0, 5 folds)", "",
         "Δ_t = mean over folds of (model − comparator) clean nMSE. Loss = mean of part (a) MARMIT m5–m6 and part "
         "(b) Kubelka–Munk k1–k4; each part = mean over its levels and the 5 folds of the change in (Cu + Zn)/2 "
         f"nMSE vs the model's own clean predictions. Reduction = 1 − loss/loss(comparator) (comparator loss "
         f"{lc:.4f}; defined if > 0.005). D = loss − loss(winner + CLR).", "",
         md(Sf), "",
         f"Selection: step {step}" + (f", proposed model **{names[prop.model]}**" if prop is not None else "") + ".",
         f"Success criterion: {why}.", "",
         f"**Pilot verdict: {verdict}.** Description: {desc}.", "",
         "In-fold k (k_PRISMA, k_S2) per fold:", "", md(K, ".4f") if len(K) else "-", "",
         "Per level (change in (Cu + Zn)/2 nMSE vs clean; mean and SD over folds):", "", md(lv), "",
         "Refit checks (baselines vs v0.5 Task 7 units and the v0.4 conformal unit; max |prediction difference|): "
         f"{C.max_abs_diff.max():.2e} over {len(C)} comparisons.", ""]
    return L, {"step": step, "proposed": None if prop is None else prop.model, "success": success, "why": why,
               "description": desc, "loss_comparator": lc, "summary": S_.to_dict("records")}


# ============================================================================ A2.8
def analyse_a28(out, an, b, groups, folds):
    rows = []
    for f in range(5):
        te, tr = np.where(folds[0] == f)[0], np.where(folds[0] != f)[0]
        mu = b.y[tr].mean(0)  # full training fold mean (A2.8: same denominator at every fraction)
        for fr in FRACS + [1.0]:
            U = load_unit(upath(out, "nozero" if fr == 1.0 else f"lc{fr:g}", 0, f))
            assert np.array_equal(U["te"], te)
            P = U["P@clean@-"]
            rows.append(dict(fraction=fr, fold=f, n_train=len(U["fit_rows"]) if "fit_rows" in U else len(tr),
                             Cu=nmse(b.y[te, 1], P[:, 1], mu[1]), Zn=nmse(b.y[te, 2], P[:, 2], mu[2])))
    R = pd.DataFrame(rows)
    R.to_csv(an / "a28_folds.csv", index=False)
    T = R.groupby("fraction").agg(n_train=("n_train", "mean"), Cu_mean=("Cu", "mean"), Cu_sd=("Cu", "std"),
                                  Zn_mean=("Zn", "mean"), Zn_sd=("Zn", "std")).reset_index()
    fl = {}
    for t in ("Cu", "Zn"):
        d = R[R.fraction == 0.8].set_index("fold")[t] - R[R.fraction == 1.0].set_index("fold")[t]
        fl[t] = dict(mean=float(d.mean()), sd=float(d.std()), flattened=bool(abs(d.mean()) <= 0.02))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6.4, 4), facecolor="#fcfcfb")
    ax.set_facecolor("#fcfcfb")
    for t, c in (("Cu", "#2a78d6"), ("Zn", "#eb6834")):
        ax.errorbar(T.n_train, T[f"{t}_mean"], yerr=T[f"{t}_sd"], color=c, lw=2, marker="o", ms=7, capsize=3,
                    label=f"{t} (mean ± fold SD)")
        ax.annotate(t, (T.n_train.iloc[-1], T[f"{t}_mean"].iloc[-1]), xytext=(8, 0), textcoords="offset points",
                    va="center", color="#0b0b0b")
    ax.set_xlabel("training plots (mean over folds)", color="#52514e")
    ax.set_ylabel("nMSE (lower is better)", color="#52514e")
    ax.set_title("A2.8 learning curve: winner without zero bands, repeat 0", loc="left", fontsize=10.5)
    ax.grid(axis="y", color="#e4e3df")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.legend(frameon=False, fontsize=8.5)
    fig.tight_layout()
    fig.savefig(an / "a28_learning_curve.png", dpi=160, facecolor="#fcfcfb")
    L = ["## A2.8 Learning curve (descriptive; repeat 0, 5 folds, nested grouped subsets)", "",
         "nMSE against the full training fold's mean at every fraction. Fraction 1.0 = the A2.3 repeat-0 fits.", "",
         md(T), "",
         *[f"- {t}: d = nMSE(0.8) − nMSE(1.0) = {fl[t]['mean']:+.4f} ± {fl[t]['sd']:.4f} (fold SD) → "
           f"**{'flattened' if fl[t]['flattened'] else 'still improving at the full training size'}**" for t in fl],
         "", "![learning curve](a28_learning_curve.png)", ""]
    return L, fl


# ============================================================================ main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", choices=["fit", "analyse"], required=True)
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--cache-dir", default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--claim", action="store_true")
    ap.add_argument("--n-jobs", type=int, default=6)
    ap.add_argument("--backend", default="threading")
    ap.add_argument("--hs-trees", type=int, default=5000)
    ap.add_argument("--hs-rfe-trees", type=int, default=1000)
    ap.add_argument("--only", nargs="*", default=None, help="fit only these model names (default: all, in order)")
    ap.add_argument("--folds", type=int, nargs="*", default=None, help="fit only these folds (smoke tests)")
    args = ap.parse_args()
    out = Path(args.out)
    (out / "units").mkdir(parents=True, exist_ok=True)
    git = git_info(ROOT)
    t0 = time.time()
    b = load_bundle(args.data_dir, "train", cache_dir=args.cache_dir)
    groups = make_groups(b.y, b.patch["prisma"])
    folds = repeated_folds(groups, 5, 3, 0)
    (out / f"config_{args.stage}_{time.strftime('%Y%m%d_%H%M%S')}_pid{os.getpid()}.json").write_text(
        json.dumps(vars(args) | {"version": __version__, **git, "zero_bands": list(ZERO_BANDS),
                                 "wet_seed": "60000 + 100 r + f", "lc_seed": "80000 + f",
                                 "km_levels": S.KM_LEVELS, "units": unit_list()}, indent=2))
    if args.stage == "fit":
        for m, r, f in unit_list():
            if (args.only and m not in args.only) or (args.folds is not None and f not in args.folds):
                continue
            p = upath(out, m, r, f)
            if p.exists() or (args.claim and not claim(p)):
                continue
            try:
                if p.exists():
                    continue
                arr = run_unit(args, b, groups, folds, m, r, f)
                save_atomic(p, version=__version__, git=json.dumps(git), **arr)
                print(f"{m} r{r}f{f} fit {arr['t_fit']:.0f}s pred {arr['t_pred']:.0f}s "
                      f"(elapsed {(time.time() - t0) / 3600:.2f} h)", flush=True)
            finally:
                if args.claim:
                    release(p)
        print(f"collected {len(list((out / 'units').glob('*.npz')))} units", flush=True)
    else:
        missing = [upath(out, *u).name for u in unit_list() if not upath(out, *u).exists()]
        if missing:
            raise SystemExit(f"{len(missing)} units missing, e.g. {missing[:5]}")
        an = out / "analysis" / time.strftime("%Y%m%d_%H%M%S")
        an.mkdir(parents=True, exist_ok=False)
        L1, r1 = analyse_a23(out, an, b, groups, folds)
        L2, r2 = analyse_pilot(out, an, b, groups, folds)
        L3, r3 = analyse_a28(out, an, b, groups, folds)
        L = ["# Amendment A2 runs: A2.3, A2.5 pilot, A2.8", "",
             f"hv2bench {__version__}, git {git['git_hash']} (dirty {git['git_dirty']}). Pre-registration tag "
             "prereg-v1-a2. Units: results/v0.6/a2/units/.", ""] + L1 + L2 + L3
        (an / "summary.md").write_text("\n".join(L), encoding="utf-8")
        (an / "results.json").write_text(json.dumps({"A2.3": r1, "pilot": r2, "A2.8": r3}, indent=2, default=float),
                                         encoding="utf-8")
        (out / "run_summary.txt").write_text(
            f"A2.3 {r1['decision']} (mean d Cu {r1['mean_d']['Cu']:+.4f}, Zn {r1['mean_d']['Zn']:+.4f}); pilot "
            f"{'SUCCESS' if r2['success'] else 'not success'} (step {r2['step']}, {r2['proposed']}); A2.8 flattened "
            f"Cu {r3['Cu']['flattened']}, Zn {r3['Zn']['flattened']}", encoding="utf-8")
        print("\n".join(L))
    print(f"done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
