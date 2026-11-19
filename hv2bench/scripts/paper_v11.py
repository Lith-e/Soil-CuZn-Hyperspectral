#!/usr/bin/env python
"""v0.11 writing phase: main-text tables and figures from SAVED outputs only (no fit, no new analysis).

    python paper_v11.py --stage mt1|mt2|mt3|mt4|mf1|mf2|mf3|mf4|mf5 --out results/v0.11/paper

Added 19 Nov 2026 (second instruction):
  mt4  M-T4 A4 Shapley split, condensed: shares by band group, all test plots, Cu and Zn, MARMIT m4 and Lobell 23 vol%,
       from results/v0.8/a4/analysis/shapley/20261113_115607/shapley_mean.csv. Groups shown by a fixed rule: share >= 10%
       in at least one of the four columns; the rest pooled as "Other three". Full table to the supplement.
  mf3  M-F3 hero restyled: the data and aggregation of analysis_v10_a7.hero (coverage_cells.csv, held-out soil, mean over
       the 4 soils per level), IEEE width, no title, colours / markers as M-F4.
  mf1  M-F1 overview diagram (no data): six boxes left to right and a pre-registration strip; tag names and dates read
       from git (git for-each-ref refs/tags/prereg-v1*).

Each stage writes results/v0.11/paper/<stage>/<YYYYmmdd_HHMMSS>/ with the table (csv, md, tex) or the figure (vector PDF
and PNG at 300 dpi), and a meta.json naming every source folder / file and the git state. Decisions of 19 Nov 2026 are
recorded in docs/paper_assets.md (item 6 / section 13).

Sources (pinned; docs/paper_assets.md sections 10-13):
  mt1  M-T1 benchmark, condensed. runs/20261031_150634_phase0_final/tables/table1_main_benchmark.csv (15 configurations;
       winner row = v0.2 in-fold run 20261029_120422_hv2v2_B2_hs_infold), Friedman mean ranks
       runs/20261114_104813_posthoc_friedman_phase0/results/avg_ranks.csv (post hoc, not registered), model B per fold
       results/v0.8/a3/analysis/tables/20261112_155401/accuracy_folds.csv (model == "B", 15 folds; mean ± SD, ddof 1).
       Row labels by the user's decision (4): "Model B (used in all moisture analyses)" and "best benchmark configuration
       (v0.2 in-fold run)". The v0.4.1 winner (Cu 0.538) is not a row (supplement, T7).
  mt2  M-T2 coverage under moisture, 90%, per element x S2 group x method (plain CV+, reference, M1 with I_S2 on W_s,
       registered M1, A7a, A7b). results/v0.10/a7/analysis/report/20261119_103419/cell_summary.csv (held-out-soil fold
       coverage min-max over the 4 leave-one-soil-out folds; K-M coverage min-max over the 4 fold calibration sets;
       width / reference and interval score / reference = median over folds, same copies; over-covered folds = fold
       97.5% CI lower bound > 0.95, reporting note c007c4e) and the rule's pass map
       results/v0.10/a7/analysis/rule/20261119_103025/pass_map.csv (A7a, A7b only; the comparators are not ruled).
  mt3  M-T3 registered improvement attempts and ceiling tests, one row each, numbers read from the saved CSVs; each
       computed verdict is checked against the verdict written in PREREGISTRATION.md (STOP if they differ).
       T24 and T28 are rows (rule: items 2, 7, 9; verdict: A2.1). T27 has fixed parameters (item 8) but no recorded
       verdict, so it is one "exploratory" row pointing to the supplement. T55 (multi-element oracle) is a row marked
       "not registered, exploratory".
  mf2  M-F2 dry vs wet spectra. Wet copies regenerated (figure only) from the registered transforms and saved
       parameters: MARMIT levels m1-m7 (simulate.MOISTURE_LEVELS), Kubelka-Munk k1-k4 (simulate.KM_LEVELS), Lobell
       transfer factors results/v0.8/a3/analysis/lobfit/20261113_094438/transfer_factors.npz, applied exactly as the
       saved predictions were made (run_v06_a2._both, analysis_v08_a3b.transfer_bundle). Plot chosen by a fixed rule:
       among the 1,502 full-mask plots, the one whose dry mean reflectance (mean of the as-observed PRISMA spectrum over
       B's 180 input bands, analysis_v08_a3b.b_input_bands) is closest to the median of those values (ties: lowest
       sample index); repeat 0 gives its outer fold f. CHECK: model B r0f<f> full (results/v0.8/a3/models) re-predicts
       the recomputed copies (Cu, Zn, mg/kg) and must match the saved predictions (results/v0.8/a3/units/B__r0f<f>__full.npz
       for as observed, MARMIT, K-M; results/v0.8/a3/lob_units/B__r0f<f>__full.npz for Lobell) to <= 1e-12 mg/kg,
       else STOP and no figure. Panel (b): MARMIT fit error (RMSE, 400-2490 nm file grid) by moisture level, per soil,
       from results/v0.8/a3/analysis/lobfit/20261113_094438/a_fit_per_spectrum.csv. Raw Lobell spectra are NOT shown
       (user's decision (2), until the permission holder confirms).
  mf4  M-F4 coverage vs relative width, held-out-soil copies, per method x element x S2 group: marker = median over
       the 4 folds; bars = fold min-max. results/v0.10/a7/analysis/report/20261119_103419/fold_table.csv (set "heldout").
  mf5  M-F5 reference coverage on the as-observed plots by I_S2 quintile (1 = driest, 5 = wettest; o * I_S2) per S2
       group, Clopper-Pearson 95% (mean of per-repeat bounds). results/v0.10/a7/analysis/rule/20261119_103025/
       secondary_is2_quintiles.csv (A7.7, descriptive).

Figures: IEEE widths 3.5 in (single column) / 7.16 in (double), 8 pt text, no titles inside figures (panel letters
only), PDF with embedded TrueType fonts (fonttype 42) + PNG 300 dpi. Colours: the dataviz skill's categorical palette in
fixed order, with a distinct marker per series so identity never rests on colour alone.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "hv2bench"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_conformal import git_info  # noqa: E402

# ---------------------------------------------------------------- pinned sources
PHASE0 = ROOT / "runs/20261031_150634_phase0_final/tables/table1_main_benchmark.csv"
FRIEDMAN = ROOT / "runs/20261114_104813_posthoc_friedman_phase0/results/avg_ranks.csv"
B_ACC = ROOT / "results/v0.8/a3/analysis/tables/20261112_155401/accuracy_folds.csv"
A7_RULE = ROOT / "results/v0.10/a7/analysis/rule/20261119_103025"
A7_REPORT = ROOT / "results/v0.10/a7/analysis/report/20261119_103419"
LOBFIT = ROOT / "results/v0.8/a3/analysis/lobfit/20261113_094438"
A3_UNITS = ROOT / "results/v0.8/a3"
BOTTLENECK = ROOT / "results/v0.5/bottleneck/statistics.csv"
HYPOTHESES = ROOT / "results/v0.5/robustness/hypotheses.csv"
A2 = ROOT / "results/v0.6/a2/analysis/20261110_232124"
A5_RULE = ROOT / "results/v0.9/a5/analysis/rule/20261116_144952/rule_table.csv"
A6_RULE = ROOT / "results/v0.9/a6/analysis/rule/20261116_181942/rule_table.csv"
ORACLE = ROOT / "results/v0.9/diag_multielement/20261114_152615/step2_oracle_summary.csv"
INVARIANT = ROOT / "results/v0.4/invariant/table_invariant.md"
S2_ZERO = ROOT / "runs/20261117_094825_a6_s2_mask_zero_check/results/table.md"

TOL_MF2 = 1e-12          # mg/kg, user's decision (1)
NOM = 0.90
EL = ("Cu", "Zn")
S2_ORDER = ("s2_full", "s2_1px")
S2_NAME = {"s2_full": "S2 full-mask", "s2_1px": "S2 one-pixel"}
M_ORDER = ("cvplus", "ref", "M1_IS2_W", "M1_IP_reg", "A7a", "A7b")
M_NAME = {"cvplus": "Plain CV+", "ref": "Reference (normalised Mondrian CV+)", "M1_IS2_W": "M1 with I_S2 on W_s",
          "M1_IP_reg": "Registered M1 (I_P, MARMIT copies)", "A7a": "A7a (max score)", "A7b": "A7b (spread in the scale)"}
M_SHORT = {"cvplus": "Plain CV+", "ref": "Reference", "M1_IS2_W": "M1 (I_S2, W_s)", "M1_IP_reg": "Registered M1",
           "A7a": "A7a", "A7b": "A7b"}
# dataviz skill, references/palette.md, categorical slots 1-8 (light), fixed order
SERIES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
MARKERS = ["o", "s", "^", "v", "D", "P"]
SEQ_BLUE = ["#86b6ef", "#6da7ec", "#5598e7", "#3987e5", "#2a78d6", "#256abf", "#1c5cab", "#184f95", "#104281", "#0d366b"]
COL1, COL2 = 3.5, 7.16   # IEEE column widths, inches


def rel(p):
    return str(Path(p).resolve().relative_to(ROOT)).replace("\\", "/")


def stop(msg):
    raise SystemExit(f"STOP: {msg}")


def md_table(df):
    cols = list(df.columns)
    out = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for _, r in df.iterrows():
        out.append("| " + " | ".join(str(r[c]).replace("|", "\\|") for c in cols) + " |")
    return "\n".join(out)


def tex_escape(s):
    s = str(s)
    for a, b in (("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("_", r"\_"), ("#", r"\#"),
                 ("±", r"$\pm$"), ("–", "--"), ("—", "---"), ("≤", r"$\le$"), ("≥", r"$\ge$"), ("×", r"$\times$"),
                 ("Δ", r"$\Delta$"), ("κ", r"$\kappa$"), ("−", "$-$"), ("†", r"$^{\dagger}$"), ("·", r"$\cdot$")):
        s = s.replace(a, b)
    return s


def tex_table(df, colspec, caption_note):
    L = [r"\begin{tabular}{" + colspec + "}", r"\toprule",
         " & ".join(tex_escape(c) for c in df.columns) + r" \\", r"\midrule"]
    for _, r in df.iterrows():
        L.append(" & ".join(tex_escape(r[c]) for c in df.columns) + r" \\")
    L += [r"\bottomrule", r"\end{tabular}", "", "% " + caption_note]
    return "\n".join(L) + "\n"


def mpl():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
                         "legend.fontsize": 7, "axes.linewidth": 0.6, "xtick.major.width": 0.6,
                         "ytick.major.width": 0.6, "lines.linewidth": 1.2, "pdf.fonttype": 42, "ps.fonttype": 42,
                         "axes.spines.top": False, "axes.spines.right": False, "savefig.bbox": "tight",
                         "savefig.pad_inches": 0.02, "axes.grid": True, "grid.color": "#e4e3df", "grid.linewidth": 0.5})
    return plt


def save_fig(fig, an, name):
    fig.savefig(an / f"{name}.pdf")
    fig.savefig(an / f"{name}.png", dpi=300)
    w, h = fig.get_size_inches()
    return {"pdf": rel(an / f"{name}.pdf"), "png": rel(an / f"{name}.png"), "size_in": [round(w, 3), round(h, 3)]}


def f3(x):
    return f"{x:.3f}"


# ============================================================================ M-T1
def stage_mt1(an):
    T = pd.read_csv(PHASE0)
    R = pd.read_csv(FRIEDMAN)
    A = pd.read_csv(B_ACC)
    B = A[A.model == "B"]
    if len(B) != 15:
        stop(f"B has {len(B)} folds in {rel(B_ACC)}, expected 15")
    bm = {t: (B[t].mean(), B[t].std(ddof=1)) for t in EL}
    # the record (HANDOFF §4, T38) gives B as Cu 0.534 ± 0.032, Zn 0.372 ± 0.029
    for t, (m, s) in zip(EL, ((0.534, 0.032), (0.372, 0.029))):
        if (round(bm[t][0], 3), round(bm[t][1], 3)) != (m, s):
            stop(f"B {t} = {bm[t]} does not match the recorded {m} ± {s}")
    T = T.merge(R[["config", "avg_rank_Cu", "avg_rank_Zn", "avg_rank_score"]], on="config", how="left")
    if T.avg_rank_Cu.isna().any() or len(T) != 15:
        stop("Friedman ranks do not match the 15 benchmark configurations")
    win = T.iloc[0]
    if win.model != "hypespectral_infold" or win.version != "v0.2" or round(win["Cu nMSE mean"], 3) != 0.536:
        stop("row 1 of T1 is not the v0.2 in-fold run with Cu 0.536")

    def ms(m, s):
        return f"{m:.3f} ± {s:.3f}"

    def mark(r, t):
        s = r.get(f"{t} sig")
        return "" if pd.isna(s) or s == "ref" else s

    rows = [{"Model": "Model B (used in all moisture analyses)", "Tuning": "in-fold search; 30 audit bands removed",
             "Cu nMSE": ms(*bm["Cu"]), "Zn nMSE": ms(*bm["Zn"]), "Six-element score": "—",
             "Mean rank Cu": "—", "Mean rank Zn": "—", "_cu": bm["Cu"][0], "_zn": bm["Zn"][0]}]
    for i, r in T.iterrows():
        name = "Best benchmark configuration (v0.2 in-fold run)" if i == 0 else r["name"]
        rows.append({"Model": name, "Tuning": r.tuning,
                     "Cu nMSE": ms(r["Cu nMSE mean"], r["Cu nMSE sd"]) + mark(r, "Cu"),
                     "Zn nMSE": ms(r["Zn nMSE mean"], r["Zn nMSE sd"]) + mark(r, "Zn"),
                     "Six-element score": ms(r["Score mean"], r["Score sd"]) + mark(r, "score"),
                     "Mean rank Cu": f"{r.avg_rank_Cu:.1f}", "Mean rank Zn": f"{r.avg_rank_Zn:.1f}",
                     "_cu": r["Cu nMSE mean"], "_zn": r["Zn nMSE mean"]})
    D = pd.DataFrame(rows)
    D.to_csv(an / "table_mt1.csv", index=False)
    S = D.drop(columns=["_cu", "_zn"])
    note = ("nMSE = MSE / MSE of the training-fold mean, mean ± SD over the 15 grouped folds (5-fold × 3 repeats, "
            "1,876 training plots); lower is better. Model B = the in-fold configuration with the 30 audit-list PRISMA "
            "bands removed; it is the model of every moisture analysis; Cu and Zn only, so no six-element score and no "
            "rank. 'Best benchmark configuration' = the v0.2 in-fold run (20261029_120422_hv2v2_B2_hs_infold), the "
            "reference for the marks: * Wilcoxon p < 0.05, † Nadeau–Bengio p < 0.05, Holm over 14 comparisons. Mean "
            "rank = Friedman mean rank over the 15 folds (post hoc, not registered; 15 configurations, B not included). "
            "The v0.4.1 re-run of the in-fold configuration (Cu 0.538 ± 0.032, Zn 0.374 ± 0.031) is in the supplement.")
    (an / "table_mt1.md").write_text("# M-T1 Benchmark (condensed)\n\n" + md_table(S) + "\n\n" + note + "\n",
                                     encoding="utf-8")
    (an / "table_mt1.tex").write_text(tex_table(S, "p{3.6cm}p{2.6cm}lllll", note), encoding="utf-8")
    return {"sources": [rel(PHASE0), rel(FRIEDMAN), rel(B_ACC)],
            "summary": f"M-T1: B Cu {bm['Cu'][0]:.3f} Zn {bm['Zn'][0]:.3f}; best benchmark configuration (v0.2) "
                       f"Cu {win['Cu nMSE mean']:.3f} Zn {win['Zn nMSE mean']:.3f}; 15 configurations + B"}


# ============================================================================ M-T2
def stage_mt2(an):
    S = pd.read_csv(A7_REPORT / "cell_summary.csv")
    P = pd.read_csv(A7_RULE / "pass_map.csv")
    rows = []
    for t in EL:
        for g in S2_ORDER:
            for m in M_ORDER:
                q = S[(S.method == m) & (S.element == t) & (S.g_s2 == g)]
                if len(q) != 1:
                    stop(f"cell_summary: {len(q)} rows for {m} {t} {g}")
                q = q.iloc[0]
                if m in ("A7a", "A7b"):
                    p = P[(P.method == m) & (P.element == t) & (P.g_s2 == g)].iloc[0]
                    fails = [k for k in ("a", "b", "c") if not p[k]]
                    verdict = "pass" if p.cell_pass else "fail (" + ", ".join(fails) + ")"
                else:
                    verdict = "not ruled"

                def rng(lo, hi):
                    return f3(lo) if abs(hi - lo) < 5e-4 else f"{lo:.3f}–{hi:.3f}"

                def over(s):
                    return "" if s == "-" else f"†{s}"
                rows.append({
                    "Element": t, "S2 group": S2_NAME[g], "Method": M_SHORT[m],
                    "As observed": f3(q.obs_cov_min) if abs(q.obs_cov_max - q.obs_cov_min) < 5e-4
                    else rng(q.obs_cov_min, q.obs_cov_max),
                    "Held-out soil (4 folds)": rng(q.ho_cov_min, q.ho_cov_max) + over(q.ho_over_folds),
                    "K-M (4 cal. sets)": rng(q.km_cov_min, q.km_cov_max) + over(q.km_over_folds),
                    "Width / ref": f"{q.ho_w_ref:.2f}", "Interval score / ref": f"{q.ho_is_ratio:.2f}",
                    "A7.6 cell": verdict,
                    # full-precision copies for the CSV
                    "_ho_min": q.ho_cov_min, "_ho_max": q.ho_cov_max, "_km_min": q.km_cov_min, "_km_max": q.km_cov_max,
                    "_obs": q.obs_cov_min, "_w_ref_ho": q.ho_w_ref, "_w_ref_km": q.km_w_ref, "_is_ref_ho": q.ho_is_ratio,
                    "_is_ref_km": q.km_is_ratio, "_over_ho": q.ho_over_folds, "_over_km": q.km_over_folds,
                    "_worst_fold": q.worst_fold})
    D = pd.DataFrame(rows)
    # checks against the A7 outcome (PREREGISTRATION.md "A7 outcome"): A7a fails only (c) in full-mask; A7b fails (a), (b)
    exp = {("A7a", "Cu", "S2 full-mask"): "fail (c)", ("A7a", "Zn", "S2 full-mask"): "fail (c)",
           ("A7b", "Cu", "S2 full-mask"): "fail (a, b)", ("A7b", "Zn", "S2 full-mask"): "fail (a, b)"}
    for (m, t, g), v in exp.items():
        got = D[(D.Method == m) & (D.Element == t) & (D["S2 group"] == g)]["A7.6 cell"].iloc[0]
        if got != v:
            stop(f"{m} {t} {g}: pass map says {got}, A7 outcome says {v}")
    D.to_csv(an / "table_mt2.csv", index=False)
    V = D[[c for c in D.columns if not c.startswith("_")]]
    note = ("90% intervals of model B, Mondrian by S2 group; coverage = share of test plots inside their interval. "
            "As observed = unwetted test plots (mean over 3 repeats). Held-out soil = Lobell-transfer copies of the "
            "left-out soil (5, 9, 16, 23 vol%), range over the 4 leave-one-soil-out folds; K-M = Kubelka–Munk copies "
            "k1–k4, range over the 4 fold calibration sets (one value if the method does not use them). Width / ref "
            "and interval score / ref: median over the 4 held-out-soil folds, relative to the reference method on the "
            "same copies (K-M values in table_mt2.csv). † = over-covered folds (fold 97.5% plot-bootstrap lower bound "
            "> 0.95; descriptive, reporting note of 19 Nov 2026), fold numbers = held-out soil. A7.6 cell: rule (a) "
            "held-out coverage, (b) K-M coverage, (c) width ≤ 1.25 × reference; only A7a and A7b are ruled.")
    (an / "table_mt2.md").write_text("# M-T2 Coverage under moisture (90%)\n\n" + md_table(V) + "\n\n" + note + "\n",
                                     encoding="utf-8")
    (an / "table_mt2.tex").write_text(tex_table(V, "lllllllll", note), encoding="utf-8")
    return {"sources": [rel(A7_REPORT / "cell_summary.csv"), rel(A7_RULE / "pass_map.csv")],
            "summary": "M-T2: 6 methods x 4 cells; A7 pass map reproduced (A7a fails (c), A7b fails (a, b) in full-mask)"}


# ============================================================================ M-T3
def stage_mt3(an):
    rows = []

    def add(attempt, where, rule, result, status, asset, ident):
        rows.append({"Attempt": attempt, "Rule": rule, "Result": result, "Status": status, "Registered": where,
                     "ID (full table)": f"{ident} ({asset})"})

    # E4 variant 1 bottleneck (T24): NI rule item 2; verdict A2.1 (PREREGISTRATION.md 249-254): no κ non-inferior
    bn = pd.read_csv(BOTTLENECK)
    if bn.non_inferior.any():
        stop("bottleneck: some κ is non-inferior, the A2.1 verdict says none")
    k5 = bn[(bn.variant == "a") & (bn.kappa == 0.5)].set_index("element")
    add("Concept-bottleneck model", "items 2, 7; verdict A2.1",
        "non-inferior: one-sided 95% NB upper bound of Δ nMSE < 0.02, Cu and Zn",
        f"best κ 0.5: Δ Cu {k5.mean_diff['Cu']:+.3f} (UB {k5.ni_upper95['Cu']:+.3f}), "
        f"Zn {k5.mean_diff['Zn']:+.3f} (UB {k5.ni_upper95['Zn']:+.3f}); no κ non-inferior",
        "NOT MET", "T24", "E4 v1")
    # item-9 hypotheses (T28)
    hy = pd.read_csv(HYPOTHESES)
    tested = hy[hy.D.notna()]
    sup = int((tested.verdict == "supported").sum())
    mo = tested[tested.hypothesis.str.startswith("moisture")].set_index("simple_fix").D
    if sup != 1 or not (mo > 0.02).all():
        stop("item-9 hypotheses differ from A2.1 (1 supported; moisture worse than both simple fixes)")
    add("Robustness hypotheses (bottleneck vs simple fixes)", "item 9; verdict A2.1",
        "tie band |D| ≤ 0.02 in six-element score vs SG derivative and CLR",
        f"{sup} of {len(tested)} tested comparisons as predicted; moisture: D {mo['winner_sgd1']:+.3f} vs SG, "
        f"{mo['winner_clr']:+.3f} vs CLR (worse, 'better' predicted)", "NOT SUPPORTED", "T28", "E4 v1, item 9")
    # E4 variant 2 pilot (T33)
    res = json.loads((A2 / "results.json").read_text(encoding="utf-8"))
    ps = pd.read_csv(A2 / "pilot_summary.csv").set_index("model")
    prop = res["pilot"]["proposed"]
    if res["pilot"]["success"]:
        stop("A2 pilot success flag is true; the A2 outcome says NOT SUCCESS")
    add("MARMIT augmentation pilot (repeat 0)", "A2.5; outcome A2",
        "(a) accuracy within +0.02, (b) held-out moisture loss −40%, (c) D < −0.02 vs winner + CLR",
        f"selected '{prop.replace('_', ' ')}': ΔCu {ps.d_Cu[prop]:+.3f}, ΔZn {ps.d_Zn[prop]:+.3f}; "
        f"loss −{100 * ps.reduction[prop]:.1f}% (< 40%); D {ps.D_vs_clr[prop]:+.3f}", "NOT SUCCESS", "T33", "E4 v2, A2.5")
    # A2.8 learning curve (T34): flattened if |mean d| ≤ 0.02, d = nMSE(0.8) − nMSE(1.0)
    lc = pd.read_csv(A2 / "a28_folds.csv")
    piv = {t: lc.pivot(index="fold", columns="fraction", values=t) for t in EL}
    d = {t: (piv[t][0.8] - piv[t][1.0]) for t in EL}
    flat = {t: abs(d[t].mean()) <= 0.02 for t in EL}
    if not all(flat.values()):
        stop("A2.8: not flattened, the A2 outcome says flattened")
    add("Learning curve (ceiling)", "A2.8; outcome A2",
        "flattened if |mean nMSE(0.8 n) − nMSE(n)| ≤ 0.02",
        f"Cu {d['Cu'].mean():+.3f} ± {d['Cu'].std(ddof=1):.3f}, Zn {d['Zn'].mean():+.3f} ± {d['Zn'].std(ddof=1):.3f}",
        "FLATTENED", "T34", "A2.8")
    # A5 (T56)
    a5 = pd.read_csv(A5_RULE)
    for cand, label in (("F1", "Remove SWIR-1 (148 PRISMA bands)"), ("F2", "Block PCA (3 SWIR-1 + 17 other components)")):
        q = a5[a5.candidate == cand].set_index("element")
        met = bool((q.a_met & q.b_met & q.c_met).all())
        if met:
            stop(f"A5 {cand} met; the A5 outcome says NOT MET")
        add(label, "A5.3; outcome A5",
            "accuracy UB ≤ +0.02 and R ≥ 0.25 with NB interval < 0 on E_KM and E_Lob, Cu and Zn",
            f"Cu acc. UB {q.acc_upper1['Cu']:+.3f}, R_Lob {q.D_Lob_R['Cu']:.2f}; "
            f"Zn R_KM {q.D_KM_R['Zn']:.2f}, R_Lob {q.D_Lob_R['Zn']:.2f}", "NOT MET", "T56", f"A5 {cand}")
    # A6 (T58)
    a6 = pd.read_csv(A6_RULE)
    for cand, label in (("G1", "Within-plot S2 statistics (SD, quartiles)"), ("G2", "S2 non-soil context")):
        q = a6[a6.candidate == cand].set_index("element")
        if q.path_met.any():
            stop(f"A6 {cand} met; the A6 outcome says NOT MET")
        extra = "; not evaluable as intended (masked S2 pixels stored as 0)" if cand == "G2" else ""
        add(label, "A6.2; outcome A6",
            "Δ nMSE ≤ −0.02 with 95% NB interval < 0 (Holm), other element UB ≤ +0.01",
            f"Δ Cu {q['diff']['Cu']:+.3f} [{q.lo['Cu']:+.3f}, {q.hi['Cu']:+.3f}], "
            f"Zn {q['diff']['Zn']:+.3f} [{q.lo['Zn']:+.3f}, {q.hi['Zn']:+.3f}]{extra}",
            "NOT MET" + (" (not evaluable as intended)" if cand == "G2" else ""), "T58" + (", T59" if cand == "G2" else ""), f"A6 {cand}")
    # A7 (rule pass map)
    pm = pd.read_csv(A7_RULE / "pass_map.csv")
    for m in ("A7a", "A7b"):
        q = pm[pm.method == m]
        n = int(q.cell_pass.sum())
        status = "SUCCESS" if n == 4 else "PARTIAL"
        if status != "PARTIAL":
            stop(f"{m}: {status}; the A7 outcome says partial")
        fail = q[~q.cell_pass]
        why = "; ".join(f"{r.element} {S2_NAME[r.g_s2]} fails " + ", ".join(k for k in "abc" if not r[k])
                        for _, r in fail.iterrows())
        add("Moisture-robust conformal: " + {"A7a": "max score over states", "A7b": "spread in the scale"}[m],
            "A7.6; outcome A7",
            "per cell: held-out-soil and K-M coverage CI ∋ 0.90 or above in ≥ 3/4 folds; width ≤ 1.25 × ref; all 4 cells",
            f"{n}/4 cells pass (one-pixel); {why}", status, "M-T2", m)
    # not registered
    orc = pd.read_csv(ORACLE).set_index(["element", "subset"])
    add("Multi-element oracle (true B, Fe, S, Mn labels; ceiling)", "not registered",
        "descriptive, no test",
        f"oracle nMSE Cu {orc.nmse_oracle_mean[('Cu', 'all')]:.3f} vs B {orc.nmse_B_mean[('Cu', 'all')]:.3f}; "
        f"Zn {orc.nmse_oracle_mean[('Zn', 'all')]:.3f} vs B {orc.nmse_B_mean[('Zn', 'all')]:.3f}",
        "EXPLORATORY", "T55", "diagnostic 14 Nov")
    add("Simple-fix transforms and proxies as features (SNV, CR, SG, CLR)", "item 8 (parameters only)",
        "no verdict recorded in PREREGISTRATION.md", "see supplement", "EXPLORATORY", "T27, supplement", "v0.4 Task 3")
    D = pd.DataFrame(rows)
    D.to_csv(an / "table_mt3.csv", index=False)
    note = ("Status: NOT MET / NOT SUPPORTED / NOT SUCCESS = registered rule not met; FLATTENED = learning-curve "
            "criterion (registered); PARTIAL = rule met in some cells only; EXPLORATORY = no registered rule or verdict. "
            "Registered = the PREREGISTRATION.md item or amendment that fixed the rule before the run, and the note that "
            "records the verdict. NB = Nadeau–Bengio corrected t (n_test/n_train = 0.25); UB = one-sided 95% upper "
            "bound; Δ = candidate − comparator (nMSE, > 0 worse); R = relative reduction of the moisture damage D. "
            "15 grouped folds unless stated (E4 v1 robustness and the A2 pilot: repeat 0, 5 folds). T27 parameters are "
            "fixed in item 8 but no verdict is recorded, so it is listed as exploratory. Full tables: the asset IDs of "
            "docs/paper_assets.md.")
    (an / "table_mt3.md").write_text("# M-T3 Registered improvement attempts and ceiling tests\n\n" + md_table(D)
                                     + "\n\n" + note + "\n", encoding="utf-8")
    (an / "table_mt3.tex").write_text(tex_table(D, "p{2.8cm}p{3.4cm}p{4.4cm}p{1.6cm}p{1.6cm}p{1.6cm}", note),
                                      encoding="utf-8")
    return {"sources": [rel(BOTTLENECK), rel(HYPOTHESES), rel(A2 / "results.json"), rel(A2 / "pilot_summary.csv"),
                        rel(A2 / "a28_folds.csv"), rel(A5_RULE), rel(A6_RULE), rel(A7_RULE / "pass_map.csv"),
                        rel(ORACLE), rel(INVARIANT), rel(S2_ZERO)],
            "summary": f"M-T3: {len(D)} rows; every computed verdict matches PREREGISTRATION.md"}


# ============================================================================ M-F2
def stage_mf2(an, args):
    import joblib
    from hv2bench import simulate as S
    from hv2bench.cv import make_groups, repeated_folds
    from hv2bench.data import load_bundle
    from run_v06_a2 import _both
    from analysis_v08_a3b import b_input_bands, transfer_bundle

    b = load_bundle(args.data_dir, "train", cache_dir=args.cache_dir)
    groups = make_groups(b.y, b.patch["prisma"])
    folds = repeated_folds(groups, 5, 3, 0)
    keep = b_input_bands(b.spectrum("prisma").shape[1])
    full = np.where(~b.s2_single_pixel())[0]
    if len(full) != 1502:
        stop(f"{len(full)} full-mask plots, expected 1,502")
    dry = np.clip(b.spectrum("prisma"), 0, None)
    v = dry[full][:, keep].mean(1)
    med = float(np.median(v))
    i = int(full[np.lexsort((full, np.abs(v - med)))[0]])     # closest to the median; ties -> lowest index
    f = int(folds[0][i])
    unit = np.load(A3_UNITS / f"units/B__r0f{f}__full.npz", allow_pickle=False)
    lob = np.load(A3_UNITS / f"lob_units/B__r0f{f}__full.npz", allow_pickle=False)
    pos = np.where(unit["te"] == i)[0]
    if len(pos) != 1 or not np.array_equal(unit["te"], lob["te"]):
        stop(f"plot {i} not found once in the saved test fold r0f{f}")
    pos = int(pos[0])
    tf = np.load(LOBFIT / "transfer_factors.npz")
    lob_levels = [k[:-len("__prisma")] for k in tf.files if k.endswith("__prisma")]

    conds = [("as observed", "", lambda bb: bb, unit)]
    for name, L, eps in S.MOISTURE_LEVELS[1:]:
        conds.append((f"MARMIT {name}", f"@moisture@{name}",
                      lambda bb, L=L, e=eps: _both(bb, lambda X, wl: S.marmit(X, wl, L, e)), unit))
    for name, w in S.KM_LEVELS:
        conds.append((f"K-M {name}", f"@km@{name}", lambda bb, w=w: _both(bb, lambda X, wl: S.km_wet(X, wl, w)), unit))
    for lvl in lob_levels:
        conds.append((f"Lobell {lvl}", f"@lob@{lvl}",
                      lambda bb, l=lvl: transfer_bundle(bb, tf[f"{l}__prisma"], tf[f"{l}__s2"]), lob))

    model = joblib.load(A3_UNITS / f"models/B__r0f{f}__full.joblib")
    from hv2bench import TARGETS
    jj = [TARGETS.index(t) for t in EL]
    check, spectra = [], {}
    for label, sfx, fn, src in conds:
        nb = fn(b)
        P = model.predict(nb, np.array([i]))[0, jj]
        saved = np.array([src[f"{t}__raw_te{sfx}"][pos] for t in EL])
        dmax = float(np.abs(P - saved).max())
        check.append({"condition": label, "key_suffix": sfx or "(as observed)", "Cu_recomputed": P[0], "Zn_recomputed": P[1],
                      "Cu_saved": saved[0], "Zn_saved": saved[1], "max_abs_diff_mgkg": dmax})
        spectra[label] = np.clip(nb.spectrum("prisma")[i], 0, None) if label != "as observed" else dry[i]
    C = pd.DataFrame(check)
    C.to_csv(an / "check_repredict.csv", index=False)
    worst = float(C.max_abs_diff_mgkg.max())
    if not worst <= TOL_MF2:
        stop(f"re-predicted copies differ from the saved predictions by {worst:.3e} mg/kg (> {TOL_MF2}); no figure. "
             f"See {rel(an / 'check_repredict.csv')}")
    wl = b.wl["prisma"]
    np.savez(an / "spectra_plot.npz", wl=wl, keep=keep, sample_index=i, **{k.replace(" ", "_"): s for k, s in spectra.items()})

    # ---- figure
    plt = mpl()
    fit = pd.read_csv(LOBFIT / "a_fit_per_spectrum.csv")
    fig = plt.figure(figsize=(COL2, 4.4))
    gs = fig.add_gridspec(2, 3, height_ratios=[1.0, 0.85], hspace=0.45, wspace=0.28)
    y = lambda s: np.where(keep, s, np.nan)  # noqa: E731  B's 180 input bands; gaps where bands are not used

    def panel(ax, labels, cols, name):
        """Dry spectrum + wet copies; the legend names only dry, first and last level (the ramp runs light -> dark)."""
        ax.plot(wl, y(spectra["as observed"]), color="#1a1a19", lw=1.4, label="dry")
        for k, (lab, c) in enumerate(zip(labels, cols)):
            ax.plot(wl, y(spectra[lab]), color=c, lw=0.9,
                    label=lab.split(" ", 1)[1] if k in (0, len(labels) - 1) else None)
        ax.set_xlim(400, 2500)
        ax.set_ylim(0, 0.41)
        ax.set_xlabel("Wavelength (nm)")
        ax.text(0.03, 0.97, name, transform=ax.transAxes, va="top", fontsize=7.5)
        ax.legend(frameon=False, loc="lower center", ncol=3, handlelength=1.2, columnspacing=0.8, handletextpad=0.4,
                  borderaxespad=0.1)

    ax1 = fig.add_subplot(gs[0, 0])
    mar = [c[0] for c in conds if c[0].startswith("MARMIT")]
    panel(ax1, mar, SEQ_BLUE[2:2 + len(mar)], "(a) MARMIT, m1–m7")
    ax1.set_ylabel("Reflectance")
    ax2 = fig.add_subplot(gs[0, 1], sharey=ax1)
    km = [c[0] for c in conds if c[0].startswith("K-M")]
    panel(ax2, km, SEQ_BLUE[3:3 + 2 * len(km):2], "Kubelka–Munk, k1–k4")
    ax3 = fig.add_subplot(gs[0, 2], sharey=ax1)
    ax3.plot(wl, y(spectra["as observed"]), color="#1a1a19", lw=1.4, label="dry")
    smc_cols = dict(zip((5, 9, 16, 23), SEQ_BLUE[2::2]))
    for lvl in lob_levels:
        smc = int(lvl.split("v")[1])
        ax3.plot(wl, y(spectra[f"Lobell {lvl}"]), color=smc_cols[smc], lw=0.7, alpha=0.9)
    for smc, c in smc_cols.items():
        ax3.plot([], [], color=c, lw=0.9, label=f"{smc}")
    ax3.set_xlim(400, 2500)
    ax3.set_xlabel("Wavelength (nm)")
    ax3.text(0.03, 0.97, "Lobell transfer, 4 soils", transform=ax3.transAxes, va="top", fontsize=7.5)
    ax3.legend(frameon=False, loc="lower center", ncol=5, handlelength=1.0, columnspacing=0.6, handletextpad=0.3,
               borderaxespad=0.1, title="vol%", title_fontsize=7)
    for ax in (ax2, ax3):
        plt.setp(ax.get_yticklabels(), visible=False)

    axb = fig.add_subplot(gs[1, :])
    wet = fit[fit.smc > fit.groupby("soil").smc.transform("min")]
    for k, (soil, q) in enumerate(wet.groupby("soil")):
        q = q.sort_values("smc")
        axb.plot(q.smc, q.rmse_marmit_file, color=SERIES[k], marker=MARKERS[k], ms=4, lw=1.0,
                 label=f"soil {soil}: {q['name'].iloc[0]}")
    axb.set_xlabel("Soil moisture of the measured wet spectrum (SMCv, vol%)")
    axb.set_ylabel("MARMIT fit RMSE\n(reflectance, 400–2490 nm)")
    axb.set_ylim(bottom=0)
    axb.text(0.005, 0.97, "(b)", transform=axb.transAxes, va="top", fontweight="bold")
    axb.legend(frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.22), handlelength=1.6)
    files = save_fig(fig, an, "fig_mf2_spectra")
    plt.close(fig)
    wet[["soil", "name", "smc", "rmse_marmit_file", "rmse_km_file", "rmse_no_change_file"]].to_csv(
        an / "panel_b_fit_error.csv", index=False)
    return {"sources": [rel(A3_UNITS / f"units/B__r0f{f}__full.npz"), rel(A3_UNITS / f"lob_units/B__r0f{f}__full.npz"),
                        rel(A3_UNITS / f"models/B__r0f{f}__full.joblib"), rel(LOBFIT / "transfer_factors.npz"),
                        rel(LOBFIT / "a_fit_per_spectrum.csv"), "hv2bench.simulate.MOISTURE_LEVELS, KM_LEVELS",
                        rel(Path(args.data_dir)), rel(Path(args.cache_dir))],
            "plot_rule": "full-mask plot whose mean as-observed PRISMA reflectance over B's 180 input bands is closest "
                         "to the median over the 1,502 full-mask plots (ties: lowest index); repeat 0",
            "sample_index": i, "fold_r0": f, "dry_mean": float(v[np.where(full == i)[0][0]]), "median": med,
            "n_conditions": len(C), "max_abs_diff_mgkg": worst, "tolerance": TOL_MF2, "figure": files,
            "summary": f"M-F2: plot {i} (r0 fold {f}); re-prediction of {len(C)} conditions max |diff| {worst:.1e} "
                       f"mg/kg (<= {TOL_MF2}); figure written"}


# ============================================================================ M-F4
def stage_mf4(an):
    F = pd.read_csv(A7_REPORT / "fold_table.csv")
    F = F[(F.set == "heldout") & F.method.isin(M_ORDER)]
    if len(F) != len(M_ORDER) * 2 * 2 * 4:
        stop(f"fold_table: {len(F)} held-out rows, expected {len(M_ORDER) * 16}")
    plt = mpl()
    fig, axes = plt.subplots(2, 2, figsize=(COL2, 4.6), sharex=True, sharey=True)
    summ = []
    for a, t in enumerate(EL):
        for c, g in enumerate(S2_ORDER):
            ax = axes[a, c]
            ax.axhline(NOM, color="#6b6a64", lw=0.8, ls="--", zorder=1)
            ax.axvline(1.25, color="#6b6a64", lw=0.8, ls=":", zorder=1)
            for k, m in enumerate(M_ORDER):
                q = F[(F.element == t) & (F.g_s2 == g) & (F.method == m)]
                x, yv = q.width_ratio.median(), q.coverage.median()
                ax.errorbar(x, yv, xerr=[[x - q.width_ratio.min()], [q.width_ratio.max() - x]],
                            yerr=[[yv - q.coverage.min()], [q.coverage.max() - yv]], fmt=MARKERS[k], color=SERIES[k],
                            ms=5, mec="white", mew=0.6, elinewidth=0.9, capsize=0, zorder=3, label=M_SHORT[m])
                summ.append({"element": t, "g_s2": g, "method": m, "width_ratio_median": x,
                             "width_ratio_min": q.width_ratio.min(), "width_ratio_max": q.width_ratio.max(),
                             "coverage_median": yv, "coverage_min": q.coverage.min(), "coverage_max": q.coverage.max()})
            ax.text(0.02, 0.04, f"({'abcd'[2 * a + c]}) {t}, {S2_NAME[g]}", transform=ax.transAxes, fontsize=7.5)
            if a == 0 and c == 0:
                ax.text(1.26, 0.655, "rule (c):\n1.25 × ref", fontsize=6.5, color="#6b6a64", va="bottom")
                ax.text(0.505, NOM + 0.004, "nominal 0.90", fontsize=6.5, color="#6b6a64", va="bottom")
            if a == 1:
                ax.set_xlabel("Median interval width / reference width")
            if c == 0:
                ax.set_ylabel("90% coverage, held-out soil")
    h, lab = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, lab, ncol=6, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.02), handletextpad=0.3,
               columnspacing=1.0)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    files = save_fig(fig, an, "fig_mf4_coverage_vs_width")
    plt.close(fig)
    pd.DataFrame(summ).to_csv(an / "fig_mf4_data.csv", index=False)
    return {"sources": [rel(A7_REPORT / "fold_table.csv")], "figure": files,
            "summary": "M-F4: coverage vs width / reference, held-out soil, 6 methods x 4 cells (median, fold min-max)"}


# ============================================================================ M-F5
def stage_mf5(an):
    Q = pd.read_csv(A7_RULE / "secondary_is2_quintiles.csv")
    if len(Q) != 20 or (Q.repeats != 3).any():
        stop("secondary_is2_quintiles.csv: expected 20 rows with 3 repeats")
    plt = mpl()
    fig, axes = plt.subplots(1, 2, figsize=(COL1, 2.5), sharey=True, layout="constrained")
    for a, t in enumerate(EL):
        ax = axes[a]
        ax.axhline(NOM, color="#6b6a64", lw=0.8, ls="--", zorder=1)
        for k, g in enumerate(S2_ORDER):
            q = Q[(Q.element == t) & (Q.g_s2 == g)].sort_values("quintile")
            x = q.quintile + (-0.12 if k == 0 else 0.12)
            ax.errorbar(x, q.coverage, yerr=[q.coverage - q.ci_lo, q.ci_hi - q.coverage], fmt=MARKERS[k] + "-",
                        color=SERIES[k], ms=4, mec="white", mew=0.5, lw=0.9, elinewidth=0.8, capsize=0,
                        label=f"{S2_NAME[g]} (n ≈ {int(round(q.n.mean()))}/bin)")
        ax.set_xticks([1, 2, 3, 4, 5])
        ax.text(0.03, 0.04, f"({'ab'[a]}) {t}", transform=ax.transAxes, fontsize=7.5)
    fig.supxlabel("I_S2 quintile within S2 group (1 = driest, 5 = wettest)", fontsize=8)
    axes[0].set_ylabel("90% coverage (reference)")
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, ncol=1, frameon=False, loc="outside upper center")
    files = save_fig(fig, an, "fig_mf5_is2_quintiles")
    plt.close(fig)
    return {"sources": [rel(A7_RULE / "secondary_is2_quintiles.csv")], "figure": files,
            "summary": "M-F5: reference coverage by I_S2 quintile, 2 S2 groups x Cu, Zn (CP 95%)"}


# ============================================================================ M-F3 (hero, restyled)
HERO = ("cvplus", "ref", "M1_IS2_W", "A7a", "A7b")      # as analysis_v10_a7.HERO (A7.8)


def stage_mf3(an):
    """Same data and aggregation as analysis_v10_a7.hero (coverage_cells.csv, set 'heldout', mean over the 4 soils per
    moisture level); restyled: IEEE width, no title, colours and markers per method as M-F4."""
    C = pd.read_csv(A7_RULE / "coverage_cells.csv")
    d = C[(C.set == "heldout") & C.method.isin(HERO)].copy()
    d["smc"] = d.level.str.split("v").str[1].astype(int)
    if len(d) != len(HERO) * 2 * 2 * 4 * 4:
        stop(f"coverage_cells: {len(d)} held-out rows for the hero methods, expected {len(HERO) * 64}")
    plt = mpl()
    fig, axes = plt.subplots(2, 2, figsize=(COL2, 4.4), sharex=True, sharey=True, layout="constrained")
    rows = []
    for a, t in enumerate(EL):
        for c, g in enumerate(S2_ORDER):
            ax = axes[a, c]
            ax.axhline(NOM, color="#6b6a64", lw=0.8, ls="--", zorder=1)
            for m in HERO:
                k = M_ORDER.index(m)
                q = d[(d.element == t) & (d.g_s2 == g) & (d.method == m)].groupby("smc").coverage.agg(["mean", "count"])
                if (q["count"] != 4).any():
                    stop(f"{m} {t} {g}: a moisture level has {q['count'].tolist()} soils, expected 4")
                ax.plot(q.index, q["mean"], marker=MARKERS[k], color=SERIES[k], ms=5, mec="white", mew=0.6, lw=1.2,
                        label=M_SHORT[m], zorder=3)
                rows += [{"element": t, "g_s2": g, "method": m, "smc": i, "coverage_mean_4_soils": v}
                         for i, v in q["mean"].items()]
            ax.set_xticks([5, 9, 16, 23])
            ax.text(0.02, 0.04, f"({'abcd'[2 * a + c]}) {t}, {S2_NAME[g]}", transform=ax.transAxes, fontsize=7.5)
            if a == 1:
                ax.set_xlabel("Moisture level of the held-out soil (vol%)")
            if c == 0:
                ax.set_ylabel("90% coverage, held-out soil")
    axes[0, 0].set_ylim(0.60, 1.0)
    axes[0, 1].text(12.5, NOM + 0.004, "nominal 0.90", fontsize=6.5, color="#6b6a64", ha="center", va="bottom")
    h, lab = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, lab, ncol=len(HERO), frameon=False, loc="outside upper center", handletextpad=0.3, columnspacing=1.2)
    files = save_fig(fig, an, "fig_mf3_hero")
    plt.close(fig)
    pd.DataFrame(rows).to_csv(an / "fig_mf3_data.csv", index=False)
    return {"sources": [rel(A7_RULE / "coverage_cells.csv")], "figure": files, "methods": HERO,
            "summary": "M-F3: hero restyled (coverage vs held-out moisture level, 5 methods x 4 cells, mean of 4 soils)"}


# ============================================================================ M-T4 (A4 Shapley, condensed)
SHAPLEY = ROOT / "results/v0.8/a4/analysis/shapley/20261113_115607"
# band groups of A4 (analysis_v08_a4.py:58) with the zone edges of A3.7 (reliance table 20261113_110119)
GROUP_WL = {"VIS": "PRISMA 400–700 nm", "NIR": "PRISMA 700–1273 nm", "SWIR-1": "PRISMA 1273–1808 nm",
            "SWIR-2": "PRISMA 2040–2500 nm", "S2-VNIR": "S2 B01–B09", "S2-SWIR": "S2 B11–B12"}
TOP_SHARE = 10.0    # %: a group is shown if its share is >= 10% in at least one of the four columns


def stage_mt4(an):
    d = pd.read_csv(SHAPLEY / "shapley_mean.csv")
    d = d[(d.subset == "all") & d.game.isin(["m4", "lob23"])]
    cols = [("Cu", "m4"), ("Cu", "lob23"), ("Zn", "m4"), ("Zn", "lob23")]
    name = {"m4": "MARMIT m4", "lob23": "Lobell 23 vol%"}
    sh = {c: d[(d.element == c[0]) & (d.game == c[1])].set_index("group") for c in cols}
    for c, q in sh.items():
        if len(q) != 6 or abs(q.share.sum() - 100) > 1e-6:
            stop(f"{c}: {len(q)} groups, shares sum to {q.share.sum()}")
    t4 = pd.read_csv(SHAPLEY / "table_m4.csv")     # cross-check with the saved display table
    chk = t4[(t4.Element == "Cu") & (t4.Plots == "all test plots") & (t4.Group == "SWIR-1")]["Share of the total change (%)"]
    if abs(float(chk.iloc[0]) - round(sh[("Cu", "m4")].share["SWIR-1"], 1)) > 1e-9:
        stop("shapley_mean.csv and table_m4.csv disagree")
    groups = list(sh[cols[0]].index)
    top = [g for g in groups if max(sh[c].share[g] for c in cols) >= TOP_SHARE]
    rest = [g for g in groups if g not in top]
    rows = []
    for g in top:
        rows.append({"Band group": g, "Range": GROUP_WL[g],
                     **{f"{e}, {name[k]}": f"{sh[(e, k)].share[g]:.0f}%" for e, k in cols}})
    rows.append({"Band group": "Other three", "Range": ", ".join(rest),
                 **{f"{e}, {name[k]}": f"{sh[(e, k)].share[rest].sum():.0f}%" for e, k in cols}})
    rows.append({"Band group": "Whole spectrum", "Range": "Δ nMSE, mean ± SD (15 folds)",
                 **{f"{e}, {name[k]}": f"+{sh[(e, k)].vN.iloc[0]:.3f} ± {sh[(e, k)].vN_sd.iloc[0]:.3f}"
                    for e, k in cols}})
    D = pd.DataFrame(rows)
    D.to_csv(an / "table_mt4.csv", index=False)
    d[["game", "element", "group", "phi", "phi_sd", "share", "vN", "vN_sd"]].to_csv(
        an / "table_mt4_full_all_plots.csv", index=False)
    note = (f"A4 (exploratory, descriptive; tag prereg-v1-a4): exact Shapley split of the change in model B's nMSE when "
            f"the whole spectrum is wetted, over six band groups (64 coalitions per fold, 15 grouped folds), all test "
            f"plots. Share = the group's part of the total change in squared error, summed over folds (%); shares can be "
            f"negative and sum to 100. MARMIT m4 = the registered primary game; Lobell 23 vol% = mean of the four "
            f"soils' Lobell-transfer copies at 23 vol%. Groups shown: share ≥ {TOP_SHARE:.0f}% in at least one column; "
            f"'Other three' = the sum of the remaining groups. Attribution is to input regions, not model features. "
            f"Full table (per S2 group, per soil, Shapley values, fold ranges): supplement ({rel(SHAPLEY / 'table.md')}).")
    (an / "table_mt4.md").write_text("# M-T4 Shapley split of the moisture effect (condensed)\n\n" + md_table(D)
                                     + "\n\n" + note + "\n", encoding="utf-8")
    (an / "table_mt4.tex").write_text(tex_table(D, "llllll", note), encoding="utf-8")
    return {"sources": [rel(SHAPLEY / "shapley_mean.csv"), rel(SHAPLEY / "table_m4.csv")], "top_rule": TOP_SHARE,
            "top_groups": top, "summary": f"M-T4: groups shown {top}; other three {rest}"}


# ============================================================================ M-F1 (overview diagram, no data)
TAG_TOPIC = {   # PREREGISTRATION.md headings / docs/HANDOFF.md §5
    "prereg-v1": "plan, items 1–12", "prereg-v1-a1": "proxies, MARMIT, E4 v1", "prereg-v1-a2": "MARMIT-EPO pilot",
    "prereg-v1-a3": "model B, moisture coverage", "prereg-v1-a3-elob": "E_Lob cell layout",
    "prereg-v1-a4": "Shapley split", "prereg-v1-a5": "moisture-robust features", "prereg-v1-a6": "within-plot S2",
    "prereg-v1-a7": "moisture-aware conformal"}
BOXES = [  # header, body lines; counts: docs/HANDOFF.md §2 (1,876 plots; one-pixel = n_soil_s2 <= 2, data.py:89)
    ("Data", ["HYPERVIEW2", "1,876 training plots", "PRISMA, 230 bands", "Sentinel-2, 12 bands", "Cu, Zn (Mehlich-3)",
              "S2 groups:", "full-mask 1,502", "one-pixel 374"]),
    ("Model B", ["leak-free benchmark:", "15 models, grouped", "5-fold × 3 repeats", "B = in-fold search,",
                 "30 audit bands out,", "fixed for all", "moisture analyses"]),
    ("Moisture copies", ["MARMIT m1–m7", "Kubelka–Munk k1–k4", "Lobell transfer:", "4 soils × 5, 9,", "16, 23 vol%"]),
    ("Intervals (90%)", ["Mondrian by S2 group", "plain CV+", "reference", "M1 (I_S2;", "registered: I_P)", "A7a, A7b"]),
    ("Evaluation", ["coverage by S2 group", "width / reference", "interval score", "leave-one-soil-out",
                    "K-M held out", "I_S2 on real plots"]),
    ("Outputs", ["coverage–width", "trade-off", "", "sampling budget"]),
]


def tags_from_git():
    import subprocess
    out = subprocess.run(["git", "for-each-ref", "--sort=creatordate", "--format=%(refname:short) %(creatordate:short)",
                          "refs/tags/prereg-v1*"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    T = [ln.split() for ln in out.splitlines() if ln.strip()]
    if [t for t, _ in T] != list(TAG_TOPIC):
        stop(f"git tags {[t for t, _ in T]} differ from the expected list {list(TAG_TOPIC)}")
    return T


def stage_mf1(an):
    from matplotlib.patches import FancyBboxPatch
    plt = mpl()
    plt.rcParams.update({"axes.grid": False})
    W, H = COL2, 2.55
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    n, bw, m = len(BOXES), 1.0, 0.04
    gap = (W - 2 * m - n * bw) / (n - 1)
    y0, y1 = 1.12, 2.50
    ink, face = "#1a1a19", "#f4f3ef"
    for i, (head, body) in enumerate(BOXES):
        x = m + i * (bw + gap)
        ax.add_patch(FancyBboxPatch((x, y0), bw, y1 - y0, boxstyle="round,pad=0,rounding_size=0.05", fc=face, ec=ink,
                                    lw=0.7))
        ax.text(x + bw / 2, y1 - 0.08, head, ha="center", va="top", fontsize=7.5, fontweight="bold", color=ink)
        ax.plot([x + 0.08, x + bw - 0.08], [y1 - 0.30, y1 - 0.30], color="#b5b3aa", lw=0.5)
        ax.text(x + bw / 2, y1 - 0.38, "\n".join(body), ha="center", va="top", fontsize=6.3, color=ink,
                linespacing=1.35)
        if i < n - 1:
            ax.annotate("", xy=(x + bw + gap - 0.01, (y0 + y1) / 2), xytext=(x + bw + 0.01, (y0 + y1) / 2),
                        arrowprops=dict(arrowstyle="-|>", lw=0.9, color=ink, mutation_scale=8, shrinkA=0, shrinkB=0))
    T = tags_from_git()                       # pre-registration strip
    ly = 0.50
    xs = np.linspace(m + 0.62, W - m - 0.72, len(T))
    ax.plot([xs[0] - 0.2, xs[-1] + 0.2], [ly, ly], color=ink, lw=0.7)
    ax.text(m, 1.00, "Pre-registration (git tags; amendments are additions only)", fontsize=6.5, color="#6b6a64",
            va="center")
    for k, ((tag, date), x) in enumerate(zip(T, xs)):
        ax.plot([x, x], [ly - 0.05, ly + 0.05], color=ink, lw=0.7)
        dd = pd.Timestamp(date).strftime("%d %b").lstrip("0")
        up = k % 2 == 0
        ax.text(x, ly + 0.08 if up else ly - 0.08, f"{tag}\n{dd}: {TAG_TOPIC[tag]}", ha="center",
                va="bottom" if up else "top", fontsize=5.6, color=ink, linespacing=1.2)
    fig.savefig(an / "fig_mf1_overview.pdf", bbox_inches=None)
    fig.savefig(an / "fig_mf1_overview.png", dpi=300, bbox_inches=None)
    plt.close(fig)
    return {"sources": ["none (design figure); tags from git for-each-ref", "PREREGISTRATION.md headings (tag topics)",
                        "docs/HANDOFF.md §2 (plot counts)"], "tags": T,
            "figure": {"pdf": rel(an / "fig_mf1_overview.pdf"), "png": rel(an / "fig_mf1_overview.png"),
                       "size_in": [W, H]},
            "summary": f"M-F1: overview diagram, 6 boxes + {len(T)} pre-registration tags"}


STAGES = {"mt1": stage_mt1, "mt2": stage_mt2, "mt3": stage_mt3, "mt4": stage_mt4, "mf1": stage_mf1, "mf2": stage_mf2,
          "mf3": stage_mf3, "mf4": stage_mf4, "mf5": stage_mf5}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", choices=list(STAGES), required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--data-dir", default=str(ROOT / "data/HYPERVIEW2"))
    ap.add_argument("--cache-dir", default=str(ROOT / "data/features/hv2bench"))
    args = ap.parse_args()
    t0 = time.time()
    an = Path(args.out) / args.stage / time.strftime("%Y%m%d_%H%M%S")
    an.mkdir(parents=True, exist_ok=False)
    res = STAGES[args.stage](an, args) if args.stage == "mf2" else STAGES[args.stage](an)
    meta = {"stage": args.stage, "args": vars(args), **git_info(ROOT), "seconds": round(time.time() - t0, 1), **res}
    (an / "meta.json").write_text(json.dumps(meta, indent=2, default=str), encoding="utf-8")
    (Path(args.out) / "run_summary.txt").write_text(res["summary"] + f" | {rel(an)}", encoding="utf-8")
    for p in sorted(an.glob("*.md")):
        print(p.read_text(encoding="utf-8"))
    print(res["summary"], "|", rel(an), f"| {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
