#!/usr/bin/env python
"""v0.8: A3.7 reliance analysis of the main model B, at prediction time on held-out folds (PREREGISTRATION.md, tag
prereg-v1-a3). Nothing is fitted: every prediction is made with the saved fitted model of one of the 15 full B fits.

    python analysis_v08_a37.py --stage pred     --out <results folder> --claim   predictions under every zone permutation
                                                                                 and zone-wise wet copy (resumable, one
                                                                                 file per outer fold; no label is used)
    python analysis_v08_a37.py --stage reliance --out ...                        A3.7 (a), (b) and the reading
    python analysis_v08_a37.py --stage reliance --out ... --smoke                the same with PERMUTED labels, repeat 0
    python analysis_v08_a37.py --stage top3     --out ... [--smoke]              top-3 counts per zone from the saved per-fold values

Readings of the registered text, fixed in this file before the analysis was run on the real labels:

  zones         the 13 zones of analysis_v07.zones (edges from the winner's two removed windows), restricted to the 180
                bands of B's Cu and Zn input; the band counts must equal the registered table (37, 14, 10, 31, 5, 5,
                19, 3, 6, 4, 17, 20, 9). S2-VNIR = the first ten S2 bands (B01-B09), S2-SWIR = B11, B12. Zones are
                named by number and wavelength range only (no feature name).
  inputs        the model's own inputs for the test fold: PRISMA patch mean, S2 soil-masked mean.
  (a) draws     one generator per outer fold, default_rng(110000 + 100 r + f). Order of the draws: first the
                within-S2-group permutations (zones Z1..Z13, S2-VNIR, S2-SWIR; 10 per zone; inside one permutation
                the one-pixel plots are shuffled first, then the full-mask plots), then the permutations across all
                test plots (secondary; same zone order, 10 per zone). A permutation moves the rows of the zone's
                columns only; all other columns stay with their plot.
  (a) value     per fold: mean over the 10 permutations of nMSE(permuted) - nMSE(as observed). Then mean and sample SD
                (ddof 1) over the folds. "Relied on" = mean >= 0.02, all test plots, within-S2-group permutation.
  (b) copies    MARMIT at m4 (L 0.052 mm, eps 1) and m2 (L 0.033 mm, eps 0.75) applied to the test spectra clipped at 0
                (as run_v06_a2._both); the zone's columns are replaced by the wet values, every other column stays as
                observed. For an S2 zone the S2 bands are wetted at their own wavelengths.
  (b) value     per fold: nMSE(zone wet) - nMSE(as observed); mean and sample SD over the folds. "Moisture-sensitive" =
                mean >= 0.02 at m4, all test plots. Change in prediction = mean and mean absolute value over the test
                plots of log prediction(zone wet) - log prediction(as observed), then mean over the folds.
  interaction   sum over the 15 zones of the single-zone change in nMSE, next to the change in nMSE of the whole-spectrum
                copy (both sensors wet; recomputed here and compared with the stored unit, max |difference| <= 1e-9).
  per S2 group  nMSE of a subset = MSE over the subset / MSE of the training-fold mean over the same subset. The two
                thresholds are registered for all test plots; the per-group values are reported and marked, they do
                not change which zones are called relied on or moisture-sensitive.
  stop rule     each saved model must reproduce its stored as-observed predictions (max |difference| <= 1e-9 mg/kg).
"""
from __future__ import annotations

import argparse
import gc
import json
import os
import platform
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import __version__  # noqa: E402
from hv2bench import simulate as S  # noqa: E402
from hv2bench.data import PRISMA_DROP_AUDIT, PRISMA_DROP_WINNER  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_v07 as V7  # noqa: E402
import analysis_v08_a3 as A  # noqa: E402
from analysis_v07 import md_table  # noqa: E402
from run_conformal import claim, git_info, load_unit, release, save_atomic  # noqa: E402

ROOT = A.ROOT
EL, JJ = A.EL, A.JJ
N_PERM, SEED = 10, 110_000
RELY, SENS = 0.02, 0.02
REG_COUNTS = [37, 14, 10, 31, 5, 5, 19, 3, 6, 4, 17, 20, 9]      # PREREGISTRATION.md A3.7, zone table
WET = {"m4": (0.052, 1.00), "m2": (0.033, 0.75)}
SUB = {"all": "all test plots", "s2_full": "S2 full-mask", "s2_1px": "S2 one-pixel"}


def zone_list(wl_p, wl_s):
    """[(name, sensor, column indices)]: 13 PRISMA zones on B's 180 input bands, then S2-VNIR and S2-SWIR."""
    keep = np.ones(len(wl_p), bool)
    keep[PRISMA_DROP_AUDIT] = False
    keep[PRISMA_DROP_WINNER] = False
    assert keep.sum() == 180
    drop = np.array(sorted(PRISMA_DROP_WINNER))
    blocks = np.split(drop, np.where(np.diff(drop) > 1)[0] + 1)
    ex = [(float((wl_p[b[0] - 1] + wl_p[b[0]]) / 2), float((wl_p[b[-1]] + wl_p[b[-1] + 1]) / 2)) for b in blocks]
    out = []
    for _, lo, hi in V7.zones(*ex):
        cols = np.where(keep & (wl_p >= lo) & (wl_p < hi))[0]
        if len(cols) == 0:
            continue                                     # the two removed water windows hold no input band
        out.append((f"Z{len(out) + 1} {lo:.0f}–{min(hi, 2500):.0f} nm", "prisma", cols))
    assert [len(c) for _, _, c in out] == REG_COUNTS, [len(c) for _, _, c in out]
    assert sum(len(c) for _, _, c in out) == 180
    assert len(wl_s) == 12 and wl_s[9] < 1000 < wl_s[10]
    out.append(("S2-VNIR B01–B09", "s2", np.arange(10)))
    out.append(("S2-SWIR B11–B12", "s2", np.array([10, 11])))
    return out


def draw_perms(g_te, r, f, n_zones):
    """(within-S2-group, across all plots): arrays (n_zones, N_PERM, n) of row indices, in the registered draw order."""
    rng = np.random.default_rng(SEED + 100 * r + f)
    n = len(g_te)
    within = np.empty((n_zones, N_PERM, n), np.int32)
    for z in range(n_zones):
        for p in range(N_PERM):
            perm = np.arange(n)
            for g in A.S2_ORDER:
                idx = np.where(g_te == g)[0]
                perm[idx] = rng.permutation(idx)
            within[z, p] = perm
    across = np.stack([[rng.permutation(n) for _ in range(N_PERM)] for _ in range(n_zones)]).astype(np.int32)
    return within, across


def upath(d, r, f):
    return d / f"B__r{r}f{f}__reliance.npz"


# ============================================================================ pred
def stage_pred(args, ctx):
    import joblib
    from joblib import parallel_config
    b, folds, g_s2 = ctx["b"], ctx["folds"], ctx["g_s2"]
    wl_p, wl_s = b.wl["prisma"], b.wl["s2"]
    Z = zone_list(wl_p, wl_s)
    rdir = Path(args.units_dir) / "reliance_units"
    rdir.mkdir(parents=True, exist_ok=True)
    git = git_info(ROOT)
    t0 = time.time()
    for r in range(3):
        for f in range(5):
            p = upath(rdir, r, f)
            if p.exists() or (args.claim and not claim(p)):
                continue
            try:
                if p.exists():
                    continue
                t1 = time.time()
                te = np.where(folds[r] == f)[0]
                n = len(te)
                stored = load_unit(ctx["units"] / f"B__r{r}f{f}__full.npz")
                assert np.array_equal(stored["te"], te)
                H0, M0 = b.patch["prisma"][te], b.masked["s2"][te]
                within, across = draw_perms(g_s2[te], r, f, len(Z))
                Hs, Ms, names = [H0], [M0], ["obs"]
                for kind, perms in (("within", within), ("across", across)):
                    for z, (_, sensor, cols) in enumerate(Z):
                        for q in range(N_PERM):
                            H, M = H0.copy(), M0.copy()
                            if sensor == "prisma":
                                H[:, cols] = H0[perms[z, q]][:, cols]
                            else:
                                M[:, cols] = M0[perms[z, q]][:, cols]
                            Hs.append(H)
                            Ms.append(M)
                            names.append(f"perm_{kind}@{z}@{q}")
                for lvl, (L, e) in WET.items():
                    Hw = S.marmit(np.clip(H0, 0, None), wl_p, L, e)
                    Mw = S.marmit(np.clip(M0, 0, None), wl_s, L, e)
                    for z, (_, sensor, cols) in enumerate(Z):
                        H, M = H0.copy(), M0.copy()
                        if sensor == "prisma":
                            H[:, cols] = Hw[:, cols]
                        else:
                            M[:, cols] = Mw[:, cols]
                        Hs.append(H)
                        Ms.append(M)
                        names.append(f"wet@{lvl}@{z}")
                    Hs.append(Hw)
                    Ms.append(Mw)
                    names.append(f"wet_whole@{lvl}")
                model = joblib.load(ctx["models"] / f"B__r{r}f{f}__full.joblib")
                P = np.empty((len(names), n, 2))
                with parallel_config(backend=args.backend):
                    for i in range(0, len(names), args.chunk):
                        j = min(i + args.chunk, len(names))
                        P[i:j] = model.predict_arrays(np.vstack(Hs[i:j]), np.vstack(Ms[i:j]))[:, JJ].reshape(j - i, n, 2)
                del model
                gc.collect()
                d0 = float(np.abs(P[0] - np.stack([stored[f"{t}__raw_te"] for t in EL], 1)).max())
                dw = max(float(np.abs(P[names.index(f"wet_whole@{lvl}")]
                                      - np.stack([stored[f"{t}__raw_te@moisture@{lvl}"] for t in EL], 1)).max()) for lvl in WET)
                if not (d0 <= A.TOL and dw <= A.TOL):
                    raise SystemExit(f"STOP: B r{r}f{f}: the saved model differs from its stored predictions "
                                     f"(as observed {d0:.3e}, whole-spectrum wet copies {dw:.3e} mg/kg)")
                save_atomic(p, te=te, P=P, names=np.array(names), within=within, across=across,
                            zones=json.dumps([(nm, s, c.tolist()) for nm, s, c in Z]), reload_max_abs_diff=d0,
                            whole_wet_max_abs_diff=dw, version=__version__, git=json.dumps(git))
                print(f"B__r{r}f{f}: {len(names)} input variants × {n} plots, reload diff {d0:.1e}, whole-spectrum wet copies "
                      f"{dw:.1e}, {time.time() - t1:.0f}s (elapsed {(time.time() - t0) / 3600:.2f} h)", flush=True)
            finally:
                if args.claim:
                    release(p)
    k = len(list(rdir.glob("*.npz")))
    (Path(args.out) / "run_summary.txt").write_text(f"A3.7 pred: {k} of 15 reliance prediction units on disk", encoding="utf-8")
    print(f"collected {k} units", flush=True)


# ============================================================================ reliance
def stage_reliance(args, an, ctx):
    b, folds, g_s2, Y = ctx["b"], ctx["folds"], ctx["g_s2"], ctx["Y"]
    Z = zone_list(b.wl["prisma"], b.wl["s2"])
    zn = [z[0] for z in Z]
    rdir = Path(args.units_dir) / "reliance_units"
    missing = [upath(rdir, r, f).name for r in ctx["reps"] for f in range(5) if not upath(rdir, r, f).exists()]
    if missing:
        raise SystemExit(f"{len(missing)} reliance units missing (run --stage pred), e.g. {missing[:3]}")
    lg = lambda P: np.log(np.maximum(P, 1e-12))  # noqa: E731
    rows, inter, reload_max = [], [], 0.0
    for r in ctx["reps"]:
        for f in range(5):
            U = load_unit(upath(rdir, r, f))
            te, tr = np.where(folds[r] == f)[0], np.where(folds[r] != f)[0]
            assert np.array_equal(U["te"], te)
            assert json.loads(str(U["zones"])) == [[nm, s, c.tolist()] for nm, s, c in Z], "units were made with other zones"
            reload_max = max(reload_max, float(U["reload_max_abs_diff"]), float(U["whole_wet_max_abs_diff"]))
            ix = {nm: i for i, nm in enumerate(U["names"].tolist())}
            P = U["P"]
            y, mu = Y[te][:, JJ], Y[tr][:, JJ].mean(0)
            masks = {"all": np.ones(len(te), bool), "s2_full": g_s2[te] == "s2_full", "s2_1px": g_s2[te] == "s2_1px"}

            def nm(Pv, m, j):
                return float(((Pv[m, j] - y[m, j]) ** 2).mean() / ((y[m, j] - mu[j]) ** 2).mean())
            for sub, m in masks.items():
                for j, t in enumerate(EL):
                    base = nm(P[ix["obs"]], m, j)
                    tot = {}
                    for lvl in WET:
                        tot[lvl] = 0.0
                        for z in range(len(Z)):
                            Pw = P[ix[f"wet@{lvl}@{z}"]]
                            dl = lg(Pw[m, j]) - lg(P[ix["obs"]][m, j])
                            d = nm(Pw, m, j) - base
                            tot[lvl] += d
                            rows.append(dict(repeat=r, fold=f, subset=sub, element=t, zone=zn[z], z=z, kind=f"wet_{lvl}", value=d,
                                             dlog_mean=float(dl.mean()), dlog_abs=float(np.abs(dl).mean())))
                        inter.append(dict(repeat=r, fold=f, subset=sub, element=t, level=lvl, sum_single_zones=tot[lvl],
                                          whole_spectrum=nm(P[ix[f"wet_whole@{lvl}"]], m, j) - base, nmse_as_observed=base))
                    for kind in ("within", "across"):
                        for z in range(len(Z)):
                            v = np.mean([nm(P[ix[f"perm_{kind}@{z}@{q}"]], m, j) for q in range(N_PERM)]) - base
                            rows.append(dict(repeat=r, fold=f, subset=sub, element=t, zone=zn[z], z=z, kind=f"perm_{kind}", value=float(v),
                                             dlog_mean=np.nan, dlog_abs=np.nan))
    F = pd.DataFrame(rows)
    F.to_csv(an / "per_fold.csv", index=False)
    I = pd.DataFrame(inter)
    I.to_csv(an / "interaction_per_fold.csv", index=False)
    nf = F[["repeat", "fold"]].drop_duplicates().shape[0]
    G = (F.groupby(["element", "subset", "kind", "z", "zone"], sort=False)
         .agg(mean=("value", "mean"), sd=("value", "std"), min=("value", "min"), max=("value", "max"),
              dlog_mean=("dlog_mean", "mean"), dlog_abs=("dlog_abs", "mean")).reset_index())
    G.to_csv(an / "zones_mean.csv", index=False)
    g = G.set_index(["element", "subset", "kind", "z"])
    pmsd = lambda q: f"{q['mean']:+.3f} ± {q['sd']:.3f}"  # noqa: E731
    star = lambda q, thr: " *" if q["mean"] >= thr else ""  # noqa: E731
    tables, verdict = {}, {}
    for t in EL:
        rr = []
        for z, name in enumerate(zn):
            a_all, b_all = g.loc[(t, "all", "perm_within", z)], g.loc[(t, "all", "wet_m4", z)]
            rely, sens = bool(a_all["mean"] >= RELY), bool(b_all["mean"] >= SENS)
            verdict[(t, name)] = (rely, sens)
            rr.append({"Zone": name, "Bands": len(Z[z][2]),
                       "(a) importance, all plots": pmsd(a_all),
                       "(a) full-mask": pmsd(g.loc[(t, "s2_full", "perm_within", z)]) + star(g.loc[(t, "s2_full", "perm_within", z)], RELY),
                       "(a) one-pixel": pmsd(g.loc[(t, "s2_1px", "perm_within", z)]) + star(g.loc[(t, "s2_1px", "perm_within", z)], RELY),
                       "Relied on (≥ 0.02)": "**yes**" if rely else "no",
                       "(b) Δ nMSE at m4, all plots": pmsd(b_all),
                       "(b) full-mask": pmsd(g.loc[(t, "s2_full", "wet_m4", z)]) + star(g.loc[(t, "s2_full", "wet_m4", z)], SENS),
                       "(b) one-pixel": pmsd(g.loc[(t, "s2_1px", "wet_m4", z)]) + star(g.loc[(t, "s2_1px", "wet_m4", z)], SENS),
                       "Moisture-sensitive (≥ 0.02)": "**yes**" if sens else "no",
                       "Both": "**yes**" if (rely and sens) else "no"})
        tables[t] = pd.DataFrame(rr)
    sec = []
    for t in EL:
        for z, name in enumerate(zn):
            sec.append({"Element": t, "Zone": name,
                        "(a) secondary: permutation across all test plots": pmsd(g.loc[(t, "all", "perm_across", z)]),
                        "(b) Δ nMSE at m2": pmsd(g.loc[(t, "all", "wet_m2", z)]),
                        "(b) m4: mean change of the prediction (%)": float(100 * np.expm1(g.loc[(t, "all", "wet_m4", z)]["dlog_mean"])),
                        "(b) m4: mean absolute change (%)": float(100 * np.expm1(g.loc[(t, "all", "wet_m4", z)]["dlog_abs"]))})
    Sec = pd.DataFrame(sec)
    Sec.to_csv(an / "secondary.csv", index=False)
    Ia = (I.groupby(["element", "subset", "level"], sort=False)
          .agg(sum_mean=("sum_single_zones", "mean"), sum_sd=("sum_single_zones", "std"), whole_mean=("whole_spectrum", "mean"),
               whole_sd=("whole_spectrum", "std"), base=("nmse_as_observed", "mean")).reset_index())
    Ti = pd.DataFrame([{"Element": q.element, "Plots": SUB[q.subset], "Level": q.level, "nMSE as observed": q.base,
                        "Sum of the 15 single-zone Δ nMSE": f"{q.sum_mean:+.3f} ± {q.sum_sd:.3f}",
                        "Δ nMSE of the whole-spectrum copy": f"{q.whole_mean:+.3f} ± {q.whole_sd:.3f}"} for q in Ia.itertuples()])
    lists = {t: {"relied": [n for n in zn if verdict[(t, n)][0]], "sensitive": [n for n in zn if verdict[(t, n)][1]],
                 "both": [n for n in zn if all(verdict[(t, n)])]} for t in EL}
    L = ["# A3.7 Reliance analysis of the main model B at prediction time (saved fitted models, no fit)", "",
         f"hv2bench {__version__}, git {git_info(ROOT)['git_hash']}. Tag prereg-v1-a3. {nf} outer folds (grouped 5×3), the full "
         f"fit of each; every model reproduced its stored predictions (max |difference| {reload_max:.1e} mg/kg, as observed and "
         "whole-spectrum wet copies). nMSE = MSE / MSE of the training-fold mean (item 1); values are differences from the "
         "as-observed nMSE of the same fold; ± = sample SD over the folds. Zones are identified by wavelength range only."
         + (" **SMOKE RUN: labels permuted, repeat 0 only; the numbers mean nothing.**" if args.smoke else ""), "",
         f"(a) Permutation importance (Breiman 2001, doi:10.1023/A:1010933404324; grouped form, Gregorutti et al. 2015, "
         f"doi:10.1016/j.csda.2015.04.002): all bands of a zone are permuted jointly across the test plots within S2 group, "
         f"{N_PERM} permutations per zone and fold (seed {SEED} + 100 r + f). Relied on = mean ≥ {RELY}, all test plots.", "",
         "(b) Zone-wise wet perturbation: MARMIT m4 on the bands of one zone, every other band as observed. "
         f"Moisture-sensitive = mean Δ nMSE ≥ {SENS}, all test plots. This is an attribution device, not a physical state: "
         "real moisture changes all bands at once.", "",
         "Per S2 group: nMSE of the group against the training-fold mean on the same plots; * = ≥ 0.02 in that group "
         "(shown for reading only; the two labels are registered for all test plots).", ""]
    for t in EL:
        L += [f"## {t}", "", md_table(tables[t]), "",
              f"Relied on: {', '.join(lists[t]['relied']) or 'none'}. Moisture-sensitive: {', '.join(lists[t]['sensitive']) or 'none'}. "
              f"**Both (the 'when and why' zones): {', '.join(lists[t]['both']) or 'none'}.**", ""]
    L += ["## Interaction: single zones against the whole spectrum", "", md_table(Ti), "",
          "## Secondary values (all test plots)", "", md_table(Sec, ".1f"), "",
          "The v0.7 pick-frequency table stays descriptive and is not used as evidence of reliance (A3.7).", ""]
    (an / "table.md").write_text("\n".join(L), encoding="utf-8")
    for t in EL:
        tables[t].to_csv(an / f"zones_{t}.csv", index=False)
    return {"folds": nf, "reload_max_abs_diff": reload_max, "zones": {t: lists[t] for t in EL},
            "interaction": Ti.to_dict("records"),
            "summary": "A3.7: " + "; ".join(
                f"{t} relied on: {', '.join(n.split(' ')[0] for n in lists[t]['relied']) or 'none'}; moisture-sensitive: "
                f"{', '.join(n.split(' ')[0] for n in lists[t]['sensitive']) or 'none'}; both: "
                f"{', '.join(n.split(' ')[0] for n in lists[t]['both']) or 'none'}" for t in EL)}


# ============================================================================ top3 (descriptive)
def stage_top3(args, an, ctx):
    """From the saved per-fold values of the latest reliance run only: in how many folds a zone is among the three
    zones with the largest permutation importance (a) (within-S2-group permutation), per element and plot subset.
    Rank 1 = largest; ties get the lower rank number in zone order (none occurred if 'ties' is 0)."""
    src = sorted((Path(args.out if args.smoke else args.units_dir) / "analysis" / "reliance").iterdir())[-1]
    F = pd.read_csv(src / "per_fold.csv")
    F = F[F.kind == "perm_within"].copy()
    key = ["repeat", "fold", "element", "subset"]
    F["rank"] = F.groupby(key).value.rank(ascending=False, method="first")
    ties = int(F.duplicated(key + ["value"]).sum())
    nf = F[["repeat", "fold"]].drop_duplicates().shape[0]
    G = (F.assign(top3=F["rank"] <= 3, top1=F["rank"] == 1).groupby(["element", "subset", "z", "zone"], sort=False)
         .agg(top3=("top3", "sum"), top1=("top1", "sum"), mean_rank=("rank", "mean"), mean_importance=("value", "mean")).reset_index())
    G.to_csv(an / "top3_counts.csv", index=False)
    g = G.set_index(["element", "subset", "z"])
    zn = F.drop_duplicates("z").sort_values("z")
    T = pd.DataFrame([{"Zone": name, **{f"{t}, {SUB[sub]}": f"{int(g.loc[(t, sub, z)].top3)} ({g.loc[(t, sub, z)].mean_rank:.1f})"
                                       for t in EL for sub in SUB}} for z, name in zip(zn.z, zn.zone)])
    L = ["# A3.7 follow-up (descriptive): how often a zone is among the top 3 under permutation (a)", "",
         f"hv2bench {__version__}, git {git_info(ROOT)['git_hash']}. Input: {A.rel(src)}/per_fold.csv (saved outputs of the A3.7 "
         f"run; no prediction, no fit). Cell = number of folds (of {nf}) in which the zone has one of the three largest "
         "permutation importances (within-S2-group permutation) of that fold; in brackets the mean rank over the folds "
         f"(1 = largest of 15). Each column sums to {3 * nf}. Tied values: {ties}. Per S2 group: importance on that group's test "
         "plots. No threshold; nothing here changes the registered labels of A3.7."
         + (" **SMOKE RUN: labels permuted, repeat 0 only; the numbers mean nothing.**" if args.smoke else ""), "",
         md_table(T), "", "Top-1 counts and mean importance: top3_counts.csv.", ""]
    (an / "table.md").write_text("\n".join(L), encoding="utf-8")
    best = {t: G[(G.element == t) & (G.subset == "all")].sort_values("top3", ascending=False).head(3) for t in EL}
    return {"source": A.rel(src), "folds": nf, "ties": ties, "table": T.to_dict("records"),
            "summary": "A3.7 top-3 counts (all plots, of %d folds): " % nf + "; ".join(
                f"{t}: " + ", ".join(f"{r.zone.split(' ')[0]} {int(r.top3)}" for r in best[t].itertuples()) for t in EL)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", choices=["pred", "reliance", "top3"], required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--units-dir", default=str(ROOT / "results/v0.8/a3"))
    ap.add_argument("--data-dir", default=str(ROOT / "data/HYPERVIEW2"))
    ap.add_argument("--cache-dir", default=str(ROOT / "data/features/hv2bench"))
    ap.add_argument("--claim", action="store_true")
    ap.add_argument("--backend", default="threading")
    ap.add_argument("--chunk", type=int, default=40, help="input variants per predict call")
    ap.add_argument("--smoke", action="store_true", help="labels permuted, repeat 0 only (code check; no real result)")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    ctx = A.setup(args)
    cfg = {"args": vars(args), "version": __version__, **git_info(ROOT), "prereg_tag": "prereg-v1-a3", "python": sys.version,
           "platform": platform.platform(), "label_permutation_seed": 12345 if args.smoke else None, "repeats": ctx["reps"],
           "perm_seed": f"{SEED} + 100 r + f", "n_perm": N_PERM, "thresholds": {"relied_on": RELY, "moisture_sensitive": SENS},
           "wet_levels": WET, "zones": [(n, s, c.tolist()) for n, s, c in zone_list(ctx["b"].wl["prisma"], ctx["b"].wl["s2"])]}
    if args.stage == "pred":
        if args.smoke:
            raise SystemExit("pred uses no label; run it without --smoke")
        (out / f"config_reliance_pred_{time.strftime('%Y%m%d_%H%M%S')}_pid{os.getpid()}.json").write_text(json.dumps(cfg, indent=2, default=str))
        stage_pred(args, ctx)
    else:
        an = out / "analysis" / args.stage / time.strftime("%Y%m%d_%H%M%S")
        an.mkdir(parents=True, exist_ok=False)
        res = (stage_reliance if args.stage == "reliance" else stage_top3)(args, an, ctx)
        (an / "meta.json").write_text(json.dumps(cfg | {"seconds": round(time.time() - t0, 1), "result": res}, indent=2,
                                                 default=str), encoding="utf-8")
        (out / "run_summary.txt").write_text(("SMOKE (labels permuted): " if args.smoke else "") + res["summary"]
                                             + f" | {A.rel(an)}", encoding="utf-8")
        print((an / "table.md").read_text(encoding="utf-8"))
    print(f"done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
