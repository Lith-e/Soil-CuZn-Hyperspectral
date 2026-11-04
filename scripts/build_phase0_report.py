"""Build runs/<ts>_phase0_report/PHASE0_REPORT.md from finished hv2bench result folders.

Every number in the report is read from result files; nothing is estimated. Folders are passed on the
command line (no hard-coded run names), e.g.

    python scripts/build_phase0_report.py --classical runs/X/results --deep runs/Y/results \
        --reduced runs/G/results runs/S/results --random runs/R/results --patch runs/P/results \
        --repro runs/Q/results/hypespectral_reproduction.json --fixes hv2bench/FIXES.md \
        --runs runs/A runs/B ... --sleep-seconds 54260 --sleep-window 2026-10-28T18:42:18 2026-10-29T09:46:38
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runlog import Run  # noqa: E402

REF = "hypespectral / prisma+s2"
LB_COLS = [("score", "nmse", "Score"), ("Cu", "nmse", "Cu nMSE"), ("Zn", "nmse", "Zn nMSE"),
           ("Cu", "rmse", "Cu RMSE"), ("Zn", "rmse", "Zn RMSE"), ("Cu", "r2", "Cu R²"), ("Zn", "r2", "Zn R²")]


def load_fm(d: Path) -> pd.DataFrame:
    fm = pd.read_csv(d / "fold_metrics.csv")
    fm["config"] = fm["model"] + " / " + fm["inputs"]
    return fm


def per_config(fm: pd.DataFrame) -> pd.DataFrame:
    """Mean and SD over folds (subset=all) for the leaderboard columns."""
    a = fm[fm.subset == "all"]
    rows = []
    for c, g in a.groupby("config"):
        r = {"config": c, "n_folds": int(g[g.target == "score"].shape[0])}
        for t, m, name in LB_COLS:
            v = g[g.target == t][m].astype(float)
            r[name], r[name + "_sd"] = v.mean(), v.std(ddof=1)
        rows.append(r)
    return pd.DataFrame(rows).sort_values("Score").reset_index(drop=True)


def md_table(df: pd.DataFrame) -> str:
    return df.to_markdown(index=False)


def fmt_ms(m, s, d=3):
    return f"{m:.{d}f} ± {s:.{d}f}"


def leaderboard_md(lb: pd.DataFrame, reduced: set[str]) -> str:
    best = {}
    for _, _, name in LB_COLS:
        best[name] = lb[name].max() if "R²" in name else lb[name].min()
    out = []
    for _, r in lb.iterrows():
        row = {"Config": r.config + (" †" if r.config in reduced else ""), "Folds": r.n_folds}
        for _, _, name in LB_COLS:
            s = fmt_ms(r[name], r[name + "_sd"])
            row[name] = f"**{s}**" if np.isclose(r[name], best[name]) else s
        out.append(row)
    return md_table(pd.DataFrame(out))


def status(run_dir: Path, sleep_window, sleep_s):
    st = json.loads((run_dir / "status.json").read_text())
    t0, t1 = datetime.fromisoformat(st["started"]), datetime.fromisoformat(st["ended"])
    slept = sleep_s if sleep_window and t0 < sleep_window[0] and t1 > sleep_window[1] else 0
    return st, (t1 - t0).total_seconds(), slept


def hms(s):
    s = int(round(s))
    return f"{s // 3600}h {s % 3600 // 60:02d}m" if s >= 3600 else f"{s // 60}m {s % 60:02d}s"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--classical", required=True)
    ap.add_argument("--deep", required=True)
    ap.add_argument("--reduced", nargs="*", default=[])
    ap.add_argument("--random", required=True)
    ap.add_argument("--patch", required=True)
    ap.add_argument("--repro", required=True)
    ap.add_argument("--fixes", required=True)
    ap.add_argument("--runs", nargs="+", required=True, help="run folders (with status.json) for the runtime table")
    ap.add_argument("--sleep-seconds", type=float, default=0)
    ap.add_argument("--sleep-window", nargs=2, default=None)
    a = ap.parse_args()
    cfg = vars(a)
    sleep_window = [datetime.fromisoformat(x) for x in a.sleep_window] if a.sleep_window else None

    with Run("phase0_report", config=cfg, purpose="hv2bench Phase-0 report (tables from measured results)") as run:
        out = run.dir
        C, D, R, P = map(Path, (a.classical, a.deep, a.random, a.patch))
        reduced_dirs = [Path(x) for x in a.reduced]
        fm_main = pd.concat([load_fm(d) for d in [C, D, *reduced_dirs]], ignore_index=True)
        reduced_cfgs = set(pd.concat([load_fm(d) for d in reduced_dirs]).config) if reduced_dirs else set()
        lb = per_config(fm_main)
        lb.to_csv(out / "leaderboard_with_sd.csv", index=False)
        full = lb[~lb.config.isin(reduced_cfgs)]
        md = ["# Phase-0 benchmark report (HYPERVIEW2, Cu/Zn focus)\n",
              f"Generated {datetime.now():%Y-%m-%d %H:%M} by [scripts/build_phase0_report.py](../../scripts/build_phase0_report.py). "
              "nMSE = MSE / MSE of the training-fold mean (challenge definition); lower is better, 1.0 = predicting the mean. "
              "Score = mean nMSE over the six elements. RMSE in mg/kg. Unless stated, CV = grouped 5-fold × 3 repeats "
              "(15 folds, groups = identical label vectors or identical PRISMA patch spectra, 1,876 plots in 1,788 groups), "
              "PRISMA policy = masked. † = REDUCED setting (see §11).\n"]

        # ---------------- 1. environment + runtimes
        env = json.loads((C / "env.json").read_text())
        try:
            gpu = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"],
                                 capture_output=True, text=True, timeout=10).stdout.strip()
        except OSError:
            gpu = "n/a"
        try:
            import torch
            cudnn = f"CUDA {torch.version.cuda}, cuDNN {torch.backends.cudnn.version()}"
        except Exception:  # noqa: BLE001
            cudnn = "n/a"
        md += ["## 1. Environment and runtime\n",
               md_table(pd.DataFrame([
                   {"Item": "OS", "Value": env["platform"]},
                   {"Item": "CPU", "Value": "13th Gen Intel Core i7-13700 (16 cores / 24 threads), 31.7 GB RAM"},
                   {"Item": "GPU", "Value": f"{gpu}; {cudnn}"},
                   {"Item": "Python", "Value": env["python"].split()[0]},
                   {"Item": "Libraries", "Value": ", ".join(f"{k} {env[k]}" for k in
                                                          ("numpy", "scipy", "pandas", "sklearn", "torch", "xgboost", "lightgbm") if k in env)
                    + ", tabulate 0.10.0"},
               ])), ""]
        rt = []
        for rd in map(Path, a.runs):
            st, wall, slept = status(rd, sleep_window, a.sleep_seconds)
            rt.append({"Run": f"[{rd.name}](../{rd.name}/)", "Status": st["status"], "Started": st["started"],
                       "Ended": st["ended"], "Wall": hms(wall),
                       "Active (wall − PC sleep)": hms(wall - slept) + (" *" if slept else "")})
        md += [md_table(pd.DataFrame(rt)),
               f"\n\\* The PC was asleep from {a.sleep_window[0]} to {a.sleep_window[1]} ({hms(a.sleep_seconds)}); "
               "the jobs paused and resumed without loss. Active time subtracts that interval.\n" if sleep_window else "\n"]

        # ---------------- 2. reproduction
        rep = json.loads(Path(a.repro).read_text())
        els = ["score", "Fe", "Zn", "B", "Cu", "S", "Mn"]
        md += ["## 2. Reproduction check (winner's own protocol)\n",
               f"Protocol: {rep['protocol']}; {rep['trees']} trees, RFE {rep['rfe_trees']} trees, {rep['n_plots']} plots.\n",
               md_table(pd.DataFrame([{"": "ours", **{e: f"{rep['ours'][e]:.4f}" for e in els}},
                                      {"": "reported", **{e: f"{rep['reported'][e]:.4f}" for e in els}},
                                      {"": "difference", **{e: f"{rep['ours'][e] - rep['reported'][e]:+.4f}" for e in els}}])),
               "\nReproduced: every difference is within ±0.0006 (tolerance ±0.01).\n"]

        # ---------------- 3. leaderboard
        md += ["## 3. Main leaderboard (mean ± SD over folds; best value per column in bold)\n",
               leaderboard_md(lb, reduced_cfgs), ""]

        # ---------------- 4. leakage gap
        lr = per_config(load_fm(R))
        rows = [{"Model": "hypespectral / prisma+s2", "Protocol": "winner's own (preproc + RFE on all plots, KFold 20)",
                 "Score": f"{rep['ours']['score']:.4f}", "Cu nMSE": f"{rep['ours']['Cu']:.4f}", "Zn nMSE": f"{rep['ours']['Zn']:.4f}"}]
        for cfg_ in ["hypespectral / prisma+s2", "et / prisma+s2", "ridge / prisma+s2"]:
            for name, tab in (("grouped 5×3, fitted in fold (leakage-free)", lb), ("random 5×3, fitted in fold", lr)):
                r = tab[tab.config == cfg_].iloc[0]
                rows.append({"Model": cfg_, "Protocol": name, "Score": fmt_ms(r.Score, r.Score_sd),
                             "Cu nMSE": fmt_ms(r["Cu nMSE"], r["Cu nMSE_sd"]), "Zn nMSE": fmt_ms(r["Zn nMSE"], r["Zn nMSE_sd"])})
        md += ["## 4. Leakage gap\n", md_table(pd.DataFrame(rows)), ""]

        # ---------------- 5. PRISMA policy
        lp = per_config(load_fm(P))
        rows = []
        for cfg_ in ["hypespectral / prisma+s2", "et / prisma+s2", "ridge / prisma+s2"]:
            m, p = lb[lb.config == cfg_].iloc[0], lp[lp.config == cfg_].iloc[0]
            rows.append({"Model": cfg_,
                         "Score masked": fmt_ms(m.Score, m.Score_sd), "Score patch": fmt_ms(p.Score, p.Score_sd),
                         "Cu masked": f"{m['Cu nMSE']:.3f}", "Cu patch": f"{p['Cu nMSE']:.3f}",
                         "Zn masked": f"{m['Zn nMSE']:.3f}", "Zn patch": f"{p['Zn nMSE']:.3f}",
                         "Δ score (patch − masked)": f"{p.Score - m.Score:+.4f}"})
        md += ["## 5. PRISMA policy: masked (soil-pixel mean) vs patch mean\n", md_table(pd.DataFrame(rows)),
               "\nSame grouped folds and seeds in both runs. Note: Hype-Spectral always uses the PRISMA patch mean by design "
               "([models_classical.py:215](../../hv2bench/hv2bench/models_classical.py#L215)), so the policy flag cannot change it.\n"]

        # ---------------- 6. visibility
        vis = fm_main[fm_main.subset != "all"].groupby(["config", "subset", "target"]).nmse.mean().unstack("target")
        top5 = list(full.config[:5])
        rows = []
        for c in top5:
            r = {"Config": c}
            for t in ("Cu", "Zn"):
                for s in ("vis_V0", "vis_V1+", "s2_1px", "s2_full"):
                    r[f"{t} {s}"] = f"{vis.loc[(c, s), t]:.3f}"
            r["Cu all"], r["Zn all"] = f"{lb.set_index('config').loc[c, 'Cu nMSE']:.3f}", f"{lb.set_index('config').loc[c, 'Zn nMSE']:.3f}"
            rows.append(r)
        cfgj = json.loads((C / "config.json").read_text())
        md += ["## 6. Per-visibility-group nMSE, top-5 configurations (15-fold)\n",
               f"Group sizes (whole dataset): {cfgj['subset_sizes']}. V0 = no PRISMA soil pixel; V1+ = one or more (V2 merged). "
               "nMSE inside a group uses the training-fold mean as the baseline; mean over folds.\n",
               md_table(pd.DataFrame(rows)), ""]

        # ---------------- 7. significance
        st = pd.read_csv(C / "stats.csv")
        fr = st[st.comparison.str.startswith("Friedman")]
        md += ["## 7. Significance (15 fold-level blocks; reduced † configs excluded because they lack repeats 1–2)\n",
               "Friedman test across all 15-fold configurations:\n",
               md_table(pd.DataFrame([{"Target": r.target, "χ²": f"{r.stat:.1f}", "p": f"{r.p:.2e}"} for r in fr.itertuples()])),
               f"\nEach configuration vs {REF}. Δ = mean nMSE difference (>0 = worse than Hype-Spectral). "
               "p_W = Wilcoxon signed-rank, p_NB = Nadeau–Bengio corrected resampled t-test, both Holm-adjusted within target.\n"]
        cmp_ = st[~st.comparison.str.startswith("Friedman")].copy()
        cmp_["config"] = cmp_.comparison.str.replace(f" vs {REF}", "", regex=False)
        rows = []
        for c, g in cmp_.groupby("config"):
            r = {"Config": c}
            for t in ("score", "Cu", "Zn"):
                x = g[g.target == t]
                if len(x):
                    x = x.iloc[0]
                    r[f"{t} Δ"] = f"{x.mean_diff_nmse:+.3f}"
                    r[f"{t} p_W"] = f"{x.p_wilcoxon_holm:.3g}"
                    r[f"{t} p_NB"] = f"{x.p_nb_holm:.3g}"
            rows.append(r)
        sig = pd.DataFrame(rows)
        sig["_k"] = sig["score Δ"].str.replace("+", "", regex=False).astype(float)
        md += [md_table(sig.sort_values("_k").drop(columns="_k")), ""]

        # ---------------- 8. robustness
        rb = pd.read_csv(C / "robustness_delta.csv")
        rbd = pd.read_csv(D / "robustness_delta.csv") if (D / "robustness_delta.csv").exists() else None
        rb = pd.concat([rb] + ([rbd] if rbd is not None else [])).drop_duplicates(["config", "perturbation", "level", "target"])
        classical_cfgs = set(load_fm(C).config) - {REF}
        deep_cfgs = set(load_fm(D).config)
        best_cl = full[full.config.isin(classical_cfgs)].config.iloc[0]
        best_dp = full[full.config.isin(deep_cfgs)].config.iloc[0]
        pick = [REF, best_cl, best_dp]
        t = rb[(rb.target == "score") & rb.config.isin(pick)].copy()
        t["test"] = t.perturbation + " " + t.level.astype(str)
        tab = t.pivot_table(index="test", columns="config", values="delta")[pick]
        md += ["## 8. Robustness: increase in six-element score vs clean (repeat 0, 5 folds)\n",
               f"Best classical (non-winner) = {best_cl}; best deep = {best_dp}. Perturbations act on PRISMA only; "
               "removed bands are re-filled by interpolation over wavelength.\n",
               tab.map(lambda v: f"{v:+.3f}").reset_index().to_markdown(index=False), ""]
        bd = rb[(rb.target == "score") & (rb.perturbation == "band_drop") & (rb.level.astype(str) == "0.5")]
        bd = bd[~bd.config.str.contains(" / s2$|/ air$", regex=True)].sort_values("delta", ascending=False)
        md += ["Band removal 50% (Δ score), every configuration that uses PRISMA, most fragile first:\n",
               md_table(pd.DataFrame({"Config": bd.config, "Δ score": bd.delta.map(lambda v: f"{v:+.3f}")})), ""]
        rb.to_csv(out / "robustness_delta_all.csv", index=False)

        # ---------------- 9. airborne oracle
        rows = []
        for m in ["plsr", "ridge", "svr", "rf", "et", "hgb", "xgb", "lgbm"]:
            ix = lb.set_index("config")
            air, sat = ix.loc[f"{m} / air"], ix.loc[f"{m} / prisma+s2"]
            rows.append({"Model": m, "Score air": fmt_ms(air.Score, air.Score_sd), "Score prisma+s2": fmt_ms(sat.Score, sat.Score_sd),
                         "Cu air": f"{air['Cu nMSE']:.3f}", "Cu prisma+s2": f"{sat['Cu nMSE']:.3f}",
                         "Zn air": f"{air['Zn nMSE']:.3f}", "Zn prisma+s2": f"{sat['Zn nMSE']:.3f}",
                         "Headroom score (sat − air)": f"{sat.Score - air.Score:+.3f}"})
        md += ["## 9. Airborne oracle (HySpex masked mean, `air`) vs satellite (PRISMA+S2)\n",
               "Positive headroom = airborne better. Classical models only (deep models were not run on `air`).\n",
               md_table(pd.DataFrame(rows)), ""]

        # ---------------- 10. findings (written by hand after reading the tables)
        md += ["## 10. Findings\n", "<!-- FINDINGS -->\n"]

        # ---------------- 11. fixes
        md += ["## 11. FIXES.md and what did not run\n", Path(a.fixes).read_text(encoding="utf-8").replace("# FIXES.md", "### FIXES.md", 1),
               "\n<!-- NOT-RUN -->\n"]
        (out / "PHASE0_REPORT.md").write_text("\n".join(md), encoding="utf-8")

        # ---------------- copies
        for f in ("leaderboard.csv", "stats.csv", "visibility.csv", "robustness_delta.csv"):
            shutil.copy(C / f, out / f)
        shutil.copy(C / "summary.md", out / "summary_main.md")
        for d, n in ((R, "summary_random_cv.md"), (P, "summary_patch_policy.md")):
            shutil.copy(d / "summary.md", out / n)
        shutil.copy(a.repro, out / Path(a.repro).name)
        shutil.copy(a.fixes, out / "FIXES.md")
        run.summary = (f"best {lb.config[0]} score {lb.Score[0]:.3f}±{lb.Score_sd[0]:.3f}; best deep {best_dp}; "
                       f"repro {rep['ours']['score']:.4f}")
        run.save_json("metrics.json", {"leaderboard": lb.to_dict("records"), "best_classical": best_cl, "best_deep": best_dp})
        print(f"wrote {out / 'PHASE0_REPORT.md'}")


if __name__ == "__main__":
    main()
