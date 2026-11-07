#!/usr/bin/env python
"""v0.5 Task 3: week-1 proxy-Cu/Zn signal table within subgroups (descriptive; no model fitted except the
2-component Gaussian mixture that defines subgroup c).

    python scripts/check_proxies_subgroups.py --features results/v0.4/proxies/proxy_features.parquet \
        --rule results/v0.5/mixing/applicability_rule.json --out results/v0.5/proxies_subgroups

Same statistics and bootstrap as week 1 (scripts/check_proxies.py: `all_stats` = Spearman of each proxy with
log Cu, log Zn, log Fe, Mn, NDVI_P, CAI and partial Spearman with log Cu / log Zn controlling for NDVI_P and CAI;
grouped bootstrap, 2,000 resamples of the CV groups, percentile 95% CI, seed 0), computed within:
  (a) S2 full-mask plots and S2 one-pixel plots;
  (b) plots NOT flagged by the proposed applicability rule of Task 2 (each SNR's rule; not applied elsewhere);
  (c) each component of a 2-component GaussianMixture (full covariance, n_init 10, random_state 0) fitted on
      the standardised (OM_vis, OM_relslope, NDVI_P, CAI) of all 1,876 plots; component A = the larger one.
Week-1 inputs: whole-patch PRISMA proxies + NDVI_S2 + S2 B12/B11 (primary), soil-pixel PRISMA proxies for
V1+ plots (secondary). Bootstrap within a subgroup resamples the CV groups present in it (their rows in it).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import __version__  # noqa: E402
from hv2bench import proxies as PX  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_proxies import CONTROLS, CORR_WITH, all_stats  # noqa: E402
from run_conformal import git_info  # noqa: E402

PRIM = PX.PRISMA_PROXIES + ["NDVI_S2", "S2_B12_B11"]
SEC = [f"{k}_soil" for k in PX.PRISMA_PROXIES]
SOIL = PX.SOIL_PROXIES + ["S2_B12_B11"] + [f"{k}_soil" for k in PX.SOIL_PROXIES]
GMM_VARS = ["OM_vis", "OM_relslope", "NDVI_P", "CAI"]


def table(D: pd.DataFrame, n_boot: int, seed: int) -> pd.DataFrame:
    """Week-1 statistics + grouped bootstrap (same loop as check_proxies.main) on the rows of D."""
    cols = PRIM + SEC
    point = all_stats(D, cols, SOIL)
    rng = np.random.default_rng(seed)
    g = D.group.to_numpy()
    ug = np.unique(g)
    members = [np.where(g == x)[0] for x in ug]
    boot = {k: [] for k in point}
    for _ in range(n_boot):
        pick = rng.integers(0, len(ug), len(ug))
        rows = np.concatenate([members[j] for j in pick])
        s = all_stats(D.iloc[rows], cols, SOIL)
        for k, v in s.items():
            boot[k].append(v)
    rec = []
    for (kind, p, t), v in point.items():
        bv = np.array(boot[(kind, p, t)], float)
        bv = bv[np.isfinite(bv)]
        m = np.isfinite(D[p].values) & np.isfinite(D[t].values)
        if kind == "partial":
            m &= np.all(np.isfinite(D[CONTROLS].values), 1)
        rec.append(dict(kind=kind, proxy=p, target=t, rho=v, n=int(m.sum()),
                        ci_lo=float(np.percentile(bv, 2.5)) if len(bv) else np.nan,
                        ci_hi=float(np.percentile(bv, 97.5)) if len(bv) else np.nan,
                        input="soil_pixel_V1+" if p.endswith("_soil") else ("S2" if p.startswith(("NDVI_S2", "S2_")) else "PRISMA_patch")))
    return pd.DataFrame(rec)


def md_block(name, R, D):
    cell = lambda r: "–" if pd.isna(r.rho) else f"{r.rho:.2f} [{r.ci_lo:.2f}, {r.ci_hi:.2f}]"  # noqa: E731
    L = [f"## {name} (n = {len(D)} plots, {D.group.nunique()} CV groups; Cu median {D.Cu.median():.2f}, "
         f"Zn median {D.Zn.median():.2f} mg/kg)", "", "Largest |ρ| with log Cu and log Zn (primary inputs):", "",
         "| Target | Statistic | Proxy | ρ [95% CI] | n |", "|---|---|---|---|---|"]
    for t in ("log_Cu", "log_Zn"):
        for kind in ("spearman", "partial"):
            d = R[(R.kind == kind) & (R.target == t) & R.input.isin(["PRISMA_patch", "S2"])].dropna(subset=["rho"])
            if len(d):
                r = d.iloc[int(np.argmax(np.abs(d.rho.values)))]
                L.append(f"| {t} | {kind} | {r.proxy} | {cell(r)} | {r.n} |")
    for kind, title, idx in (("spearman", "Spearman ρ, primary inputs", PRIM), ("spearman", "Spearman ρ, soil-pixel input (V1+)", SEC)):
        piv = R[(R.kind == kind) & R.proxy.isin(idx)].assign(c=lambda d: d.apply(cell, axis=1))
        L += ["", f"{title}:", "", piv.pivot(index="proxy", columns="target", values="c").reindex(idx)[CORR_WITH].fillna("–").to_markdown()]
    piv = R[R.kind == "partial"].assign(c=lambda d: d.apply(lambda r: f"{cell(r)} (n={r.n})", axis=1))
    L += ["", "Partial Spearman with log Cu and log Zn (controls NDVI_P, CAI):", "",
          piv.pivot(index="proxy", columns="target", values="c").reindex(SOIL).fillna("–").to_markdown(), ""]
    return L


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--features", required=True)
    ap.add_argument("--rule", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n-boot", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    git = git_info(Path(__file__).resolve().parents[2])
    D = pd.read_parquet(args.features)
    rule = json.loads(Path(args.rule).read_text())

    from sklearn.mixture import GaussianMixture
    from sklearn.preprocessing import StandardScaler
    Z = StandardScaler().fit_transform(D[GMM_VARS].to_numpy(float))
    gm = GaussianMixture(2, covariance_type="full", n_init=10, random_state=0).fit(Z)
    lab = gm.predict(Z)
    big = int(np.argmax(np.bincount(lab)))
    comp = np.where(lab == big, "A", "B")

    subgroups = {"S2 full-mask": ~D.s2_1px.to_numpy(), "S2 one-pixel": D.s2_1px.to_numpy()}
    for snr, v in rule.items():
        flag = np.zeros(len(D), bool)
        if v["NDVI_P_threshold"] == v["NDVI_P_threshold"]:  # not NaN
            flag |= D.NDVI_P.to_numpy() >= v["NDVI_P_threshold"]
        if v["CAI_threshold"] == v["CAI_threshold"]:
            flag |= D.CAI.to_numpy() >= v["CAI_threshold"]
        subgroups[f"Not flagged by the proposed rule (SNR {snr})"] = ~flag
    subgroups |= {"GMM component A": comp == "A", "GMM component B": comp == "B"}

    all_rows, L = [], ["# Proxy–Cu/Zn signal by subgroup (Task 3, descriptive)", "",
                       f"hv2bench {__version__}, git {git['git_hash']}. Week-1 statistics (scripts/check_proxies.py "
                       f"`all_stats`), grouped bootstrap {args.n_boot} resamples, seed {args.seed}. Input: {args.features}. "
                       "Proposed applicability rule (Task 2): " + "; ".join(
                           f"SNR {s}: NDVI_P ≥ {v['NDVI_P_threshold']:.3f} or CAI ≥ {v['CAI_threshold']:.2f}" for s, v in rule.items()) + ".", "",
                       "## GMM components (standardised OM_vis, OM_relslope, NDVI_P, CAI)", "",
                       "| Component | Plots | Mean Cu mg/kg | Mean Zn mg/kg | Mean OM_vis | Mean OM_relslope | Mean NDVI_P | Mean CAI | S2 one-pixel share |",
                       "|---|---|---|---|---|---|---|---|---|"]
    for c in ("A", "B"):
        d = D[comp == c]
        L.append(f"| {c} | {len(d)} | {d.Cu.mean():.3f} | {d.Zn.mean():.3f} | {d.OM_vis.mean():.3f} | "
                 f"{d.OM_relslope.mean():.5f} | {d.NDVI_P.mean():.3f} | {d.CAI.mean():.3f} | {d.s2_1px.mean():.3f} |")
    L += ["", f"GMM: converged {gm.converged_}, lower bound {gm.lower_bound_:.4f}.", ""]
    from joblib import Parallel, delayed  # one process per subgroup; each uses its own seeded generator
    parts = {name: D[m].reset_index(drop=True) for name, m in subgroups.items()}
    tabs = Parallel(n_jobs=min(len(parts), 8))(delayed(table)(Dm, args.n_boot, args.seed) for Dm in parts.values())
    for (name, Dm), R in zip(parts.items(), tabs):
        all_rows.append(R.assign(subgroup=name))
        L += md_block(name, R, Dm)
        print(f"{name}: n={len(Dm)} ({time.time() - t0:.0f}s)", flush=True)
    pd.concat(all_rows).to_csv(out / "correlations_subgroups.csv", index=False)
    pd.DataFrame({"sample_index": D.sample_index, "gmm_component": comp}).to_csv(out / "gmm_components.csv", index=False)
    (out / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (out / "meta.json").write_text(json.dumps({"args": vars(args), "version": __version__, **git,
                                               "seconds": round(time.time() - t0, 1)}, indent=2))
    (out / "run_summary.txt").write_text(
        "subgroups: " + ", ".join(f"{k} {int(v.sum())}" for k, v in subgroups.items()), encoding="utf-8")
    print(f"done in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
