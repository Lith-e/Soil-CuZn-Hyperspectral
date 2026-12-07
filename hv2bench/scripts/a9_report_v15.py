#!/usr/bin/env python
"""v0.15-a9run step 3: independent re-check of every A9 number from the saved files (<= 1e-12) and the supplementary
figure. No fit, no prediction, no new statistic: everything is recomputed from the analysis outputs and compared.

    python a9_report_v15.py --an results/v0.15/a9/<ts> --pred results/v0.15/a9 --out <folder>

Re-checks (each max |difference| <= 1e-12, else exit 1 before any figure is written):
  1  per-soil coverage and relative width (per_soil_level.csv) from intervals.parquet, recomputed here (coverage per
     repeat = mean of the covered flags, then mean over repeats; width = median(w) / median(as-observed reference w)).
  2  A9.3 cells (a93_cells.csv): median over soils, the soil bootstrap (default_rng(190000) fresh per cell, 2,000,
     percentiles 2.5 / 97.5), label, Lobell mean (fig_mf3_data.csv), median relative width; and the summary word.
  3  table (c) a9_per_soil.csv from per_soil_level.csv.
  4  A9.4 a94_spearman.csv: gap = 0.90 - mean full-mask reference coverage over the soil's levels; Spearman and the
     bootstrap (default_rng(190001), 2,000) recomputed; soil properties re-read (hick_v15.soil_properties).
  5  A9.5: drift_log of every lab spectrum recomputed from the saved repeat-0 full-model predictions
     (hick_units/B__r0f{f}__full.npz {t}__raw_lab); drift_pct = 100 (exp - 1); bins (a95_bins.csv) from
     a95_per_spectrum.csv. (The relative width per spectrum is the analysis' own output; its bins are re-checked.)
Figure fig_a9_coverage: IEEE double column (7.16 in), 2 x 2 panels (Cu / Zn x full-mask / one-pixel); reference
coverage of each Hick soil (grey dots) by level, the median over soils with its 95% bootstrap interval (black), the
Lobell mean (open diamond) and the 0.90 line. Vector PDF + 600-dpi PNG; plotted_values.csv read back from the
artists and compared with the sources; fonts >= 8 pt; no text outside the figure; white PNG edge.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import hick_v15 as H  # noqa: E402
from figfix_v14 import drawn_texts, mpl  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
REF = "mondrian_cvplus_norm_G_S2"
MF3 = ROOT / "results/v0.11/paper/mf3/20261119_231413/fig_mf3_data.csv"
TOL, NB, NOM, DPI, W_IN, MIN_PT = 1e-12, 2000, 0.90, 600, 7.16, 8.0
LEVELS, GROUPS, EL = (5, 9, 16, 23), ("s2_full", "s2_1px"), ("Cu", "Zn")
GNAME = {"s2_full": "full-mask", "s2_1px": "one-pixel"}
ap = argparse.ArgumentParser()
ap.add_argument("--an", required=True)
ap.add_argument("--pred", required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args()
an, pred, out = Path(a.an), Path(a.pred), Path(a.out)
out.mkdir(parents=True, exist_ok=True)
CH = []
TIE = 1e-12


def rcsv(p):
    return pd.read_csv(p, float_precision="round_trip")    # exact float round trip (pandas' default parser is not)


def rec(name, diff, n):
    CH.append(dict(check=name, n_values=int(n), max_abs_diff=float(diff), passed=bool(diff <= TOL)))
    print(f"[{'pass' if diff <= TOL else 'FAIL'}] {name}: {n} values, max |diff| {diff:.2e}")


def mdiff(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    assert x.shape == y.shape, (x.shape, y.shape)
    both_nan = np.isnan(x) & np.isnan(y)
    return float(np.where(both_nan, 0.0, np.abs(x - y)).max()) if x.size else 0.0


# ---- 1. per-soil coverage and width from the intervals
iv = pd.read_parquet(an / "intervals.parquet")
ps = rcsv(an / "per_soil_level.csv")
lob = iv[iv.family == "lob"]
cov = (lob.groupby(["element", "method", "g_s2", "soil", "smc", "repeat"])["cov"].mean()
       .groupby(["element", "method", "g_s2", "soil", "smc"]).mean().rename("cov_re").reset_index())
ro = iv[(iv.family == "obs") & (iv.method == REF)][["repeat", "sample_index", "element", "w"]].rename(columns={"w": "w0"})
lw = lob.merge(ro, on=["repeat", "sample_index", "element"])
wr = lw.groupby(["element", "method", "g_s2", "soil", "smc"]).agg(m=("w", "median"), m0=("w0", "median")).reset_index()
wr["wrel_re"] = wr.m / wr.m0
chkdf = ps.merge(cov.rename(columns={"g_s2": "group"}), on=["element", "method", "group", "soil", "smc"]) \
          .merge(wr.rename(columns={"g_s2": "group"}), on=["element", "method", "group", "soil", "smc"])
assert len(chkdf) == len(ps) == len(cov)
rec("1 per-soil coverage from intervals.parquet", mdiff(chkdf.coverage, chkdf.cov_re), len(chkdf))
rec("1 per-soil relative width from intervals.parquet", mdiff(chkdf.width_rel, chkdf.wrel_re), len(chkdf))

# ---- 2. A9.3 cells and the summary word
T = rcsv(an / "a93_cells.csv")
mf3 = rcsv(MF3)
re_rows = []
for r in T.itertuples():
    q = ps[(ps.method == r.method) & (ps.element == r.element) & (ps.group == r.group) & (ps.smc == r.smc)]
    v = q.coverage.values
    idx = np.random.default_rng(190000).integers(0, len(v), size=(NB, len(v)))
    lo, hi = np.percentile(np.median(v[idx], axis=1), [2.5, 97.5])
    lab = "below" if hi < NOM - TIE else ("above" if lo > NOM + TIE else "contains 0.90")
    lm = mf3[(mf3.element == r.element) & (mf3.g_s2 == r.group) & (mf3.smc == r.smc)
             & (mf3.method == ("ref" if r.method == REF else "cvplus"))].coverage_mean_4_soils
    re_rows.append(dict(n=len(v), med=np.median(v), lo=lo, hi=hi, lab=lab, lm=float(lm.iloc[0]),
                        wrel=float(q.width_rel.median())))
R2 = pd.DataFrame(re_rows)
rec("2 A9.3 number of soils", mdiff(T.n_soils, R2.n), len(T))
rec("2 A9.3 median coverage", mdiff(T.median_coverage, R2.med), len(T))
rec("2 A9.3 bootstrap bounds", max(mdiff(T.boot_lo, R2.lo), mdiff(T.boot_hi, R2.hi)), 2 * len(T))
rec("2 A9.3 Lobell mean", mdiff(T.lobell_mean, R2.lm), len(T))
rec("2 A9.3 median relative width", mdiff(T.median_width_rel, R2.wrel), len(T))
rec("2 A9.3 labels (mismatches)", float((T.label.values != R2.lab.values).sum()), len(T))
six = [("Zn", v) for v in LEVELS] + [("Cu", 5), ("Cu", 9)]
fm = T[(T.method == REF) & (T.group == "s2_full")].set_index(["element", "smc"]).label
below = [fm[c] == "below" for c in six]
word = "replicated" if all(below) else ("partly replicated" if any(below) else "not replicated")
meta = json.loads((an / "meta.json").read_text(encoding="utf-8"))
rec("2 summary word (mismatch)", float(word != meta["summary"]), 1)

# ---- 3. table (c)
PS = rcsv(an / "a9_per_soil.csv")
q = ps[ps.method == REF]
d3 = 0.0
for t in EL:
    for g in GROUPS:
        m = q[(q.element == t) & (q.group == g)].groupby("soil").coverage.mean()
        d3 = max(d3, mdiff(PS.set_index("soil")[f"{t} {g}"].loc[m.index], m.values))
rec("3 table (c) per-soil means", d3, len(PS) * 4)

# ---- 4. A9.4
S = rcsv(an / "a94_spearman.csv")
props = H.soil_properties()
d4, n4 = 0.0, 0
for r in S.itertuples():
    qq = q[(q.element == r.element) & (q.group == "s2_full")]
    gap = (NOM - qq.groupby("soil").coverage.mean()).rename("gap").reset_index().merge(props, on="soil")
    gap["gap"] = gap.gap.round(12)
    x, y = gap[r.property].values, gap.gap.values
    rho = stats.spearmanr(x, y).statistic
    idx = np.random.default_rng(190001).integers(0, len(x), size=(NB, len(x)))
    bs = [stats.spearmanr(x[i], y[i]).statistic for i in idx if np.ptp(x[i]) > 0 and np.ptp(y[i]) > 0]
    lo, hi = np.percentile(bs, [2.5, 97.5])
    d4 = max(d4, abs(rho - r.rho), abs(lo - r.boot_lo), abs(hi - r.boot_hi), abs(len(gap) - r.n),
             abs((NB - len(bs)) - r.resamples_dropped))
    n4 += 5
rec("4 A9.4 rho, bootstrap bounds, n, dropped resamples", d4, n4)

# ---- 5. A9.5
per = rcsv(an / "a95_per_spectrum.csv")
meta_h, wl, Rh = H.hick_data()
dry = {s: int(d.smc.idxmin()) for s, d in meta_h.groupby("soil")}
dry_of = np.array([dry[s] for s in meta_h.soil])
d5 = 0.0
for t in EL:
    P = [np.load(pred / "hick_units" / f"B__r0f{f}__full.npz")[f"{t}__raw_lab"] for f in range(5)]
    D = np.stack([np.log(np.maximum(p, 1e-12)) - np.log(np.maximum(p, 1e-12))[dry_of] for p in P]).mean(0)
    pl = per[(per.quantity == "drift_log") & (per.element == t)]
    pp = per[(per.quantity == "drift_pct") & (per.element == t)]
    assert np.array_equal(pl.soil.values, meta_h.soil.values) and np.array_equal(pl.smc.values, meta_h.smc.values)
    d5 = max(d5, mdiff(pl.value, D), mdiff(pp.value, 100 * np.expm1(D)))
rec("5 A9.5 drift per spectrum (log, percent) from the saved full-model predictions", d5, 4 * len(meta_h))
B5 = rcsv(an / "a95_bins.csv")
sb = per.groupby(["quantity", "element", "assumed_group", "bin", "soil"])["value"].mean()
ag = sb.groupby(["quantity", "element", "assumed_group", "bin"]).agg(["size", "median", "min", "max"]).reset_index()
mm = B5.merge(ag, on=["quantity", "element", "assumed_group", "bin"])
assert len(mm) == len(B5) == len(ag)
rec("5 A9.5 bins: n soils, median, min, max", max(mdiff(mm.n_soils, mm["size"]), mdiff(mm["median_x"], mm["median_y"]),
                                                mdiff(mm["min_x"], mm["min_y"]), mdiff(mm["max_x"], mm["max_y"])), 4 * len(mm))
C = pd.DataFrame(CH)
C.to_csv(out / "checks.csv", index=False)
if not C.passed.all():
    raise SystemExit("STOP: a re-check failed; no figure written")

# ---- figure
plt = mpl()
fig, axes = plt.subplots(2, 2, figsize=(W_IN, 4.6), sharey=True)
ymin = min(ps[ps.method == REF].coverage.min(), T[T.method == REF].boot_lo.min(), T[T.method == REF].lobell_mean.min(),
           0.9) - 0.02
YTOP = 1.012                                  # headroom: soils at coverage 1.000 are not cut by the frame
ART, PV = [], []
soils = sorted(ps.soil.unique())
for i, t in enumerate(EL):
    for j, g in enumerate(GROUPS):
        ax = axes[i, j]
        ax.axhline(NOM, color="0.35", lw=0.8, ls=(0, (4, 3)), zorder=1)
        for k, v in enumerate(LEVELS):
            qd = ps[(ps.method == REF) & (ps.element == t) & (ps.group == g) & (ps.smc == v)].sort_values("soil")
            x = k - 0.32 + 0.24 * (qd.soil.map({s: n for n, s in enumerate(soils)}).values / (len(soils) - 1))
            sc = ax.scatter(x, qd.coverage.values, s=7, color="0.62", lw=0, zorder=2)
            ART.append(("soil", t, g, v, sc, qd.coverage.values, "per_soil_level.csv", "coverage"))
            c = T[(T.method == REF) & (T.element == t) & (T.group == g) & (T.smc == v)].iloc[0]
            eb = ax.errorbar([k + 0.08], [c.median_coverage], yerr=[[c.median_coverage - c.boot_lo], [c.boot_hi - c.median_coverage]],
                             fmt="s", ms=4.5, color="black", lw=1.0, capsize=2.5, capthick=1.0, zorder=4)
            ART.append(("median", t, g, v, eb, np.array([c.median_coverage, c.boot_lo, c.boot_hi]), "a93_cells.csv",
                        "median_coverage, boot_lo, boot_hi"))
            ln, = ax.plot([k + 0.26], [c.lobell_mean], "D", ms=4.5, mfc="white", mec="black", mew=1.0, zorder=5)
            ART.append(("lobell", t, g, v, ln, np.array([c.lobell_mean]), "a93_cells.csv (= fig_mf3_data.csv)", "lobell_mean"))
        ax.set_xticks(range(4), [str(v) for v in LEVELS])
        ax.set_xlim(-0.5, 3.5)
        ax.set_ylim(ymin, YTOP)
        ax.set_title(f"({'abcd'[2 * i + j]}) {t}, {GNAME[g]}")
        if i == 1:
            ax.set_xlabel("Volumetric moisture of the wet copy (vol%)")
        if j == 0:
            ax.set_ylabel("Coverage of 90% intervals")
h = [plt.Line2D([], [], ls="", marker="o", ms=3, color="0.62"),
     plt.Line2D([], [], ls="-", marker="s", ms=4.5, color="black", lw=1.0),
     plt.Line2D([], [], ls="", marker="D", ms=4.5, mfc="white", mec="black", mew=1.0),
     plt.Line2D([], [], ls=(0, (4, 3)), color="0.35", lw=0.8)]
fig.legend(h, ["Hick soil (28 laboratory soils)", "Median over Hick soils, 95% bootstrap interval",
               "Lobell & Asner mean (4 soils)", "Target 0.90"], loc="lower center", ncol=2, frameon=False,
           bbox_to_anchor=(0.5, 0.0), handlelength=1.8, columnspacing=1.2)
fig.tight_layout(rect=(0, 0.10, 1, 1))
# read the plotted values back from the artists
for kind, t, g, v, art, src, sfile, scol in ART:
    if kind == "soil":
        y = art.get_offsets()[:, 1]
    elif kind == "median":
        y = np.array([art.lines[0].get_ydata()[0], *art.lines[2][0].get_segments()[0][:, 1]])
    else:
        y = np.asarray(art.get_ydata(), float)
    for n, (yy, ss) in enumerate(zip(y, src)):
        PV.append(dict(panel=f"{t} {GNAME[g]}", series=kind, smc=v, i=n, plotted=float(yy), source_value=float(ss),
                       source=f"{an.as_posix()}/{sfile}", column=scol, abs_diff=abs(float(yy) - float(ss))))
PVd = pd.DataFrame(PV)
PVd.to_csv(out / "plotted_values.csv", index=False)
worst = float(PVd.abs_diff.max())
if not worst <= TOL:
    raise SystemExit(f"STOP: plotted values differ from the sources by {worst:.3e}; no figure written")
fig.canvas.draw()
r = fig.canvas.get_renderer()
Wd, Hd = fig.bbox.width, fig.bbox.height
small = [(x.get_text()[:30], x.get_fontsize()) for x in drawn_texts(fig) if x.get_fontsize() < MIN_PT - 1e-9]
outside = [x.get_text()[:30] for x in drawn_texts(fig) if (lambda b: b.x0 < -0.5 or b.y0 < -0.5 or b.x1 > Wd + 0.5 or b.y1 > Hd + 0.5)(x.get_window_extent(r))]
fig.savefig(out / "fig_a9_coverage.pdf")
fig.savefig(out / "fig_a9_coverage.png", dpi=DPI)
import matplotlib.image as mimg  # noqa: E402
img = mimg.imread(out / "fig_a9_coverage.png")[..., :3]
lum = img @ np.array([0.2126, 0.7152, 0.0722])
edge = np.concatenate([lum[:3].ravel(), lum[-3:].ravel(), lum[:, :3].ravel(), lum[:, -3:].ravel()])
fc = dict(width_in=float(fig.get_size_inches()[0]), png_px=list(img.shape[:2]), plotted_values=len(PVd),
          plotted_max_abs_diff=worst, fonts_below_8pt=small, text_outside=outside, png_edge_nonwhite=int((edge < 0.97).sum()),
          y_range=[float(ymin), YTOP], passed=bool(not small and not outside and int((edge < 0.97).sum()) == 0
                                                    and abs(fig.get_size_inches()[0] - W_IN) < 1e-9))
(out / "figure_checks.json").write_text(json.dumps(fc, indent=1), encoding="utf-8")
s = (f"A9 report: {int(C.passed.sum())}/{len(C)} re-checks passed (max |diff| {C.max_abs_diff.max():.1e}); figure "
     f"fig_a9_coverage (PDF + {DPI}-dpi PNG): {len(PVd)} plotted values, max |diff| {worst:.1e}; figure checks "
     f"{'passed' if fc['passed'] else 'FAILED'}; summary word {word}")
(out / "run_summary.txt").write_text(s + "\n", encoding="utf-8")
print(json.dumps(fc, indent=1))
print(s)
if not fc["passed"]:
    raise SystemExit(1)
