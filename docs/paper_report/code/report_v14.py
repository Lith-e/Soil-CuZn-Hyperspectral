"""v0.14 paper report: read-only inventory and number verification (no refit, no prediction, no new analysis).

Stages
  inventory : index of run folders, figure files and key tables (CSV) from runs/, results/, reports/, docs/.
  verify    : every headline number of the report request (24 Nov 2026) looked up in the saved outputs;
              value as stored, file, row/column, run folder, MATCH / MISMATCH. Counts over saved rows are
              labelled DERIVED (the count itself is not stored); nothing is estimated.
Outputs go to --out (the v0.14 report run folder). Sources are only read.

Readings fixed before running:
  * "Lobell-derived" = the path is in the excluded list of the 23 Nov cloud-safe archive
    (D:/Backup_Path/offsite/hv2bench_20261123b_cloud_safe.tar.gz.excluded.txt, over-inclusive rule of
    scripts/backup_archive_v13.py), or, for files written after that archive, the file/folder belongs to a stage
    that reads Lobell copies (refcheck_v13). Unknown -> "unknown".
  * "superseded" = the run's RUNS.md row says SUPERSEDED, or the folder is a smoke / permuted-label check, or a
    later timestamp folder of the same stage exists in v0.11/v0.12 (paper_assets.md §13 / HANDOFF item 19 name
    the current ones explicitly; those are used).
  * Rounding for MATCH: the stored value rounded to the number of decimals of the expected value equals it.
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[5]
EXCLUDED = Path("D:/Backup_Path/offsite/hv2bench_20261123b_cloud_safe.tar.gz.excluded.txt")
A8_UNCOMMITTED = ("results/v0.13/condcov_detail", "results/v0.13/feasibility", "results/v0.13/drift_smoke")

CURRENT = {  # current folder per paper stage (docs/paper_assets.md §13.2; docs/HANDOFF.md items 17, 19)
    "results/v0.11/paper/mf1": "20261119_231410", "results/v0.11/paper/mf2": "20261119_231307",
    "results/v0.11/paper/mf3": "20261119_231413", "results/v0.11/paper/mf4": "20261119_230304",
    "results/v0.11/paper/mf5": "20261119_231342", "results/v0.11/paper/mt3": "20261119_231259",
    "results/v0.12/shift": "20261121_141427", "results/v0.12/tradeoff": "20261121_141453",
    "results/v0.8/a3/analysis/budget": "20261113_094430",
}


def rel(p):
    return Path(p).resolve().relative_to(ROOT).as_posix()


def runs_table():
    rows_md = {}
    for line in (ROOT / "runs/RUNS.md").read_text(encoding="utf-8").splitlines():
        m = re.search(r"\[(\d{8}_\d{6}_[^\]]+)\]", line)
        if m:
            rows_md[m.group(1)] = line
    out = []
    for d in sorted((ROOT / "runs").iterdir()):
        if not d.is_dir():
            continue
        cfg = json.loads((d / "config.json").read_text(encoding="utf-8")) if (d / "config.json").exists() else {}
        st = json.loads((d / "status.json").read_text(encoding="utf-8")) if (d / "status.json").exists() else {}
        res = cfg.get("results_dir", "")
        res_rel = ""
        if res:
            try:
                res_rel = rel(res)
            except ValueError:
                res_rel = res
        commit = ""
        if res and Path(res).exists():  # meta.json of the newest output folder written by this run
            metas = sorted(Path(res).rglob("meta.json"), key=lambda p: p.stat().st_mtime)
            started = st.get("started", "")
            for mp in metas:
                try:
                    mj = json.loads(mp.read_text(encoding="utf-8"))
                except Exception:
                    continue
                if mj.get("git_hash") and mp.parent.name >= d.name[:15]:
                    commit = mj["git_hash"][:7] + " (meta.json)"
                    break
        if not commit and st.get("started"):
            h = subprocess.run(["git", "log", "-1", "--format=%h", f"--before={st['started']}"], cwd=ROOT,
                               capture_output=True, text=True).stdout.strip()
            commit = f"{h} (inferred: last commit before start)" if h else "[UNTRACED]"
        md = rows_md.get(d.name, "")
        outs = []  # v2: output folders passed as --out (A7, v0.11+ scripts write outside runs/<x>/results)
        rc = cfg.get("resolved_command", []) or []
        for i, c in enumerate(rc[:-1]):
            if c == "--out":
                try:
                    outs.append(rel(ROOT / rc[i + 1]) if not Path(rc[i + 1]).is_absolute() else rel(rc[i + 1]))
                except ValueError:
                    pass
        ver = re.match(r"\d{8}_\d{6}_(v\d+\w*?|phase0|hv2v?\d?)", d.name)
        out.append(dict(run=d.name, date=d.name[:8], version=(ver.group(1) if ver else d.name[16:].split("_")[0]),
                        status=st.get("status", "?"), purpose=cfg.get("purpose", ""), results_dir=res_rel,
                        commit=commit, superseded="SUPERSEDED" in md, in_runs_md=bool(md), out_dirs=";".join(outs)))
    return pd.DataFrame(out)


def lobell_map():
    m = {}
    if EXCLUDED.exists():
        for line in EXCLUDED.read_text(encoding="utf-8").splitlines()[1:]:
            if "\t" in line:
                p, r = line.split("\t", 1)
                m[p] = r
    return m


def figure_index(runs):
    lob = lobell_map()
    res_to_run = {}
    for r in runs.itertuples():
        for rd in {r.results_dir, *r.out_dirs.split(";")} - {""}:
            res_to_run.setdefault(rd, []).append(r.run)
    sup = set(runs.loc[runs.superseded, "run"])
    rows = []
    for base in ("results", "runs", "reports", "docs"):
        for p in sorted((ROOT / base).rglob("*")):
            if p.suffix.lower() not in (".png", ".pdf", ".svg") or "v0.14" in p.parts:
                continue
            rp = rel(p)
            # run folder: runs/<x>/... directly, else the run whose results_dir is the longest prefix
            run = ""
            if rp.startswith("runs/"):
                run = rp.split("/")[1]
            else:
                best = ""
                for rd in res_to_run:
                    if rp.startswith(rd + "/") and len(rd) > len(best):
                        best = rd
                if best:
                    cands = res_to_run[best]
                    ts = re.search(r"/(\d{8}_\d{6})/", rp)
                    run = cands[0] if len(cands) == 1 else next(
                        (c for c in cands if ts and abs(int(c[9:15]) - int(ts.group(1)[9:])) <= 5), " | ".join(cands))
            meta = p.parent / "meta.json"
            data, shows = "", ""
            if meta.exists():
                try:
                    mj = json.loads(meta.read_text(encoding="utf-8"))
                    data = "; ".join(mj.get("sources", []))
                    shows = mj.get("summary", "")
                except Exception:
                    pass
            local = sorted(x.name for x in p.parent.glob("*.csv"))
            if local:
                data = (data + "; " if data else "") + "folder CSVs: " + ", ".join(local[:6])
            if not shows and run:
                pr = runs.loc[runs.run == run.split(" | ")[0], "purpose"]
                shows = pr.iloc[0] if len(pr) else ""
            stage = str(p.parent.parent.relative_to(ROOT).as_posix())
            if any(s in rp for s in ("smoke", "permuted")):
                state = "not a result (permuted-label code check)"
            elif any(rp.startswith(a) for a in A8_UNCOMMITTED):
                state = "EXCLUDED (uncommitted A8-prep code; not a source)"
            elif run and any(x in sup for x in run.split(" | ")):
                state = "superseded"
            elif stage in CURRENT:
                state = "current" if p.parent.name == CURRENT[stage] else "superseded"
            else:
                state = "current (no later version found)"
            # v2: the archive list holds tables/predictions only (no images), so a figure is judged by its data:
            # Lobell-derived if a CSV/npz/parquet beside it is on the excluded list, or a meta.json source / the path
            # names a Lobell-copy stage (over-inclusive, like backup_archive_v13.py).
            sib = [rel(x) for x in p.parent.iterdir() if x.suffix in (".csv", ".npz", ".parquet", ".md")]
            hit_sib = [x for x in sib if x in lob]
            keys = ("lob", "v0.10/a7", "refcheck", "v0.13/flags", "v0.12/shift", "v0.12/tradeoff", "v0.12/condcov",
                    "/mf2/", "/mf3/", "/mf4/", "/mf5/", "/a7/", "a4/analysis/shapley", "elob", "lobboot")
            hit_key = [k for k in keys if k in rp or k in data]
            if hit_sib:
                lb = "yes (data file beside it on the archive's Lobell list: " + Path(hit_sib[0]).name + ")"
            elif hit_key:
                lb = "yes (uses Lobell copies or A7 intervals calibrated on them: " + hit_key[0] + ")"
            else:
                lb = "no (no Lobell-derived input found)"
            raw = ("no raw Lobell spectrum; panel (a) shows a HYPERVIEW2 plot x Lobell transfer factors (derived) [CHECK permission]"
                   if "/mf2/" in rp else "no")
            rows.append(dict(path=rp, run=run or "[UNTRACED]", shows=shows[:200], data=data[:300], state=state,
                             lobell_derived=lb, raw_lobell_spectra_shown=raw))
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------------------------- verify
CHECKS = []


def chk(cid, what, expected, stored, file, where, run, kind="value"):
    """kind: value (MATCH when rounded equal), range (expected is (lo, hi) of rounded stored range),
    text (string compare), info (stored only), derived (count over saved rows)."""
    if kind == "info":
        status = "STORED (no expected value given)"
    elif isinstance(expected, str) or isinstance(stored, str):
        status = "MATCH" if str(expected) == str(stored) else "MISMATCH"
    else:
        dec = len(str(expected).split(".")[1]) if "." in str(expected) else 0
        status = "MATCH" if round(float(stored), dec) == round(float(expected), dec) else "MISMATCH"
    if kind == "derived":
        status += " (DERIVED count of saved rows)"
    CHECKS.append(dict(id=cid, quantity=what, expected=expected, stored=stored, file=file, where=where, run=run,
                       status=status))


def verify():
    R = ROOT / "results"
    # 1. accuracy
    f = "results/v0.12/metrics/20261121_141336/metrics_summary.csv"
    m = pd.read_csv(ROOT / f)
    exp_r2 = {("Cu", "all"): 0.466, ("Cu", "s2_full"): 0.505, ("Cu", "s2_1px"): 0.235,
              ("Zn", "all"): 0.629, ("Zn", "s2_full"): 0.608, ("Zn", "s2_1px"): 0.545}
    b = m[m.row.str.startswith("Model B")]
    for (el, sub), e in exp_r2.items():
        r = b[(b.element == el) & (b.subset == sub)].iloc[0]
        chk(f"1.R2.{el}.{sub}", f"Model B R2 {el} {sub}", e, round(r.R2_mean, 6), f,
            f"row Model B/{el}/{sub}, col R2_mean", "20261121_141335_v12_metrics")
        for col in ("RMSE_mgkg_mean", "RPIQ_mean", "nMSE_mean"):
            chk(f"1.{col.split('_')[0]}.{el}.{sub}", f"Model B {col} {el} {sub} (pooled per repeat)", "",
                round(r[col], 4), f, f"row Model B/{el}/{sub}, col {col}", "20261121_141335_v12_metrics", "info")
        chk(f"1.n.{el}.{sub}", f"n plots {el} {sub}", {"all": 1876, "s2_full": 1502, "s2_1px": 374}[sub], int(r.n),
            f, "col n", "20261121_141335_v12_metrics")
    f = "results/v0.11/paper/mt1/20261119_230050/table_mt1.csv"
    t = pd.read_csv(ROOT / f)
    chk("1.nMSE.B.Cu", "M-T1 Model B Cu nMSE (15-fold mean)", 0.534, round(t.iloc[0]._cu, 6), f, "row 1, col _cu",
        "20261119_230041_v11_paper_mt1")
    chk("1.nMSE.B.Zn", "M-T1 Model B Zn nMSE (15-fold mean)", 0.372, round(t.iloc[0]._zn, 6), f, "row 1, col _zn",
        "20261119_230041_v11_paper_mt1")
    chk("1.nMSE.v02.Cu", "M-T1 best config (v0.2) Cu nMSE", 0.536, round(t.iloc[1]._cu, 6), f, "row 2, col _cu",
        "20261119_230041_v11_paper_mt1")
    f = "results/v0.4/conformal/accuracy.csv"
    a = pd.read_csv(ROOT / f)
    v = a[(a.subset == "all") & (a.target == "Cu")].nmse.mean()
    chk("1.nMSE.v041.Cu", "v0.4.1 winner Cu nMSE (mean of 15 saved fold rows; = T7)", 0.538, round(v, 6), f,
        "subset all, target Cu, mean of nmse over 15 rows", "20261105_201707_v04_conformal_winner_assemble")
    # 2. covariate shift
    f = "results/v0.12/shift/20261121_141427/shift_ks.csv"
    k = pd.read_csv(ROOT / f)
    for g, e in (("s2_full", 0.016), ("s2_1px", 0.044)):
        r = k[(k.quantity == "I_S2") & (k.g_s2 == g)].iloc[0]
        chk(f"2.KS.{g}", f"KS D test vs train, I_S2, {g}", e, round(r.D_median, 6), f, f"I_S2/{g}, col D_median",
            "20261121_141426_v12_shift")
    f = "results/v0.12/shift/20261121_141427/shift_outside_real_range.csv"
    o = pd.read_csv(ROOT / f)
    for g, (lo, hi) in (("s2_full", (60, 98)), ("s2_1px", (41, 70))):
        s = o[(o.quantity == "I_S2") & (o.g_s2 == g)].frac_outside_real_1_99 * 100
        chk(f"2.out.{g}.min", f"% wet copies outside real I_S2 1-99%, {g}, min over MARMIT/K-M/Lobell", lo,
            round(s.min(), 2), f, f"I_S2/{g} rows, col frac_outside_real_1_99", "20261121_141426_v12_shift")
        chk(f"2.out.{g}.max", f"% wet copies outside real I_S2 1-99%, {g}, max", hi, round(s.max(), 2), f,
            f"I_S2/{g} rows", "20261121_141426_v12_shift")
    s = o[o.quantity == "predicted_mgkg"].frac_outside_real_1_99 * 100
    chk("2.pred.max", "max % of wet-copy predictions outside real 1-99% (<= 0.8)", 0.8, round(s.max(), 2), f,
        "predicted_mgkg rows, max of frac_outside_real_1_99", "20261121_141426_v12_shift")
    # 3. refcheck
    f = "results/v0.13/refcheck/20261123_105009/reference_by_level.csv"
    rc = pd.read_csv(ROOT / f)
    run = "20261123_105007_v13_refcheck"
    chk("3.rows", "reference rows", 108, len(rc), f, "all rows", run)
    below = rc[rc.ci_entirely_below_090]
    chk("3.below", "rows with CP CI fully below 0.90", 35, len(below), f, "col ci_entirely_below_090", run)
    chk("3.below.fullmask", "of these, rows in full-mask", 35, int((below.g_s2 == "s2_full").sum()), f, "g_s2", run)
    one = rc[rc.g_s2 == "s2_1px"].coverage
    chk("3.onepx.min", "one-pixel coverage min", 0.939, round(one.min(), 6), f, "s2_1px rows, col coverage", run)
    chk("3.onepx.max", "one-pixel coverage max", 0.989, round(one.max(), 6), f, "s2_1px rows", run)
    zf = rc[(rc.g_s2 == "s2_full") & (rc.element == "Zn")]
    r = zf.loc[zf.coverage.idxmin()]
    chk("3.zn.min", "full-mask Zn minimum coverage", 0.792, round(r.coverage, 6), f, f"row {r.copy_type}/{r.level}", run)
    chk("3.zn.min.level", "level of that minimum", "s3v16", r.level, f, "col level", run)
    chk("3.zn.s3v9", "full-mask Zn coverage at s3v9 (tie check at 3 dp)", "", round(
        zf[zf.level == "s3v9"].coverage.iloc[0], 6), f, "row lobell/s3v9", run, "info")
    # width ratio per series: level with smallest vs largest inside-fraction
    ratios = []
    for (g, el, ct), d in rc.groupby(["g_s2", "element", "copy_type"]):
        groups = [d] if ct != "lobell" else [x for _, x in d.groupby(d.level.str[:2])]
        for x in groups:
            lo_in = x.loc[x.frac_inside_real_1_99.idxmin()]
            hi_in = x.loc[x.frac_inside_real_1_99.idxmax()]
            ratios.append(dict(g=g, el=el, series=ct if ct != "lobell" else x.level.iloc[0][:2],
                               ratio=lo_in.median_width_mgkg / hi_in.median_width_mgkg))
    rt = pd.DataFrame(ratios)
    chk("3.series", "number of series", 24, len(rt), f, "groupby", run, "derived")
    gt1 = rt[rt.ratio > 1]
    chk("3.ratio.n", "series with width ratio > 1", 23, len(gt1), f, "median_width_mgkg, frac_inside_real_1_99",
        run, "derived")
    chk("3.ratio.min", "ratio min over those", 1.01, round(gt1.ratio.min(), 4), f, "derived", run, "derived")
    chk("3.ratio.max", "ratio max over those", 1.43, round(gt1.ratio.max(), 4), f, "derived", run, "derived")
    ex = rt[rt.ratio <= 1].iloc[0]
    chk("3.ratio.exc", "exception series", "s2_full/Cu/s2", f"{ex.g}/{ex.el}/{ex.series}", f, "derived", run, "derived")
    chk("3.ratio.exc.val", "exception ratio", 0.97, round(ex.ratio, 4), f, "derived", run, "derived")
    # 4. M-F5 quintile
    f = "results/v0.10/a7/analysis/rule/20261119_103025/secondary_is2_quintiles.csv"
    q = pd.read_csv(ROOT / f)
    r = q[(q.element == "Zn") & (q.g_s2 == "s2_full") & (q.quintile == 5)].iloc[0]
    run = "20261119_103021_v10_a7_rule"
    chk("4.q5", "Zn full-mask highest I_S2 quintile coverage", 0.848, round(r.coverage, 6), f, "Zn/s2_full/q5", run)
    chk("4.q5.lo", "CI low", 0.803, round(r.ci_lo, 6), f, "col ci_lo", run)
    chk("4.q5.hi", "CI high", 0.887, round(r.ci_hi, 6), f, "col ci_hi", run)
    # 5. A7a/A7b vs reference (trade-off effect sizes) and registered verdicts
    f = "results/v0.12/tradeoff/20261121_141453/tradeoff_effect_sizes.csv"
    te = pd.read_csv(ROOT / f)
    for r in te.itertuples():
        chk(f"5.{r.method}.{r.element}.{r.g_s2}.{r.set}",
            f"{r.method} vs ref {r.element} {r.g_s2} {r.set}: cov diff / width ratio / IS ratio", "",
            f"{r.coverage_diff:+.3f} [{r.coverage_diff_lo:+.3f},{r.coverage_diff_hi:+.3f}] / {r.width_ratio:.3f} "
            f"[{r.width_ratio_lo:.3f},{r.width_ratio_hi:.3f}] / {r.interval_score_ratio:.3f} "
            f"[{r.interval_score_ratio_lo:.3f},{r.interval_score_ratio_hi:.3f}]", f, "row", "20261121_141451_v12_tradeoff",
            "info")
    f = "results/v0.10/a7/analysis/rule/20261119_103025/pass_map.csv"
    pm = pd.read_csv(ROOT / f)
    for meth in ("A7a", "A7b"):
        n_pass = int(pm[pm.method == meth].cell_pass.sum())
        chk(f"5.{meth}.cells", f"{meth} cells passing A7.6 (registered: partial = 2 of 4)", 2, n_pass, f,
            "col cell_pass", "20261119_103021_v10_a7_rule")
    w3 = int((pm.worst_fold == 3).sum())
    chk("9.soil3", "worst held-out fold = soil 3 (cells of 8)", 7, w3, f, "col worst_fold", "20261119_103021_v10_a7_rule",
        "derived")
    # 6. v0.13 flags
    fl = "results/v0.13/flags/20261123_101123/"
    run = "20261123_101122_v13_flags"
    p99 = pd.read_csv(ROOT / fl / "p99_thresholds.csv")
    for (qn, el, g), e in {("I_S2", "-", "s2_full"): 0.0858, ("sigma_hat", "Cu", "s2_full"): 0.2278,
                           ("sigma_hat", "Zn", "s2_full"): 0.5040, ("I_S2", "-", "s2_1px"): -0.0891,
                           ("sigma_hat", "Cu", "s2_1px"): 0.2207, ("sigma_hat", "Zn", "s2_1px"): 0.3596}.items():
        r = p99[(p99.quantity == qn) & (p99.element == el) & (p99.g_s2 == g)].iloc[0]
        chk(f"6.P99.{qn}.{el}.{g}", f"P99 {qn} {el} {g}", e, round(r.P99, 6), fl + "p99_thresholds.csv",
            f"{qn}/{el}/{g}, col P99", run)
    ff = pd.read_csv(ROOT / fl / "false_flag_real_plots.csv")
    for s, (lo, hi) in (("train", (2.0, 2.1)), ("test", (1.9, 2.2))):
        x = ff[ff.set == s].flag_rate * 100
        chk(f"6.ff.{s}.min", f"real-plot flag rate {s} min (%)", lo, round(x.min(), 3), fl + "false_flag_real_plots.csv",
            f"set {s}, col flag_rate", run)
        chk(f"6.ff.{s}.max", f"real-plot flag rate {s} max (%)", hi, round(x.max(), 3), fl + "false_flag_real_plots.csv",
            f"set {s}, col flag_rate", run)
    fr = pd.read_csv(ROOT / fl / "flag_rates_by_level.csv")
    rate_col = [c for c in fr.columns if c in ("flag_rate", "rate")][0]
    for ct in sorted(fr.copy_type.unique()) if "copy_type" in fr.columns else []:
        x = fr[fr.copy_type == ct][rate_col] * 100
        chk(f"6.wet.{ct}", f"wet-copy flag rate range {ct} (%)", "", f"{x.min():.1f}-{x.max():.1f}",
            fl + "flag_rates_by_level.csv", f"copy_type {ct}, col {rate_col}", run, "info")
    io = pd.read_csv(ROOT / fl / "coverage_inside_outside.csv")
    io = io[io.method == "ref"]
    ins, outs = io[io.split.str.startswith("inside")], io[io.split.str.startswith("outside")]
    chk("6.in.min", "ref coverage inside real range, min", 0.725, round(ins.coverage.min(), 6), fl + "coverage_inside_outside.csv", "method ref, inside", run)
    chk("6.in.max", "ref coverage inside, max", 0.975, round(ins.coverage.max(), 6), fl + "coverage_inside_outside.csv", "method ref, inside", run)
    chk("6.out.min", "ref coverage outside, min", 0.855, round(outs.coverage.min(), 6), fl + "coverage_inside_outside.csv", "method ref, outside", run)
    chk("6.out.max", "ref coverage outside, max", 0.985, round(outs.coverage.max(), 6), fl + "coverage_inside_outside.csv", "method ref, outside", run)
    key = ["element", "g_s2", "copy_type"]
    mm = ins.set_index(key).coverage.to_frame("inside").join(outs.set_index(key).coverage.rename("outside")).dropna()
    chk("6.out_gt_in", "cells with outside > inside (ref)", 11, int((mm.outside > mm.inside).sum()),
        fl + "coverage_inside_outside.csv", "method ref, paired by element x group x copy type", run, "derived")
    chk("6.cells", "paired cells", 12, len(mm), fl + "coverage_inside_outside.csv", "", run, "derived")
    fu = pd.read_csv(ROOT / fl / "coverage_flagged_unflagged.csv")
    fu = fu[fu.method == "ref"]
    mf = fu[fu.split == "flagged"].set_index(key).coverage.to_frame("fl").join(
        fu[fu.split == "unflagged"].set_index(key).coverage.rename("un")).dropna()
    chk("6.flag_gt_un", "cells with flagged coverage > unflagged (ref)", 10, int((mf.fl > mf.un).sum()),
        fl + "coverage_flagged_unflagged.csv", "method ref, paired", run, "derived")
    chk("6.flag.cells", "paired cells", 12, len(mf), fl + "coverage_flagged_unflagged.csv", "", run, "derived")
    # 7. conditional coverage
    bn = "results/v0.13/bins/20261123_101154/"
    run = "20261123_101152_v13_bins"
    cs = pd.read_csv(ROOT / "results/v0.12/condcov/20261121_140946/condcov_summary.csv")
    chk("7.bins", "conditional-coverage bins", 156, len(cs), "results/v0.12/condcov/20261121_140946/condcov_summary.csv",
        "rows", "20261121_140944_v12_condcov")
    ta = pd.read_csv(ROOT / bn / "table_A_ci_below_090.csv")
    tb = pd.read_csv(ROOT / bn / "table_B_point_below_ci_includes_090.csv")
    chk("7.A", "Table A bins (CI fully below 0.90)", 5, len(ta), bn + "table_A_ci_below_090.csv", "rows", run)
    chk("7.B", "Table B bins", 31, len(tb), bn + "table_B_point_below_ci_includes_090.csv", "rows", run)
    mn = pd.read_csv(ROOT / bn / "minimum_coverage_per_method.csv")
    for r in mn.itertuples():
        chk(f"7.min.{r.method}", f"minimum bin coverage {r.method} ({r.element} {r.S2_group} {r.binning} q{r.quintile})",
            "", f"{r.coverage:.3f} [{r.ci_lo:.3f}, {r.ci_hi:.3f}]", bn + "minimum_coverage_per_method.csv", "row", run, "info")
    txt = (ROOT / bn / "report.md").read_text(encoding="utf-8")
    e1 = re.search(r"upper edge ([\d.]+) mg/kg", txt).group(1)
    e2 = re.search(r"one-pixel plot is ([\d.]+) mg/kg", txt).group(1)
    chk("7.empty.edge", "Zn lowest predicted quintile upper edge", 3.622, float(e1), bn + "report.md", "section Empty bin", run)
    chk("7.empty.min", "lowest one-pixel Zn prediction", 3.735, float(e2), bn + "report.md", "section Empty bin", run)
    for meth, el, g in (("cvplus", "Cu", "s2_full"), ("ref", "Cu", "s2_full"), ("cvplus", "Zn", "s2_full"),
                        ("ref", "Zn", "s2_full"), ("cvplus", "Cu", "s2_1px"), ("ref", "Cu", "s2_1px")):
        r = cs[(cs.by == "sigma") & (cs.method == meth) & (cs.element == el) & (cs.g_s2 == g) & (cs.quintile == 5)] \
            if "sigma" in set(cs.by) else cs[(cs.by.str.startswith("sigma")) & (cs.method == meth) & (cs.element == el)
                                              & (cs.g_s2 == g) & (cs.quintile == 5)]
        r = r.iloc[0]
        chk(f"7.q5sig.{meth}.{el}.{g}", f"highest-sigma-hat quintile coverage {meth} {el} {g}", "",
            f"{r.coverage:.3f} [{r.cp95_lo:.3f}, {r.cp95_hi:.3f}] n={r.n_plots_mean:.0f}",
            "results/v0.12/condcov/20261121_140946/condcov_summary.csv", f"by {r.by}, q5", "20261121_140944_v12_condcov", "info")
    # 8. sampling budget (table.md text; log-space squared error)
    f = "results/v0.8/a3/analysis/budget/20261113_094430/table.md"
    txt = (ROOT / f).read_text(encoding="utf-8")
    for el, e in (("Cu", 37), ("Zn", 44)):
        line = [l for l in txt.splitlines() if l.startswith("| B (main model)") and f"| {el} " in l and "σ̂ (per-tree" in l][0]
        left20 = float(line.split("|")[5].split("±")[0])
        chk(f"8.{el}", f"% of squared (log) error removed by testing top 20% by sigma-hat ({el})", e,
            round((1 - left20) * 100, 2), f, f"row B/{el}/σ̂, col 'error left after testing 20%' = {left20}",
            "20261113_094429_v08_a3_budget")
        lr = [l for l in txt.splitlines() if l.startswith("| B (main model)") and f"| {el} " in l and "random" in l][0]
        chk(f"8.{el}.random", f"% removed by random 20% ({el})", 20, round((1 - float(lr.split("|")[5].split("±")[0])) * 100, 1),
            f, "row random", "20261113_094429_v08_a3_budget")
    # 10. dataset sizes (files)
    hv = ROOT / "data/HYPERVIEW2"
    n_tr = sum(1 for _ in open(hv / "train_gt.csv", encoding="utf-8")) - 1
    chk("10.train", "training plots (train_gt.csv rows)", 1876, n_tr, "data/HYPERVIEW2/train_gt.csv", "rows - header", "-")
    chk("10.test", "test plots (PRISMA files)", 1888, len(list((hv / "test/hsi_satellite").glob("*.npz"))),
        "data/HYPERVIEW2/test/hsi_satellite", "file count", "-")
    chk("10.test.s2", "test plots (S2 files)", 1888, len(list((hv / "test/msi_satellite").glob("*.npz"))),
        "data/HYPERVIEW2/test/msi_satellite", "file count", "-")
    sh = (ROOT / "results/v0.12/shift/20261121_141427/report.md").read_text(encoding="utf-8")
    chk("10.test.groups", "test S2 groups (full-mask / one-pixel)", "1507/381",
        "/".join(re.search(r"'test': \{'s2_full': (\d+), 's2_1px': (\d+)\}", sh).groups()),
        "results/v0.12/shift/20261121_141427/report.md", "line 'Group sizes'", "20261121_141426_v12_shift")
    return pd.DataFrame(CHECKS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["inventory", "verify"], required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--suffix", default="", help="v2: file suffix so an earlier run's files are not overwritten")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if a.stage == "inventory":
        runs = runs_table()
        runs.to_csv(out / f"inventory_runs{a.suffix}.csv", index=False)
        figs = figure_index(runs)
        figs.to_csv(out / f"inventory_figures{a.suffix}.csv", index=False)
        print(f"runs {len(runs)} (superseded {int(runs.superseded.sum())}); figures {len(figs)}; "
              f"states {figs.state.value_counts().to_dict()}")
        (out / f"run_summary_inventory{a.suffix}.txt").write_text(f"inventory: runs {len(runs)}, figures {len(figs)}\n", encoding="utf-8")
    else:
        v = verify()
        v.to_csv(out / "verified_numbers.csv", index=False)
        bad = v[v.status.str.startswith("MISMATCH")]
        print(v.to_string())
        print(f"checks {len(v)}; MATCH {int(v.status.str.startswith('MATCH').sum())}; MISMATCH {len(bad)}")
        (out / "run_summary_verify.txt").write_text(f"verify: {len(v)} checks, {len(bad)} mismatches\n", encoding="utf-8")


if __name__ == "__main__":
    main()
