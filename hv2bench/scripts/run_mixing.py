#!/usr/bin/env python
"""v0.5 Task 2: vegetation / residue cover and moisture simulation on OSSL (PREREGISTRATION.md A1.5-A1.8).

    python scripts/run_mixing.py --validation results/v0.5/validation --ossl-raw data/OSSL/raw \
        --ossl-cache data/features/ossl --data-dir data/HYPERVIEW2 --lib data/USGS_splib07/ASCIIdata_splib07a \
        --selection results/v0.5/endmembers/selection.csv \
        --hv2-proxies results/v0.4/proxies/proxy_features.parquet --out results/v0.5/mixing

OSSL CC-BY spectra (2-nm grid, 400-2500 nm) -> factor applied on the 2-nm grid -> PRISMA resampling (primary
FWHM = local band spacing) -> noise (sigma_b of Task 1, same config) -> proxies (proxies.py).
Factors, one at a time: vegetation cover (each A1.8 green-vegetation spectrum), residue cover (each dry-plant
spectrum), at c in {0, .1, .2, .4, .6, .8}; moisture levels m0-m7 (MARMIT, simulate.py). Jointly: vegetation
x moisture (moisture on the soil component, then cover mixing).
Per Task-1-validated constituent proxy, SNR (100, 200) and level: Spearman rho with its constituent (same
samples and log rule as Task 1), per endmember spectrum and the median across the spectra of each type.
Failure level (A1.7): smallest simulated level with |rho| < 0.5 (per spectrum; and for the median |rho|).
NDVI_P and CAI (median over the OSSL spectra) are recorded at each cover level, so a failure cover can be
written as NDVI_P / CAI thresholds. A proposed (not applied) applicability-flag rule and the number of
HYPERVIEW2 training plots it would flag are reported. Resumable: per-block caches in <out>/cache/.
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
from hv2bench import __version__  # noqa: E402
from hv2bench import ossl as O  # noqa: E402
from hv2bench import simulate as S  # noqa: E402
from hv2bench.data import load_wavelengths, prisma_keep  # noqa: E402
from hv2bench.usgs import load_endmember  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_conformal import git_info  # noqa: E402
from validate_proxies import PAIRS, THRESH, cfg_name  # noqa: E402

SNRS = (100, 200)
FWHM = "spacing"
EXTRA = ["NDVI_P", "CAI"]


def spearman(x, y):
    return float(np.corrcoef(rankdata(x), rankdata(y))[0, 1])


def first_fail(levels, absrho):
    """Smallest level (in the given order) with |rho| < THRESH, or None."""
    for lv, a in zip(levels, absrho):
        if np.isfinite(a) and a < THRESH:
            return lv
    return None


def run_block(key, make_rows, Rb_fun, n_soil, wp, keep, sig, seed, cache, n_jobs):
    """Cached: proxies for one simulated block of n_soil spectra."""
    path = cache / f"{key}.npz"
    if path.exists():
        with np.load(path) as z:
            return {k: z[k] for k in z.files}
    Rb = Rb_fun()
    rng = np.random.default_rng(seed)
    Rb = Rb + rng.normal(size=Rb.shape) * sig[None, :]
    P = S.parallel_proxies(Rb, wp, keep, n_jobs=n_jobs)
    np.savez(path, **{k: v.astype(np.float32) for k, v in P.items()})
    return {k: v.astype(np.float32) for k, v in P.items()}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for a in ("--validation", "--ossl-raw", "--ossl-cache", "--data-dir", "--lib", "--selection", "--hv2-proxies", "--out"):
        ap.add_argument(a, required=True)
    ap.add_argument("--seed", type=int, default=80_000)
    ap.add_argument("--n-jobs", type=int, default=12)
    args = ap.parse_args()
    out = Path(args.out)
    cache = out / "cache"
    cache.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    git = git_info(Path(__file__).resolve().parents[2])
    dec = json.loads((Path(args.validation) / "decisions.json").read_text())
    concepts = [p for p in dec["concepts"] if p in dict(PAIRS)]
    fe_concepts = [p for p in dec["concepts"] if p not in dict(PAIRS)]
    meta, R, wl = O.load_ccby(args.ossl_raw, args.ossl_cache)
    wp = load_wavelengths(Path(args.data_dir))["prisma"]
    keep = prisma_keep(len(wp), "audit")
    srf = O.gaussian_srf(wl, wp, O.local_spacing(wp))
    sel = pd.read_csv(args.selection)
    ends = {t: sel[sel.type == t].reset_index(drop=True) for t in ("green_vegetation", "dry_plant")}
    E = {t: {r.record: load_endmember(args.lib, r.file, r.chapter, wl) for r in d.itertuples()} for t, d in ends.items()}
    print(f"concepts {concepts}; Fe concepts {fe_concepts}; OSSL {len(meta)}; green {len(E['green_vegetation'])}, "
          f"dry {len(E['dry_plant'])}; git {git}", flush=True)
    y = {con: meta[con].to_numpy(float) for _, con in PAIRS}
    ok = {p: np.isfinite(y[c]) & ((y[c] > 0) if c == "oc" else True) for p, c in PAIRS}
    resamp = lambda X: np.asarray(X, float) @ srf.T  # noqa: E731
    # MARMIT on the 2-nm grid, then resampling; cover mixing and resampling are both linear, so the resampled
    # wet soils are mixed with the resampled endmembers (identical to mixing on the 2-nm grid)
    wet = {name: resamp(S.marmit(R, wl, L, eps)) for name, L, eps in S.MOISTURE_LEVELS}
    Eb = {t: {rec: resamp(em[None, :])[0] for rec, em in d.items()} for t, d in E.items()}

    rows, idx_rows = [], []
    for si, snr in enumerate(SNRS):
        sig = np.load(Path(args.validation) / "cache" / f"sigma_{cfg_name(FWHM, snr)}.npy")
        base = args.seed + 100_000 * si

        def record(P, factor, level, typ, rec, moisture="m0"):
            for p in concepts:
                c = dict(PAIRS)[p]
                m = ok[p] & np.isfinite(P[p])
                rows.append(dict(snr=snr, factor=factor, level=level, moisture=moisture, type=typ, record=rec,
                                 proxy=p, constituent=c, n=int(m.sum()), rho=spearman(P[p][m], y[c][m])))
            idx_rows.append(dict(snr=snr, factor=factor, level=level, moisture=moisture, type=typ, record=rec,
                                 **{f"{k}_median": float(np.nanmedian(P[k])) for k in EXTRA},
                                 **{f"{k}_p05": float(np.nanpercentile(P[k], 5)) for k in EXTRA},
                                 **{f"{k}_p95": float(np.nanpercentile(P[k], 95)) for k in EXTRA}))

        # moisture alone
        for mi, (mname, L, eps) in enumerate(S.MOISTURE_LEVELS):
            P = run_block(f"snr{snr}_moist_{mname}", None, lambda W=wet[mname]: W, len(R), wp, keep, sig,
                          base + mi, cache, args.n_jobs)
            record(P, "moisture", mname, "soil", -1, mname)
        # cover alone and vegetation x moisture
        for ti, (typ, factor) in enumerate((("green_vegetation", "vegetation"), ("dry_plant", "residue"))):
            for ei, (rec, em) in enumerate(Eb[typ].items()):
                for ci, c in enumerate(S.COVERS):
                    moist = S.MOISTURE_LEVELS if typ == "green_vegetation" else S.MOISTURE_LEVELS[:1]
                    for mi, (mname, L, eps) in enumerate(moist):
                        seed = base + 1000 + 1_000_000 * ti + 10_000 * ei + 100 * ci + mi  # unique per block
                        P = run_block(f"snr{snr}_{factor}_{rec}_c{c:g}_{mname}", None,
                                      lambda W=wet[mname], em=em, c=c: S.cover_mix(W, em, c),
                                      len(R), wp, keep, sig, seed, cache, args.n_jobs)
                        record(P, factor if mname == "m0" else "vegetation_x_moisture", c, typ, rec, mname)
            print(f"SNR {snr}: {typ} done ({time.time() - t0:.0f}s)", flush=True)

    D = pd.DataFrame(rows)
    D["abs_rho"] = D.rho.abs()
    med = (D[D.record != -1].groupby(["snr", "factor", "level", "moisture", "type", "proxy", "constituent"])
           .abs_rho.median().reset_index().assign(record="median"))
    Dm = pd.concat([D.assign(record=D.record.astype(str)), med], ignore_index=True)
    Dm.to_csv(out / "mixing.csv", index=False)
    IX = pd.DataFrame(idx_rows)
    IX.to_csv(out / "cover_indices.csv", index=False)

    # ---------------- failure limits (A1.7)
    lim = []
    for snr in SNRS:
        for p in concepts:
            d = D[(D.snr == snr) & (D.proxy == p)]
            mo = d[d.factor == "moisture"].set_index("level").abs_rho.reindex([m[0] for m in S.MOISTURE_LEVELS])
            lim.append(dict(snr=snr, proxy=p, factor="moisture", record="soil",
                            failure_level=first_fail(mo.index, mo.values)))
            for factor, typ in (("vegetation", "green_vegetation"), ("residue", "dry_plant")):
                dd = d[d.factor == factor]
                for rec, g in dd.groupby("record"):
                    g = g.set_index("level").abs_rho.reindex(S.COVERS)
                    lim.append(dict(snr=snr, proxy=p, factor=factor, record=str(rec),
                                    failure_level=first_fail(g.index, g.values)))
                gm = med[(med.snr == snr) & (med.proxy == p) & (med.factor == factor)].set_index("level").abs_rho.reindex(S.COVERS)
                fl = first_fail(gm.index, gm.values)
                ix = IX[(IX.snr == snr) & (IX.factor == factor)].groupby("level")[["NDVI_P_median", "CAI_median"]].median()
                lim.append(dict(snr=snr, proxy=p, factor=factor, record="median", failure_level=fl,
                                NDVI_P_at_failure=float(ix.loc[fl, "NDVI_P_median"]) if fl is not None else np.nan,
                                CAI_at_failure=float(ix.loc[fl, "CAI_median"]) if fl is not None else np.nan))
    Lm = pd.DataFrame(lim)
    Lm.to_csv(out / "failure_limits.csv", index=False)

    # ---------------- proposed applicability rule (not applied)
    HV = pd.read_parquet(args.hv2_proxies)
    prop = {}
    for snr in SNRS:
        q = Lm[(Lm.snr == snr) & (Lm.record == "median")]
        nd = q[q.factor == "vegetation"].NDVI_P_at_failure.dropna()
        ca = q[q.factor == "residue"].CAI_at_failure.dropna()
        thr_n = float(nd.min()) if len(nd) else np.nan
        thr_c = float(ca.min()) if len(ca) else np.nan
        flag = np.zeros(len(HV), bool)
        if np.isfinite(thr_n):
            flag |= HV.NDVI_P.to_numpy() >= thr_n
        if np.isfinite(thr_c):
            flag |= HV.CAI.to_numpy() >= thr_c
        prop[snr] = dict(NDVI_P_threshold=thr_n, CAI_threshold=thr_c, n_flagged=int(flag.sum()), n=int(len(HV)),
                         n_flagged_ndvi=int((HV.NDVI_P.to_numpy() >= thr_n).sum()) if np.isfinite(thr_n) else 0,
                         n_flagged_cai=int((HV.CAI.to_numpy() >= thr_c).sum()) if np.isfinite(thr_c) else 0)
    (out / "applicability_rule.json").write_text(json.dumps(prop, indent=2))
    figure(med, concepts, out / "fig_mixing_rho.png")

    # ---------------- report
    L = ["# Cover and moisture simulation (Task 2)", "",
         f"hv2bench {__version__}, git {git['git_hash']}. Validated constituent proxies (Task 1): "
         f"{', '.join(concepts) if concepts else 'none'}"
         + (f"; Fe concepts {', '.join(fe_concepts)} are not part of this run (see note)" if fe_concepts else "")
         + f". OSSL CC-BY spectra: {len(meta)}. Endmembers (A1.8): {len(E['green_vegetation'])} green vegetation, "
         f"{len(E['dry_plant'])} dry plant material. Primary FWHM, SNR 100 and 200 (sigma_b from Task 1). MARMIT "
         f"theta = {S.THETA_DEG:g} deg, levels " + ", ".join(f"{n} (L {L_:g} mm, ε {e:g})" for n, L_, e in S.MOISTURE_LEVELS)
         + ". Vegetation x moisture: moisture on the soil component, then cover mixing.", "",
         "## Failure levels (smallest level with |ρ| < 0.5; median |ρ| across spectra of each type)", "",
         "| SNR | Proxy | Moisture | Vegetation cover | NDVI_P at failure | Residue cover | CAI at failure |",
         "|---|---|---|---|---|---|---|"]
    for snr in SNRS:
        for p in concepts:
            q = Lm[(Lm.snr == snr) & (Lm.proxy == p)]
            mo = q[q.factor == "moisture"].failure_level.iloc[0]
            v = q[(q.factor == "vegetation") & (q.record == "median")].iloc[0]
            r = q[(q.factor == "residue") & (q.record == "median")].iloc[0]
            fmt = lambda x: "none (≥ 0.5 at all levels)" if x is None or (isinstance(x, float) and np.isnan(x)) else str(x)  # noqa: E731
            L.append(f"| {snr} | {p} | {fmt(mo)} | {fmt(v.failure_level)} | {v.NDVI_P_at_failure:.3f} | "
                     f"{fmt(r.failure_level)} | {r.CAI_at_failure:.2f} |")
    L += ["", "Per-spectrum failure levels: failure_limits.csv. |ρ| per level and spectrum: mixing.csv.", "",
          "## Median |ρ| by level", ""]
    for factor, levels in (("moisture", [m[0] for m in S.MOISTURE_LEVELS]), ("vegetation", S.COVERS), ("residue", S.COVERS)):
        L += [f"### {factor}", "", "| SNR | Proxy | " + " | ".join(map(str, levels)) + " |",
              "|---|---|" + "---|" * len(levels)]
        for snr in SNRS:
            for p in concepts:
                if factor == "moisture":
                    g = D[(D.snr == snr) & (D.proxy == p) & (D.factor == "moisture")].set_index("level").abs_rho
                else:
                    g = med[(med.snr == snr) & (med.proxy == p) & (med.factor == factor)].set_index("level").abs_rho
                L.append(f"| {snr} | {p} | " + " | ".join(f"{g.get(lv, np.nan):.3f}" for lv in levels) + " |")
        L.append("")
    L += ["### vegetation x moisture (median |ρ| across green spectra; rows = cover, columns = moisture)", ""]
    for snr in SNRS:
        for p in concepts:
            g = med[(med.snr == snr) & (med.proxy == p) & med.factor.isin(["vegetation", "vegetation_x_moisture"])
                    & (med.type == "green_vegetation")]
            pv = g.pivot_table(index="level", columns="moisture", values="abs_rho")[[m[0] for m in S.MOISTURE_LEVELS]]
            L += [f"SNR {snr}, {p}:", "", pv.round(3).to_markdown(), ""]
    L += ["## Proposed applicability-flag rule (not applied; a later amendment is needed to use it)", "",
          "Flag a plot if NDVI_P ≥ the lowest NDVI_P-at-failure across the validated proxies (vegetation, median "
          "|ρ|), or CAI ≥ the lowest CAI-at-failure (residue). HYPERVIEW2 values: week-1 whole-patch proxies of the "
          "training plots.", "", "| SNR | NDVI_P threshold | CAI threshold | Plots flagged (NDVI_P / CAI / either) |",
          "|---|---|---|---|"]
    for snr, v in prop.items():
        L.append(f"| {snr} | {v['NDVI_P_threshold']:.3f} | {v['CAI_threshold']:.2f} | {v['n_flagged_ndvi']} / "
                 f"{v['n_flagged_cai']} / {v['n_flagged']} of {v['n']} |")
    (out / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (out / "meta.json").write_text(json.dumps({"args": vars(args), "version": __version__, **git,
                                               "seconds": round(time.time() - t0, 1), "python": sys.version,
                                               "platform": platform.platform()}, indent=2))
    (out / "run_summary.txt").write_text("; ".join(f"SNR {s}: flags {v['n_flagged']}/{v['n']}" for s, v in prop.items()),
                                         encoding="utf-8")
    print("\n".join(L[:20]))
    print(f"done in {time.time() - t0:.0f}s", flush=True)


def figure(med, concepts, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    slots = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]  # dataviz reference slots, fixed order by proxy
    surface, ink, muted = "#fcfcfb", "#0b0b0b", "#52514e"
    fig, axes = plt.subplots(1, 3, figsize=(15, 4), sharey=True, facecolor=surface)
    for ax, (factor, title) in zip(axes, (("moisture", "Moisture (MARMIT level)"), ("vegetation", "Green vegetation cover"),
                                          ("residue", "Dry residue cover"))):
        ax.set_facecolor(surface)
        for i, p in enumerate(concepts):
            for snr, ls in ((100, "-"), (200, "--")):
                if factor == "moisture":
                    g = med[(med.snr == snr) & (med.proxy == p) & (med.factor == "moisture")]
                else:
                    g = med[(med.snr == snr) & (med.proxy == p) & (med.factor == factor)]
                g = g.copy()
                g["x"] = [S.MOISTURE_LEVELS.index(next(m for m in S.MOISTURE_LEVELS if m[0] == lv)) if factor == "moisture"
                          else float(lv) for lv in g.level]
                g = g.sort_values("x")
                ax.plot(g.x, g.abs_rho, color=slots[i % len(slots)], ls=ls, marker="o", ms=4, lw=2,
                        label=f"{p}, SNR {snr}")
        ax.axhline(THRESH, color=muted, lw=0.8, ls=":")
        if factor == "moisture":
            ax.set_xticks(range(len(S.MOISTURE_LEVELS)), [m[0] for m in S.MOISTURE_LEVELS])
        ax.set_title(title, fontsize=10, color=ink)
        ax.grid(alpha=0.2, lw=0.6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.tick_params(colors=muted)
    axes[0].set_ylabel("|Spearman ρ| with constituent\n(median across endmember spectra)", color=ink)
    axes[-1].legend(fontsize=8, frameon=False, loc="upper left", bbox_to_anchor=(1.02, 1), labelcolor=ink)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
