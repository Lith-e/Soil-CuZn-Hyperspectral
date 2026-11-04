"""Build runs/<ts>_phase0_report_v2/PHASE0_REPORT_v2.md (hv2bench round 2) from measured results only.

Every configuration is keyed by model / inputs + version (from config.json `hv2bench_version`, missing =
v0.1), tuned/untuned (`tune`) and scan type (`scan`, Mamba models only). When the same key exists in a
v0.1 and a v0.2 folder, the v0.2 row is used (lgbm, ridge, plsr, svr and the deep models were re-run).
Statistics use holm() and nadeau_bengio() imported from hv2bench/scripts/summarize.py, so the tests are
identical to v0.1.

    python scripts/build_phase0_report_v2.py --grouped <results dirs...> --random20 <B3 results> \
        --random5 <v0.1 random results> --repro <json> --clip-check <run dir> --subset <run dir> \
        --fixes hv2bench/FIXES.md [--scan-test <json>] --runs <run dirs...>
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "hv2bench" / "scripts"))
from runlog import Run  # noqa: E402
from summarize import holm, nadeau_bengio  # noqa: E402

DEEP = {"cnn1d", "rnn", "sformer", "s2mamba", "gmamba", "edl"}
MAMBA = {"s2mamba", "gmamba"}
LB = [("score", "nmse", "Score"), ("Cu", "nmse", "Cu nMSE"), ("Zn", "nmse", "Zn nMSE"), ("Cu", "rmse", "Cu RMSE"),
      ("Zn", "rmse", "Zn RMSE"), ("Cu", "r2", "Cu R²"), ("Zn", "r2", "Zn R²")]
FOCUS = ["score", "Cu", "Zn"]


# ----------------------------------------------------------------------------- loading
def tags(results: Path) -> dict:
    c = json.loads((results / "config.json").read_text())
    return dict(run=results.parent.name, version="v" + c.get("hv2bench_version", "0.1.0")[:3], tune=int(c.get("tune", 0)),
                scan=c.get("scan", "ref"), cv=c["cv"], folds=int(c["folds"]), repeats=int(c["repeats"]),
                policy=c["prisma_policy"], epochs=int(c.get("epochs", 300)), patience=int(c.get("patience", 30)),
                n_plots=int(c["n_plots"]))


def label(r) -> str:
    t = {"hypespectral": "winner's settings", "hypespectral_infold": "in-fold search"}.get(
        r["model"], "tuned" if r["tune"] > 0 else "untuned")
    s = f", scan {r['scan']}" if r["model"] in MAMBA else ""
    red = " †" if r["reduced"] else ""
    return f"{r['model']} / {r['inputs']} [{r['version']}, {t}{s}]{red}"


def load(dirs) -> pd.DataFrame:
    parts = []
    for d in map(Path, dirs):
        fm = pd.read_csv(d / "fold_metrics.csv")
        for k, v in tags(d).items():
            fm[k] = v
        parts.append(fm)
    fm = pd.concat(parts, ignore_index=True)
    fm["reduced"] = fm.model.isin(DEEP) & ((fm.folds * fm.repeats < 15) | (fm.epochs != 300) | (fm.patience != 30))
    # prefer v0.2 when the same (model, inputs, tune, scan, reduced) exists in both versions
    key = ["model", "inputs", "tune", "scan", "reduced"]
    newest = fm.groupby(key).version.transform("max")
    fm = fm[fm.version == newest].copy()
    fm["config"] = fm.apply(label, axis=1)
    return fm


def per_config(fm: pd.DataFrame) -> pd.DataFrame:
    a = fm[fm.subset == "all"]
    rows = []
    for c, g in a.groupby("config"):
        f = g.iloc[0]
        r = {"config": c, "model": f.model, "inputs": f.inputs, "version": f.version, "tuned": f.tune > 0,
             "scan": f.scan if f.model in MAMBA else "-", "reduced": bool(f.reduced), "run": f.run,
             "n_folds": int((g.target == "score").sum())}
        for t, m, name in LB:
            v = g[g.target == t][m].astype(float)
            r[name], r[name + "_sd"] = v.mean(), v.std(ddof=1)
        rows.append(r)
    return pd.DataFrame(rows).sort_values("Score").reset_index(drop=True)


def ms(m, s):
    return f"{m:.3f} ± {s:.3f}"


def lb_md(lb: pd.DataFrame) -> str:
    best = {n: (lb[n].max() if "R²" in n else lb[n].min()) for _, _, n in LB}
    out = []
    for _, r in lb.iterrows():
        row = {"Config": r.config, "Folds": r.n_folds}
        for _, _, n in LB:
            s = ms(r[n], r[n + "_sd"])
            row[n] = f"**{s}**" if np.isclose(r[n], best[n]) else s
        out.append(row)
    return pd.DataFrame(out).to_markdown(index=False)


# ----------------------------------------------------------------------------- statistics
def sig_tests(fm, configs, ref, n, k):
    n_test, n_train = n / k, n - n / k
    a = fm[(fm.subset == "all") & fm.config.isin(configs)]
    fr_rows, rows = [], []
    for t in FOCUS:
        wide = a[a.target == t].pivot_table(index=["repeat", "fold"], columns="config", values="nmse").dropna(axis=1)
        fr = stats.friedmanchisquare(*[wide[c].values for c in wide.columns])
        fr_rows.append({"Target": t, "Configs": wide.shape[1], "χ²": f"{fr.statistic:.1f}", "p": f"{fr.pvalue:.2e}"})
        comps = [c for c in wide.columns if c != ref]
        dm, pw, pnb = [], [], []
        for c in comps:
            d = wide[c].values - wide[ref].values
            dm.append(d.mean())
            pw.append(stats.wilcoxon(d).pvalue if np.any(d != 0) else 1.0)
            pnb.append(nadeau_bengio(d, n_train, n_test))
        for c, m_, p1, p2, h1, h2, nb in zip(comps, dm, pw, pnb, holm(pw), holm(np.nan_to_num(pnb, nan=1.0)),
                                             [int((wide[c].values < wide[ref].values).sum()) for c in comps]):
            rows.append({"target": t, "config": c, "ref": ref, "mean_diff": m_, "folds_better_than_ref": nb,
                         "n_folds": len(wide), "p_wilcoxon": p1, "p_wilcoxon_holm": h1, "p_nb": p2, "p_nb_holm": h2})
    return pd.DataFrame(fr_rows), pd.DataFrame(rows)


def sig_md(st: pd.DataFrame) -> str:
    rows = []
    for c, g in st.groupby("config"):
        r = {"Config": c}
        for t in FOCUS:
            x = g[g.target == t].iloc[0]
            r[f"{t} Δ"] = f"{x.mean_diff:+.3f}"
            r[f"{t} better/{x.n_folds}"] = x.folds_better_than_ref
            r[f"{t} p_W"] = f"{x.p_wilcoxon_holm:.3g}"
            r[f"{t} p_NB"] = f"{x.p_nb_holm:.3g}"
        rows.append(r)
    d = pd.DataFrame(rows)
    d["_k"] = d["score Δ"].astype(float)
    return d.sort_values("_k").drop(columns="_k").to_markdown(index=False)


# ----------------------------------------------------------------------------- robustness
def robustness(dirs, fm, configs):
    parts = []
    for d in map(Path, dirs):
        p = d / "robustness.csv"
        if p.exists():
            rb = pd.read_csv(p)
            for k, v in tags(d).items():
                rb[k] = v
            parts.append(rb)
    rb = pd.concat(parts, ignore_index=True)
    rb["reduced"] = rb.model.isin(DEEP) & ((rb.folds * rb.repeats < 15) | (rb.epochs != 300) | (rb.patience != 30))
    rb["config"] = rb.apply(label, axis=1)
    rb = rb[rb.config.isin(set(fm.config))]  # same version preference as the leaderboard
    clean = fm[(fm.subset == "all") & (fm.repeat == 0)].groupby(["config", "target"]).nmse.mean()
    g = rb[rb.target.isin(FOCUS)].groupby(["config", "perturbation", "level", "target"]).nmse.mean().reset_index()
    g["clean"] = [clean.get((c, t), np.nan) for c, t in zip(g.config, g.target)]
    g["delta"] = g.nmse - g.clean
    return g


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--grouped", nargs="+", required=True, help="grouped 5x3 masked results dirs (v0.1 and v0.2)")
    ap.add_argument("--random20", required=True)
    ap.add_argument("--random5", required=True)
    ap.add_argument("--repro", required=True)
    ap.add_argument("--clip-check", required=True)
    ap.add_argument("--subset", required=True)
    ap.add_argument("--fixes", required=True)
    ap.add_argument("--scan-test", default=None)
    ap.add_argument("--v01-robustness", default=None, help="v0.1 report robustness_delta_all.csv (for the clipping comparison)")
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--scratch", default=None, help="test mode: write into this folder, no run logging")
    a = ap.parse_args()

    class _Scratch:  # test mode stand-in for runlog.Run
        def __init__(self, d):
            self.dir, self.summary = Path(d), ""
            self.dir.mkdir(parents=True, exist_ok=True)

        def save_json(self, name, obj):
            (self.dir / name).write_text(json.dumps(obj, indent=2, default=str))

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

    ctx = _Scratch(a.scratch) if a.scratch else Run("phase0_report_v2", config=vars(a),
                                                    purpose="hv2bench v0.2 Phase-0 report (round 2)")
    with ctx as run:
        out = run.dir
        fm_all = load(a.grouped)
        fm_all = fm_all[(fm_all.cv == "grouped") & (fm_all.policy == "masked")]
        lb_all = per_config(fm_all)
        lb_all.to_csv(out / "leaderboard_all_inputs.csv", index=False)
        fm = fm_all[fm_all.inputs == "prisma+s2"]
        lb = per_config(fm)
        lb.to_csv(out / "leaderboard_prisma_s2.csv", index=False)
        n = int(fm.n_plots.iloc[0])

        md = ["# Phase-0 benchmark report, round 2 (hv2bench v0.2)\n",
              f"Generated {datetime.now():%Y-%m-%d %H:%M} by [scripts/build_phase0_report_v2.py](../../scripts/build_phase0_report_v2.py). "
              "nMSE = MSE / MSE of the training-fold mean; lower is better. Score = mean nMSE of the six elements. RMSE in mg/kg. "
              "Unless stated: grouped 5-fold × 3 repeats (15 folds), PRISMA policy masked, inputs prisma+s2. "
              "Row tags: [version, tuned/untuned, scan type for Mamba]. † = reduced setting (fewer folds and/or epochs). "
              "v0.1 tree rows are reused unchanged (clipping is a no-op for them, §1).\n"]

        # 1 ---------------------------------------------------------------- changes + clip check
        cc = pd.read_csv(Path(a.clip_check) / "clip_check.csv")
        ccs = cc.groupby(["model"]).agg(n_pred=("n", "sum"), n_outside=("n_below", "sum")).reset_index()
        ccs["n_outside"] = ccs.n_outside + cc.groupby("model").n_above.sum().values
        ccs = ccs.sort_values("n_outside", ascending=False)
        md += ["## 1. What changed since v0.1\n",
               "| # | Change | Effect on rows |\n|---|---|---|\n"
               "| A1 | Predictions clipped to the training-fold min–max per element (TargetTransform: SkModel + TorchModel) | linear, SVR, boosting and deep models re-run as v0.2 |\n"
               "| A2 | New `hypespectral_infold`: raw bands, k and ExtraTrees hyperparameters all chosen inside the training fold | new rows |\n"
               "| A3 | `--scan fast` (mamba_ssm kernel) for the Mamba models; same model definition | full Mamba runs only if the equivalence test passed (§8) |\n"
               "| A4 | scripts/subset_analysis.py (no training) | §4 |\n"
               "| B1 | `--tune 20`: same random-search budget (inner grouped 3-fold) for et, rf, hgb, xgb, lgbm, svr | new tuned rows |\n",
               "Full list of code changes: FIXES.md (copied here; summarised in §8).\n",
               "**A1 no-op check** on all v0.1 predictions (all inputs; classical, random-CV and patch runs), "
               "count of element-level predictions outside the training-fold min–max:\n",
               ccs.rename(columns={"model": "Model", "n_pred": "Predictions", "n_outside": "Outside range"}).to_markdown(index=False),
               "\nhypespectral, et, rf, hgb and xgb have 0 predictions outside the range, so clipping cannot change them and their v0.1 rows are reused. "
               "lgbm had 28 (all below the minimum, S and Zn) and was re-run as v0.2, as were ridge, plsr and svr (B4).\n"]

        # 2 ---------------------------------------------------------------- fair leaderboard
        side = []
        for m_, g in lb[~lb.reduced].groupby("model"):
            u, t = g[~g.tuned], g[g.tuned]
            row = {"Model": m_}
            for name in ("Score", "Cu nMSE", "Zn nMSE"):
                row[f"{name} untuned"] = ms(u.iloc[0][name], u.iloc[0][name + "_sd"]) if len(u) else "-"
                row[f"{name} tuned"] = ms(t.iloc[0][name], t.iloc[0][name + "_sd"]) if len(t) else "-"
            row["Δ score (tuned − untuned)"] = f"{t.iloc[0].Score - u.iloc[0].Score:+.3f}" if len(u) and len(t) else "-"
            side.append(row)
        side = pd.DataFrame(side)
        side["_k"] = [min(lb[(lb.model == m_) & ~lb.reduced].Score) for m_ in side.Model]
        full = lb[(lb.n_folds == 15) & ~lb.reduced]
        fair = full[full.model != "hypespectral"]
        best_fair = fair.config.iloc[0]
        infold = full[full.model == "hypespectral_infold"].config.iloc[0]
        md += ["## 2. Fair leaderboard (prisma+s2; mean ± SD over folds; best per column in bold)\n",
               lb_md(lb), "\nUntuned vs tuned, side by side (15-fold rows):\n",
               side.sort_values("_k").drop(columns="_k").to_markdown(index=False), "",
               f"\"Fair\" = every choice made inside the training fold. All rows qualify except the original `hypespectral`, "
               f"whose bands, k and hyperparameters come from the winner's search on all plots. **Best fair model: {best_fair}.**\n"]

        # 6 (computed here, printed later) ---------------------------------- significance
        cfgs = list(full.config)
        fr1, st1 = sig_tests(fm, cfgs, best_fair, n, 5)
        st1.to_csv(out / "stats_vs_best_fair.csv", index=False)
        fr1.to_csv(out / "stats_friedman.csv", index=False)
        st2 = None
        if infold != best_fair:
            _, st2 = sig_tests(fm, cfgs, infold, n, 5)
            st2.to_csv(out / "stats_vs_hypespectral_infold.csv", index=False)

        # 3 ---------------------------------------------------------------- leakage decomposition
        rep = json.loads(Path(a.repro).read_text())
        r20 = per_config(load([a.random20]))
        r5 = per_config(load([a.random5]))
        f20 = load([a.random20])

        def get(tab, model):
            r = tab[tab.model == model].iloc[0]
            return r

        hs20, in20 = get(r20, "hypespectral"), get(r20, "hypespectral_infold")
        hs5r, hs5g, in5g = get(r5, "hypespectral"), get(full, "hypespectral"), get(full, "hypespectral_infold")
        s20 = f20[(f20.subset == "all") & (f20.target == "score")].pivot_table(index="fold", columns="model", values="nmse")
        d20 = s20["hypespectral_infold"] - s20["hypespectral"]
        p20 = stats.wilcoxon(d20).pvalue

        def se(r):
            return r.Score_sd / np.sqrt(r.n_folds)

        steps = [
            ("0", "Winner's own protocol: PCA + RFE fitted on ALL plots, winner's choices, KFold 20 (rs=1)", "v0.1 repro", rep["ours"]["score"], np.nan, rep["ours"]["Cu"], rep["ours"]["Zn"], "-"),
            ("1", "hypespectral, random 20-fold: PCA + RFE fitted in fold, winner's fixed choices", "v0.2 B3", hs20.Score, se(hs20), hs20["Cu nMSE"], hs20["Zn nMSE"], "pure leakage of preprocessing (0 → 1); fold split differs from the winner's KFold"),
            ("2", "hypespectral_infold, random 20-fold: bands, k, hyperparameters also chosen in fold", "v0.2 B3", in20.Score, se(in20), in20["Cu nMSE"], in20["Zn nMSE"], f"leakage of choices (1 → 2); same 20 folds, paired Wilcoxon p = {p20:.3g}, infold better on {(d20 < 0).sum()}/20 folds"),
            ("3", "hypespectral_infold, grouped 5-fold × 3", "v0.2 B2", in5g.Score, se(in5g), in5g["Cu nMSE"], in5g["Zn nMSE"], "training size 95% → 80% + grouping (2 → 3)"),
        ]
        chk = [
            ("1", "hypespectral, random 20-fold", "v0.2 B3", hs20.Score, se(hs20), "-"),
            ("1b", "hypespectral, random 5-fold × 3", "v0.1", hs5r.Score, se(hs5r), "training size 95% → 80% (1 → 1b)"),
            ("1c", "hypespectral, grouped 5-fold × 3", "v0.1", hs5g.Score, se(hs5g), "grouping (1b → 1c)"),
        ]
        t1 = pd.DataFrame([{"Step": s, "Protocol": p, "Source": src, "Score": f"{v:.4f}", "SE": ("-" if np.isnan(e) else f"{e:.4f}"),
                            "Cu": f"{cu:.4f}", "Zn": f"{zn:.4f}", "Δ score vs previous": ("-" if i == 0 else f"{v - steps[i - 1][3]:+.4f}"),
                            "What the step isolates": w} for i, (s, p, src, v, e, cu, zn, w) in enumerate(steps)])
        t2 = pd.DataFrame([{"Step": s, "Protocol": p, "Source": src, "Score": f"{v:.4f}", "SE": f"{e:.4f}",
                            "Δ vs previous": ("-" if i == 0 else f"{v - chk[i - 1][3]:+.4f}"), "Isolates": w}
                           for i, (s, p, src, v, e, w) in enumerate(chk)])
        md += ["## 3. Leakage decomposition (Hype-Spectral)\n", t1.to_markdown(index=False),
               "\nSE = SD over folds / √folds. Training size and grouping inside step 2 → 3, split with the original model:\n",
               t2.to_markdown(index=False), ""]

        # 4 ---------------------------------------------------------------- subset analysis
        sa = pd.read_csv(Path(a.subset) / "subset_analysis.csv")
        dt = pd.read_csv(Path(a.subset) / "subset_distribution_tests.csv")
        sa["reduced"] = False
        sa["config"] = sa.apply(lambda r: label({"model": r.model, "inputs": r.inputs, "version": "v" + str(r.version)[:3],
                                                 "tune": r.tune, "scan": r.scan, "reduced": False}), axis=1)
        top = [c for c in full.config[:6]]
        sub = sa[sa.config.isin(top) & sa.subset.isin(["s2_1px", "s2_full"])]
        cols = ["config", "element", "subset", "n", "true_mean", "true_sd", "pred_mean", "bias", "r2_within", "nmse_vs_train_mean", "rmse"]
        sub = sub[cols].sort_values(["element", "config", "subset"])
        md += ["## 4. Subset analysis: Sentinel-2 one-pixel plots\n",
               "True-label distributions (Mann–Whitney U and two-sample KS, two-sided):\n",
               dt[["element", "a", "b", "n_a", "n_b", "mean_a", "mean_b", "sd_a", "sd_b", "mannwhitney_p", "ks_D", "ks_p"]].round(4).to_markdown(index=False),
               "\nPer configuration (top-6 fair + original, 15-fold), s2_1px vs s2_full. R²_within uses the subset's own mean; "
               "nMSE uses the training-fold mean; bias = mean(pred − true) in mg/kg; mean over repeats:\n",
               sub.round(3).to_markdown(index=False), ""]
        sub.to_csv(out / "subset_analysis_top.csv", index=False)

        # 5 ---------------------------------------------------------------- robustness
        rb = robustness(a.grouped, fm_all, None)
        rb.to_csv(out / "robustness_delta.csv", index=False)
        tuned_trees = full[full.tuned & full.model.isin(["et", "rf", "hgb", "xgb", "lgbm"])]
        deep = lb[lb.model.isin(DEEP - MAMBA) & ~lb.reduced]
        mamba = lb[lb.model.isin(MAMBA)]
        mamba_full = mamba[~mamba.reduced]
        pick = [x for x in [tuned_trees.config.iloc[0] if len(tuned_trees) else None, infold,
                            deep.config.iloc[0] if len(deep) else None,
                            (mamba_full if len(mamba_full) else mamba).config.iloc[0] if len(mamba) else None] if x]
        t = rb[(rb.target == "score") & rb.config.isin(pick)].copy()
        t["test"] = t.perturbation + " " + t.level.astype(str)
        tab = t.pivot_table(index="test", columns="config", values="delta")[[p for p in pick if p in set(t.config)]]
        lin = rb[(rb.target == "score") & (rb.perturbation == "band_drop") & (rb.level.astype(str) == "0.5")]
        lin = lin[lin.config.str.contains("ridge|plsr|svr|cnn1d|edl") & ~lin.config.str.contains(r"/ (?:s2|air) \[", regex=True)].copy()
        if a.v01_robustness:
            v1 = pd.read_csv(a.v01_robustness)
            v1 = v1[(v1.target == "score") & (v1.perturbation == "band_drop") & (v1.level.astype(str) == "0.5")].set_index("config").delta
            lin["v0.1 Δ (unclipped)"] = [v1.get(c.split(" [")[0], np.nan) for c in lin.config]
        md += ["## 5. Robustness after clipping (increase in score vs clean; repeat 0, 5 folds; PRISMA perturbed only)\n",
               "Best tuned tree, hypespectral_infold, best deep (non-Mamba) and best Mamba:\n",
               tab.map(lambda v: f"{v:+.3f}").reset_index().to_markdown(index=False),
               "\n50% band removal for the models that blew up in v0.1, now clipped (v0.2, all inputs):\n",
               lin.drop(columns=[c for c in lin.columns if c not in ("config", "delta", "v0.1 Δ (unclipped)")])
               .sort_values("delta", ascending=False).rename(columns={"delta": "v0.2 Δ (clipped)"})
               .map(lambda v: f"{v:+.3f}" if isinstance(v, float) else v).to_markdown(index=False), ""]

        # 6 ---------------------------------------------------------------- significance tables
        md += ["## 6. Significance (15 fold-level blocks; reduced † rows excluded)\n",
               "Friedman test across all 15-fold prisma+s2 configurations:\n", fr1.to_markdown(index=False),
               f"\n### 6a. Each configuration vs the best fair model ({best_fair})\n",
               "Δ = mean nMSE difference (> 0 = worse than the reference); better/15 = folds where the configuration beats the reference; "
               "p_W = Wilcoxon signed-rank, p_NB = Nadeau–Bengio corrected resampled t-test, both Holm-adjusted within target.\n",
               sig_md(st1), ""]
        if st2 is not None:
            md += [f"### 6b. Each configuration vs hypespectral_infold ({infold})\n", sig_md(st2), ""]
        else:
            md += [f"### 6b. vs hypespectral_infold\n\nThe best fair model *is* hypespectral_infold, so 6a already is this test set.\n"]

        # runtimes ----------------------------------------------------------
        rt = []
        for rd in map(Path, a.runs):
            s = json.loads((rd / "status.json").read_text())
            rt.append({"Run": f"[{rd.name}](../{rd.name}/)", "Status": s["status"], "Started": s["started"],
                       "Ended": s["ended"], "Wall": f"{s['seconds'] / 3600:.2f} h"})
        md += ["## 7. Findings\n", "<!-- FINDINGS -->\n",
               "## 8. What did not run, and FIXES.md\n", "<!-- NOT-RUN -->\n",
               "### Runtimes of the v0.2 runs\n", pd.DataFrame(rt).to_markdown(index=False), "",
               Path(a.fixes).read_text(encoding="utf-8").replace("# FIXES.md", "### FIXES.md", 1)]
        (out / "PHASE0_REPORT_v2.md").write_text("\n".join(md), encoding="utf-8")

        for src, dst in [(Path(a.fixes), "FIXES.md"), (Path(a.repro), Path(a.repro).name),
                         (Path(a.clip_check) / "clip_check.md", "clip_check.md"), (Path(a.clip_check) / "clip_check.csv", "clip_check.csv"),
                         (Path(a.subset) / "subset_analysis.csv", "subset_analysis.csv"),
                         (Path(a.subset) / "subset_analysis.md", "subset_analysis.md"),
                         (Path(a.subset) / "subset_distribution_tests.csv", "subset_distribution_tests.csv")]:
            shutil.copy(src, out / dst)
        if a.scan_test and Path(a.scan_test).exists():
            shutil.copy(a.scan_test, out / "scan_equivalence_test.json")
        run.summary = f"best fair {best_fair} score {fair.Score.iloc[0]:.3f}; infold {in5g.Score:.3f}; HS {hs5g.Score:.3f}"
        run.save_json("metrics.json", {"best_fair": best_fair, "robustness_pick": pick, "leaderboard": lb.to_dict("records")})
        print(f"wrote {out / 'PHASE0_REPORT_v2.md'}")


if __name__ == "__main__":
    main()
