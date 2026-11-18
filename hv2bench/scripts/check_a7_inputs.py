"""Read-only feasibility check for a possible amendment A7: which saved predictions and models of model B exist.

Inspects only file lists, array key names, shapes and plot IDs (te / cal) of the saved B units; never reads a
prediction value, an interval, a coverage or a width; loads no model and predicts nothing; uses no label.

For every repeat r (0-2) and outer fold f (0-4):
  units/B__r{r}f{f}__{full,inner0..4}.npz     outer model and the 5 inner CV+ models (run_v08_a3.py)
  calib_units/B__r{r}f{f}__inner{k}__calcopies.npz   MARMIT calibration copies, inner model k (analysis_v08_a3.stage_calpred)
  lob_units/B__r{r}f{f}__{full,inner0..4}.npz Lobell-transfer copies of the outer TEST fold (analysis_v08_a3b.stage_lobpred)
  models/B__r{r}f{f}__{full,inner0..4}.joblib saved fitted models (existence and size only)
Checks: te identical across a fold's files; inner cal sets disjoint and their union = the outer training fold
(complement of te; the 5 te sets of a repeat must partition all plots); which conditions exist on the test side
(te) and on the calibration side (cal) for Cu and Zn (raw, mu, sd); calcopies cal = the inner unit's cal.
Lobell soils: measured SMC range per soil from data/Lobell_2002/raw/Lobell_2002.csv (index file; no spectrum read)
against the transfer levels 5, 9, 16, 23 vol% (analysis_v08_a3b.SMC_LEVELS), and the level list stored in each
lob unit.

    python hv2bench/scripts/check_a7_inputs.py --a3 results/v0.8/a3 --lob-csv data/Lobell_2002/raw/Lobell_2002.csv --out <folder>
"""
import argparse
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

EL = ("Cu", "Zn")
KEYS = ("raw", "mu", "sd")
MARMIT = [f"m{i}" for i in range(1, 8)]
KM = [f"k{i}" for i in range(1, 5)]
SMC_LEVELS = (5, 9, 16, 23)          # analysis_v08_a3b.py:99
INNER_K, CAL_COPIES = 5, 3           # analysis_v08_a3.py:90, :107


def keys_of(p):
    with np.load(p, allow_pickle=False) as z:
        ids = {k: z[k].copy() for k in ("te", "cal") if k in z.files}
        meta = {k: z[k].item() for k in ("levels", "reload_max_abs_diff") if k in z.files}
        shapes = {k: z[k].shape for k in z.files}
    return set(shapes), shapes, ids, meta


def has_all(keys, shapes, side, sfx, n):
    need = [f"{t}__{k}_{side}{sfx}" for t in EL for k in KEYS]
    return all(k in keys and shapes[k] == (n,) for k in need)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a3", default="results/v0.8/a3")
    ap.add_argument("--lob-csv", default="data/Lobell_2002/raw/Lobell_2002.csv")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    A3, out = Path(a.a3), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows, problems = [], []
    n_plots = None
    for r in range(3):
        te_all = []
        for f in range(5):
            name = f"B__r{r}f{f}"
            fu = A3 / "units" / f"{name}__full.npz"
            K, S, I, _ = keys_of(fu)
            te = I["te"]
            te_all.append(te)
            row = dict(repeat=r, fold=f, n_te=len(te),
                       full_te_obs=has_all(K, S, "te", "", len(te)),
                       full_te_marmit=all(has_all(K, S, "te", f"@moisture@{m}", len(te)) for m in MARMIT),
                       full_te_km=all(has_all(K, S, "te", f"@km@{k}", len(te)) for k in KM),
                       full_model=(A3 / "models" / f"{name}__full.joblib").exists())
            lf = A3 / "lob_units" / f"{name}__full.npz"
            LK, LS, LI, LM = keys_of(lf)
            levels = json.loads(LM["levels"])
            row["full_te_lob_levels"] = sum(has_all(LK, LS, "te", f"@lob@{v}", len(te)) for v in levels)
            row["lob_full_te_equal"] = bool(np.array_equal(LI["te"], te))
            cals, inner_flags = [], []
            for k in range(INNER_K):
                iu = A3 / "units" / f"{name}__inner{k}.npz"
                K, S, I, _ = keys_of(iu)
                cal = I["cal"]
                cals.append(cal)
                cside = sorted({re.sub(r"^(Cu|Zn|B|Fe|S|Mn)__\w+?_cal", "", x) for x in K if "_cal" in x})
                cp = A3 / "calib_units" / f"{name}__inner{k}__calcopies.npz"
                cK, cS, cI, cM = keys_of(cp) if cp.exists() else (set(), {}, {}, {})
                lK, lS, lI, _ = keys_of(A3 / "lob_units" / f"{name}__inner{k}.npz")
                inner_flags.append(dict(
                    te_equal=bool(np.array_equal(I["te"], te)),
                    cal_obs=has_all(K, S, "cal", "", len(cal)),
                    cal_side_conditions=cside,
                    te_obs=has_all(K, S, "te", "", len(te)),
                    te_marmit=all(has_all(K, S, "te", f"@moisture@{m}", len(te)) for m in MARMIT),
                    te_km=all(has_all(K, S, "te", f"@km@{x}", len(te)) for x in KM),
                    calcopies=cp.exists(),
                    calcopies_cal_equal=bool(cp.exists() and np.array_equal(cI["cal"], cal)),
                    calcopies_complete=bool(cp.exists() and all(
                        f"{t}__{q}_c{c}" in cK and cS[f"{t}__{q}_c{c}"] == (len(cal),)
                        for t in EL for q in KEYS for c in range(CAL_COPIES))),
                    calcopies_reload_diff=float(cM.get("reload_max_abs_diff", np.nan)),
                    lob_te_equal=bool(np.array_equal(lI["te"], te)),
                    lob_te_levels=sum(has_all(lK, lS, "te", f"@lob@{v}", len(te)) for v in levels),
                    lob_cal_keys=sum(1 for x in lK if "cal" in x),
                    model=(A3 / "models" / f"{name}__inner{k}.joblib").exists()))
            cat = np.concatenate(cals)
            row.update(
                inner_te_equal=all(x["te_equal"] for x in inner_flags),
                inner_cal_disjoint=len(np.unique(cat)) == len(cat),
                inner_cal_sizes=[len(c) for c in cals],
                inner_cal_obs=all(x["cal_obs"] for x in inner_flags),
                inner_cal_side_conditions=sorted({c for x in inner_flags for c in x["cal_side_conditions"]}),
                inner_te_obs=all(x["te_obs"] for x in inner_flags),
                inner_te_marmit=all(x["te_marmit"] for x in inner_flags),
                inner_te_km=all(x["te_km"] for x in inner_flags),
                calcopies_files=sum(x["calcopies"] for x in inner_flags),
                calcopies_cal_equal=all(x["calcopies_cal_equal"] for x in inner_flags),
                calcopies_complete=all(x["calcopies_complete"] for x in inner_flags),
                calcopies_reload_diff_max=max(x["calcopies_reload_diff"] for x in inner_flags),
                lob_inner_te_equal=all(x["lob_te_equal"] for x in inner_flags),
                lob_inner_te_levels_min=min(x["lob_te_levels"] for x in inner_flags),
                lob_inner_cal_keys=sum(x["lob_cal_keys"] for x in inner_flags),
                inner_models=sum(x["model"] for x in inner_flags),
                levels=levels, _cal=cat)
            rows.append(row)
        allte = np.concatenate(te_all)
        n = len(allte)
        if len(np.unique(allte)) != n or allte.min() != 0 or allte.max() != n - 1:
            problems.append(f"repeat {r}: the 5 test folds do not partition 0..{n - 1}")
        n_plots = n if n_plots is None else n_plots
        for row in rows[-5:]:
            te = te_all[row["fold"]]
            row["inner_cal_union_is_train"] = bool(np.array_equal(np.sort(row.pop("_cal")),
                                                                  np.setdiff1d(np.arange(n), te)))
    # ---- Lobell soils: measured range vs transfer levels
    meta = pd.read_csv(a.lob_csv)
    soils = []
    stored = rows[0]["levels"]
    for s, d in meta.groupby(meta.ID.astype(int)):
        lo, hi = float(d.SMCv.min()), float(d.SMCv.max())
        inside = [v for v in SMC_LEVELS if lo <= v <= hi]
        soils.append(dict(soil=int(s), name=str(d.Name.iloc[0]), n_spectra=int(len(d)), smc_min=lo, smc_max=hi,
                          levels_in_range=inside, levels_skipped=[v for v in SMC_LEVELS if v not in inside],
                          levels_in_lob_units=[int(x.split("v")[1]) for x in stored if x.startswith(f"s{s}v")]))
    same_levels = all(r_["levels"] == stored for r_ in rows)
    for r_ in rows:
        r_.pop("levels")
    # ---- model folder
    jl = sorted((A3 / "models").glob("*.joblib"))
    b_jl = [p for p in jl if p.name.startswith("B__")]
    size_gb = sum(p.stat().st_size for p in b_jl) / 1e9
    ok = lambda c: all(r_[c] for r_ in rows)
    summary = dict(
        n_plots=n_plots, folds=len(rows),
        full_te_obs=ok("full_te_obs"), full_te_marmit=ok("full_te_marmit"), full_te_km=ok("full_te_km"),
        full_te_lob_all16=all(r_["full_te_lob_levels"] == len(stored) for r_ in rows),
        lob_full_te_equal=ok("lob_full_te_equal"),
        inner_te_equal=ok("inner_te_equal"), inner_cal_disjoint=ok("inner_cal_disjoint"),
        inner_cal_union_is_train=ok("inner_cal_union_is_train"), inner_cal_obs=ok("inner_cal_obs"),
        inner_cal_side_conditions=sorted({c for r_ in rows for c in r_["inner_cal_side_conditions"]}),
        inner_te_obs=ok("inner_te_obs"), inner_te_marmit=ok("inner_te_marmit"), inner_te_km=ok("inner_te_km"),
        calcopies_files=sum(r_["calcopies_files"] for r_ in rows), calcopies_cal_equal=ok("calcopies_cal_equal"),
        calcopies_complete=ok("calcopies_complete"),
        calcopies_reload_diff_max=max(r_["calcopies_reload_diff_max"] for r_ in rows),
        lob_inner_te_equal=ok("lob_inner_te_equal"),
        lob_inner_te_all16=all(r_["lob_inner_te_levels_min"] == len(stored) for r_ in rows),
        lob_cal_side_keys=sum(r_["lob_inner_cal_keys"] for r_ in rows),
        lob_levels_stored=stored, lob_levels_same_in_every_unit=same_levels,
        b_full_models=sum(r_["full_model"] for r_ in rows), b_inner_models=sum(r_["inner_models"] for r_ in rows),
        b_model_files=len(b_jl), b_model_size_gb=round(size_gb, 1), all_joblib=len(jl),
        soils=soils, soils_with_all_four=sum(len(s["levels_in_range"]) == 4 for s in soils), problems=problems)
    pd.DataFrame(rows).to_csv(out / "per_fold.csv", index=False)
    (out / "check.json").write_text(json.dumps(summary, indent=1, default=str), encoding="utf-8")
    L = ["# A7 feasibility check (read-only: file lists, key names, shapes, plot IDs)", "",
         f"Plots {n_plots}; outer folds {len(rows)} (3 repeats × 5).", "", "| Check | Result |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in summary.items() if k not in ("soils",)]
    L += ["", "## Lobell soils", "", "| Soil | Name | Spectra | SMC range (vol%) | Levels in range | Skipped | In lob units |",
          "|---|---|---|---|---|---|---|"]
    L += [f"| {s['soil']} | {s['name']} | {s['n_spectra']} | {s['smc_min']:g}–{s['smc_max']:g} | {s['levels_in_range']} "
          f"| {s['levels_skipped'] or 'none'} | {s['levels_in_lob_units']} |" for s in soils]
    (out / "table.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    msg = (f"A7 inputs: calcopies {summary['calcopies_files']}/75 complete={summary['calcopies_complete']}; "
           f"cal-side wet conditions in units {summary['inner_cal_side_conditions']}; lob cal-side keys "
           f"{summary['lob_cal_side_keys']}; B models {summary['b_full_models']} full + {summary['b_inner_models']} inner; "
           f"soils with all 4 levels {summary['soils_with_all_four']}/4; problems {len(problems)}")
    (out / "run_summary.txt").write_text(msg, encoding="utf-8")
    print("\n".join(L))
    print(msg)


if __name__ == "__main__":
    main()
