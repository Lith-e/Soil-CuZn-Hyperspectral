#!/usr/bin/env python
"""v0.5 Task 6: constrained concept bottleneck, Cu and Zn, target space (log), 15 outer folds (grouped 5 x 3,
the benchmark folds: cv.repeated_folds(groups, 5, 3, seed 0)).

    python scripts/run_bottleneck.py --stage time     ... one g fit (Cu + Zn) on r0f0 for the wall-time estimate
    python scripts/run_bottleneck.py --stage fit --claim ...   (several workers share units through lock files)
    python scripts/run_bottleneck.py --stage assemble ...

Units per (variant, repeat r, fold f), cached in <out>/units/ (resumable):
  f        f(c) for Cu and Zn on the outer training fold (tuned), its test predictions; f_oof on the training fold
           from inner grouped 5-fold refits (each tuned; inner folds cv.repeated_folds(groups[tr], 5, 1,
           seed 30000 + 100 r + f)); variant a also: 20 refits with the concept rows permuted within the training
           fold (same hyperparameters as the unpermuted fit), test predictions.
  g_full   g(x) fitted to r = z - f_oof on the whole training fold; test predictions.
  g_k      (k = 0..4) g fitted without inner fold k; predictions on inner fold k (g_oof).
Variants: a = A1.3 constraints; b = unconstrained (all monotonic_cst 0); c = without Fe concepts (only if Task 1
validated an Fe concept).
Assembly: per kappa in {0, .25, .5, 1}: lambda = largest value in [0, 1] (step 0.01) with residual share
Cov(lambda g_oof, y_oof) / Var(y_oof) <= kappa on the training fold (kappa = 1 -> lambda = 1);
y_hat = f + lambda g on the test fold, back-transformed with exp (no clipping); nMSE in mg/kg vs the training-fold
mean (benchmark definition). Statistics vs the winner (v0.4.1 Task 1 full-fold fits): Wilcoxon signed-rank and
Nadeau-Bengio (n_test/n_train = 0.25), Holm across kappa within element and variant; non-inferiority
(PREREGISTRATION.md item 2): one-sided 95% NB upper bound of mean(candidate - winner) < 0.02.
Pass-through share pi = Cov(f, y_hat) / Var(y_hat) on the test fold.
Permutation check (variant a, kappa = 0): nMSE of the permuted-concept f minus unpermuted f; p = (1 + #perms with
mean nMSE <= unpermuted mean nMSE) / (1 + 20), means over the 15 folds.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import FOCUS, TARGETS, __version__  # noqa: E402
from hv2bench import bottleneck as BN  # noqa: E402
from hv2bench.cv import make_groups, repeated_folds  # noqa: E402
from hv2bench.data import load_bundle  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_conformal import claim, git_info, load_unit, release, save_atomic  # noqa: E402
from run_invariant import NB_RATIO, NI_MARGIN, nb_test  # noqa: E402
from summarize import holm  # noqa: E402

KAPPAS = (0.0, 0.25, 0.5, 1.0)
N_PERM = 20
FE = ("Fe_BD1", "Fe_BD2")
ROOT = Path(__file__).resolve().parents[2]
WINNER_ACC = ROOT / "results/v0.4/conformal/accuracy.csv"


def setup(args):
    b = load_bundle(args.data_dir, "train", cache_dir=args.cache_dir)
    groups = make_groups(b.y, b.patch["prisma"])
    folds = repeated_folds(groups, 5, 3, 0)
    dec = json.loads((Path(args.validation) / "decisions.json").read_text())
    concepts = list(dec["concepts"])
    cons = {p: dec["decisions"][p]["constraint"] for p in concepts}
    variants = {"a": (concepts, True), "b": (concepts, False)}
    if any(p in FE for p in concepts):
        variants["c"] = ([p for p in concepts if p not in FE], True)
    return b, groups, folds, concepts, cons, variants


def csts(concepts, cons, constrained, t):
    return [int(cons[p][t]) if constrained else 0 for p in concepts] + [0] * len(BN.NUISANCE)


def inner_k(groups, tr, r, f):
    return repeated_folds(groups[tr], 5, 1, seed=30_000 + 100 * r + f)[0]


def unit_list(variants, folds):
    us = []
    for kind in ["f", "g_full"] + [f"g_{k}" for k in range(5)]:  # f units first: g units depend on them
        for v in variants:
            for r in range(folds.shape[0]):
                for f in range(5):
                    us.append((v, r, f, kind))
    return us


def upath(out, v, r, f, kind):
    return out / "units" / f"bn_{v}__r{r}f{f}__{kind}.npz"


def run_f(args, b, groups, folds, v, r, f, concepts, cons, constrained):
    te, tr = np.where(folds[r] == f)[0], np.where(folds[r] != f)[0]
    C = BN.concept_matrix(b, np.arange(b.n), concepts)
    kof = inner_k(groups, tr, r, f)
    arr, info = dict(te=te, tr=tr, k_of=kof, concepts=np.array(concepts, dtype="U")), {}
    for t in FOCUS:
        z = np.log(b.y[:, TARGETS.index(t)])
        cst = csts(concepts, cons, constrained, t)
        seed = 50_000 + 100 * r + f
        m, prm = BN.fit_f(C[tr], z[tr], groups[tr], cst, seed, n_jobs=args.n_jobs)
        arr[f"{t}__f_te"], info[t] = m.predict(C[te]), {"params": prm, "cst": cst}
        oof = np.empty(len(tr))
        for k in range(5):
            a, h = tr[kof != k], tr[kof == k]
            mk, _ = BN.fit_f(C[a], z[a], groups[a], cst, seed + 1 + k, n_jobs=args.n_jobs)
            oof[kof == k] = mk.predict(C[h])
        arr[f"{t}__f_oof"] = oof
        if v == "a":
            rng = np.random.default_rng(60_000 + 100 * r + f + (0 if t == "Cu" else 1_000_000))
            P = []
            nc = len(concepts)
            for _ in range(N_PERM):
                Cp = C[tr].copy()
                Cp[:, :nc] = Cp[rng.permutation(len(tr)), :nc]  # concept rows permuted, nuisance kept
                mp, _ = BN.fit_f(Cp, z[tr], groups[tr], cst, seed, n_jobs=args.n_jobs, params=prm)
                P.append(mp.predict(C[te]))
            arr[f"{t}__f_perm_te"] = np.array(P)
    arr["info"] = json.dumps(info)
    return arr


def run_g(args, b, groups, folds, v, r, f, kind, out):
    F = load_unit(upath(out, v, r, f, "f"))
    tr, te, kof = F["tr"], F["te"], F["k_of"]
    res = {t: np.log(b.y[tr, TARGETS.index(t)]) - F[f"{t}__f_oof"] for t in FOCUS}
    if kind == "g_full":
        fit_rows, pred_rows, sel = tr, te, np.ones(len(tr), bool)
    else:
        k = int(kind[2:])
        sel = kof != k
        fit_rows, pred_rows = tr[sel], tr[~sel]
    g = BN.HypeSpectralInFoldResidual(n_estimators=args.hs_trees, rfe_trees=args.hs_rfe_trees, n_jobs=args.n_jobs)
    t0 = time.time()
    from joblib import parallel_config
    with parallel_config(backend=args.backend):
        g.fit_targets(b, fit_rows, {t: res[t][sel] for t in FOCUS}, groups[fit_rows])
    pr = g.predict_targets(b, pred_rows)
    return dict(pred_rows=pred_rows, t_fit=time.time() - t0, info=json.dumps(g.info),
                **{f"{t}__g": pr[t] for t in FOCUS})


def assemble(args, out, b, variants, folds):
    acc = pd.read_csv(WINNER_ACC)
    acc = acc[(acc.subset == "all") & acc.target.isin(FOCUS)]
    win = acc.pivot_table(index=["repeat", "fold"], columns="target", values="nmse")
    rows, shr, perm = [], [], []
    for v in variants:
        for r in range(folds.shape[0]):
            for f in range(5):
                F = load_unit(upath(out, v, r, f, "f"))
                G = load_unit(upath(out, v, r, f, "g_full"))
                Gk = [load_unit(upath(out, v, r, f, f"g_{k}")) for k in range(5)]
                tr, te, kof = F["tr"], F["te"], F["k_of"]
                for t in FOCUS:
                    j = TARGETS.index(t)
                    y_tr, y_te = b.y[tr, j], b.y[te, j]
                    base = ((y_te - y_tr.mean()) ** 2).mean()
                    g_oof = np.empty(len(tr))
                    for k in range(5):
                        g_oof[kof == k] = Gk[k][f"{t}__g"]
                    f_oof, f_te, g_te = F[f"{t}__f_oof"], F[f"{t}__f_te"], G[f"{t}__g"]
                    for kap in KAPPAS:
                        lam = BN.choose_lambda(f_oof, g_oof, kap)
                        yh = f_te + lam * g_te
                        nm = float(((np.exp(yh) - y_te) ** 2).mean() / base)
                        rows.append(dict(variant=v, repeat=r, fold=f, element=t, kappa=kap, lam=lam, nmse=nm,
                                         nmse_winner=float(win.loc[(r, f), t])))
                        shr.append(dict(variant=v, repeat=r, fold=f, element=t, kappa=kap, lam=lam,
                                        pi_test=BN.share(f_te, yh), residual_share_train=BN.share(lam * g_oof, f_oof + lam * g_oof)))
                    if v == "a":
                        nm0 = float(((np.exp(f_te) - y_te) ** 2).mean() / base)
                        for p, fp in enumerate(F[f"{t}__f_perm_te"]):
                            perm.append(dict(repeat=r, fold=f, element=t, perm=p, nmse_f=nm0,
                                             nmse_perm=float(((np.exp(fp) - y_te) ** 2).mean() / base)))
    A, S, P = pd.DataFrame(rows), pd.DataFrame(shr), pd.DataFrame(perm)
    st = []
    for (v, t), g in A.groupby(["variant", "element"]):
        recs = []
        for kap, q in g.groupby("kappa"):
            d = (q.nmse - q.nmse_winner).to_numpy()
            p_nb, ub = nb_test(d)
            recs.append(dict(variant=v, element=t, kappa=kap, n_folds=len(d), nmse_mean=q.nmse.mean(), nmse_sd=q.nmse.std(),
                             winner_mean=q.nmse_winner.mean(), mean_diff=d.mean(),
                             p_wilcoxon=stats.wilcoxon(d).pvalue if np.any(d != 0) else 1.0, p_nb=p_nb, ni_upper95=ub,
                             non_inferior=bool(ub < NI_MARGIN), lam_mean=q.lam.mean()))
        for rr, a_, b_ in zip(recs, holm([x["p_wilcoxon"] for x in recs]), holm(np.nan_to_num([x["p_nb"] for x in recs], nan=1.0))):
            rr["p_wilcoxon_holm"], rr["p_nb_holm"] = a_, b_
        st += recs
    ST = pd.DataFrame(st)
    A.to_csv(out / "accuracy.csv", index=False)
    S.to_csv(out / "shares.csv", index=False)
    pstat = []
    if len(P):
        for t, g in P.groupby("element"):
            obs = g.groupby(["repeat", "fold"]).nmse_f.first().mean()
            pm = g.groupby("perm").nmse_perm.mean()
            pstat.append(dict(element=t, nmse_f_mean=obs, nmse_perm_mean=pm.mean(), gap_mean=pm.mean() - obs,
                              gap_min=pm.min() - obs, p_perm=(1 + int((pm <= obs).sum())) / (1 + len(pm))))
        P = P.merge(pd.DataFrame(pstat)[["element", "p_perm"]], on="element")
    P.to_csv(out / "permutation.csv", index=False)
    ST.to_csv(out / "statistics.csv", index=False)
    return ST, S, pd.DataFrame(pstat)


def table_md(ST, S, PS, variants, concepts, cons, git):
    L = ["# Constrained concept bottleneck (Task 6)", "",
         f"hv2bench {__version__}, git {git['git_hash']}. Concepts (Task 1): " + ", ".join(
             f"{p} (Cu {cons[p]['Cu']:+d}, Zn {cons[p]['Zn']:+d})" for p in concepts)
         + f"; nuisance inputs {', '.join(BN.NUISANCE)} (unconstrained). Variants: "
         + "; ".join(f"{v} = {'constrained' if c else 'unconstrained'}, {len(cs)} concepts" for v, (cs, c) in variants.items())
         + f". 15 outer folds. NI: one-sided 95% Nadeau–Bengio upper bound of Δ nMSE < {NI_MARGIN} (ratio {NB_RATIO}). "
         "Holm across κ within element and variant.", ""]
    for v in variants:
        L += [f"## Variant {v}", "", "| Element | κ | λ (mean) | nMSE | Δ vs winner | p Wilcoxon (Holm) | p NB (Holm) | NB 95% upper | NI | π test (mean) |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for r in ST[ST.variant == v].sort_values(["element", "kappa"]).itertuples():
            pi = S[(S.variant == v) & (S.element == r.element) & (S.kappa == r.kappa)].pi_test.mean()
            L.append(f"| {r.element} | {r.kappa:g} | {r.lam_mean:.2f} | {r.nmse_mean:.3f} ± {r.nmse_sd:.3f} | {r.mean_diff:+.3f} | "
                     f"{r.p_wilcoxon:.3g} ({r.p_wilcoxon_holm:.3g}) | {r.p_nb:.3g} ({r.p_nb_holm:.3g}) | {r.ni_upper95:+.3f} | "
                     f"{'yes' if r.non_inferior else 'no'} | {pi:.3f} |")
        L.append("")
    if len(PS):
        L += ["## Concept-permutation check (variant a, κ = 0, 20 permutations)", "",
              "| Element | nMSE f | mean nMSE permuted | gap (mean) | gap (smallest) | p |", "|---|---|---|---|---|---|"]
        for r in PS.itertuples():
            L.append(f"| {r.element} | {r.nmse_f_mean:.3f} | {r.nmse_perm_mean:.3f} | {r.gap_mean:+.3f} | {r.gap_min:+.3f} | {r.p_perm:.3f} |")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", choices=["time", "fit", "assemble"], required=True)
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--cache-dir", default=None)
    ap.add_argument("--validation", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--claim", action="store_true")
    ap.add_argument("--n-jobs", type=int, default=6)
    ap.add_argument("--backend", choices=["loky", "threading"], default="threading")
    ap.add_argument("--hs-trees", type=int, default=5000)
    ap.add_argument("--hs-rfe-trees", type=int, default=1000)
    args = ap.parse_args()
    out = Path(args.out)
    (out / "units").mkdir(parents=True, exist_ok=True)
    git = git_info(ROOT)
    t0 = time.time()
    b, groups, folds, concepts, cons, variants = setup(args)
    cfg = vars(args) | {"version": __version__, **git, "concepts": concepts, "constraints": cons,
                        "variants": {k: [v[0], v[1]] for k, v in variants.items()}, "kappas": KAPPAS, "n_perm": N_PERM}
    (out / f"config_{args.stage}_{time.strftime('%Y%m%d_%H%M%S')}_pid{os.getpid()}.json").write_text(json.dumps(cfg, indent=2))
    env = {"python": sys.version, "platform": platform.platform(), "cpu_count": os.cpu_count()}
    for lib in ("numpy", "sklearn", "scipy", "pandas"):
        env[lib] = __import__(lib).__version__
    (out / "env.json").write_text(json.dumps(env, indent=2))
    print(f"concepts {concepts}; variants {list(variants)}; git {git}", flush=True)
    if args.stage == "time":
        tr = np.where(folds[0] != 0)[0]
        res = {t: np.log(b.y[tr, TARGETS.index(t)]) - np.log(b.y[tr, TARGETS.index(t)]).mean() for t in FOCUS}
        g = BN.HypeSpectralInFoldResidual(n_estimators=args.hs_trees, rfe_trees=args.hs_rfe_trees, n_jobs=args.n_jobs)
        from joblib import parallel_config
        t1 = time.time()
        with parallel_config(backend=args.backend):
            g.fit_targets(b, tr, res, groups[tr])
        tg = time.time() - t1
        t1 = time.time()
        C = BN.concept_matrix(b, tr, concepts)
        BN.fit_f(C, res["Cu"], groups[tr], csts(concepts, cons, True, "Cu"), 0, n_jobs=args.n_jobs)
        tf = time.time() - t1
        n_g = len(variants) * 15 * 6
        rec = dict(g_fit_seconds=tg, f_fit_seconds=tf, n_g_fits=n_g, n_f_fits=len(variants) * 15 * 2 * 6,
                   g_hours_single_stream=n_g * tg / 3600)
        (out / "timing.json").write_text(json.dumps(rec, indent=2))
        (out / "run_summary.txt").write_text(f"one g fit (Cu+Zn) {tg:.0f}s, one tuned f fit {tf:.1f}s; "
                                             f"{n_g} g fits = {rec['g_hours_single_stream']:.1f} h single stream", encoding="utf-8")
        print(rec)
    elif args.stage == "fit":
        units = unit_list(variants, folds)
        while True:  # passes until every unit exists; g units wait for their f unit (possibly another worker's)
            todo = [u for u in units if not upath(out, *u).exists()]
            if not todo:
                break
            progressed = False
            for v, r, f, kind in todo:
                p = upath(out, v, r, f, kind)
                if p.exists() or (kind != "f" and not upath(out, v, r, f, "f").exists()):
                    continue
                if args.claim and not claim(p):
                    continue
                try:
                    if p.exists():
                        continue
                    t1 = time.time()
                    cs, constrained = variants[v]
                    arr = (run_f(args, b, groups, folds, v, r, f, cs, cons, constrained) if kind == "f"
                           else run_g(args, b, groups, folds, v, r, f, kind, out))
                    save_atomic(p, version=__version__, git=json.dumps(git), **arr)
                    progressed = True
                finally:
                    if args.claim:
                        release(p)
                print(f"{v} r{r}f{f} {kind:6s} {time.time() - t1:7.1f}s (elapsed {(time.time() - t0) / 3600:.2f} h)",
                      flush=True)
            if not progressed:
                time.sleep(60)  # remaining units are claimed by other workers or wait for an f unit
    else:
        ST, S, PS = assemble(args, out, b, variants, folds)
        (out / "table_bottleneck.md").write_text(table_md(ST, S, PS, variants, concepts, cons, git), encoding="utf-8")
        ok = ST[ST.non_inferior].groupby("kappa").element.nunique()
        (out / "run_summary.txt").write_text(
            "NI for both Cu and Zn at kappa: " + (", ".join(f"{k:g}" for k, n in ok.items() if n == 2) or "none"), encoding="utf-8")
        print((out / "table_bottleneck.md").read_text(encoding="utf-8"))
    print(f"done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
