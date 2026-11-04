#!/usr/bin/env python
"""v0.4 Task 2: week-1 descriptive signal check of the pre-registered proxies (no model fitting).

    python scripts/check_proxies.py --data-dir data/HYPERVIEW2 --cache-dir data/features/hv2bench \
        --out results/v0.4/proxies

On all 1,876 training plots:
  * the 8 PRISMA proxies on the whole-patch mean (pre-registered input), NDVI_S2 and S2 B12/B11, and the
    PRISMA proxies on the soil-pixel mean for V1+ plots (secondary input, suffix _soil);
  * Spearman rho of each proxy with log Cu, log Zn, log Fe, Mn, NDVI_P and CAI;
  * partial Spearman of each soil proxy with log Cu and log Zn, controlling for NDVI_P and CAI
    (ranks residualised on the ranks of the two controls by least squares);
  * grouped bootstrap 95% percentile CIs (2,000 resamples of the CV groups, cv.make_groups);
  * share of plots where each window / proxy is unavailable; proxy distributions.
The report states the largest |rho| and partial |rho| for Cu and Zn without interpretation.
"""
from __future__ import annotations

import argparse
import json
import platform
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import TARGETS, __version__  # noqa: E402
from hv2bench import proxies as PX  # noqa: E402
from hv2bench.cv import make_groups  # noqa: E402
from hv2bench.data import PRISMA_DROP_AUDIT, load_bundle, prisma_keep  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_conformal import git_info  # noqa: E402

CORR_WITH = ["log_Cu", "log_Zn", "log_Fe", "Mn", "NDVI_P", "CAI"]
CONTROLS = ["NDVI_P", "CAI"]


def _rank(v):
    return rankdata(v)


def spearman(x, y):
    m = np.isfinite(x) & np.isfinite(y)
    if m.sum() < 10:
        return np.nan
    a, b = _rank(x[m]), _rank(y[m])
    return float(np.corrcoef(a, b)[0, 1])


def partial_spearman(x, y, C):
    m = np.isfinite(x) & np.isfinite(y) & np.all(np.isfinite(C), 1)
    if m.sum() < 10:
        return np.nan
    Z = np.column_stack([np.ones(m.sum())] + [_rank(c) for c in C[m].T])
    rx, ry = _rank(x[m]), _rank(y[m])
    ex = rx - Z @ np.linalg.lstsq(Z, rx, rcond=None)[0]
    ey = ry - Z @ np.linalg.lstsq(Z, ry, rcond=None)[0]
    return float(np.corrcoef(ex, ey)[0, 1])


def all_stats(D: pd.DataFrame, proxies, soil):
    out = {}
    for p in proxies:
        for t in CORR_WITH:
            if p != t:
                out[("spearman", p, t)] = spearman(D[p].values, D[t].values)
    C = D[CONTROLS].values
    for p in soil:
        for t in ("log_Cu", "log_Zn"):
            out[("partial", p, t)] = partial_spearman(D[p].values, D[t].values, C)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--cache-dir", default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n-boot", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    b = load_bundle(args.data_dir, "train", cache_dir=args.cache_dir)
    wl, wl_s2 = b.wl["prisma"], b.wl["s2"]
    keep = prisma_keep(len(wl), "audit")
    groups = make_groups(b.y, b.patch["prisma"])
    vis = b.visibility()
    v1p = vis != "V0"

    # ---------------- proxies
    P = PX.prisma_proxies(b.patch["prisma"], wl, keep)          # pre-registered input: whole patch
    S = PX.s2_proxies(b.masked["s2"], wl_s2)                    # soil-masked S2 mean
    Ps = PX.prisma_proxies(np.where(v1p[:, None], b.masked["prisma"], np.nan), wl, keep)  # V1+ only
    D = pd.DataFrame({"sample_index": np.arange(b.n), "group": groups, "visibility": vis,
                      "s2_1px": b.s2_single_pixel()})
    for k, v in P.items():
        D[k] = v
    for k, v in S.items():
        D[k] = v
    for k, v in Ps.items():
        D[f"{k}_soil"] = v
    for t in TARGETS:
        D[t] = b.y[:, TARGETS.index(t)]
    for t in ("Cu", "Zn", "Fe"):
        D[f"log_{t}"] = np.log(D[t])
    D.to_parquet(out / "proxy_features.parquet", index=False)

    prim = PX.PRISMA_PROXIES + ["NDVI_S2", "S2_B12_B11"]
    sec = [f"{k}_soil" for k in PX.PRISMA_PROXIES]
    soil_prim = PX.SOIL_PROXIES + ["S2_B12_B11"]
    soil_sec = [f"{k}_soil" for k in PX.SOIL_PROXIES]

    # ---------------- availability (stop rule c is about the band list; per-plot shares reported too)
    av = PX.window_availability(b.patch["prisma"], wl, keep)
    win_bands = {w: int(((wl >= lo) & (wl <= hi) & keep).sum()) for w, (lo, hi) in PX.WINDOWS.items()}
    avail = pd.DataFrame([{"window": w, "nm": f"{PX.WINDOWS[w][0]}-{PX.WINDOWS[w][1]}",
                           "valid_bands_in_list": win_bands[w],
                           "share_plots_unavailable": float(1 - av[w].mean())} for w in PX.WINDOWS])
    unavail_proxy = {p: float(D[p].isna().mean()) for p in prim}
    unavail_proxy |= {p: float(D.loc[v1p, p].isna().mean()) for p in sec}  # share of V1+ plots
    stop_c = [w for w, n in win_bands.items() if n < 2]

    # ---------------- statistics + grouped bootstrap
    cols = prim + sec
    point = all_stats(D, cols, soil_prim + soil_sec)
    rng = np.random.default_rng(args.seed)
    ug = np.unique(groups)
    members = [np.where(groups == g)[0] for g in ug]
    boot = {k: [] for k in point}
    for i in range(args.n_boot):
        pick = rng.integers(0, len(ug), len(ug))
        rows = np.concatenate([members[j] for j in pick])
        s = all_stats(D.iloc[rows], cols, soil_prim + soil_sec)
        for k, v in s.items():
            boot[k].append(v)
        if (i + 1) % 250 == 0:
            print(f"bootstrap {i + 1}/{args.n_boot} ({time.time() - t0:.0f}s)", flush=True)
    rec = []
    for (kind, p, t), v in point.items():
        bv = np.array(boot[(kind, p, t)], float)
        bv = bv[np.isfinite(bv)]
        m = np.isfinite(D[p].values) & np.isfinite(D[t].values)
        if kind == "partial":
            m &= np.all(np.isfinite(D[CONTROLS].values), 1)
        rec.append(dict(kind=kind, proxy=p, input="soil_pixel_V1+" if p.endswith("_soil") else
                        ("S2" if p.startswith(("NDVI_S2", "S2_")) else "PRISMA_patch"),
                        target=t, rho=v, ci_lo=float(np.percentile(bv, 2.5)) if len(bv) else np.nan,
                        ci_hi=float(np.percentile(bv, 97.5)) if len(bv) else np.nan, n=int(m.sum()),
                        n_boot_valid=int(len(bv))))
    R = pd.DataFrame(rec)
    R.to_csv(out / "correlations.csv", index=False)

    # ---------------- distributions
    dist = D[cols].describe(percentiles=[0.05, 0.25, 0.5, 0.75, 0.95]).T
    dist.to_csv(out / "proxy_distributions.csv")

    # ---------------- report (no interpretation)
    def top(kind, t, inputs):
        d = R[(R.kind == kind) & (R.target == t) & R.input.isin(inputs)].dropna(subset=["rho"])
        d = d.iloc[np.argsort(-np.abs(d.rho.values))]
        return d.iloc[0] if len(d) else None

    L = ["# Proxy signal check (week 1, descriptive)", "",
         f"hv2bench {__version__}, git {git_info(Path(__file__).resolve().parents[2])['git_hash']}. "
         f"{b.n} training plots, {len(ug)} CV groups. Definitions: PREREGISTRATION.md item 5 (tag prereg-v1), "
         "code hv2bench/hv2bench/proxies.py. Water-band list: PRISMA_DROP_AUDIT "
         f"({len(PRISMA_DROP_AUDIT)} bands removed). No model was fitted.", "",
         f"Spearman rho with grouped bootstrap 95% percentile CI ({args.n_boot} resamples of CV groups, seed "
         f"{args.seed}). Partial rho controls for NDVI_P and CAI (whole-patch values).", "",
         "## Largest |rho| for Cu and Zn", "",
         "| Target | Statistic | Input | Proxy | rho [95% CI] | n |", "|---|---|---|---|---|---|"]
    for t in ("log_Cu", "log_Zn"):
        for kind in ("spearman", "partial"):
            for lab, inp in (("primary (PRISMA patch + S2)", ["PRISMA_patch", "S2"]),
                             ("secondary (soil pixels, V1+)", ["soil_pixel_V1+"])):
                r = top(kind, t, inp)
                if r is not None:
                    L.append(f"| {t} | {kind} | {lab} | {r.proxy} | {r.rho:.3f} [{r.ci_lo:.3f}, {r.ci_hi:.3f}] | {r.n} |")
    L += ["", "## Spearman rho, primary inputs", ""]
    piv = R[(R.kind == "spearman") & R.input.isin(["PRISMA_patch", "S2"])].assign(
        cell=lambda d: d.apply(lambda r: f"{r.rho:.2f} [{r.ci_lo:.2f}, {r.ci_hi:.2f}]", axis=1))
    L.append(piv.pivot(index="proxy", columns="target", values="cell").reindex(prim)[CORR_WITH].fillna("–").to_markdown())
    L += ["", "## Spearman rho, secondary input (soil-pixel mean, V1+ plots only)", ""]
    piv = R[(R.kind == "spearman") & (R.input == "soil_pixel_V1+")].assign(
        cell=lambda d: d.apply(lambda r: f"{r.rho:.2f} [{r.ci_lo:.2f}, {r.ci_hi:.2f}]", axis=1))
    L.append(piv.pivot(index="proxy", columns="target", values="cell").reindex(sec)[CORR_WITH].to_markdown())
    L += ["", "## Partial Spearman with log Cu and log Zn (controls: NDVI_P, CAI)", ""]
    piv = R[R.kind == "partial"].assign(cell=lambda d: d.apply(
        lambda r: f"{r.rho:.2f} [{r.ci_lo:.2f}, {r.ci_hi:.2f}] (n={r.n})", axis=1))
    L.append(piv.pivot(index="proxy", columns="target", values="cell").reindex(soil_prim + soil_sec).to_markdown())
    L += ["", "## Window availability", "",
          "Stop rule (c), pre-registered windows with fewer than 2 valid bands in the water-band list: "
          + (", ".join(stop_c) if stop_c else "none") + ".", "",
          avail.to_markdown(index=False), "",
          "Share of plots with the proxy unavailable (soil-pixel proxies: share of V1+ plots):", "",
          pd.Series(unavail_proxy, name="share_unavailable").to_frame().to_markdown(), "",
          "## Proxy distributions", "", dist.round(4).to_markdown(), ""]
    (out / "report.md").write_text("\n".join(L), encoding="utf-8")
    meta = {"args": vars(args), "hv2bench_version": __version__, **git_info(Path(__file__).resolve().parents[2]),
            "python": sys.version, "platform": platform.platform(), "seconds": round(time.time() - t0, 1),
            "stop_rule_c_windows": stop_c, "window_valid_bands": win_bands}
    (out / "meta.json").write_text(json.dumps(meta, indent=2))
    lines = []
    for t in ("log_Cu", "log_Zn"):
        a, c = top("spearman", t, ["PRISMA_patch", "S2"]), top("partial", t, ["PRISMA_patch", "S2"])
        lines.append(f"{t} max|rho| {a.proxy} {a.rho:.2f}, max|partial| {c.proxy} {c.rho:.2f}")
    (out / "run_summary.txt").write_text("; ".join(lines) + (f"; STOP(c): {stop_c}" if stop_c else ""), encoding="utf-8")
    print("\n".join(L[:20]))
    print(f"done in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
