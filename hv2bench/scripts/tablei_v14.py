#!/usr/bin/env python
"""v0.14-tableI (28 Nov 2026): extended Table I (benchmark + accuracy), MAE, Cu rounding floor, manuscript-number checks,
cross-sensor search. The analysis phase is CLOSED: no refit, no new prediction, no tuning, no bootstrap. Every number comes
from a saved file (saved metrics or saved out-of-fold predictions); earlier outputs are never edited.

    python tablei_v14.py --item mae|floor|bench|acc|verify|xsensor --out results/v0.14/tableI/<block timestamp>/<item>

Items (run in this order; bench and acc read the outputs of mae and floor in the same block)
  mae      (a) Phase 0: per-fold MAE (mg/kg) of Cu and Zn for the 15 configurations of phase0_final Table 1, read from each
           source run's fold_metrics.csv; mean +/- SD (ddof=1) over the 15 folds. Checks: per-fold MAE recomputed from the
           run's saved predictions.csv (mg/kg) and train_gt.csv equals fold_metrics; nMSE and RMSE mean/SD from the same
           rows equal Table 1 (so the fold set and ddof match).
           (b) Model B: MAE from the saved out-of-fold predictions (results/v0.8/a3/units, mg/kg). Two schemes:
           "fold" = mean +/- SD of the 15 fold values (as Table I (a)); "pooled" = per repeat on the pooled predictions of
           its 5 folds, mean (min-max) of the 3 repeats, per S2 group (as metrics_summary.csv of v0.12). Checks: fold nMSE =
           accuracy_folds.csv; pooled nMSE, R2, RMSE, RPIQ = metrics_per_repeat.csv and metrics_summary.csv (<= 1e-12).
  floor    Rounding step of the Cu and Zn labels (train_gt.csv, 1,876 plots): smallest positive difference between distinct
           values, share of labels that are multiples of it; floor = step/sqrt(12) (RMSE of uniform rounding error) and
           step/4 (its MAE); as % of model B's pooled RMSE / MAE. [UNTRACED] if no single step fits >= 99% of the labels.
  bench    Table I panel (a): T-I_benchmark_v2.tex + .md (+ checks.csv); .tex and .md copied to docs/paper_report/tables/.
  acc      Table I panel (b): T-I_accuracy_v2.tex + .md, and T-I_combined.tex + .md ((a) and (b) in one table*); copied.
  verify   verify_v2_numbers.md: manuscript numbers against their saved sources (read only).
  xsensor  Search of the records for a cross-sensor test (read only): hits.csv + xsensor.md.

Units: errors in mg/kg (hv2bench/hv2bench/metrics.py:9-29); nMSE, score, R2 and RPIQ are ratios computed on mg/kg values.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "hv2bench" / "scripts"))
sys.path.insert(0, str(ROOT / "hv2bench"))
import close_v14 as CL  # noqa: E402  (ledger, Table renderer of v0.14-close; not modified)

TOL = 1e-12
EL = ("Cu", "Zn")
REPS, FOLDS = (0, 1, 2), (0, 1, 2, 3, 4)
SUBSETS = ("all", "s2_full", "s2_1px")
DOCS_T = ROOT / "docs/paper_report/tables"
P0 = "runs/20261031_150634_phase0_final"
T1 = f"{P0}/tables/table1_main_benchmark.csv"
SIG = f"{P0}/tables/table1_significance.csv"
T2 = f"{P0}/tables/table2_inputs.csv"
T3 = f"{P0}/tables/table3_leakage.csv"
T5 = f"{P0}/tables/table5_full_leaderboard.csv"
SUMMARY_MD = f"{P0}/results_summary.md"
METHODS_MD = f"{P0}/methods_benchmark.md"
FR = "runs/20261114_104813_posthoc_friedman_phase0/results"
FRIED, RANKS = f"{FR}/friedman.csv", f"{FR}/avg_ranks.csv"
REPRO = "runs/20261028_165720_hv2_repro/results/hypespectral_reproduction.json"
B_ACC = "results/v0.8/a3/analysis/tables/20261112_155401/accuracy_folds.csv"
UNITS = "results/v0.8/a3/units"
METRICS = "results/v0.12/metrics/20261121_141336/metrics_summary.csv"
METRICS_REP = "results/v0.12/metrics/20261121_141336/metrics_per_repeat.csv"
MT1 = "results/v0.11/paper/mt1/20261119_230050/table_mt1.csv"
GT = "data/HYPERVIEW2/train_gt.csv"
MULTI = "results/v0.9/diag_multielement/20261114_152615/step2_oracle_summary.csv"
A6 = "results/v0.9/a6/analysis/rule/20261116_181942/rule_table.csv"
A5 = "results/v0.9/a5/analysis/rule/20261116_144952/rule_table.csv"
MT4 = "results/v0.11/paper/mt4/20261119_231302/table_mt4.csv"
A2 = "results/v0.6/a2/analysis/20261110_232124/pilot_summary.csv"
A2_MD = "results/v0.6/a2/analysis/20261110_232124/summary.md"
DATA_PY = "hv2bench/hv2bench/data.py"
MC_PY = "hv2bench/hv2bench/models_classical.py"
A3B_PY = "hv2bench/scripts/analysis_v08_a3b.py"
IMPL = "docs/IMPLEMENTATION_REPORT.md"
B_NAME = "Model B (used in all moisture analyses)"          # row name in the v0.12 / v0.11 files
FAMILY = {"hypespectral_infold": "tree ensemble", "et": "tree ensemble", "rf": "tree ensemble", "xgb": "boosting",
          "lgbm": "boosting", "hgb": "boosting", "svr": "kernel", "ridge": "linear", "plsr": "linear", "cnn1d": "CNN",
          "rnn": "RNN", "sformer": "Transformer", "gmamba": "state-space", "s2mamba": "state-space", "edl": "evidential"}
TUNING = {"in-fold search": "in-fold search", "tuned (RS-20)": "RS-20", "tuned (RS-12)": "RS-12", "untuned": "untuned"}
EXTRA_BANNED = [r"\bv0\.\d+", r"\bA\d\.\d", r"phase0", r"fold_metrics"]
stop = CL.stop


def rel(p) -> str:
    p = Path(p).resolve()
    try:
        return p.relative_to(ROOT).as_posix()
    except ValueError:          # --dry-run outside the repository: absolute path (ROOT / absolute = absolute)
        return p.as_posix()


def md_table(df: pd.DataFrame) -> str:
    cols = [str(c) for c in df.columns]
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        out.append("| " + " | ".join("" if pd.isna(v) else str(v) for v in r.tolist()) + " |")
    return "\n".join(out)


_TEX0 = CL.tex


def tex(s: str) -> str:
    """close_v14.tex plus two glyphs used here (chi-squared, square root)."""
    s = _TEX0(s.replace("χ²", "\x03").replace("√12", "\x04"))
    return s.replace("\x03", "$\\chi^{2}$").replace("\x04", "$\\sqrt{12}$")


CL.tex = tex          # Table.to_tex / cell_tex look tex up in close_v14 at call time
_FMT0 = CL.fmt


def fmt(f, v):
    """close_v14.fmt plus 4 decimals (used by the verify ledger)."""
    return f"{v:.4f}" if f == "f4" else _FMT0(f, v)


CL.fmt = fmt          # Checks.num / recheck look fmt up in close_v14 at call time


def sha(p: Path):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


class Simple:
    """Plain check list for the computing items (mae, floor): value vs reference, |diff| <= tol."""

    def __init__(self):
        self.rows = []

    def eq(self, name, value, ref, tol=TOL, source=""):
        d = abs(float(value) - float(ref))
        self.rows.append(dict(check=name, value=float(value), reference=float(ref), abs_diff=d, tol=tol, ok=d <= tol,
                              source=source))

    def true(self, name, ok, detail="", source=""):
        self.rows.append(dict(check=name, value=float(bool(ok)), reference=1.0, abs_diff=0.0 if ok else np.inf, tol=0.0,
                              ok=bool(ok), source=source, detail=detail))

    def write(self, path):
        D = pd.DataFrame(self.rows)
        D.to_csv(path, index=False)
        bad = D[~D.ok.astype(bool)]
        if len(bad):
            stop(f"{path.name}: {len(bad)} checks failed\n{bad.head(10).to_string()}")
        num = D[D.tol > 0]
        return {"n_checks": int(len(D)), "n_numeric": int(len(num)),
                "max_abs_diff": float(num.abs_diff.max()) if len(num) else 0.0}


def labels():
    gt = pd.read_csv(ROOT / GT).sort_values("sample_index")
    if not np.array_equal(gt.sample_index.to_numpy(), np.arange(1876)):
        stop(f"{GT}: sample_index is not 0..1875")
    return gt


# ============================================================================ item mae
def item_mae(out: Path):
    C = Simple()
    gt = labels()
    Y = {t: gt[t].to_numpy(float) for t in EL}
    T = pd.read_csv(ROOT / T1)
    C.true("Table 1 has 15 configurations", len(T) == 15, f"{len(T)} rows", T1)
    summ, cache = [], {}
    for i, x in T.iterrows():
        fmp = f"runs/{x.run}/results/fold_metrics.csv"
        prp = f"runs/{x.run}/results/predictions.csv"
        fm = pd.read_csv(ROOT / fmp)
        fm = fm[(fm.subset == "all") & (fm.model == x.model) & (fm.inputs == x.inputs)]
        if prp not in cache:
            cache[prp] = pd.read_csv(ROOT / prp, usecols=["model", "inputs", "repeat", "fold", "sample_index", "Cu", "Zn"])
        pr = cache[prp]
        pr = pr[(pr.model == x.model) & (pr.inputs == x.inputs)]
        C.true(f"{x.config}: 3 x 1876 saved predictions", len(pr) == 3 * 1876, f"{len(pr)}", prp)
        for t in EL:
            f = fm[fm.target == t].sort_values(["repeat", "fold"])
            C.true(f"{x.config} {t}: 15 distinct folds in fold_metrics", len(f) == 15 and
                   len(f[["repeat", "fold"]].drop_duplicates()) == 15, f"{len(f)}", fmp)
            for (r, k), q in pr.groupby(["repeat", "fold"]):
                mae = float(np.abs(q[t].to_numpy() - Y[t][q.sample_index.to_numpy()]).mean())
                rec = f[(f.repeat == r) & (f.fold == k)]
                C.eq(f"{x.config} {t} r{r}f{k}: MAE from predictions.csv = fold_metrics", mae, float(rec.mae.iloc[0]),
                     source=f"{prp}; {fmp}")
            for m, col in (("nmse", f"{t} nMSE"), ("rmse", f"{t} RMSE")):
                C.eq(f"{x.config} {t}: mean {m} of the 15 rows = Table 1", f[m].mean(), x[f"{col} mean"], source=T1)
                C.eq(f"{x.config} {t}: SD (ddof=1) {m} = Table 1", f[m].std(ddof=1), x[f"{col} sd"], source=T1)
            summ.append(dict(row=x["name"], config=x.config, model=x.model, element=t, scheme="fold", subset="all",
                             n=1876, n_folds=15, MAE_mean=f.mae.mean(), MAE_sd=f.mae.std(ddof=1), MAE_min=f.mae.min(),
                             MAE_max=f.mae.max(), nMSE_mean=f.nmse.mean(), nMSE_sd=f.nmse.std(ddof=1),
                             RMSE_mean=f.rmse.mean(), RMSE_sd=f.rmse.std(ddof=1), R2_mean=np.nan, RPIQ_mean=np.nan,
                             source=fmp))
    # ---- model B
    from hv2bench import TARGETS
    from hv2bench.data import load_bundle
    b = load_bundle(ROOT / "data/HYPERVIEW2", "train", cache_dir=ROOT / "data/features/hv2bench")
    g = np.where(b.s2_single_pixel(), "s2_1px", "s2_full")
    for t in EL:
        C.eq(f"bundle labels {t} = train_gt.csv (max |diff|)", np.abs(b.y[:, TARGETS.index(t)] - Y[t]).max(), 0.0, source=GT)
    acc = pd.read_csv(ROOT / B_ACC)
    acc = acc[acc.model == "B"]
    MR = pd.read_csv(ROOT / METRICS_REP)
    MS = pd.read_csv(ROOT / METRICS)
    U = {}
    for r in REPS:
        for k in FOLDS:
            p = ROOT / UNITS / f"B__r{r}f{k}__full.npz"
            with np.load(p, allow_pickle=False) as z:
                U[(r, k)] = {"te": z["te"].copy(), "Cu": z["Cu__raw_te"].copy(), "Zn": z["Zn__raw_te"].copy()}
    folds_rows, rep_rows = [], []
    for t in EL:
        fv = []
        for r in REPS:
            seen = np.concatenate([U[(r, k)]["te"] for k in FOLDS])
            C.true(f"B r{r}: the 5 held-out folds cover the 1876 plots once", np.array_equal(np.sort(seen), np.arange(1876)),
                   "", UNITS)
            yy, pp, mu, ix = [], [], [], []
            for k in FOLDS:
                u = U[(r, k)]
                te = u["te"]
                tr = np.setdiff1d(np.arange(1876), te)
                m = float(Y[t][tr].mean())
                y, p = Y[t][te], u[t]
                e = p - y
                nm = float((e ** 2).sum() / ((y - m) ** 2).sum())
                rec = acc[(acc.repeat == r) & (acc.fold == k)]
                C.eq(f"B {t} r{r}f{k}: fold nMSE = accuracy_folds.csv", nm, float(rec[t].iloc[0]), source=B_ACC)
                fv.append(dict(element=t, repeat=r, fold=k, n=len(te), MAE=float(np.abs(e).mean()),
                               RMSE=float(np.sqrt((e ** 2).mean())), nMSE=nm))
                yy.append(y), pp.append(p), mu.append(np.full(len(te), m)), ix.append(te)
            y, p, mu, ix = map(np.concatenate, (yy, pp, mu, ix))
            for s in SUBSETS:
                ms = np.ones(len(ix), bool) if s == "all" else (g[ix] == s)
                ys, ps, mus = y[ms], p[ms], mu[ms]
                e2 = (ps - ys) ** 2
                rmse = float(np.sqrt(e2.mean()))
                q75, q25 = np.percentile(ys, [75, 25])
                v = dict(element=t, subset=s, repeat=r, n=int(ms.sum()), MAE=float(np.abs(ps - ys).mean()), RMSE_mgkg=rmse,
                         R2=float(1 - e2.sum() / ((ys - ys.mean()) ** 2).sum()), nMSE=float(e2.sum() / ((ys - mus) ** 2).sum()),
                         RPIQ=float((q75 - q25) / rmse))
                rep_rows.append(v)
                rec = MR[(MR.row == B_NAME) & (MR.element == t) & (MR.subset == s) & (MR.repeat == r)]
                C.true(f"B {t} {s} r{r}: one row in metrics_per_repeat", len(rec) == 1, "", METRICS_REP)
                C.eq(f"B {t} {s} r{r}: n", v["n"], rec.n.iloc[0], source=METRICS_REP)
                for c in ("nMSE", "R2", "RMSE_mgkg", "RPIQ"):
                    C.eq(f"B {t} {s} r{r}: {c} recomputed = metrics_per_repeat", v[c], rec[c].iloc[0], source=METRICS_REP)
        F = pd.DataFrame(fv)
        folds_rows += fv
        C.eq(f"B {t}: mean of 15 fold nMSE = accuracy_folds mean", F.nMSE.mean(), acc[t].mean(), source=B_ACC)
        summ.append(dict(row=B_NAME, config="model_B", model="B", element=t, scheme="fold", subset="all", n=1876,
                         n_folds=15, MAE_mean=F.MAE.mean(), MAE_sd=F.MAE.std(ddof=1), MAE_min=F.MAE.min(),
                         MAE_max=F.MAE.max(), nMSE_mean=F.nMSE.mean(), nMSE_sd=F.nMSE.std(ddof=1), RMSE_mean=F.RMSE.mean(),
                         RMSE_sd=F.RMSE.std(ddof=1), R2_mean=np.nan, RPIQ_mean=np.nan, source=UNITS))
    R = pd.DataFrame(rep_rows)
    for t in EL:
        for s in SUBSETS:
            q = R[(R.element == t) & (R.subset == s)]
            ms = MS[(MS.row == B_NAME) & (MS.element == t) & (MS.subset == s)]
            C.true(f"B {t} {s}: one row in metrics_summary", len(ms) == 1, "", METRICS)
            for c in ("nMSE", "R2", "RMSE_mgkg", "RPIQ"):
                C.eq(f"B {t} {s}: mean of 3 repeats {c} = metrics_summary", q[c].mean(), ms[f"{c}_mean"].iloc[0],
                     source=METRICS)
            summ.append(dict(row=B_NAME, config="model_B", model="B", element=t, scheme="pooled", subset=s,
                             n=int(q.n.iloc[0]), n_folds=15, MAE_mean=q.MAE.mean(), MAE_sd=np.nan, MAE_min=q.MAE.min(),
                             MAE_max=q.MAE.max(), nMSE_mean=q.nMSE.mean(), nMSE_sd=np.nan, RMSE_mean=q.RMSE_mgkg.mean(),
                             RMSE_sd=np.nan, R2_mean=q.R2.mean(), RPIQ_mean=q.RPIQ.mean(), source=UNITS))
    S = pd.DataFrame(summ)
    S.to_csv(out / "mae.csv", index=False)
    pd.DataFrame(folds_rows).to_csv(out / "mae_folds_modelB.csv", index=False)
    R.to_csv(out / "mae_per_repeat_modelB.csv", index=False)
    res = C.write(out / "checks.csv")
    show = S.copy()
    for c in ("MAE_mean", "MAE_sd", "MAE_min", "MAE_max", "nMSE_mean", "nMSE_sd", "RMSE_mean", "R2_mean", "RPIQ_mean"):
        show[c] = show[c].map(lambda v: "" if pd.isna(v) else f"{v:.4f}")
    (out / "mae.md").write_text(
        "# MAE (mg/kg) for Table I\n\nPost hoc, from saved files only (no refit, no new prediction).\n\n"
        "scheme fold = mean ± SD (ddof=1) of the 15 fold values (5 folds × 3 repeats); scheme pooled = per repeat on the "
        "pooled out-of-fold predictions of its 5 folds, mean (min–max) of the 3 repeats, the pooling of "
        f"{METRICS}. Phase 0 MAE from each run's fold_metrics.csv; model B from {UNITS}.\n\n"
        + md_table(show.drop(columns=["source"])) + "\n", encoding="utf-8")
    bm = {t: S[(S.config == "model_B") & (S.element == t) & (S.scheme == "pooled") & (S.subset == "all")].MAE_mean.iloc[0]
          for t in EL}
    res["summary"] = (f"MAE: 15 Phase-0 configs x Cu, Zn (fold mean ± SD) + model B fold and pooled (3 subsets); "
                      f"B pooled MAE Cu {bm['Cu']:.4f}, Zn {bm['Zn']:.4f} mg/kg; {res['n_checks']} checks, "
                      f"max |diff| {res['max_abs_diff']:.1e}")
    res["pooling"] = "model B pooled: per repeat on the pooled out-of-fold predictions of its 5 folds, mean of 3 repeats"
    return res


# ============================================================================ item floor
def item_floor(out: Path):
    C = Simple()
    gt = labels()
    mae = pd.read_csv(out.parent / "mae" / "mae.csv")
    MS = pd.read_csv(ROOT / METRICS)
    sys.path.insert(0, str(ROOT / "hv2bench"))
    from hv2bench.metrics import cu_rounding_floor
    rows = []
    for t in EL:
        v = gt[t].to_numpy(float)
        u = np.unique(v)
        d = np.diff(u)
        dmin = float(d[d > 0].min())
        step = round(dmin, 9)
        k = v / step
        share = float(np.mean(np.abs(k - np.round(k)) <= 1e-6))
        dk = d / step
        share_gaps = float(np.mean(np.abs(dk - np.round(dk)) <= 1e-6))
        ok = share >= 0.99
        brmse = float(MS[(MS.row == B_NAME) & (MS.element == t) & (MS.subset == "all")].RMSE_mgkg_mean.iloc[0])
        bmae = float(mae[(mae.config == "model_B") & (mae.element == t) & (mae.scheme == "pooled") &
                         (mae.subset == "all")].MAE_mean.iloc[0])
        fr, fm = step / np.sqrt(12), step / 4
        nm = (step ** 2 / 12) / float(np.var(v))
        if t == "Cu":
            C.eq("Cu nMSE-equivalent floor = metrics.cu_rounding_floor(y, step)", nm, cu_rounding_floor(v, step),
                 source="hv2bench/hv2bench/metrics.py:40-42")
        C.true(f"{t}: 1876 labels", len(v) == 1876, "", GT)
        C.true(f"{t}: share of labels on the step >= 0.99", ok, f"{share:.4f}", GT)
        rows.append(dict(element=t, n_labels=len(v), n_distinct=len(u), min_mgkg=float(v.min()), max_mgkg=float(v.max()),
                         smallest_positive_diff_raw=dmin, step_mgkg=step if ok else np.nan, share_labels_multiple=share,
                         share_gaps_multiple=share_gaps, floor_rmse_mgkg=fr if ok else np.nan,
                         floor_mae_mgkg=fm if ok else np.nan, B_rmse_pooled_mgkg=brmse,
                         floor_rmse_share_of_B_rmse=fr / brmse if ok else np.nan, B_mae_pooled_mgkg=bmae,
                         floor_mae_share_of_B_mae=fm / bmae if ok else np.nan, floor_nmse_equiv=nm if ok else np.nan,
                         status="ok" if ok else "[UNTRACED]"))
    D = pd.DataFrame(rows)
    D.to_csv(out / "rounding_floor.csv", index=False)
    res = C.write(out / "checks.csv")
    c = D.set_index("element").loc["Cu"]
    z = D.set_index("element").loc["Zn"]
    (out / "rounding_floor.md").write_text(
        "# Rounding floor of the Cu and Zn labels\n\nFrom data/HYPERVIEW2/train_gt.csv (1,876 plots, mg/kg). Step = smallest "
        "positive difference between distinct values; floor = step/√12 (RMSE of a uniform rounding error on ±step/2) and "
        "step/4 (its MAE). Model B: pooled per repeat, mean of 3 repeats.\n\n" + md_table(D) + "\n",
        encoding="utf-8")
    res["summary"] = (f"rounding floor: Cu step {c.step_mgkg:g} mg/kg ({c.share_labels_multiple:.1%} of labels), floor "
                      f"RMSE {c.floor_rmse_mgkg:.4f} = {c.floor_rmse_share_of_B_rmse:.1%} of B's Cu RMSE "
                      f"{c.B_rmse_pooled_mgkg:.4f}; Zn step {z.step_mgkg:g} ({z.share_labels_multiple:.1%}), "
                      f"{z.floor_rmse_share_of_B_rmse:.1%} of B's Zn RMSE; {res['n_checks']} checks")
    return res


# ============================================================================ tables
def mdc(s: str) -> str:
    """Neutral markup -> Markdown cell (marks escaped so * never starts emphasis)."""
    def sup(m):
        g = m.group(1)
        if re.fullmatch(r"[a-z]", g):
            return f"<sup>{g}</sup>"
        return ("^" + g) if re.match(r"[-\d]", g) else g.replace("*", "\\*")
    s = re.sub(r"\^\{(.+?)\}", sup, s)
    return s.replace("|", "\\|")


class Table(CL.Table):
    def to_md(self):
        n = len(self.cols)
        out = [f"# {self.title}", "", f"**{self.caption}**", "",
               "| " + " | ".join(mdc(h.replace("\\\\", " ")) for h in self.cols) + " |", "|" + "---|" * n]
        for b in self.body:
            if b[0] in ("row", "header"):
                cells = [mdc(c.replace("\\\\", " ")) for c in b[1]]
                if b[0] == "header":
                    cells = [f"**{c}**" if c else "" for c in cells]
                out.append("| " + " | ".join(cells) + " |")
            elif b[0] == "group":
                out.append(f"| *{mdc(b[1])}* |" + " |" * (n - 1))
        out += [""] + [mdc(x) for x in self.notes]
        return "\n".join(out) + "\n"

    def tabular_lines(self):
        L = self.to_tex().splitlines()
        a = next(i for i, x in enumerate(L) if x.startswith("\\begin{tabular}"))
        b = next(i for i, x in enumerate(L) if x.startswith("\\end{tabular}"))
        return L[a - 1:b + 1], L[b + 1:-1]          # (\setlength + tabular), (notes parbox)


def marks(sig: str) -> str:
    sig = "" if sig in ("ref", "", "nan") else sig
    return f"^{{{sig}}}" if sig else ""


def build_bench(K: CL.Checks, block: Path) -> Table:
    w = "T-I(a)"
    MAE = rel(block / "mae" / "mae.csv")
    T, M, Rk, Fr, L3 = CL.load(T1), CL.load(MAE), CL.load(RANKS), CL.load(FRIED), CL.load(T3)
    K.claim(w, "15 configurations", len(T) == 15, f"{len(T)}")
    order = list(np.argsort(T["Score mean"].to_numpy(), kind="stable"))
    t = Table("T-I-bench", "Table I (a): benchmark",
              "TABLE I. Benchmark for soil Cu and Zn on the 1,876 HYPERVIEW2 training plots: 15 fully in-fold configurations, "
              "the original Hype-Spectral protocol and the analysis model (model B)",
              ["Model", "Family", "Tuning", "Cu nMSE", "Zn nMSE", "Cu MAE\\\\(mg/kg)", "Zn MAE\\\\(mg/kg)", "Score",
               "Friedman\\\\mean rank"], 7.16, ["l", "l", "l", "l", "l", "l", "l", "l", "c"], fixed={0: 2.75},
              tabcolsep=2.6)
    rows = []          # (cells dict, values dict, in_fold)
    for i in order:
        cfg = K.str_(w, f"row {i} config", T1, i, "config")
        model = K.str_(w, f"{cfg} model", T1, i, "model")
        name = "Hype-Spectral, fully in-fold" if model == "hypespectral_infold" else K.str_(w, f"{cfg} name", T1, i, "name")
        tun = TUNING[K.str_(w, f"{cfg} tuning", T1, i, "tuning")]
        cell, val = {"Model": name, "Family": FAMILY[model], "Tuning": tun}, {}
        for el in EL:
            mu, v = K.numv(w, f"{cfg} {el} nMSE mean", T1, [i], f"{el} nMSE mean")
            sd = K.num(w, f"{cfg} {el} nMSE sd", T1, [i], f"{el} nMSE sd")
            sg = K.str_(w, f"{cfg} {el} sig", T1, i, f"{el} sig")
            cell[f"{el} nMSE"], val[f"{el} nMSE"] = f"{mu} ± {sd}{marks(sg)}", v
            j = CL.one(M, config=cfg, element=el, scheme="fold")
            a, v = K.numv(w, f"{cfg} {el} MAE mean", MAE, [j], "MAE_mean")
            b = K.num(w, f"{cfg} {el} MAE sd", MAE, [j], "MAE_sd")
            cell[f"{el} MAE"], val[f"{el} MAE"] = f"{a} ± {b}", v
        mu, v = K.numv(w, f"{cfg} score mean", T1, [i], "Score mean")
        sd = K.num(w, f"{cfg} score sd", T1, [i], "Score sd")
        sg = K.str_(w, f"{cfg} score sig", T1, i, "score sig")
        cell["Score"], val["Score"] = f"{mu} ± {sd}{marks(sg)}", v
        r = CL.one(Rk, config=cfg)
        K.claim(w, f"{cfg}: Friedman file nMSE mean = Table 1 score", abs(Rk.nmse_mean_score.iloc[r] - v) <= TOL,
                f"|diff| {abs(Rk.nmse_mean_score.iloc[r] - v):.1e}")
        cell["Rank"], val["Rank"] = K.numv(w, f"{cfg} Friedman mean rank (score)", RANKS, [r], "avg_rank_score", f="f1")
        rows.append((cell, val, True))
    K.claim(w, "rows sorted by score, best first", all(np.diff([v["Score"] for _, v, _ in rows]) >= 0), "ascending")
    # original protocol (exact reproduction): table3 step 0 (= the reproduction file)
    i0 = CL.one(L3, Step="0")
    rp = json.loads((ROOT / REPRO).read_text(encoding="utf-8"))
    cell = {"Model": "Hype-Spectral, original protocol^{a}", "Family": "tree ensemble", "Tuning": "winner's settings"}
    for key, col in (("Score", "Score"), ("Cu nMSE", "Cu"), ("Zn nMSE", "Zn")):
        s, v = K.numv(w, f"original protocol {col}", T3, [i0], col)
        jk = "score" if col == "Score" else col
        K.claim(w, f"original protocol {col}: table 3 = reproduction file", abs(v - rp["ours"][jk]) <= TOL,
                f"|diff| {abs(v - rp['ours'][jk]):.1e}")
        cell[key] = s
    cell.update({"Cu MAE": "--", "Zn MAE": "--", "Rank": "--"})
    orig = (cell, {}, False)
    # model B
    cell, val = {"Model": "Analysis model (model B)^{b}", "Family": "tree ensemble", "Tuning": "in-fold search"}, {}
    mt1 = CL.load(MT1)
    for el in EL:
        j = CL.one(M, config="model_B", element=el, scheme="fold")
        mu, v = K.numv(w, f"model B {el} nMSE mean", MAE, [j], "nMSE_mean")
        sd = K.num(w, f"model B {el} nMSE sd", MAE, [j], "nMSE_sd")
        cell[f"{el} nMSE"], val[f"{el} nMSE"] = f"{mu} ± {sd}", v
        shown = str(mt1[mt1.Model == B_NAME][f"{el} nMSE"].iloc[0])
        K.claim(w, f"model B {el} nMSE = v0.11 Table I string", shown == f"{mu} ± {sd}", f"{shown} vs {mu} ± {sd}")
        a, v = K.numv(w, f"model B {el} MAE mean", MAE, [j], "MAE_mean")
        b = K.num(w, f"model B {el} MAE sd", MAE, [j], "MAE_sd")
        cell[f"{el} MAE"], val[f"{el} MAE"] = f"{a} ± {b}", v
    cell.update({"Score": "--", "Rank": "--"})
    modelb = (cell, val, True)
    # bold: best (lowest) per column among the fully in-fold rows, at the shown precision (ties at that precision all bold)
    allrows = rows + [orig, modelb]
    for col in ("Cu nMSE", "Zn nMSE", "Cu MAE", "Zn MAE", "Score", "Rank"):
        nd = 1 if col == "Rank" else 3
        cand = [(f"{v[col]:.{nd}f}", c) for c, v, inf in allrows if inf and col in v]
        best = min(cand, key=lambda z: float(z[0]))[0]
        won = [c for x, c in cand if x == best]
        for c in won:
            c[col] = f"**{c[col]}**"
        K.claim(w, f"bold {col}", len(won) >= 1, f"best {best}: " + "; ".join(c["Model"] for c in won))
    t.group("Benchmark: 15 configurations, fully in-fold, sorted by score")
    keys = ["Model", "Family", "Tuning", "Cu nMSE", "Zn nMSE", "Cu MAE", "Zn MAE", "Score", "Rank"]
    for c, _, _ in rows:
        t.row([c[k] for k in keys])
    t.group("Not ranked")
    for c, _, _ in (orig, modelb):
        t.row([c[k] for k in keys])
    # ---- footnote numbers
    fr = {x: CL.one(Fr, target=x) for x in ("score", "Cu", "Zn")}
    chi = {x: K.num(w, f"Friedman chi2 {x}", FRIED, [fr[x]], "chi2", f="f1") for x in fr}
    df_ = K.num(w, "Friedman df", FRIED, [fr["score"]], "df", f="int")
    pmax = max(float(Fr.p.iloc[fr[x]]) for x in fr)
    K.claim(w, "Friedman p < 1e-24 for score, Cu and Zn", pmax < 1e-24, f"max p {pmax:.2e}")
    S = CL.load(SIG)
    ncmp = {x: len(CL.rows_of(S, target=x)) for x in ("score", "Cu", "Zn")}
    K.claim(w, "14 comparisons per column", all(v == 14 for v in ncmp.values()), str(ncmp))
    K.text(w, "RS-20 scheme", METHODS_MD, "Tree ensembles and SVR receive a 20-configuration random search scored the same way")
    K.text(w, "in-fold search scheme", METHODS_MD, "ExtraTrees hyperparameters by inner grouped 3-fold CV")
    K.text(w, "RS-12 scheme", METHODS_MD, "receive 12 configurations per outer fold")
    K.text(w, "RS-12 inner split", METHODS_MD, "lowest validation MSE on an inner grouped 15% split")
    K.text(w, "deep targets log-transformed", METHODS_MD, "log-transformed, standardised targets")
    K.text(w, "reproduction protocol", REPRO, '"protocol": "winner (preprocessing+RFE on all plots, KFold 20, rs=1)"')
    K.text(w, "reproduction published score", REPRO, '"score": 0.3959')
    K.text(w, "score not available for B", IMPL, "the challenge score (not available for B)")
    K.text(w, "B: 50 removed, 180 kept", IMPL, "= 50 removed, **180 kept**")
    K.text(w, "groups", "hv2bench/hv2bench/cv.py", "def make_groups")
    nfold = K.num(w, "n folds", T1, [order[0]], "n_folds", f="int")
    t.notes = [
        f"Grouped 5-fold × 3-repeat cross-validation ({nfold} folds; plots that share a PRISMA pixel or an identical label "
        "vector stay in one fold); every cell is the mean ± SD (ddof = 1) over the 15 folds. nMSE = MSE / MSE of "
        "predicting the training-fold mean; score = mean nMSE over the six elements (B, Cu, Zn, Fe, S, Mn), the challenge "
        "score; both are ratios computed on mg/kg values, lower is better. MAE in mg/kg. Deep models are fitted on "
        "log-transformed targets; their predictions are back-transformed and scored in mg/kg like all other rows. "
        "Tuning: in-fold search = raw bands, number of RFE features and ExtraTrees settings chosen by inner grouped 3-fold "
        "cross-validation; RS-20 = random search over 20 configurations (tree ensembles, boosting, SVR), scored the same "
        "way; RS-12 = random search over 12 configurations per outer fold on an inner grouped 15% split (deep models); "
        "untuned = default settings. "
        f"Friedman mean rank of the score over the 15 folds (post hoc; 15 configurations): χ² = {chi['score']}, "
        f"df = {df_}, p < 10^{{-24}} (Cu χ² = {chi['Cu']}, Zn χ² = {chi['Zn']}, same df, both p < 10^{{-24}}); the 15 "
        "folds are not independent (3 repeats of the same plots). "
        "* Holm-adjusted Wilcoxon signed-rank test, † Holm-adjusted Nadeau–Bengio corrected t-test, both p < 0.05 against "
        "the fully in-fold Hype-Spectral configuration (14 comparisons per column; MAE not tested). "
        "Bold = lowest value per column among the fully in-fold rows.",
        "^{a} The published winning method reproduced exactly (PCA and RFE fitted on all plots, the winner's fixed "
        "choices, ungrouped 20-fold cross-validation with 95% of the plots for training): not fully in-fold; one "
        "cross-validation estimate, so no SD; its predictions were not saved, so no MAE.",
        "^{b} The fully in-fold Hype-Spectral configuration fitted for Cu and Zn only, with 6 further low-signal PRISMA "
        "bands removed (50 removed, 180 kept); it is the model of every later analysis. Cu and Zn only, so no score; not "
        "ranked and not tested."]
    return t


def build_acc(K: CL.Checks, block: Path) -> Table:
    w = "T-I(b)"
    MAE = rel(block / "mae" / "mae.csv")
    FL = rel(block / "floor" / "rounding_floor.csv")
    M, S, F = CL.load(MAE), CL.load(METRICS), CL.load(FL)
    t = Table("T-I-acc", "Table I (b): accuracy of model B",
              "TABLE I. Accuracy of the analysis model (model B) for soil Cu and Zn on the 1,876 HYPERVIEW2 training plots, "
              "by Sentinel-2 soil-pixel group",
              ["Element", "Plots", "n", "R²", "RMSE (mg/kg)", "MAE (mg/kg)", "RPIQ", "nMSE"], 7.16,
              ["l", "l", "r", "c", "c", "c", "c", "c"], tabcolsep=6.0)
    lab = {"all": "all (pooled)", "s2_full": "full-mask", "s2_1px": "one-pixel"}
    for el in EL:
        for s in SUBSETS:
            i = CL.one(S, row=B_NAME, element=el, subset=s)
            j = CL.one(M, config="model_B", element=el, scheme="pooled", subset=s)
            n = K.num(w, f"{el} {s} n", METRICS, [i], "n", f="intc")
            K.claim(w, f"{el} {s}: n of mae.csv = metrics_summary", int(M.n.iloc[j]) == int(S.n.iloc[i]), "")
            for c, mc in (("nMSE_mean", "nMSE_mean"), ("R2_mean", "R2_mean"), ("RMSE_mgkg_mean", "RMSE_mean"),
                          ("RPIQ_mean", "RPIQ_mean")):
                d = abs(float(S[c].iloc[i]) - float(M[mc].iloc[j]))
                K.claim(w, f"{el} {s} {c}: recomputed (mae.csv) = metrics_summary", d <= TOL, f"|diff| {d:.1e}")
            mark = "^{c}" if (el == "Cu" and s == "all") else ""
            t.row([el, lab[s], n, K.num(w, f"{el} {s} R2", METRICS, [i], "R2_mean"),
                   K.num(w, f"{el} {s} RMSE", METRICS, [i], "RMSE_mgkg_mean") + mark,
                   K.num(w, f"{el} {s} MAE", MAE, [j], "MAE_mean") + mark,
                   K.num(w, f"{el} {s} RPIQ", METRICS, [i], "RPIQ_mean", f="f2"),
                   K.num(w, f"{el} {s} nMSE", METRICS, [i], "nMSE_mean")])
    fc = CL.one(F, element="Cu")
    K.claim(w, "Cu step status ok", str(F.status.iloc[fc]) == "ok", str(F.status.iloc[fc]))
    step = K.num(w, "Cu step", FL, [fc], "step_mgkg", f="f1")
    share = K.num(w, "Cu share on step", FL, [fc], "share_labels_multiple", f="pct1")
    frm = K.num(w, "Cu floor RMSE", FL, [fc], "floor_rmse_mgkg")
    frp = K.num(w, "Cu floor RMSE % of B", FL, [fc], "floor_rmse_share_of_B_rmse", f="pct1")
    fmm = K.num(w, "Cu floor MAE", FL, [fc], "floor_mae_mgkg")
    fmp = K.num(w, "Cu floor MAE % of B", FL, [fc], "floor_mae_share_of_B_mae", f="pct1")
    fold = {el: K.num(w, f"{el} fold-mean nMSE (panel a)", MAE, [CL.one(M, config="model_B", element=el, scheme="fold")],
                      "nMSE_mean") for el in EL}
    K.text(w, "one-pixel = at most two S2 soil pixels", DATA_PY, 'return self.n_soil["s2"] <= 2')
    t.notes = [
        "Out-of-fold predictions of model B (grouped 5-fold × 3 repeats), in mg/kg. Each metric is computed per repeat on "
        "the pooled predictions of its 5 folds (every plot predicted once per repeat), then averaged over the 3 repeats. "
        "R², RMSE, MAE and RPIQ in mg/kg space; RPIQ = interquartile range of the observed values / RMSE. nMSE = sum of "
        "squared errors / sum of squared differences from each plot's training-fold mean, pooled per repeat, mean of 3 "
        f"repeats; Table I (a) instead gives the mean of the 15 per-fold nMSEs (Cu {fold['Cu']}, Zn {fold['Zn']}). "
        "Full-mask = plots with more than two Sentinel-2 (S2) soil pixels; one-pixel = at most two.",
        f"^{{c}} Cu labels are reported in {step} mg/kg steps ({share}% of the labels). Uniform rounding alone gives an RMSE "
        f"of {step}/√12 = {frm} mg/kg ({frp}% of the pooled Cu RMSE) and an MAE of {step}/4 = {fmm} mg/kg ({fmp}% of "
        "the pooled Cu MAE)."]
    return t


def check_text(t: Table, where: str, K: CL.Checks):
    txt = " ".join([t.caption] + t.notes)
    hits = CL.banned_hits(txt) + [m.group(0) for rx in EXTRA_BANNED for m in re.finditer(rx, txt)]
    K.claim(where, "no run ids, paths, version or rule labels in caption/footnotes", not hits, str(hits))
    return hits


def write_table(t: Table, out: Path, stem: str, K: CL.Checks):
    CL.write_new(out / f"{stem}.tex", t.to_tex())
    CL.write_new(out / f"{stem}.md", t.to_md())
    return t.width_check()


def item_bench(out: Path):
    K = CL.Checks()
    t = build_bench(K, out.parent)
    t.tid = "T-I-bench"
    check_text(t, "T-I(a)", K)
    K.claim("T-I(a)", "wording: fully in-fold Hype-Spectral", "fully in-fold" in t.to_md(), "")
    wd = write_table(t, out, "T-I_benchmark_v2", K)
    res = K.write(out / "checks.csv")
    for ext in ("tex", "md"):
        CL.copy_new(out / f"T-I_benchmark_v2.{ext}", DOCS_T / f"T-I_benchmark_v2.{ext}")
    res.update(width=wd, summary=f"T-I(a) benchmark v2: 17 rows (15 + original protocol + model B); {res['n_checks']} checks "
                                  f"({res['n_numeric']} numeric), max |diff| {res['max_abs_diff']:.1e}; width "
                                  f"{wd['estimated_width_pt']} of {wd['limit_pt']} pt (estimate); copied to docs/paper_report/tables/")
    return res


def item_acc(out: Path):
    K = CL.Checks()
    block = out.parent
    ta = build_bench(K, block)
    tb = build_acc(K, block)
    check_text(tb, "T-I(b)", K)
    wb = write_table(tb, out, "T-I_accuracy_v2", K)
    old = (block / "bench" / "T-I_benchmark_v2.tex").read_text(encoding="utf-8")
    K.claim("T-I combined", "panel (a) rebuilt = T-I_benchmark_v2.tex of this block", ta.to_tex() == old, "string equality")
    # combined: one table*, two tabulars
    ta_tab, ta_notes = ta.tabular_lines()
    tb_tab, tb_notes = tb.tabular_lines()
    cap = ("Accuracy of soil Cu and Zn prediction on the 1,876 HYPERVIEW2 training plots: (a) benchmark of 15 fully "
           "in-fold configurations, the original Hype-Spectral protocol and the analysis model (model B); (b) accuracy of "
           "model B by Sentinel-2 soil-pixel group")
    hits = CL.banned_hits(cap) + [m.group(0) for rx in EXTRA_BANNED for m in re.finditer(rx, cap)]
    K.claim("T-I combined", "caption clean", not hits, str(hits))
    L = ["% Table I, panels (a) and (b) in one table*. IEEE style; needs \\usepackage{booktabs}.", "\\begin{table*}[!t]",
         f"\\caption{{{CL.tex(cap)}}}", "\\label{tab:T-I}", "\\centering", "\\footnotesize",
         "\\textit{(a) Benchmark}\\par\\smallskip"] + ta_tab + ta_notes + ["\\par\\medskip",
         "\\textit{(b) Accuracy of model B}\\par\\smallskip"] + tb_tab + tb_notes + ["\\end{table*}"]
    CL.write_new(out / "T-I_combined.tex", "\n".join(L) + "\n")
    md_a = ta.to_md().split("\n", 2)[2]
    md_b = tb.to_md().split("\n", 2)[2]
    CL.write_new(out / "T-I_combined.md", f"# Table I (combined)\n\n**TABLE I. {cap}**\n\n## (a) Benchmark\n\n{md_a}\n"
                                         f"## (b) Accuracy of model B\n\n{md_b}")
    res = K.write(out / "checks.csv")
    for stem in ("T-I_accuracy_v2", "T-I_combined"):
        for ext in ("tex", "md"):
            CL.copy_new(out / f"{stem}.{ext}", DOCS_T / f"{stem}.{ext}")
    res.update(width_b=wb, summary=f"T-I(b) accuracy v2: 6 rows (Cu, Zn x pooled / full-mask / one-pixel) + MAE, Cu rounding "
                                    f"floor footnote; T-I_combined (a)+(b); {res['n_checks']} checks ({res['n_numeric']} "
                                    f"numeric), max |diff| {res['max_abs_diff']:.1e}; width (b) {wb['estimated_width_pt']} of "
                                    f"{wb['limit_pt']} pt; copied to docs/paper_report/tables/")
    return res


# ============================================================================ item verify
def item_verify(out: Path):
    K = CL.Checks()
    w = "verify"
    V = []

    def row(claim, manuscript, found, source, match, meaning):
        V.append(dict(n=len(V) + 1, claim=claim, manuscript=manuscript, found=found, source=source, match=match,
                      meaning=meaning))

    def near(found, ms):
        d = len(ms.split(".")[1]) if "." in ms else 0
        return "yes" if f"{abs(found):.{d}f}" == ms.lstrip("+-−") and (found < 0) == ms.startswith(("-", "−")) else "no"

    T, S, L3, L5, L2 = CL.load(T1), CL.load(SIG), CL.load(T3), CL.load(T5), CL.load(T2)
    rp = json.loads((ROOT / REPRO).read_text(encoding="utf-8"))
    # 1-2 reproduction
    i0 = CL.one(L3, Step="0")
    _, sc = K.numv(w, "reproduction score", T3, [i0], "Score", f="f4")
    K.text(w, "reproduction score in json", REPRO, f'"score": {rp["ours"]["score"]!r}')
    row("Exact reproduction of Hype-Spectral: score 0.3959", "0.3959", f"{sc:.4f} (published 0.3959)",
        f"{T3} row Step 0 'Score'; {REPRO} ours.score / reported.score", near(sc, "0.3959"),
        "Our re-run of the winner's own protocol (PCA + RFE fitted on all 1,876 plots, winner's fixed choices, KFold 20, "
        "random_state 1): six-element score, compared with the published CV score.")
    diffs = {e: abs(rp["ours"][e] - rp["reported"][e]) for e in ("B", "Cu", "Zn", "Fe", "S", "Mn")}
    emax = max(diffs, key=diffs.get)
    K.claim(w, "max element diff <= 0.0006", diffs[emax] <= 0.0006 + 1e-12, f"{emax} {diffs[emax]:.5f}")
    row("… every element within 0.0006 of the published CV", "≤ 0.0006",
        f"max |ours − published| = {diffs[emax]:.5f} ({emax}); " + ", ".join(f"{e} {v:.4f}" for e, v in diffs.items()),
        f"{REPRO} ours vs reported (per element nMSE)", "yes",
        "Per-element nMSE of our reproduction vs the published per-element CV values; the published values have 4 "
        "decimals, so the bound is at that precision.")
    # 3-6 winner
    iw = CL.one(T, model="hypespectral_infold")
    for lab, col, ms in (("score", "Score", "0.422"), ("Cu", "Cu nMSE", "0.536"), ("Zn", "Zn nMSE", "0.375")):
        _, v = K.numv(w, f"winner {lab}", T1, [iw], f"{col} mean")
        if col == "Score":
            row("Fully in-fold winner: score 0.422", ms, f"{v:.4f} ± {T[f'{col} sd'].iloc[iw]:.4f}",
                f"{T1} row hypespectral_infold, 'Score mean'", near(v, ms),
                "Mean over 15 folds (grouped 5-fold × 3) of the six-element score of fully in-fold Hype-Spectral.")
        else:
            _, s = K.numv(w, f"winner {lab} sd", T1, [iw], f"{col} sd")
            msd = {"Cu": "0.034", "Zn": "0.031"}[lab]
            row(f"Fully in-fold winner: {lab} {ms} ± {msd}", f"{ms} ± {msd}", f"{v:.4f} ± {s:.4f}",
                f"{T1} row hypespectral_infold, '{col} mean/sd'", "yes" if near(v, ms) == near(s, msd) == "yes" else "no",
                f"{lab} nMSE, mean ± SD (ddof 1) over the 15 folds.")
    nb = int(S.folds_better_than_ref.max())
    K.num(w, "folds better than winner (max)", SIG, list(range(len(S))), "folds_better_than_ref", op="max", f="int")
    Rk = CL.load(RANKS)
    rw = CL.one(Rk, model="Hype-Spectral (in-fold)")
    rks = [K.numv(w, f"winner rank {x}", RANKS, [rw], f"avg_rank_{x}", f="f2")[1] for x in ("score", "Cu", "Zn")]
    row("Fully in-fold winner best on 15/15 folds", "15/15",
        f"no other configuration better on any fold (max folds_better_than_ref = {nb} of 15, all 42 comparisons); "
        f"Friedman mean rank {rks[0]:.2f} / {rks[1]:.2f} / {rks[2]:.2f} (score / Cu / Zn)",
        f"{SIG} 'folds_better_than_ref', 'n_folds'; {RANKS}", "yes" if nb == 0 and max(rks) == 1.0 else "no",
        "In each of the 15 folds the winner has the lowest score, Cu nMSE and Zn nMSE of the 15 configurations.")
    # 7-9 p-values
    pw = S.p_wilcoxon_holm.to_numpy(float)
    K.num(w, "Holm Wilcoxon p min", SIG, list(range(len(S))), "p_wilcoxon_holm", op="min", f="g")
    K.num(w, "Holm Wilcoxon p max", SIG, list(range(len(S))), "p_wilcoxon_holm", op="max", f="g")
    K.num(w, "raw Wilcoxon p max", SIG, list(range(len(S))), "p_wilcoxon", op="max", f="g")
    row("Holm-adjusted Wilcoxon p = 0.0013", "0.0013",
        f"{pw.min():.5f} in every one of the 42 comparisons (score, Cu, Zn × 14); raw two-sided exact p = "
        f"{S.p_wilcoxon.max():.2e} (= 2/2^15, all 15 folds favour the winner) × 14 (Holm)",
        f"{SIG} 'p_wilcoxon_holm'; 0.0013 found in no saved file (searched *.md, *.tex, *.txt, *.csv, *.json)",
        "no [UNTRACED]",
        "Saved value is 0.00085 for every comparison vs the fully in-fold winner. The manuscript should use p = 0.00085 "
        "(Holm-adjusted Wilcoxon, 14 comparisons; the smallest value possible with 15 folds).")
    ib = int(np.argmax(S.p_nb_holm.to_numpy(float)))
    _, pnbmax = K.numv(w, "Holm NB p max", SIG, list(range(len(S))), "p_nb_holm", op="max", f="g")
    row("Nadeau–Bengio p ≤ 0.005", "≤ 0.005",
        f"max Holm-adjusted NB p over the 42 comparisons = {pnbmax:.4f} ({S.target.iloc[ib]}, {S.config.iloc[ib]})",
        f"{SIG} 'p_nb_holm'", "yes" if pnbmax <= 0.005 else "no",
        "True as a bound for every comparison vs the winner (score, Cu, Zn); the tightest true bound is "
        f"p ≤ {np.ceil(pnbmax * 1e4) / 1e4:.4f}.")
    ie = CL.one(S, target="score", config="et / prisma+s2 [v0.2, tuned]")
    _, a = K.numv(w, "score vs ET Holm Wilcoxon", SIG, [ie], "p_wilcoxon_holm", f="g")
    _, b = K.numv(w, "score vs ET Holm NB", SIG, [ie], "p_nb_holm", f="g")
    ln = CL.find_line(SUMMARY_MD, "Holm-adjusted Wilcoxon p = 0.00085, Nadeau–Bengio p = 2.9e-06")
    K.text(w, "phase0 finding 1", SUMMARY_MD, "Holm-adjusted Wilcoxon p = 0.00085, Nadeau–Bengio p = 2.9e-06")
    row("phase0_final: p = 0.00085 and 2.9e-06 vs ExtraTrees", "0.00085; 2.9e-06", f"{a:.5f}; {b:.2e}",
        f"{SIG} row score / et tuned; {SUMMARY_MD}:{ln}", "yes" if f"{a:.5f}" == "0.00085" and f"{b:.1e}" == "2.9e-06" else "no",
        "Both belong to the SCORE comparison of fully in-fold Hype-Spectral vs tuned ExtraTrees (the second-best "
        "configuration): 0.00085 = Holm Wilcoxon, 2.9e-06 = Holm Nadeau–Bengio. Manuscript: use these two for the "
        "winner-vs-runner-up statement (Wilcoxon 0.00085 also holds for all 42 comparisons).")
    # 10-11 decomposition
    st = {s: CL.one(L3, Step=s) for s in ("0", "1", "2", "3", "3a", "3b")}
    sco = {s: K.numv(w, f"table3 step {s} score", T3, [st[s]], "Score", f="f4")[1] for s in st}
    dl = {s: K.numv(w, f"table3 step {s} delta", T3, [st[s]], "Δ", f="f4")[1] for s in ("1", "2", "3", "3a", "3b")}
    tot = sco["3"] - sco["0"]
    K.claim(w, "steps 1+2+3 = total", abs(dl["1"] + dl["2"] + dl["3"] - tot) <= 1e-12, f"{tot:.6f}")
    ln4 = CL.find_line(SUMMARY_MD, "Most of the gap between the winner's 0.396 and our 0.422 is protocol, not leakage")
    row("0.396 → 0.422 decomposition", "0.396 → 0.422",
        f"{sco['0']:.4f} → {sco['1']:.4f} (+{dl['1']:.4f} preprocessing in fold) → {sco['2']:.4f} (+{dl['2']:.4f} "
        f"choices in fold) → {sco['3']:.4f} (+{dl['3']:.4f} training size 95%→80% + grouping; split on the original "
        f"model: +{dl['3a']:.4f} size, +{dl['3b']:.4f} grouping); total +{tot:.4f}",
        f"{T3} steps 0–3b, 'Score', 'Δ'; {SUMMARY_MD}:{ln4} (finding 4)", "yes",
        f"Steps 1–2 use {K.str_(w, 'step 1 CV', T3, st['1'], 'CV')} CV with training fraction "
        f"{K.num(w, 'step 1 train fraction', T3, [st['1']], 'Train fraction', f='f2')}; step 3 is the benchmark protocol "
        f"({K.str_(w, 'step 3 CV', T3, st['3'], 'CV')}). 3a/3b are measured on the original model and do not add exactly "
        "to step 3.")
    K.text(w, "reproduction protocol", REPRO, '"protocol": "winner (preprocessing+RFE on all plots, KFold 20, rs=1)"')
    lk = dl["1"] + dl["2"]
    pw2 = "paired Wilcoxon p = 0.0192, in-fold better on 5/20 folds"
    K.text(w, "step 2 Wilcoxon", T3, pw2)
    row("'leakage about 0.005'", "≈ 0.005", f"{dl['1']:.4f} + {dl['2']:.4f} = {lk:.4f}",
        f"{T3} steps 1, 2 'Δ', 'Isolates'", "yes" if abs(lk - 0.005) < 0.001 else "no",
        f"Leakage = preprocessing fitted on all plots (+{dl['1']:.4f}) plus choices made on all plots (+{dl['2']:.4f}; "
        f"{pw2}): {lk:.4f} of the +{tot:.4f} gap; the rest (+{dl['3']:.4f}) is protocol (smaller training folds, grouping).")
    # 12-16 Table 1 numbers
    for nm, mod, cu, zn in (("Tuned BiGRU", "rnn", "0.684", "0.550"), ("S²Mamba (tuned)", "s2mamba", "0.704", "0.566"),
                            ("PLSR", "plsr", "0.708", "0.674"), ("XGBoost (tuned)", "xgb", "0.618", "0.475"),
                            ("ExtraTrees tuned", "et", "0.624", "0.482")):
        i = CL.one(T, model=mod)
        _, a = K.numv(w, f"{mod} Cu", T1, [i], "Cu nMSE mean")
        _, b = K.numv(w, f"{mod} Zn", T1, [i], "Zn nMSE mean")
        tun = T.tuning.iloc[i]
        row(f"{nm} {cu} / {zn}", f"{cu} / {zn}", f"{a:.4f} / {b:.4f} ({tun})", f"{T1} row {mod}, 'Cu/Zn nMSE mean'",
            "yes" if near(a, cu) == near(b, zn) == "yes" else "no",
            f"Cu / Zn nMSE, mean of 15 folds, {tun}" + (" (PLSR is untuned: do not call it tuned)" if mod == "plsr" else "") + ".")
    # 17 extra tuning trees
    dd = []
    for mod in ("et", "rf", "xgb", "lgbm", "hgb"):
        it = CL.rows_of(L5, model=mod, inputs="prisma+s2", tuning="tuned (RS-20)")
        iu = CL.rows_of(L5, model=mod, inputs="prisma+s2", tuning="untuned")
        K.claim(w, f"{mod}: one tuned and one untuned prisma+s2 row", len(it) == 1 and len(iu) == 1, f"{len(it)}, {len(iu)}")
        _, a = K.numv(w, f"{mod} tuned score", T5, it, "Score mean", f="f4")
        _, b = K.numv(w, f"{mod} untuned score", T5, iu, "Score mean", f="f4")
        dd.append((mod, a - b, float(L5["Cu nMSE mean"].iloc[it[0]] - L5["Cu nMSE mean"].iloc[iu[0]]),
                   float(L5["Zn nMSE mean"].iloc[it[0]] - L5["Zn nMSE mean"].iloc[iu[0]])))
    mx = max(abs(x[1]) for x in dd)
    row("Extra tuning changed the trees by < 0.01", "< 0.01",
        "score tuned − untuned: " + ", ".join(f"{m} {d:+.4f}" for m, d, _, _ in dd) + f" (max |Δ| {mx:.4f}; Cu max |Δ| "
        f"{max(abs(x[2]) for x in dd):.4f}, Zn {max(abs(x[3]) for x in dd):.4f})",
        f"{T5} rows prisma+s2, tuned (RS-20) vs untuned", "yes" if mx < 0.01 else "no",
        "RS-20 random search vs default settings, PRISMA+S2, 15 folds, for the five tree models (ExtraTrees, random forest, "
        "XGBoost, LightGBM, HistGB). SVR (kernel) is not a tree model and is not included.")
    # 18 S2 helps every model
    sp = []
    for (mod, tun, ver, scan), q in L5.groupby(["model", "tuning", "version", "scan"], sort=False):
        a = CL.rows_of(L5, model=mod, tuning=tun, version=ver, scan=scan, inputs="prisma")
        b = CL.rows_of(L5, model=mod, tuning=tun, version=ver, scan=scan, inputs="prisma+s2")
        if len(a) == 1 and len(b) == 1:
            va = K.numv(w, f"{mod} {tun} {ver} {scan} prisma score", T5, a, "Score mean", f="f4")[1]
            vb = K.numv(w, f"{mod} {tun} {ver} {scan} prisma+s2 score", T5, b, "Score mean", f="f4")[1]
            sp.append((f"{mod}" + (f" {scan}" if scan not in ("-", "") else "") + f" ({tun}, {ver})", va, vb))
    K.claim(w, "S2 pairs found", len(sp) > 0, f"{len(sp)}")
    allb = all(b < a for _, a, b in sp)
    tuned_pairs = sum("untuned" not in m for m, _, _ in sp)
    row("S2 helps every model", "every model",
        f"PRISMA+S2 < PRISMA alone in {sum(b < a for _, a, b in sp)}/{len(sp)} model runs with both inputs: "
        + ", ".join(f"{m} {a:.3f}→{b:.3f}" for m, a, b in sp), f"{T5} 'Score mean', inputs prisma vs prisma+s2, "
        "same model, tuning, version and scan", "yes" if allb else "no",
        "Adding the S2 soil-pixel mean to PRISMA lowers the six-element score for every model that was run with both "
        f"inputs; {tuned_pairs} of these pairs are tuned (the tuned configurations were run on PRISMA+S2 only), so the "
        f"statement holds for the untuned versions of all {len({m.split()[0] for m, _, _ in sp})} model types.")
    # 19 airborne
    ia = CL.one(L2, model="et", tuning="untuned", inputs="air", target="score")
    ip = CL.one(L2, model="et", tuning="untuned", inputs="prisma+s2", target="score")
    _, a = K.numv(w, "ET air", T2, [ia], "mean")
    _, b = K.numv(w, "ET prisma+s2", T2, [ip], "mean")
    K.text(w, "airborne = HySpex", "data/HYPERVIEW2/README.md", "HySpex VS-725")
    row("HySpex adds nothing (airborne oracle 0.540 vs 0.490)", "0.540 vs 0.490", f"{a:.4f} vs {b:.4f}",
        f"{T2} et untuned, inputs air vs prisma+s2; sensor: data/HYPERVIEW2/README.md:14",
        "yes" if near(a, "0.540") == near(b, "0.490") == "yes" else "no",
        "Untuned ExtraTrees on airborne HySpex alone (training plots only, 'oracle') vs on PRISMA+S2. Airborne was never "
        "added to PRISMA+S2, so 'adds nothing' means 'airborne alone is no better than the satellite pair'.")
    # 20 other elements
    MU = CL.load(MULTI)
    a = K.numv(w, "oracle Cu", MULTI, [CL.one(MU, element="Cu", subset="all")], "nmse_oracle_mean")[1]
    b = K.numv(w, "oracle Zn", MULTI, [CL.one(MU, element="Zn", subset="all")], "nmse_oracle_mean")[1]
    bc = K.numv(w, "B Cu (multielement)", MULTI, [CL.one(MU, element="Cu", subset="all")], "nmse_B_mean")[1]
    bz = K.numv(w, "B Zn (multielement)", MULTI, [CL.one(MU, element="Zn", subset="all")], "nmse_B_mean")[1]
    K.text(w, "oracle 500 trees", "docs/HANDOFF.md", "Oracle ExtraTrees (500 trees, random_state 1) on the TRUE labels")
    row("Other elements' true values predict Cu/Zn at nMSE 0.68 / 0.64", "0.68 / 0.64", f"{a:.3f} / {b:.3f}",
        f"{MULTI} rows Cu/Zn all", "yes" if near(a, "0.68") == near(b, "0.64") == "yes" else "no",
        "Unregistered, exploratory oracle: ExtraTrees (500 trees) on the TRUE labels of B, Fe, S, Mn, same 15 folds; "
        f"mean fold nMSE (model B from spectra on the same folds: {bc:.3f} / {bz:.3f}).")
    # 21 within-plot S2
    A6t = CL.load(A6)
    g = {el: CL.one(A6t, candidate="G1", element=el) for el in EL}
    dc = K.numv(w, "G1 Cu diff", A6, [g["Cu"]], "diff", f="f4")[1]
    dz = K.numv(w, "G1 Zn diff", A6, [g["Zn"]], "diff", f="f4")[1]
    pc = K.numv(w, "G1 Cu p_holm", A6, [g["Cu"]], "p_holm")[1]
    pz = K.numv(w, "G1 Zn p_holm", A6, [g["Zn"]], "p_holm")[1]
    row("Within-plot S2 stats −0.004 / +0.001 (n.s.)", "−0.004 / +0.001", f"{dc:+.4f} / {dz:+.4f} (Holm p {pc:.2f} / {pz:.2f})",
        f"{A6} rows G1 Cu/Zn 'diff', 'p_holm'", "yes" if near(dc, "-0.004") == near(dz, "0.001") == "yes" else "no",
        "Registered A6 candidate G1 (model B + S2 soil-pixel SD, 25th, 75th percentile per band) minus B, nMSE, mean of "
        "15 folds; Nadeau–Bengio, Holm over two candidates; not significant.")
    # 22 MARMIT m4
    M4 = CL.load(MT4)
    iw4 = CL.one(M4, **{"Band group": "Whole spectrum"})
    sc_ = K.str_(w, "M-T4 Cu m4", MT4, iw4, "Cu, MARMIT m4")
    sz_ = K.str_(w, "M-T4 Zn m4", MT4, iw4, "Zn, MARMIT m4")
    vc, vz = float(sc_.split()[0]), float(sz_.split()[0])
    row("MARMIT m4: nMSE +0.47 (Cu), +0.61 (Zn)", "+0.47 / +0.61", f"{sc_} / {sz_}",
        f"{MT4} row 'Whole spectrum', columns 'Cu, MARMIT m4' / 'Zn, MARMIT m4'",
        "yes" if near(vc, "+0.47") == near(vz, "+0.61") == "yes" else "no",
        "Increase in model B's nMSE when every held-out plot's whole spectrum (PRISMA and S2) is replaced by its MARMIT m4 "
        "wet copy; mean ± SD over 15 folds (A4 Shapley table).")
    # 23 augmentation
    P2 = CL.load(A2)
    ra = K.numv(w, "aug_only reduction", A2, [CL.one(P2, model="aug_only")], "reduction", f="f4")[1]
    K.text(w, "40% required", A2_MD, "(b) reduction ≥ 40% NOT met")
    row("MARMIT augmentation: 21% reduction vs 40% target", "21% vs 40%", f"{ra:.1%} (target ≥ 40%, not met)",
        f"{A2} row aug_only 'reduction'; {A2_MD}:{CL.find_line(A2_MD, '(b) reduction ≥ 40% NOT met')}",
        "yes" if f"{100 * ra:.0f}" == "21" else "no",
        "Registered A2 pilot (repeat 0, 5 folds): 1 − loss(augmentation only) / loss(comparator); loss = mean change in "
        "(Cu+Zn)/2 nMSE over held-out MARMIT m5–m6 and Kubelka–Munk k1–k4. NOT SUCCESS.")
    # 24-25 SWIR-1
    A5t = CL.load(A5)
    f1 = CL.one(A5t, candidate="F1", element="Cu")
    rl = K.numv(w, "F1 Cu R Lob", A5, [f1], "D_Lob_R")[1]
    rlo = K.numv(w, "F1 Cu R Lob lo", A5, [f1], "D_Lob_R_lo")[1]
    rhi = K.numv(w, "F1 Cu R Lob hi", A5, [f1], "D_Lob_R_hi")[1]
    rk = K.numv(w, "F1 Cu R KM", A5, [f1], "D_KM_R")[1]
    row("SWIR-1 removal: ~20% less moisture damage for Cu", "≈ 20%",
        f"{rl:.1%} [95% {rlo:.1%}, {rhi:.1%}] on the Lobell transfer copies; {rk:.1%} on Kubelka–Munk",
        f"{A5} row F1 Cu 'D_Lob_R', 'D_KM_R'", "yes" if abs(rl - 0.20) < 0.025 else "no",
        "Registered A5 candidate F1 (model B without the 32 SWIR-1 bands): relative reduction R of the moisture damage "
        f"D vs B. ≈20% holds on the Lobell (measured-spectra) copies only; on Kubelka–Munk it is {rk:.0%}. F1 NOT MET.")
    nc = K.numv(w, "F1 Cu nMSE", A5, [f1], "nmse_cand")[1]
    nbv = K.numv(w, "B Cu nMSE (A5)", A5, [f1], "nmse_B")[1]
    row("SWIR-1 removal: Cu nMSE 0.550 vs 0.534", "0.550 vs 0.534", f"{nc:.4f} vs {nbv:.4f}",
        f"{A5} row F1 Cu 'nmse_cand', 'nmse_B'", "yes" if near(nc, "0.550") == near(nbv, "0.534") == "yes" else "no",
        f"As-observed Cu nMSE (mean of 15 folds) of F1 vs model B: removing SWIR-1 costs {nc - nbv:+.3f}.")
    # 26 bands
    from hv2bench.data import PRISMA_DROP_AUDIT, PRISMA_DROP_WINNER
    wn, au = set(PRISMA_DROP_WINNER), set(PRISMA_DROP_AUDIT)
    K.text(w, "audit list", DATA_PY, "PRISMA_DROP_AUDIT = list(range(99, 108)) + list(range(142, 159)) + list(range(226, 230))")
    K.text(w, "winner list", DATA_PY, "PRISMA_DROP_WINNER = list(range(97, 115)) + list(range(144, 170))")
    K.text(w, "Cu/Zn path drops winner bands", MC_PY, "keep[PRISMA_DROP_WINNER] = False")
    K.text(w, "180 asserted", A3B_PY, "assert keep.sum() == 180")
    extra = sorted(au - wn)
    row("Model B removes six more bands than the winner (44 + 6 = 50 removed, 180 kept)", "44 + 6 = 50; 180",
        f"winner {len(wn)}, audit {len(au)}, overlap {len(wn & au)}, extra {len(extra)} {extra}; union {len(wn | au)}, "
        f"kept {230 - len(wn | au)}",
        f"{DATA_PY}:{CL.find_line(DATA_PY, 'PRISMA_DROP_AUDIT = ')}, :{CL.find_line(DATA_PY, 'PRISMA_DROP_WINNER = ')}; "
        f"{MC_PY}:{CL.find_line(MC_PY, 'keep[PRISMA_DROP_WINNER] = False')}; {A3B_PY}:{CL.find_line(A3B_PY, 'assert keep.sum() == 180')}",
        "yes" if (len(wn), len(extra), len(wn | au)) == (44, 6, 50) else "no",
        f"For Cu and Zn the winner's PRISMA input drops its {len(wn)} water-vapour bands ({230 - len(wn)} kept); model B "
        f"also drops the {len(au)} low-signal audit bands, {len(wn & au)} of which are already in the winner's list, so "
        f"{len(extra)} more: {230 - len(wn | au)} kept.")
    D = pd.DataFrame(V)
    D["_o"] = D.match.map(lambda m: 0 if m.startswith("no") else 1)
    D = D.sort_values(["_o", "n"]).drop(columns="_o")
    D.to_csv(out / "verify.csv", index=False)
    md = ["# Manuscript numbers checked against saved files (v0.14-tableI)", "",
          "Read only; no refit, no new prediction. Mismatches first. 'found' is read from the source; 'match' compares at "
          "the manuscript's precision.", "",
          "| # | Claim | Manuscript | Found | Source | Match | Meaning |", "|---|---|---|---|---|---|---|"]
    for _, r in D.iterrows():
        md.append("| " + " | ".join(str(r[c]).replace("|", "\\|") for c in
                                    ("n", "claim", "manuscript", "found", "source", "match", "meaning")) + " |")
    CL.write_new(out / "verify_v2_numbers.md", "\n".join(md) + "\n")
    res = K.write(out / "checks.csv")
    nm_ = int((D.match.str.startswith("no")).sum())
    res["summary"] = (f"verify: {len(D)} numbers, {len(D) - nm_} match, {nm_} mismatch/[UNTRACED] "
                      f"({'; '.join(D[D.match.str.startswith('no')].claim)}); {res['n_checks']} checks, max |diff| "
                      f"{res['max_abs_diff']:.1e}")
    return res


# ============================================================================ item xsensor
XS_RX = re.compile(r"(?i)cross[-_ ]?sensor|sensor[-_ ]transfer|across sensors|airborne\s*(→|->|to)\s*PRISMA|"
                   r"one encoder|EnMAP-like|Landsat-9|transfer to other sensors")


def item_xsensor(out: Path):
    K = CL.Checks()
    w = "xsensor"
    files = [ROOT / "runs/RUNS.md", ROOT / "docs/HANDOFF.md", ROOT / "PREREGISTRATION.md"]
    for base, exts in (("results", (".md", ".csv", ".json", ".txt")), ("scripts", (".py", ".sh", ".md")),
                       ("hv2bench/scripts", (".py",)), ("hv2bench/hv2bench", (".py",))):
        files += sorted(p for p in (ROOT / base).rglob("*") if p.is_file() and p.suffix in exts
                        and p.stat().st_size < 5_000_000 and "__pycache__" not in p.parts)
    hits = []
    for p in files:
        if p.resolve() == Path(__file__).resolve():
            continue
        try:
            lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for i, ln in enumerate(lines, 1):
            if XS_RX.search(ln):
                hits.append(dict(file=rel(p), line=i, text=ln.strip()[:300],
                                 run=";".join(re.findall(r"\[(\d{8}_\d{6}_[^\]]+)\]\(", ln))))
    H = pd.DataFrame(hits, columns=["file", "line", "text", "run"])
    H.to_csv(out / "hits.csv", index=False)
    runs_hits = H[H.file == "runs/RUNS.md"]
    run_ids = sorted({r for x in runs_hits.run for r in x.split(";") if r})
    K.text(w, "registered (b) not run", "PREREGISTRATION.md", "**(b) Cross-sensor test (EnMAP, Sentinel-2, Landsat-9; A2.6 "
           "design): not run.** User's decision of 12 Nov 2026.")
    K.text(w, "handoff: not to be started", "docs/HANDOFF.md", "Not to be started: A2.6; the cross-sensor test (A3.8 b")
    K.text(w, "no response file", "PREREGISTRATION.md", "No response file is downloaded for a cross-sensor test.")
    K.claim(w, "RUNS.md: only the wall-clock estimate run mentions the test", run_ids == ["20261111_115553_v07_EST"],
            str(run_ids))
    lp = CL.find_line("PREREGISTRATION.md", "**(b) Cross-sensor test (EnMAP")
    lh = CL.find_line("docs/HANDOFF.md", "Not to be started: A2.6; the cross-sensor test")
    md = f"""# Cross-sensor test: run or not run? (read only)

**Answer: not run.** The cross-sensor test was registered as part of the A2.6 design (PRISMA resampled to EnMAP,
Sentinel-2 and Landsat-9 bands, refit on repeat 0) and re-registered as A3.8 (b), then explicitly set to "not run" by the
user's decision of 12 Nov 2026 (PREREGISTRATION.md:{lp}; docs/HANDOFF.md:{lh} "Not to be started"). Reasons recorded there:
S2 and Landsat-9 have too few bands for the model's PRISMA block, no official EnMAP response file was found, and an
"EnMAP-like" input from PRISMA would be an interpolation. No response file was downloaded and no model was refitted on
another sensor's bands. "Future work" in the registration.

- Runs that mention it: {', '.join(run_ids) or 'none'} (wall-clock estimate only, nothing fitted).
- Not a cross-sensor test either: the Phase 0 single-input runs (PRISMA only, S2 only, airborne HySpex only) train and
  test on the same sensor; the airborne→PRISMA transfer of the research plan (TEEP_Research_Context (1).md §7.2) was never
  registered or run.
- Search: {len(files)} files (runs/RUNS.md, docs/HANDOFF.md, PREREGISTRATION.md, text files under results/, scripts/,
  hv2bench/scripts/, hv2bench/hv2bench/); pattern `{XS_RX.pattern}`; {len(H)} matching lines (hits.csv).

| file | lines |
|---|---|
""" + "\n".join(f"| {f} | {', '.join(map(str, q.line.tolist()[:12]))}{' …' if len(q) > 12 else ''} |"
                for f, q in H.groupby("file", sort=False)) + "\n"
    CL.write_new(out / "xsensor.md", md)
    res = K.write(out / "checks.csv")
    res["summary"] = (f"cross-sensor search: NOT RUN (registered A3.8 b / A2.6 design, user decision 12 Nov 2026); "
                      f"{len(H)} hits in {H.file.nunique()} of {len(files)} files; runs mentioning it: {', '.join(run_ids)} "
                      f"(estimate only)")
    return res


ITEMS = {"mae": item_mae, "floor": item_floor, "bench": item_bench, "acc": item_acc, "verify": item_verify,
         "xsensor": item_xsensor}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--item", choices=ITEMS, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--dry-run", action="store_true", help="debugging: write to --out only, never to docs/")
    a = ap.parse_args()
    CL.DRY = a.dry_run
    t0 = time.time()
    out = Path(a.out).resolve()
    if not re.search(r"tableI[/\\]\d{8}_\d{6}[/\\]" + a.item + r"$", out.as_posix()) and not a.dry_run:
        stop(f"--out must be results/v0.14/tableI/<YYYYmmdd_HHMMSS>/{a.item}")
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        stop(f"{out} is not empty; outputs are never overwritten")
    shutil.copy2(__file__, out / Path(__file__).name)
    res = ITEMS[a.item](out)
    from run_conformal import git_info
    meta = {"item": a.item, "args": vars(a), **git_info(ROOT), "seconds": round(time.time() - t0, 1),
            "script_sha256": sha(Path(__file__)), "close_v14_sha256": sha(Path(CL.__file__)),
            "note": "Post hoc, read only: no refit, no new prediction, no tuning, no bootstrap.", **res}
    (out / "meta.json").write_text(json.dumps(meta, indent=2, default=str), encoding="utf-8")
    try:
        shown = out.relative_to(ROOT).as_posix()
    except ValueError:
        shown = str(out)
    (out / "run_summary.txt").write_text(res["summary"] + f" | {shown}", encoding="utf-8")
    print(res["summary"], "|", shown, f"| {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
