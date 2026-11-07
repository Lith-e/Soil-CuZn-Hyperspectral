#!/usr/bin/env python
"""v0.5 Task 1: validate the pre-registered soil proxies on OSSL (PREREGISTRATION.md items 5-6, A1.1-A1.4, A1.8).

    python scripts/validate_proxies.py --ossl-raw data/OSSL/raw --ossl-cache data/features/ossl \
        --data-dir data/HYPERVIEW2 --lib data/USGS_splib07/ASCIIdata_splib07a \
        --selection results/v0.5/endmembers/selection.csv \
        --hv2-proxies results/v0.4/proxies/proxy_features.parquet --out results/v0.5/validation

Settings ("configs"): FWHM = local band spacing (primary) or 14 nm (sensitivity) x SNR 100 / 200.
Per config: OSSL CC-BY spectra (hv2bench/ossl.py) -> Gaussian resampling to the 230 PRISMA bands -> additive
noise (sigma_b = median resampled reflectance of band b / SNR) -> proxies (proxies.py, audit water-band list).

Constituent proxies (A1.3): OM_relslope, OM_vis ~ organic carbon (OC > 0, log for R^2); Clay_BD ~ clay;
Carb_BD ~ CaCO3 (raw). Per pair: n, Spearman rho, percentile bootstrap 95% CI (resampling samples), R^2 of
5-fold CV linear regression of the constituent on the proxy (pooled out-of-fold predictions). Subsets: all
CC-BY samples (decision), by dataset, by clay tercile (samples with clay; tercile cut points on clay).
Fe proxies (A1.1): every A1.8 goethite/hematite spectrum mixed linearly with every OSSL spectrum at
fractions 0, 1, 2, 5, 10, 20% (on the 2-nm grid; resampling is linear, so the resampled spectra are mixed),
then noise; rho(fraction, proxy) pooled over all mixtures (decision), per spectrum, median per type.
Decision (A1.3): pass if |rho| >= 0.5 at the primary FWHM; reported at SNR 100 and 200. If the two SNRs
disagree for a proxy, the report says so and no concept decision is made for it.
Distributions: proxies on the resampled OSSL spectra vs HYPERVIEW2 (week-1 whole-patch values); a proxy is
flagged if its HYPERVIEW2 median lies outside the OSSL 5-95% range.
Resumable: per-config proxy tables and per-endmember mixture proxies are cached in <out>/cache/.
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
from hv2bench import proxies as PX  # noqa: E402
from hv2bench.data import load_wavelengths, prisma_keep  # noqa: E402
from hv2bench.usgs import load_endmember  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_conformal import git_info  # noqa: E402

CONFIGS = [("spacing", 100), ("spacing", 200), (14.0, 100), (14.0, 200)]
PRIMARY = "spacing"
PAIRS = [("OM_relslope", "oc"), ("OM_vis", "oc"), ("Clay_BD", "clay"), ("Carb_BD", "caco3")]
FE = ["Fe_BD1", "Fe_BD2"]
FRACTIONS = (0.0, 0.01, 0.02, 0.05, 0.10, 0.20)
THRESH = 0.5
# item 7 / A1.3: sign of each constituent per element (0 = free)
CONSTITUENT_SIGN = {"oc": {"Cu": 1, "Zn": 1}, "clay": {"Cu": 1, "Zn": 1}, "fe_oxide": {"Cu": 1, "Zn": 1},
                    "caco3": {"Cu": 0, "Zn": -1}}


def cfg_name(fwhm, snr):
    return f"fwhm-{'spacing' if fwhm == 'spacing' else f'{fwhm:g}nm'}_snr{snr}"


def spearman(x, y):
    return float(np.corrcoef(rankdata(x), rankdata(y))[0, 1])


def boot_ci(x, y, n_boot, rng):
    n = len(x)
    v = np.empty(n_boot)
    for i in range(n_boot):
        idx = rng.integers(0, n, n)
        v[i] = spearman(x[idx], y[idx])
    v = v[np.isfinite(v)]
    return float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))


def cv_r2(x, y, seed):
    from sklearn.linear_model import LinearRegression
    from sklearn.model_selection import KFold, cross_val_predict
    p = cross_val_predict(LinearRegression(), x[:, None], y, cv=KFold(5, shuffle=True, random_state=seed))
    return float(1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum())


def proxies_for(R, wp, keep):
    return pd.DataFrame(PX.prisma_proxies(R, wp, keep))


# ----------------------------------------------------------------------------- per-config proxies
def config_proxies(cfg_i, fwhm, snr, R, wl, wp, keep, args, cache):
    path = cache / f"proxies_{cfg_name(fwhm, snr)}.parquet"
    Rb = O.resample(R, wl, wp, fwhm)
    if path.exists():
        return pd.read_parquet(path), Rb
    noisy, sig = O.add_noise(Rb, snr, seed=args.seed + 1000 * cfg_i)
    P = proxies_for(noisy, wp, keep)
    P.to_parquet(path, index=False)
    np.save(cache / f"sigma_{cfg_name(fwhm, snr)}.npy", sig)
    return P, Rb


def pair_stats(P, meta, cfg, args, rng):
    rows = []
    clay = meta["clay"].to_numpy(float)
    have_clay = np.isfinite(clay)
    cuts = np.quantile(clay[have_clay], [1 / 3, 2 / 3])
    terc = np.full(len(meta), "", object)
    terc[have_clay] = np.where(clay[have_clay] <= cuts[0], "T1", np.where(clay[have_clay] <= cuts[1], "T2", "T3"))
    ds = meta[O.KEY[0]].to_numpy()
    subsets = {"all": np.ones(len(meta), bool)} | {f"dataset={d}": ds == d for d in O.CCBY} | \
              {f"clay_tercile={t}": terc == t for t in ("T1", "T2", "T3")}
    for proxy, con in PAIRS:
        y_all = meta[con].to_numpy(float)
        x_all = P[proxy].to_numpy(float)
        ok = np.isfinite(x_all) & np.isfinite(y_all) & ((y_all > 0) if con == "oc" else True)
        for sname, sm in subsets.items():
            m = ok & sm
            n = int(m.sum())
            if n < 30:
                rows.append(dict(**cfg, proxy=proxy, constituent=con, subset=sname, n=n))
                continue
            x, y = x_all[m], y_all[m]
            rho = spearman(x, y)
            lo, hi = boot_ci(x, y, args.n_boot, rng)
            r2 = cv_r2(x, np.log(y) if con == "oc" else y, args.seed)
            rows.append(dict(**cfg, proxy=proxy, constituent=con, subset=sname, n=n, rho=rho, ci_lo=lo, ci_hi=hi,
                             r2_cv=r2, y_space="log" if con == "oc" else "raw"))
    return rows, {"clay_tercile_cuts": cuts.tolist()}


# ----------------------------------------------------------------------------- Fe mixtures
def fe_mixtures(cfg_i, fwhm, snr, Rb_soil, wl, wp, keep, sel, args, cache):
    sig = np.load(cache / f"sigma_{cfg_name(fwhm, snr)}.npy")
    f_col, out = np.repeat(FRACTIONS, len(Rb_soil)), {}
    for e_i, r in enumerate(sel.itertuples()):
        path = cache / f"femix_{cfg_name(fwhm, snr)}_{r.record}.npz"
        if not path.exists():
            em = load_endmember(args.lib, r.file, r.chapter, wl)
            em_b = O.resample(em[None, :], wl, wp, fwhm)[0]
            vals = {p: [] for p in FE}
            for f_i, f in enumerate(FRACTIONS):
                mix = (1 - f) * Rb_soil + f * em_b[None, :]
                rng = np.random.default_rng(args.seed + 100_000 + 1000 * cfg_i + 10 * e_i + f_i)
                mix = mix + rng.normal(size=mix.shape) * sig[None, :]
                P = PX.prisma_proxies(mix, wp, keep)
                for p in FE:
                    vals[p].append(P[p])
            np.savez(path, **{p: np.concatenate(v) for p, v in vals.items()}, fraction=f_col)
        with np.load(path) as z:
            out[r.record] = {p: z[p] for p in FE} | {"fraction": z["fraction"]}
    return out


def fe_stats(mix, sel, cfg):
    rows = []
    types = dict(zip(sel.record, sel.type))
    for p in FE:
        per = {}
        for rec, d in mix.items():
            m = np.isfinite(d[p])
            per[rec] = spearman(d["fraction"][m], d[p][m])
            rows.append(dict(**cfg, proxy=p, subset=f"spectrum={rec}", type=types[rec], n=int(m.sum()), rho=per[rec]))
        for t in ("goethite", "hematite"):
            v = [per[r] for r in per if types[r] == t]
            rows.append(dict(**cfg, proxy=p, subset=f"median_{t}", type=t, n=len(v), rho=float(np.median(v))))
            fx = np.concatenate([mix[r]["fraction"] for r in mix if types[r] == t])
            px = np.concatenate([mix[r][p] for r in mix if types[r] == t])
            m = np.isfinite(px)
            rows.append(dict(**cfg, proxy=p, subset=f"pooled_{t}", type=t, n=int(m.sum()), rho=spearman(fx[m], px[m])))
        fx = np.concatenate([d["fraction"] for d in mix.values()])
        px = np.concatenate([d[p] for d in mix.values()])
        m = np.isfinite(px)
        rows.append(dict(**cfg, proxy=p, subset="all", type="goethite+hematite", n=int(m.sum()),
                         rho=spearman(fx[m], px[m])))
    return rows


# ----------------------------------------------------------------------------- decisions and report
def decisions(V):
    """Pass/fail per proxy at the primary FWHM, all samples / all mixtures, at each SNR."""
    out = {}
    d = V[(V.fwhm == PRIMARY) & (V.subset == "all")]
    for proxy in [p for p, _ in PAIRS] + FE:
        q = d[d.proxy == proxy].set_index("snr")
        res = {int(s): dict(rho=float(q.loc[s, "rho"]), passed=bool(abs(q.loc[s, "rho"]) >= THRESH)) for s in q.index}
        agree = len({v["passed"] for v in res.values()}) == 1
        con = "fe_oxide" if proxy in FE else dict(PAIRS)[proxy]
        rho0 = res[min(res)]["rho"]
        o = int(np.sign(rho0)) if agree and res[min(res)]["passed"] else 0
        out[proxy] = dict(constituent=con, by_snr=res, snr_agree=agree,
                          decision=("pass" if res[min(res)]["passed"] else "fail") if agree else "undecided (SNRs disagree)",
                          orientation=o if agree and res[min(res)]["passed"] else None,
                          constraint={e: (o * CONSTITUENT_SIGN[con][e]) for e in ("Cu", "Zn")}
                          if agree and res[min(res)]["passed"] else None)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ossl-raw", required=True)
    ap.add_argument("--ossl-cache", required=True)
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--lib", required=True)
    ap.add_argument("--selection", required=True)
    ap.add_argument("--hv2-proxies", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n-boot", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=70_000)
    args = ap.parse_args()
    out = Path(args.out)
    cache = out / "cache"
    cache.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    git = git_info(Path(__file__).resolve().parents[2])
    meta, R, wl = O.load_ccby(args.ossl_raw, args.ossl_cache)
    wp = load_wavelengths(Path(args.data_dir))["prisma"]
    keep = prisma_keep(len(wp), "audit")
    sel = pd.read_csv(args.selection)
    fe_sel = sel[sel.type.isin(["goethite", "hematite"])].reset_index(drop=True)
    print(f"OSSL CC-BY spectra {len(meta)}; Fe-oxide endmembers {len(fe_sel)}; git {git}", flush=True)

    rows, fe_rows, dist_rows, info = [], [], [], {}
    rng = np.random.default_rng(args.seed)
    HV = pd.read_parquet(args.hv2_proxies)
    for ci, (fwhm, snr) in enumerate(CONFIGS):
        cfg = dict(fwhm="spacing" if fwhm == "spacing" else f"{fwhm:g}nm", snr=snr)
        P, Rb = config_proxies(ci, fwhm, snr, R, wl, wp, keep, args, cache)
        r_, inf = pair_stats(P, meta, cfg, args, rng)
        rows += r_
        info.update(inf)
        print(f"{cfg_name(fwhm, snr)}: constituent stats done ({time.time() - t0:.0f}s)", flush=True)
        mix = fe_mixtures(ci, fwhm, snr, Rb, wl, wp, keep, fe_sel, args, cache)
        fe_rows += fe_stats(mix, fe_sel, cfg)
        print(f"{cfg_name(fwhm, snr)}: Fe mixtures done ({time.time() - t0:.0f}s)", flush=True)
        for p in PX.PRISMA_PROXIES:
            q = np.nanpercentile(P[p], [5, 25, 50, 75, 95])
            h = np.nanpercentile(HV[p], [5, 25, 50, 75, 95])
            dist_rows.append(dict(**cfg, proxy=p, **{f"ossl_p{k}": v for k, v in zip((5, 25, 50, 75, 95), q)},
                                  **{f"hv2_p{k}": v for k, v in zip((5, 25, 50, 75, 95), h)},
                                  hv2_median_outside_ossl_5_95=bool(h[2] < q[0] or h[2] > q[4])))
    C_ = pd.DataFrame(rows).assign(kind="constituent")
    F_ = pd.DataFrame(fe_rows).assign(kind="fe_mixture", constituent="fe_oxide_fraction")
    V = pd.concat([C_, F_], ignore_index=True)
    V.to_csv(out / "validation.csv", index=False)
    Dd = pd.DataFrame(dist_rows)
    Dd.to_csv(out / "distributions.csv", index=False)
    dec = decisions(V)
    concepts = {p: d for p, d in dec.items() if d["decision"] == "pass"}
    soil_pass = len(concepts) > 0
    undecided = [p for p, d in dec.items() if d["decision"].startswith("undecided")]
    (out / "decisions.json").write_text(json.dumps(dict(decisions=dec, concepts=list(concepts),
                                                        undecided=undecided, **info), indent=2))

    # ---------------- report (numbers only, no interpretation)
    L = ["# Proxy validation on OSSL (Task 1)", "",
         f"hv2bench {__version__}, git {git['git_hash']}. PREREGISTRATION.md items 5-6 and A1.1-A1.4, A1.8 "
         f"(tag prereg-v1-a1). OSSL v1.2 CC-BY rows (KSSL.SSL, ICRAF.ISRIC): {len(meta)} spectra with every "
         f"2-nm value in 400-2500 nm. Resampling to the 230 PRISMA bands with Gaussian responses; primary FWHM = "
         f"local band spacing ({O.local_spacing(wp).min():.2f}-{O.local_spacing(wp).max():.2f} nm), sensitivity "
         f"FWHM = 14 nm. Noise: additive Gaussian, sigma_b = median resampled reflectance / SNR (SNR 100, 200; "
         f"seeds {args.seed} + 1000 x config). Bootstrap: {args.n_boot} resamples of samples (seed {args.seed}). "
         f"OC pairs use OC > 0 (log OC for R²). Clay tercile cut points: "
         f"{', '.join(f'{c:.1f}' for c in info['clay_tercile_cuts'])} %.", "",
         "## Decision (primary FWHM, all samples / all mixtures; pass if |ρ| ≥ 0.5)", "",
         "| Proxy | Tested against | ρ at SNR 100 | ρ at SNR 200 | Decision | Orientation o | Constraint Cu | Constraint Zn |",
         "|---|---|---|---|---|---|---|---|"]
    sym = {1: "+ (increasing)", -1: "− (decreasing)", 0: "free"}
    for p, d in dec.items():
        c = d["constraint"]
        L.append(f"| {p} | {d['constituent']} | {d['by_snr'][100]['rho']:.3f} | {d['by_snr'][200]['rho']:.3f} | "
                 f"{d['decision']} | {'' if d['orientation'] is None else d['orientation']:} | "
                 f"{'' if c is None else sym[c['Cu']]} | {'' if c is None else sym[c['Zn']]} |")
    L += ["", f"Concept set: {', '.join(concepts) if concepts else 'none'}."
          + (f" Fe concepts are simulation-validated only (A1.1)." if any(p in FE for p in concepts) else ""),
          (f"Undecided (SNR 100 and 200 disagree): {', '.join(undecided)}." if undecided else ""),
          ("STOP RULE (b): no soil proxy passes validation." if not soil_pass else ""), "",
          "## Constituent proxies, all settings", "",
          "| FWHM | SNR | Proxy | Constituent | Subset | n | ρ [95% CI] | CV R² |", "|---|---|---|---|---|---|---|---|"]
    for r in C_.itertuples():
        cell = "" if pd.isna(getattr(r, "rho", np.nan)) else f"{r.rho:.3f} [{r.ci_lo:.3f}, {r.ci_hi:.3f}]"
        r2 = "" if pd.isna(getattr(r, "r2_cv", np.nan)) else f"{r.r2_cv:.3f}"
        L.append(f"| {r.fwhm} | {r.snr} | {r.proxy} | {r.constituent} | {r.subset} | {r.n} | {cell} | {r2} |")
    L += ["", "## Fe-oxide mixtures (ρ between added fraction and proxy)", "",
          f"{len(fe_sel)} splib07a spectra (A1.8) x {len(meta)} OSSL spectra x fractions {', '.join(f'{f:g}' for f in FRACTIONS)}.",
          "", "| FWHM | SNR | Proxy | All mixtures | Pooled goethite | Pooled hematite | Median goethite | Median hematite |",
          "|---|---|---|---|---|---|---|---|"]
    for (fw, sn, p), g in F_.groupby(["fwhm", "snr", "proxy"], sort=False):
        gg = g.set_index("subset").rho
        L.append(f"| {fw} | {sn} | {p} | {gg['all']:.3f} | {gg['pooled_goethite']:.3f} | {gg['pooled_hematite']:.3f} | "
                 f"{gg['median_goethite']:.3f} | {gg['median_hematite']:.3f} |")
    L += ["", "Per-spectrum ρ: validation.csv (subset = spectrum=<record>).", "",
          "## Distributions: OSSL-resampled vs HYPERVIEW2 (week-1 whole-patch proxies)", "",
          "| FWHM | SNR | Proxy | OSSL 5 / 25 / 50 / 75 / 95 % | HYPERVIEW2 5 / 25 / 50 / 75 / 95 % | HV2 median outside OSSL 5–95 % |",
          "|---|---|---|---|---|---|"]
    for r in Dd.itertuples():
        o = " / ".join(f"{getattr(r, f'ossl_p{k}'):.4g}" for k in (5, 25, 50, 75, 95))
        h = " / ".join(f"{getattr(r, f'hv2_p{k}'):.4g}" for k in (5, 25, 50, 75, 95))
        L.append(f"| {r.fwhm} | {r.snr} | {r.proxy} | {o} | {h} | {'yes' if r.hv2_median_outside_ossl_5_95 else 'no'} |")
    (out / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    meta_out = {"args": vars(args), "hv2bench_version": __version__, **git, "python": sys.version,
                "platform": platform.platform(), "seconds": round(time.time() - t0, 1), "configs": CONFIGS,
                "fractions": FRACTIONS, "n_ossl": int(len(meta)), "endmembers": fe_sel.record.tolist()}
    (out / "meta.json").write_text(json.dumps(meta_out, indent=2, default=str))
    summ = (f"concepts: {', '.join(concepts) if concepts else 'none'}"
            + (f"; undecided: {', '.join(undecided)}" if undecided else "")
            + ("; STOP (b): no soil proxy passes" if not soil_pass else ""))
    (out / "run_summary.txt").write_text(summ, encoding="utf-8")
    print("\n".join(L[:20]))
    print(f"done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
