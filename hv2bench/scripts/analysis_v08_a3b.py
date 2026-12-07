#!/usr/bin/env python
"""v0.8: A3.0 (h) sampling-budget curve for B and the A3.5 Lobell & Asner tests (PREREGISTRATION.md, tag prereg-v1-a3).

Nothing is fitted to a label here. Inputs: results/v0.8/a3/units and models (the B refit and the repeat-0 A3.8a models),
results/v0.8/a3/calib_units (A3.3), data/Lobell_2002 (permission: pers. comm. S. Jacquemoud, 10 Nov 2026; never
committed), data/Sentinel2_SRF (ESA COPE-GSEG-EOPG-TN-15-0007 v4.0; never committed).

    python analysis_v08_a3b.py --stage budget  --out <results folder>   A3.0 (h): budget curve of B (v0.5 Task 5 method)
    python analysis_v08_a3b.py --stage lobfit  --out ...                A3.5 (a) fit error, A3.2 V3 indices, transfer fit
    python analysis_v08_a3b.py --stage lobpred --out ... --claim        predictions of the saved models on the laboratory
                                                                        spectra and the Lobell-transfer copies (resumable,
                                                                        one file per model; no label is used)
    python analysis_v08_a3b.py --stage lobell  --out ...                A3.5 (b) drift, (c) interval width, E_Lob coverage
    python analysis_v08_a3b.py --stage lobdesc --out ...                A3.5 follow-up (descriptive): per-plot change; S2-group split
    python analysis_v08_a3b.py --stage elob    --out ...                A3.3 and A3.4 on E_Lob (layout: tag prereg-v1-a3-elob)
    python analysis_v08_a3b.py --stage bands   --out ...                B's highest band; band responses at the file end
    python analysis_v08_a3b.py --stage lobboot --out ...                plot bootstrap of the per-S2-group transfer coverage
    python analysis_v08_a3b.py --stage diag    --out ...                POST-HOC, not registered: residual and scale per S2 group

Every analysis stage writes to a NEW folder <out>/analysis/<stage>/<timestamp>/. --smoke (lobell, budget) permutes the
labels and uses repeat 0 only.

Readings of the registered text, fixed in this file before any of these analyses was run (the text leaves these open):

  budget        the loop of run_budget.py (v0.5 Task 5), unchanged, on B's as-observed intervals; sigma-hat and the
                point prediction are those of the full fit. Check: the same loop on the v0.4.1 intervals reproduces
                results/v0.5/budget/budget.csv and ause.csv.
  file grid     the spectra run from 350 to 2490 nm in 1-nm steps (the text says 400-2500 nm). Model fits use
                400-2490 nm: the water tables start at 400 nm (simulate.water_tables).
  PRISMA bands  A1.4 rule (ossl.gaussian_srf, FWHM = local band spacing) on the file's whole grid; band 229 (2490 nm)
                has half its response cut at the end of the file; it is not an input of any of the four models.
  S2 bands      response-weighted mean on the 1-nm grid, 12 bands in the bundle's order (B10 left out), S2A; S2B is the
                sensitivity check. The share of each response that lies outside the file's grid is reported.
  SMC           the SMCv column (vol%; SMCv = SMCg x Density is checked). Driest = each soil's lowest SMCv.
  (a) fits      one least-squares fit per wet spectrum and per grid. File grid: 400-2490 nm. PRISMA grid: the 180
                bands of B's Cu and Zn input, model applied at the band centres to the resampled driest spectrum (as
                the simulation of A1.5 / A2.4 does). MARMIT: for a given L the best eps in [0, 1] is closed-form
                (R_M is linear in eps), so L is searched on 400 log-spaced values in [1e-5, 1] mm plus 0 and refined
                by bounded scalar minimisation; Kubelka-Munk w the same on [1e-5, 1] cm plus 0. At a bound = within
                1e-6 of it. Spearman rho of L*eps and of w with SMC uses the wet spectra only.
  V3            Spearman rho between index and SMC over all spectra of a soil (the driest included), and pooled over
                the 41 spectra. A soil counts if |rho| >= 0.8 with the simulation's sign o; pooled |rho| >= 0.5 with
                sign o.
  transfer fit  per soil and file wavelength (350-2490 nm), R/R_d = a + (1 - a) exp(-c SMC) over all levels of the soil:
                c on 2,000 log-spaced values in [1e-3, 3] per vol%, a closed-form for each c (unconstrained). The factor
                F(lambda, SMC) = a + (1 - a) exp(-c SMC) is computed on the file grid and brought to the PRISMA and S2
                bands with the same responses as the spectra. A plot's wet copy = its as-observed spectrum (clipped at
                0, as run_v06_a2._both) x F. Levels 5, 9, 16, 23 vol%, per soil; a level outside a soil's range is skipped.
  (b) direct    per model, the five repeat-0 fold models predict the 41 resampled spectra; D = log prediction - log
                prediction of the same soil's driest spectrum, mean over the five models; percent = 100 (exp(D) - 1).
                "Up to 23 vol%" = every level up to and including the measured level nearest 23 vol%.
  (b) transfer  each repeat-0 fold model predicts its own test fold (every plot once); d = log prediction of the copy -
                log stored as-observed prediction; D = mean of d over the plots.
  (c)           90% (and 80%) intervals in target space, main model B, all 15 folds. Direct: width / width at the same
                soil's driest spectrum, per fold, mean over the folds. A laboratory spectrum has no S2 group: the
                reference method and M1 are computed under each S2 group's calibration and both are shown. Plain and
                normalised CV+ need no group (asked for by the user on 13 Nov 2026; not in the registered item c).
                Transfer: mean width of the test plots' copies / mean as-observed width of the same plots, pooled
                within a repeat, mean over the repeats.
  E_Lob         coverage of the same intervals on the transfer copies (label unchanged), pooled as in A3.1. The A3.3
                success rule and the A3.4 flag check are NOT applied to E_Lob here.
"""
from __future__ import annotations

import argparse
import gc
import hashlib
import json
import os
import platform
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import optimize, stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import TARGETS, __version__  # noqa: E402
from hv2bench import conformal as C  # noqa: E402
from hv2bench import ossl as O  # noqa: E402
from hv2bench import simulate as S  # noqa: E402
from hv2bench.data import PRISMA_DROP_AUDIT, PRISMA_DROP_WINNER, Bundle  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_v08_a3 as A  # noqa: E402
import run_budget as RB  # noqa: E402
import saved_values as SV  # noqa: E402  orientation o and V2 outcomes, read from the saved index run (audit S2)
from analysis_v07 import md_table  # noqa: E402
from run_conformal import claim, git_info, load_unit, release, save_atomic  # noqa: E402

ROOT = A.ROOT
EL, JJ = A.EL, A.JJ
LOB_DIR = ROOT / "data/Lobell_2002/raw"
LOB_SHA = "d52814e31e86fd76a892b61c38061d352032905339ea6ec83048c1bf94829753"     # runs/RUNS.md, download_lobell
SRF_DIR = ROOT / "data/Sentinel2_SRF/raw"
SRF_SHA = "1a9edc27d692a570911a460d589f188da0fc3e27f0b0bd1ad322059c380519b0"     # runs/RUNS.md, download_s2_srf
S2_COLS = ["B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "B8A", "B9", "B11", "B12"]
SMC_LEVELS = (5, 9, 16, 23)                 # A2.4
C_GRID = np.geomspace(1e-3, 3.0, 2000)      # per vol%
SEARCH = np.concatenate([[0.0], np.geomspace(1e-5, 1.0, 400)])
V3_SOIL, V3_N, V3_POOL = 0.8, 3, 0.5        # A3.2 V3
MODELS = list(A.A38)                        # B, aug_only, winner_clr, winner_sgd1
LIMIT = ("Lab-vs-satellite limitation (A3.5): these are laboratory spectra of four sieved soil samples under a lamp, "
         "with no atmosphere, no mixed pixels, no residue or roughness, and none of them from the HYPERVIEW2 region. In "
         "the direct route a model trained on satellite plot means is applied far outside its training domain, so "
         "absolute predictions are meaningless and only the change with moisture is read. In the transfer route the "
         "moisture response of four soils is assumed to hold for other soils (unsourced, our choice, A2.4). The S2 "
         "input is synthetic in both routes. Four soils cannot show how drift varies between soil types.")


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ============================================================================ budget (A3.0 h)
def budget_curves(iv, seed=0):
    """The loop of run_budget.main (v0.5 Task 5), unchanged. Returns (curves with the mean rows, AUSE rows)."""
    repeats = sorted(iv.repeat.unique())
    rows, ause_rows = [], []
    for t in RB.ELEMENTS:
        for r in repeats:
            d = iv[(iv.element == t) & (iv.repeat == r)]
            for alpha in C.ALPHAS:
                err, U = RB.rankings(d, alpha)
                n = len(err)
                if n != d.sample_index.nunique():
                    raise AssertionError("every plot must appear exactly once per repeat")
                if alpha == C.ALPHAS[0]:
                    err0 = err
                    rng = np.random.default_rng(seed + 1000 * r)
                    ref = np.mean([RB.remaining(rng.permutation(n).astype(float), err) for _ in range(RB.N_RANDOM)], 0)
                    curves = {"random": ref, "oracle": RB.remaining(err, err), "sigma": RB.remaining(U["sigma"], err)}
                    u_of = {"sigma": U["sigma"]}
                else:
                    assert np.array_equal(err, err0)
                    curves, u_of = {}, {}
                for name in ("width_cvplus_norm", "width_mondrian_cvplus_norm_G_S2"):
                    curves[name], u_of[name] = RB.remaining(U[name], err), U[name]
                for name, c in curves.items():
                    a = np.nan if name == "random" else float(np.trapezoid(ref - c, RB.KS))
                    al = alpha if name.startswith("width") else np.nan
                    for k, v in zip(RB.KS, c):
                        rows.append(dict(element=t, repeat=r, alpha=al, ranking=name, k=k, remaining=v,
                                         area_vs_random=a, n=n))
                    if name in u_of:
                        ause_rows.append(dict(element=t, repeat=r, alpha=al, ranking=name,
                                              ause=C.ause(u_of[name], err), area_vs_random=a))
    B = pd.DataFrame(rows)
    agg = (B.groupby(["element", "alpha", "ranking", "k"], dropna=False)
           .agg(remaining_mean=("remaining", "mean"), remaining_sd=("remaining", "std"),
                area_mean=("area_vs_random", "mean"), area_sd=("area_vs_random", "std")).reset_index()
           .assign(repeat="mean"))
    return B, agg, pd.DataFrame(ause_rows)


def b_intervals(ctx):
    """B's as-observed normalised CV+ intervals (A3.1 code) with the full fit's point prediction and sigma-hat."""
    iv = A.coverage_frames(ctx["units"], "B", ctx["Y"], ctx["g_s2"], ctx["folds"], ctx["reps"], A.CONDS[:1])
    iv = iv[iv.method.isin(["cvplus_norm", "mondrian_cvplus_norm_G_S2"])]
    rows = []
    for r in ctx["reps"]:
        for f in range(5):
            full = load_unit(ctx["units"] / f"B__r{r}f{f}__full.npz")
            for t in EL:
                rows.append(pd.DataFrame(dict(repeat=r, fold=f, sample_index=full["te"], element=t,
                                              mu_z=full[f"{t}__mu_te"], sigma=full[f"{t}__sd_te"])))
    return iv.merge(pd.concat(rows, ignore_index=True), on=["repeat", "fold", "sample_index", "element"],
                    validate="many_to_one")


def stage_budget(args, an, ctx):
    check = None
    if not args.smoke:   # the same loop on the v0.4.1 intervals must give the published v0.5 files
        iv4 = pd.read_parquet(A.V04 / "intervals.parquet")
        iv4 = iv4[(iv4.base == "winner") & iv4.element.isin(EL) & iv4.method.isin(["cvplus_norm", "mondrian_cvplus_norm_G_S2"])]
        B4, _, A4 = budget_curves(iv4, 0)
        pub = pd.read_csv(ROOT / "results/v0.5/budget/budget.csv")
        pub = pub[pub.repeat.astype(str) != "mean"].assign(repeat=lambda d: d.repeat.astype(int))
        key = ["element", "repeat", "alpha", "ranking", "k"]
        mm = B4.assign(k=B4.k.round(2)).merge(pub.assign(k=pub.k.round(2)), on=key, suffixes=("", "_pub"))
        assert len(mm) == len(B4) == len(pub), "published budget.csv does not match row for row"
        pa = pd.read_csv(ROOT / "results/v0.5/budget/ause.csv")
        ma = A4.merge(pa, on=["element", "repeat", "alpha", "ranking"], suffixes=("", "_pub"))
        assert len(ma) == len(A4) == len(pa)
        check = {"remaining": float(np.abs(mm.remaining - mm.remaining_pub).max()),
                 "ause": float(np.abs(ma.ause - ma.ause_pub).max())}
        if max(check.values()) > 1e-9:
            raise SystemExit(f"this code does not reproduce the published v0.5 budget curve: {check}")
    iv = b_intervals(ctx)
    B, agg, Au = budget_curves(iv, args.seed)
    Bo = pd.concat([B.assign(repeat=B.repeat.astype(str)), agg], ignore_index=True)
    Bo.to_csv(an / "budget.csv", index=False)
    Au.to_csv(an / "ause.csv", index=False)
    RB.figure(Bo.assign(alpha=Bo.alpha.astype(float)), an / "fig_budget.png")
    old = None if args.smoke else pd.read_csv(ROOT / "results/v0.5/budget/budget.csv")
    names = {"oracle": "oracle (true error)", "sigma": "σ̂ (per-tree SD)", "width_cvplus_norm": "width, normalised CV+ (90%)",
             "width_mondrian_cvplus_norm_G_S2": "width, reference method (90%)", "random": "random selection (mean of 200 orders)"}

    def rows_of(agg_, au_, label):
        out = []
        for t in EL:
            for name in names:
                al = 0.1 if name.startswith("width") else np.nan
                q = agg_[(agg_.element == t) & (agg_.ranking == name) & (agg_.alpha.isna() if np.isnan(al) else np.isclose(agg_.alpha, al))]
                a = au_[(au_.element == t) & (au_.ranking == name) & (au_.alpha.isna() if np.isnan(al) else np.isclose(au_.alpha, al))] \
                    if au_ is not None else pd.DataFrame()
                rem = {k: q[np.isclose(q.k, k)].iloc[0] for k in (0.1, 0.2, 0.5)}
                out.append({"Model": label, "Element": t, "Plots chosen by": names[name],
                            **{f"error left after testing {round(100 * k)}%": f"{rem[k].remaining_mean:.3f} ± {rem[k].remaining_sd:.3f}"
                               for k in (0.1, 0.2, 0.5)},
                            "Area vs random": "–" if name == "random" else f"{q.area_mean.iloc[0]:.4f} ± {q.area_sd.iloc[0]:.4f}",
                            "AUSE": "–" if a.empty else f"{a.ause.mean():.3f} ± {a.ause.std():.3f}",
                            "_t": t, "_name": name, "_area": float(q.area_mean.iloc[0]) if name != "random" else np.nan,
                            **{f"_rem{round(100 * k)}": float(rem[k].remaining_mean) for k in (0.1, 0.2, 0.5)}})
        return out
    T = pd.DataFrame(rows_of(agg, Au, "B (main model)"))
    To = None
    if old is not None:
        oa = old[old.repeat.astype(str) == "mean"]
        To = pd.DataFrame(rows_of(oa, pd.read_csv(ROOT / "results/v0.5/budget/ause.csv"), "v0.4.1 winner (v0.5 run)"))
    show = [c for c in T.columns if not c.startswith("_")]
    n = int(B.n.iloc[0])
    L = ["# A3.0 (h) Sampling-budget curve of the main model B (saved units, no fit)", "",
         f"hv2bench {__version__}, git {git_info(ROOT)['git_hash']}. Tag prereg-v1-a3. Method of v0.5 Task 5 "
         "(hv2bench/scripts/run_budget.py), unchanged. As-observed plots; per repeat every plot appears once "
         f"(n = {n}). Target space (log). Error = squared error of B's point prediction (full fit). The top k% of the "
         "plots by a ranking are lab-tested (their error is set to 0); the table gives the share of the total squared "
         f"error that is left. Random = mean of {RB.N_RANDOM} seeded orders (seed {args.seed} + 1000 r). Mean ± SD over "
         f"the {len(ctx['reps'])} repeats. Area = ∫ (random − ranking) dk over k ∈ [0, 0.5] (larger = better). AUSE "
         "(Ilg et al. 2018, doi:10.1007/978-3-030-01234-2_40) over removal fractions 0–0.98."
         + (" **SMOKE RUN: labels permuted, repeat 0 only; the numbers mean nothing.**" if args.smoke else ""), "",
         ("Check: the same loop on the v0.4.1 intervals reproduces results/v0.5/budget (max |difference| remaining "
          f"{check['remaining']:.1e}, AUSE {check['ause']:.1e}).") if check else "", "",
         md_table(T[show]), "", "Figure: fig_budget.png (same layout as F5). Widths at 80%: budget.csv.", ""]
    if To is not None:
        L += ["## For comparison: the v0.4.1 winner (results/v0.5/budget, not recomputed)", "", md_table(To[show]), ""]
    (an / "table.md").write_text("\n".join(L), encoding="utf-8")
    g = T.set_index(["_t", "_name"])
    s = "; ".join(f"{t}: after testing 20% by σ̂ {g.loc[(t, 'sigma'), '_rem20']:.3f} of the error is left (random "
                  f"{g.loc[(t, 'random'), '_rem20']:.3f}, oracle {g.loc[(t, 'oracle'), '_rem20']:.3f}); area vs random "
                  f"{g.loc[(t, 'sigma'), '_area']:.4f}" for t in EL)
    return {"check_v05": check, "table": T.drop(columns=show[3:]).to_dict("records"), "summary": "A3.0 (h) budget curve of B: " + s}


# ============================================================================ Lobell & Asner data and resampling
def lob_data():
    """(meta, wl, R): the 41 spectra of the Lobell_2002 database, rows in file order."""
    idx = LOB_DIR / "Lobell_2002.csv"
    if sha256(idx) != LOB_SHA:
        raise SystemExit("Lobell_2002.csv does not have the SHA-256 recorded at download")
    meta = pd.read_csv(idx)
    wl, R = None, []
    for fn in meta.Refl_file:
        d = pd.read_csv(LOB_DIR / "spectra" / fn, sep="\t")
        assert list(d.columns) == ["Wvl", "R"], fn
        if wl is None:
            wl = d.Wvl.values.astype(float)
        assert np.array_equal(wl, d.Wvl.values), f"{fn}: another wavelength grid"
        R.append(d.R.values.astype(float))
    R = np.stack(R)
    meta = meta.assign(soil=meta.ID.astype(int), smc=meta.SMCv.astype(float),
                       short=meta.Name.str.split().str[-1])
    return meta, wl, R


def s2_response(sheet):
    """(grid nm, responses (12, n)) of one platform, bands in the bundle's order."""
    import openpyxl
    files = sorted(SRF_DIR.glob("*.xlsx"))
    assert len(files) == 1 and sha256(files[0]) == SRF_SHA, "Sentinel-2 response file missing or changed"
    wb = openpyxl.load_workbook(files[0], read_only=True, data_only=True)
    rows = [r for r in wb[f"Spectral Responses ({sheet})"].iter_rows(values_only=True) if r and r[0] is not None]
    head, body = rows[0], rows[1:]
    col = {str(h).split("_")[-1]: i for i, h in enumerate(head) if h is not None}
    grid = np.array([r[0] for r in body], float)
    W = np.array([[float(r[col[c]] or 0.0) for r in body] for c in S2_COLS])
    return grid, W


def lob_setup(b, data=None):
    """Everything derived from the spectra, the band responses and the transfer fit (inputs only).
    data: (meta, wl, R) as lob_data returns them; default None = the Lobell database (behaviour as before v0.15).
    v0.15 (A9): Hick et al. 2026 spectra are passed in here (hick_v15.hick_data); the mathematics is unchanged."""
    meta, wl, R = lob_data() if data is None else data
    wp, ws = b.wl["prisma"], b.wl["s2"]
    Wp = O.gaussian_srf(wl, wp, O.local_spacing(wp))                     # (230, n_wl), rows sum to 1 on the file grid
    Ws, outside = {}, {}
    for sheet in ("S2A", "S2B"):
        g, W = s2_response(sheet)
        pos = np.searchsorted(g, wl)
        assert np.array_equal(g[pos], wl), "the response grid does not contain the file's wavelengths"
        inside = W[:, pos]
        outside[sheet] = (1 - inside.sum(1) / W.sum(1)).tolist()
        Ws[sheet] = inside / inside.sum(1, keepdims=True)
    Rp = R @ Wp.T
    Rs = {k: R @ W.T for k, W in Ws.items()}
    dry = {}
    for s, d in meta.groupby("soil"):
        dry[int(s)] = int(d.smc.idxmin())
    dry_of = np.array([dry[s] for s in meta.soil])
    # ---- transfer fit (A2.4): R / R_d = a + (1 - a) exp(-c SMC), per soil and file wavelength
    fit, factors = {}, {}
    for s, d in meta.groupby("soil"):
        s = int(s)
        y = R[d.index] / R[dry[s]][None, :]                              # (levels, n_wl)
        smc = d.smc.values
        best = np.full(len(wl), np.inf)
        a_b, c_b = np.zeros(len(wl)), np.zeros(len(wl))
        for c in C_GRID:
            e = np.exp(-c * smc)[:, None]
            den = ((1 - e) ** 2).sum()
            a = ((y - e) * (1 - e)).sum(0) / den
            sse = ((y - (a + (1 - a) * e)) ** 2).sum(0)
            m = sse < best
            best[m], a_b[m], c_b[m] = sse[m], a[m], c
        pred = R[dry[s]][None, :] * (a_b + (1 - a_b) * np.exp(-np.outer(smc, c_b)))
        res = R[d.index] - pred
        sst = ((R[d.index] - R[d.index].mean(0)) ** 2).sum()
        fit[s] = dict(a=a_b, c=c_b, r2=float(1 - (res ** 2).sum() / sst), rmse=float(np.sqrt((res ** 2).mean())),
                      smc_min=float(smc.min()), smc_max=float(smc.max()), n=int(len(d)),
                      c_at_bound=int(((c_b == C_GRID[0]) | (c_b == C_GRID[-1])).sum()), a_negative=int((a_b < 0).sum()),
                      rmse_by_level=np.sqrt((res ** 2).mean(1)).tolist())
        for v in SMC_LEVELS:
            if not (smc.min() <= v <= smc.max()):
                continue
            F = a_b + (1 - a_b) * np.exp(-c_b * v)
            factors[f"s{s}v{v}"] = (Wp @ F, Ws["S2A"] @ F)
    h = hashlib.sha256(b"".join(np.ascontiguousarray(np.concatenate(v)).tobytes() for v in factors.values())
                       + np.ascontiguousarray(Rp).tobytes() + np.ascontiguousarray(Rs["S2A"]).tobytes()
                       + np.ascontiguousarray(Rs["S2B"]).tobytes()).hexdigest()
    return dict(meta=meta, wl=wl, R=R, Rp=Rp, Rs=Rs, dry=dry, dry_of=dry_of, fit=fit, factors=factors, outside=outside,
                signature=h)


def lab_bundle(b, P, M):
    n = len(P)
    return Bundle(masked={"prisma": P.copy(), "s2": M.copy()}, patch={"prisma": P.copy(), "s2": M.copy()},
                  n_soil={"prisma": np.full(n, 99), "s2": np.full(n, 99)},
                  wl={"prisma": b.wl["prisma"], "s2": b.wl["s2"]})


def transfer_bundle(b, Fp, Fs):
    nb = b.copy_with()
    for store in (nb.masked, nb.patch):
        store["prisma"] = np.clip(store["prisma"], 0, None) * Fp[None, :]
        store["s2"] = np.clip(store["s2"], 0, None) * Fs[None, :]
    return nb


def b_input_bands(n=230):
    keep = np.ones(n, bool)
    keep[PRISMA_DROP_AUDIT] = False
    keep[PRISMA_DROP_WINNER] = False
    assert keep.sum() == 180
    return keep


# ============================================================================ lobfit: A3.5 (a), A3.2 V3, transfer fit
def _refine(fun, j):
    lo, hi = SEARCH[max(j - 1, 0)], SEARCH[min(j + 1, len(SEARCH) - 1)]
    if hi <= lo:
        return SEARCH[j]
    r = optimize.minimize_scalar(fun, bounds=(lo, hi), method="bounded", options={"xatol": 1e-9})
    return float(r.x) if r.fun < fun(SEARCH[j]) else float(SEARCH[j])


def fit_marmit(Rd, y, wl):
    """Least squares over L in [0, 1] mm and eps in [0, 1]; returns (L, eps, rmse)."""
    def prof(L):
        d = S.marmit(Rd, wl, L, 1.0) - Rd
        den = float((d * d).sum())
        e = 0.0 if den == 0 else float(np.clip((d * (y - Rd)).sum() / den, 0.0, 1.0))
        return float(((y - Rd - e * d) ** 2).sum()), e
    sse = np.array([prof(L)[0] for L in SEARCH])
    L = _refine(lambda v: prof(v)[0], int(np.argmin(sse)))
    s, e = prof(L)
    return L, e, float(np.sqrt(s / len(y)))


def fit_km(Rd, y, wl):
    f = lambda w: float(((y - S.km_wet(Rd, wl, w)) ** 2).sum())  # noqa: E731
    sse = np.array([f(w) for w in SEARCH])
    w = _refine(f, int(np.argmin(sse)))
    return w, float(np.sqrt(f(w) / len(y)))


def rho(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) < 3 or np.ptp(x) == 0 or np.ptp(y) == 0:
        return np.nan
    return float(stats.spearmanr(x, y).statistic)


def v3_table(vals, meta, o_sim, v2):
    """A3.2 V3 per index from index values and SMC; o_sim and v2 come from the saved index run (saved_values)."""
    v3 = []
    for n, v in vals.items():
        v = np.asarray(v)
        base = n.split(" ")[0]
        o = o_sim[base]
        per = {int(s): rho(v[d.index], d.smc) for s, d in meta.groupby("soil")}
        pooled = rho(v, meta.smc)
        n_ok = sum(1 for r in per.values() if abs(r) >= V3_SOIL and np.sign(r) == o)
        ok = bool(n_ok >= V3_N and abs(pooled) >= V3_POOL and np.sign(pooled) == o)
        status = "not validated (V2 failed)" if not v2[base] else ("validated (V2 and V3 hold)" if ok else "not validated (V3 fails)")
        v3.append({"Index": n, "Sign o (simulation)": f"{o:+.0f}", **{f"ρ soil {s}": r for s, r in per.items()},
                   "Soils with |ρ| ≥ 0.8 and sign o (need 3)": n_ok, "ρ pooled (need |ρ| ≥ 0.5, sign o)": pooled,
                   "V3": "holds" if ok else "fails", "V2 (simulated)": "holds" if v2[base] else "fails", "Status (A3.2)": status,
                   "_ok": ok, "_pooled": pooled, "_per": per})
    return pd.DataFrame(v3)


def stage_lobfit(args, an, ctx):
    b = ctx["b"]
    Lb = lob_setup(b)
    meta, wl, R, Rp = Lb["meta"], Lb["wl"], Lb["R"], Lb["Rp"]
    wp = b.wl["prisma"]
    keep = b_input_bands(len(wp))
    mf = (wl >= 400) & (wl <= 2500)
    # ---- data description
    unit_dev = float(np.abs(meta.SMCg * meta.Density - meta.SMCv).max())
    desc = []
    for s, d in meta.groupby("soil"):
        desc.append({"Soil": f"{s} {d.Name.iloc[0]}", "Spectra": len(d), "Wet spectra used in (a)": len(d) - 1,
                     "SMC of the driest (vol%)": float(d.smc.min()), "SMC range of the wet spectra (vol%)":
                         f"{d.smc[d.smc > d.smc.min()].min():g}–{d.smc.max():g}",
                     "Transfer levels used (vol%)": ", ".join(str(v) for v in SMC_LEVELS if f"s{s}v{v}" in Lb["factors"]),
                     "Transfer levels skipped": ", ".join(str(v) for v in SMC_LEVELS if f"s{s}v{v}" not in Lb["factors"]) or "none"})
    Desc = pd.DataFrame(desc)
    bad = int((~np.isfinite(R)).sum()), int((R <= 0).sum()), int((R >= 1).sum())
    # ---- (a)
    rows = []
    for i, m in meta.iterrows():
        j = Lb["dry_of"][i]
        if i == j:
            continue
        r = {"soil": int(m.soil), "name": m.Name, "smc": m.smc, "file": m.Refl_file}
        for grid, (Rd, y, w_) in {"file": (R[j][mf], R[i][mf], wl[mf]), "prisma": (Rp[j][keep], Rp[i][keep], wp[keep])}.items():
            L, e, rm = fit_marmit(Rd, y, w_)
            w, rk = fit_km(Rd, y, w_)
            r.update({f"L_mm_{grid}": L, f"eps_{grid}": e, f"Leps_{grid}": L * e, f"rmse_marmit_{grid}": rm,
                      f"w_cm_{grid}": w, f"rmse_km_{grid}": rk,
                      f"marmit_L_at_bound_{grid}": bool(L <= 1e-6 or L >= 1 - 1e-6),
                      f"marmit_eps_at_bound_{grid}": bool(e <= 1e-6 or e >= 1 - 1e-6),
                      f"km_at_bound_{grid}": bool(w <= 1e-6 or w >= 1 - 1e-6),
                      f"rmse_no_change_{grid}": float(np.sqrt(((y - Rd) ** 2).mean()))})
        rows.append(r)
    Fa = pd.DataFrame(rows)
    Fa.to_csv(an / "a_fit_per_spectrum.csv", index=False)
    summ = []
    for s, d in Fa.groupby("soil"):
        top = d.loc[d.smc.idxmax()]
        row = {"Soil": f"{s} {d.name.iloc[0]}", "Wet spectra": len(d)}
        for grid, gname in (("file", "file grid"), ("prisma", "PRISMA bands")):
            row[f"RMSE MARMIT / K–M, median ({gname})"] = f"{d[f'rmse_marmit_{grid}'].median():.4f} / {d[f'rmse_km_{grid}'].median():.4f}"
        row["RMSE MARMIT / K–M at the highest SMC (file grid)"] = f"{top.rmse_marmit_file:.4f} / {top.rmse_km_file:.4f} ({top.smc:g} vol%)"
        row["ρ(RMSE, SMC) MARMIT / K–M"] = f"{rho(d.rmse_marmit_file, d.smc):+.2f} / {rho(d.rmse_km_file, d.smc):+.2f}"
        row["ρ(L·ε, SMC)"] = rho(d.Leps_file, d.smc)
        row["ρ(w, SMC)"] = rho(d.w_cm_file, d.smc)
        row["MARMIT fits better (file / PRISMA)"] = (f"{int((d.rmse_marmit_file < d.rmse_km_file).sum())} / "
                                                     f"{int((d.rmse_marmit_prisma < d.rmse_km_prisma).sum())} of {len(d)}")
        row["Fits at a bound: L, ε, w (file grid)"] = (f"{int(d.marmit_L_at_bound_file.sum())}, {int(d.marmit_eps_at_bound_file.sum())}, "
                                                       f"{int(d.km_at_bound_file.sum())}")
        summ.append(row)
    allrow = {"Soil": "all four", "Wet spectra": len(Fa),
              "RMSE MARMIT / K–M, median (file grid)": f"{Fa.rmse_marmit_file.median():.4f} / {Fa.rmse_km_file.median():.4f}",
              "RMSE MARMIT / K–M, median (PRISMA bands)": f"{Fa.rmse_marmit_prisma.median():.4f} / {Fa.rmse_km_prisma.median():.4f}",
              "RMSE MARMIT / K–M at the highest SMC (file grid)": "",
              "ρ(RMSE, SMC) MARMIT / K–M": f"{rho(Fa.rmse_marmit_file, Fa.smc):+.2f} / {rho(Fa.rmse_km_file, Fa.smc):+.2f} (pooled)",
              "ρ(L·ε, SMC)": rho(Fa.Leps_file, Fa.smc), "ρ(w, SMC)": rho(Fa.w_cm_file, Fa.smc),
              "MARMIT fits better (file / PRISMA)": f"{int((Fa.rmse_marmit_file < Fa.rmse_km_file).sum())} / "
                                                    f"{int((Fa.rmse_marmit_prisma < Fa.rmse_km_prisma).sum())} of {len(Fa)}",
              "Fits at a bound: L, ε, w (file grid)": f"{int(Fa.marmit_L_at_bound_file.sum())}, {int(Fa.marmit_eps_at_bound_file.sum())}, "
                                                      f"{int(Fa.km_at_bound_file.sum())}"}
    Sa = pd.DataFrame(summ + [allrow])
    Sa.to_csv(an / "a_fit_summary.csv", index=False)
    # where does each model break down: RMSE by SMC band, pooled over soils
    bands = [(0, 10), (10, 25), (25, 45), (45, 100)]
    Bk = pd.DataFrame([{"SMC (vol%)": f"{lo} < SMC ≤ {hi}", "Wet spectra": int(((Fa.smc > lo) & (Fa.smc <= hi)).sum()),
                        "RMSE MARMIT, median (file grid)": Fa.rmse_marmit_file[(Fa.smc > lo) & (Fa.smc <= hi)].median(),
                        "RMSE K–M, median (file grid)": Fa.rmse_km_file[(Fa.smc > lo) & (Fa.smc <= hi)].median(),
                        "RMSE if nothing is changed (dry spectrum), median": Fa.rmse_no_change_file[(Fa.smc > lo) & (Fa.smc <= hi)].median(),
                        "Fitted L·ε, median (mm)": Fa.Leps_file[(Fa.smc > lo) & (Fa.smc <= hi)].median(),
                        "Fitted w, median (cm)": Fa.w_cm_file[(Fa.smc > lo) & (Fa.smc <= hi)].median()} for lo, hi in bands])
    Bk.to_csv(an / "a_fit_by_smc.csv", index=False)
    # ---- V3
    pair = A.s2_pair(b.wl["s2"])
    I = {"S2A": A.idx_from(Rp, Lb["Rs"]["S2A"], pair), "S2B": A.idx_from(Rp, Lb["Rs"]["S2B"], pair)}
    vals = {"I_P": I["S2A"]["I_P"], "I_P2": I["S2A"]["I_P2"], "I_S2": I["S2A"]["I_S2"], "I_S2 (S2B responses)": I["S2B"]["I_S2"]}
    pd.DataFrame({"soil": meta.soil, "smc": meta.smc, **vals}).to_csv(an / "v3_index_values.csv", index=False)
    V3 = v3_table(vals, meta, SV.orientation(), SV.v2_outcomes())
    V3.drop(columns=["_per"]).to_csv(an / "v3_indices.csv", index=False)
    # ---- transfer fit
    Tf = pd.DataFrame([{"Soil": f"{s} {meta.Name[meta.soil == s].iloc[0]}", "Levels": f["n"],
                        "Measured SMC range (vol%)": f"{f['smc_min']:g}–{f['smc_max']:g}", "R²": f["r2"], "RMSE (reflectance)": f["rmse"],
                        "Wavelengths with c at a grid end": f["c_at_bound"], "Wavelengths with a < 0": f["a_negative"]}
                       for s, f in Lb["fit"].items()])
    Tf.to_csv(an / "transfer_fit.csv", index=False)
    from analysis_v10_a7 import soil_of   # v0.15: two-digit-safe (was int(k[1])); same result for soils 1-4
    Fx = pd.DataFrame([{"Level": k, "Soil": soil_of(k), "SMC (vol%)": int(k.split("v")[1]),
                        "PRISMA factor, median over B's 180 bands": float(np.median(Fp[keep])),
                        "min": float(Fp[keep].min()), "max": float(Fp[keep].max()),
                        "at 2199 nm": float(Fp[int(np.argmin(np.abs(wp - 2198.9)))]),
                        "S2 B11 / B12": f"{Fs[pair[0]]:.3f} / {Fs[pair[1]]:.3f}"} for k, (Fp, Fs) in Lb["factors"].items()])
    Fx.to_csv(an / "transfer_factors.csv", index=False)
    np.savez(an / "transfer_factors.npz", **{f"{k}__prisma": v[0] for k, v in Lb["factors"].items()},
             **{f"{k}__s2": v[1] for k, v in Lb["factors"].items()})
    show3 = [c for c in V3.columns if not c.startswith("_")]
    out_s2 = "; ".join(f"{k}: largest share outside the file grid {max(v):.1e} ({S2_COLS[int(np.argmax(v))]})" for k, v in Lb["outside"].items())
    L = ["# A3.5 Lobell & Asner (2002): (a) fit error of MARMIT and Kubelka–Munk, A3.2 V3 indices, transfer fit", "",
         f"hv2bench {__version__}, git {git_info(ROOT)['git_hash']}. Tag prereg-v1-a3. Data: Lobell_2002 database of the "
         "MARMIT repository (commit 087c8c154c52; Lobell & Asner 2002, doi:10.2136/sssaj2002.7220; Bablet et al. 2018, "
         "doi:10.1016/j.rse.2018.07.031; Dupiau et al. 2022, doi:10.1016/j.rse.2022.112951; used with permission, pers. "
         "comm. S. Jacquemoud, 10 Nov 2026; not redistributed). Inputs only: no model, no label.", "", LIMIT, "",
         "## Data: what was usable", "",
         f"{meta.soil.nunique()} soils, {len(meta)} spectra, all usable; none excluded. Grid {wl[0]:g}–{wl[-1]:g} nm in "
         f"{np.diff(wl).max():g}-nm steps ({len(wl)} values; the registered text says 400–2500 nm). Non-finite values: "
         f"{bad[0]}; values ≤ 0: {bad[1]}; values ≥ 1: {bad[2]}. SMC = column SMCv in vol% (max |SMCg × Density − SMCv| = "
         f"{unit_dev:.2f}). The driest spectrum of every soil is at SMC 0 and serves as R_d, so (a) has "
         f"{len(Fa)} wet spectra. Left out of the model fits: 350–399 nm (the water tables start at 400 nm); 2491–2500 nm "
         "is not in the file. " + out_s2 + ".", "", md_table(Desc, ".0f"), "",
         "## (a) Fit error against measured moisture (descriptive; no threshold)", "",
         "One least-squares fit per wet spectrum: MARMIT over L ∈ [0, 1] mm and ε ∈ [0, 1], Kubelka–Munk over w ∈ [0, 1] "
         "cm, R_d = the soil's driest spectrum. RMSE in reflectance units. File grid = 400–2490 nm; PRISMA bands = the "
         "180 bands of B's Cu and Zn input. ρ = Spearman, wet spectra only.", "", md_table(Sa), "",
         "Where the fit error grows (all soils pooled, file grid):", "", md_table(Bk, ".4f"), "",
         "Per spectrum: a_fit_per_spectrum.csv.", "",
         "## A3.2 V3: moisture indices against measured SMC (I_P is already not validated; all reported descriptively)", "",
         "Spectra resampled to the PRISMA bands (A1.4 rule) and the S2 bands (S2A responses). Spearman ρ over all "
         "spectra of a soil; pooled over the 41 spectra. Soils: " +
         "; ".join(f"{s} = {d.Name.iloc[0]} (n = {len(d)})" for s, d in meta.groupby("soil")) + ".", "",
         md_table(V3[show3], ".2f"), "",
         "**I_P2 is not promoted whatever its result (A3.2). I_S2 is a sensitivity index.**", "",
         "## Lobell-transfer fit (A2.4): R/R_d = a + (1 − a)·exp(−c·SMC), per soil and wavelength", "", md_table(Tf), "",
         "Factor applied to the HYPERVIEW2 plots (transfer route):", "", md_table(Fx), ""]
    (an / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {"n_soils": int(meta.soil.nunique()), "n_spectra": int(len(meta)), "n_wet": int(len(Fa)),
            "a_summary": Sa.to_dict("records"), "v3": V3.drop(columns=["_per"]).to_dict("records"),
            "transfer_fit": Tf.to_dict("records"), "s2_response_outside_file_grid": Lb["outside"], "signature": Lb["signature"],
            "summary": f"A3.5 (a): {len(Fa)} wet spectra of 4 soils; median RMSE MARMIT {Fa.rmse_marmit_file.median():.4f}, "
                       f"Kubelka-Munk {Fa.rmse_km_file.median():.4f} (file grid); MARMIT better in "
                       f"{int((Fa.rmse_marmit_file < Fa.rmse_km_file).sum())} of {len(Fa)}; V3: "
                       + "; ".join(f"{r['Index']} pooled rho {r['_pooled']:+.2f}, {r['V3']}" for r in v3)}


# ============================================================================ lobpred: predictions of the saved models
def lob_units():
    U = [("B", r, f, "full") for r in range(3) for f in range(5)]
    U += [(m, 0, f, None) for m in MODELS[1:] for f in range(5)]
    U += [("B", r, f, f"inner{k}") for r in range(3) for f in range(5) for k in range(A.INNER_K)]
    return U


def uname(m, r, f, part):
    return f"{m}__r{r}f{f}" + (f"__{part}" if part else "")


def stage_lobpred(args, ctx):
    import joblib
    from joblib import parallel_config
    b, folds = ctx["b"], ctx["folds"]
    lobdir = Path(args.units_dir) / "lob_units"
    lobdir.mkdir(parents=True, exist_ok=True)
    Lb = lob_setup(b)
    labs = {"lab": lab_bundle(b, Lb["Rp"], Lb["Rs"]["S2A"]), "labB": lab_bundle(b, Lb["Rp"], Lb["Rs"]["S2B"])}
    rows = np.arange(len(Lb["meta"]))
    git = git_info(ROOT)
    t0 = time.time()
    for u in lob_units():
        m, r, f, part = u
        p = lobdir / (uname(*u) + ".npz")
        if p.exists() or (args.claim and not claim(p)):
            continue
        try:
            if p.exists():
                continue
            t1 = time.time()
            te = np.where(folds[r] == f)[0]
            stored = load_unit(ctx["units"] / (uname(*u) + ".npz"))
            assert np.array_equal(stored["te"], te)
            model = joblib.load(ctx["models"] / (uname(*u) + ".joblib"))
            arr = dict(te=te, signature=Lb["signature"], levels=json.dumps(list(Lb["factors"])))
            with parallel_config(backend=args.backend):
                P0 = model.predict(b, te)[:, JJ]            # the saved model must reproduce its stored predictions
                ref = np.stack([stored[f"{t}__raw_te"] for t in EL], 1) if m == "B" else stored["P@clean@-"][:, JJ]
                d0 = float(np.abs(P0 - ref).max())
                if not d0 <= A.TOL:
                    raise SystemExit(f"STOP: {uname(*u)}: the saved model differs from its stored predictions by {d0:.3e} mg/kg")
                for lvl, (Fp, Fs) in Lb["factors"].items():
                    nb = transfer_bundle(b, Fp, Fs)
                    if m == "B":
                        for t, d in C.base_outputs(model, nb, te).items():
                            for key in ("raw", "mu", "sd"):
                                arr[f"{t}__{key}_te@lob@{lvl}"] = d[key]
                    else:
                        arr[f"P@lob@{lvl}"] = model.predict(nb, te)[:, JJ]
                for tag, lb in labs.items():
                    if m == "B":
                        for t, d in C.base_outputs(model, lb, rows).items():
                            for key in ("raw", "mu", "sd"):
                                arr[f"{t}__{key}_{tag}"] = d[key]
                    else:
                        arr[f"P_{tag}"] = model.predict(lb, rows)[:, JJ]
            del model
            gc.collect()
            save_atomic(p, version=__version__, git=json.dumps(git), reload_max_abs_diff=d0, **arr)
            print(f"{uname(*u)}: {len(Lb['factors'])} transfer levels × {len(te)} plots, {len(rows)} laboratory spectra, "
                  f"reload diff {d0:.1e}, {time.time() - t1:.0f}s (elapsed {(time.time() - t0) / 3600:.2f} h)", flush=True)
        finally:
            if args.claim:
                release(p)
    n = len(list(lobdir.glob("*.npz")))
    (Path(args.out) / "run_summary.txt").write_text(
        f"lobpred: {n} of {len(lob_units())} Lobell prediction units on disk (laboratory spectra and transfer copies)",
        encoding="utf-8")
    print(f"collected {n} units", flush=True)


# ============================================================================ lobell: A3.5 (b), (c), E_Lob coverage
def near23(meta, s):
    d = meta[meta.soil == s]
    return int((d.smc - 23).abs().idxmin())


def lob_index(b, Lb):
    """Index values under every condition incl. the transfer levels, the orientation o, the S2 band pair."""
    pair = A.s2_pair(b.wl["s2"])
    CI = A.cond_index(b)
    o, _, _, _ = A.index_validation(CI, b.s2_single_pixel())
    for lvl, (Fp, Fs) in Lb["factors"].items():
        nb = transfer_bundle(b, Fp, Fs)
        CI[("lob", lvl)] = A.idx_from(nb.patch["prisma"], nb.masked["s2"], pair)
    return CI, o, pair


def lob_frames(ctx, LU, CI, o, conds, hook=None, coverage=True):
    """Interval frames of B with the transfer levels as extra conditions: (A3.3 methods via A.calib_fold, the four CV+
    methods via A.coverage_frames). The saved B units are extended by the Lobell prediction units while this runs."""
    orig = A.fold_units

    def fold_units_lob(units, r, f, base="B"):
        full, inner, te, cal, k_of = orig(units, r, f, base)
        if base == "B":
            full = full | {k: v for k, v in LU[f"B__r{r}f{f}__full"].items() if "@lob@" in k}
            inner = [u | {k: v for k, v in LU[f"B__r{r}f{f}__inner{i}"].items() if "@lob@" in k} for i, u in enumerate(inner)]
        return full, inner, te, cal, k_of
    A.fold_units = fold_units_lob
    try:
        frames = []
        for r in ctx["reps"]:
            for f in range(5):
                fr, _, _ = A.calib_fold(ctx, r, f, o, CI, conds=conds, hook=hook)
                frames.append(fr)
                print(f"r{r}f{f} assembled", flush=True)
        cal_iv = pd.concat(frames, ignore_index=True)
        cov_iv = A.coverage_frames(ctx["units"], "B", ctx["Y"], ctx["g_s2"], ctx["folds"], ctx["reps"], conds) if coverage else None
    finally:
        A.fold_units = orig
    return cal_iv, cov_iv


def load_lob_units(args, ctx, Lb):
    lobdir = Path(args.units_dir) / "lob_units"
    need = [u for u in lob_units() if u[1] in ctx["reps"] or u[0] != "B"]
    missing = [uname(*u) for u in need if not (lobdir / (uname(*u) + ".npz")).exists()]
    if missing:
        raise SystemExit(f"{len(missing)} Lobell prediction units missing (run --stage lobpred), e.g. {missing[:3]}")
    LU = {uname(*u): load_unit(lobdir / (uname(*u) + ".npz")) for u in need}
    stale = [k for k, v in LU.items() if str(v["signature"]) != Lb["signature"]]
    if stale:
        raise SystemExit(f"{len(stale)} prediction units were made from other inputs (signature differs), e.g. {stale[:3]}")
    return LU


def stage_lobell(args, an, ctx):
    b, folds, g_s2 = ctx["b"], ctx["folds"], ctx["g_s2"]
    lobdir = Path(args.units_dir) / "lob_units"
    Lb = lob_setup(b)
    meta = Lb["meta"]
    need = [u for u in lob_units() if u[1] in ctx["reps"] or u[0] != "B"]
    missing = [uname(*u) for u in need if not (lobdir / (uname(*u) + ".npz")).exists()]
    if missing:
        raise SystemExit(f"{len(missing)} Lobell prediction units missing (run --stage lobpred), e.g. {missing[:3]}")
    LU = {uname(*u): load_unit(lobdir / (uname(*u) + ".npz")) for u in need}
    stale = [k for k, v in LU.items() if str(v["signature"]) != Lb["signature"]]
    if stale:
        raise SystemExit(f"{len(stale)} prediction units were made from other inputs (signature differs), e.g. {stale[:3]}")
    reload_max = max(float(v["reload_max_abs_diff"]) for v in LU.values())
    levels = list(Lb["factors"])
    soils = sorted(Lb["dry"])
    sname = {s: meta.Name[meta.soil == s].iloc[0] for s in soils}
    n23 = {s: near23(meta, s) for s in soils}

    # ------------------------------------------------------------------ (b) drift
    def preds(m, f, key):
        """(n, 2) Cu and Zn predictions in mg/kg: key = 'obs', 'lab', 'labB' or a transfer level."""
        if m == "B":
            if key == "obs":
                u = load_unit(ctx["units"] / f"B__r0f{f}__full.npz")
                return np.stack([u[f"{t}__raw_te"] for t in EL], 1)
            u = LU[f"B__r0f{f}__full"]
            return np.stack([u[f"{t}__raw_{key}" if key.startswith("lab") else f"{t}__raw_te@lob@{key}"] for t in EL], 1)
        if key == "obs":
            return load_unit(ctx["units"] / f"{m}__r0f{f}.npz")["P@clean@-"][:, JJ]
        return LU[f"{m}__r0f{f}"][f"P_{key}" if key.startswith("lab") else f"P@lob@{key}"]
    lg = lambda P: np.log(np.maximum(P, 1e-12))  # noqa: E731
    dr, tr_rows, tr_plot = [], [], []
    for m in MODELS:
        for tag in ("lab", "labB"):
            D = np.stack([lg(preds(m, f, tag)) - lg(preds(m, f, tag))[Lb["dry_of"]] for f in range(5)])   # (5, 41, 2)
            for j, t in enumerate(EL):
                for i in range(len(meta)):
                    dr.append(dict(model=m, s2_response="S2A" if tag == "lab" else "S2B", element=t, soil=int(meta.soil[i]),
                                   smc=float(meta.smc[i]), D=float(D[:, i, j].mean()), D_pct=float(100 * np.expm1(D[:, i, j].mean())),
                                   D_pct_min_fold=float(100 * np.expm1(D[:, i, j].min())),
                                   D_pct_max_fold=float(100 * np.expm1(D[:, i, j].max())), row=i))
        for lvl in levels:
            d = np.concatenate([lg(preds(m, f, lvl)) - lg(preds(m, f, "obs")) for f in range(5)])           # (1876, 2)
            te = np.concatenate([np.where(folds[0] == f)[0] for f in range(5)])
            for j, t in enumerate(EL):
                for sub, msk in (("all", np.ones(len(te), bool)), ("s2_full", g_s2[te] == "s2_full"), ("s2_1px", g_s2[te] == "s2_1px")):
                    x = d[msk, j]
                    tr_rows.append(dict(model=m, element=t, level=lvl, soil=int(lvl[1]), smc=int(lvl.split("v")[1]), subset=sub,
                                        n=int(msk.sum()), D=float(x.mean()), D_pct=float(100 * np.expm1(x.mean())),
                                        mean_abs_pct=float(100 * np.expm1(np.abs(x).mean())),
                                        p05_pct=float(100 * np.expm1(np.percentile(x, 5))), p95_pct=float(100 * np.expm1(np.percentile(x, 95)))))
    Dd, Dt = pd.DataFrame(dr), pd.DataFrame(tr_rows)
    Dd.to_csv(an / "b_drift_direct.csv", index=False)
    Dt.to_csv(an / "b_drift_transfer.csv", index=False)
    pct = lambda v: f"{v:+.1f}"  # noqa: E731
    sum_d, sum_t = [], []
    for m in MODELS:
        for t in EL:
            q = Dd[(Dd.model == m) & (Dd.element == t) & (Dd.s2_response == "S2A")]
            qB = Dd[(Dd.model == m) & (Dd.element == t) & (Dd.s2_response == "S2B")]
            row = {"Model": A.A38[m].split(" (")[0], "Element": t}
            up, whole = [], []
            for s in soils:
                qs = q[q.soil == s]
                row[f"{sname[s].split()[-1]} ({meta.smc[n23[s]]:g} vol%)"] = pct(float(qs[qs.row == n23[s]].D_pct.iloc[0]))
                up.append(float(qs[qs.smc <= meta.smc[n23[s]]].D_pct.abs().max()))
                whole.append(float(qs.D_pct.abs().max()))
            row["Largest |D| up to ~23 vol%, by soil"] = " / ".join(f"{v:.1f}" for v in up)
            row["Largest |D|, whole range, by soil"] = " / ".join(f"{v:.1f}" for v in whole)
            row["Largest |D|, whole range, S2B responses"] = " / ".join(
                f"{float(qB[qB.soil == s].D_pct.abs().max()):.1f}" for s in soils)
            row["_up"], row["_whole"], row["_m"] = max(up), max(whole), m
            sum_d.append(row)
            q = Dt[(Dt.model == m) & (Dt.element == t) & (Dt.subset == "all")]
            x23 = q[q.smc == 23].set_index("soil")
            row = {"Model": A.A38[m].split(" (")[0], "Element": t,
                   "D at 23 vol%, mean of the four soils": pct(float(x23.D_pct.mean())),
                   "D at 23 vol%, by soil": " / ".join(pct(float(x23.D_pct[s])) for s in soils),
                   "D at 23 vol%, Entisol alone": pct(float(x23.D_pct[4])),
                   "Largest |D| over 5–23 vol%: mean of the four soils / Entisol":
                       f"{float(q.groupby('smc').D_pct.mean().abs().max()):.1f} / {float(q[q.soil == 4].D_pct.abs().max()):.1f}",
                   "Mean |change| per plot at 23 vol%, Entisol": f"{float(x23.mean_abs_pct[4]):.1f}",
                   "_d23": float(x23.D_pct.mean()), "_m": m}
            sum_t.append(row)
    Sd, St = pd.DataFrame(sum_d), pd.DataFrame(sum_t)
    Sd.drop(columns=["_m"]).to_csv(an / "b_drift_direct_summary.csv", index=False)
    St.drop(columns=["_m"]).to_csv(an / "b_drift_transfer_summary.csv", index=False)

    # ------------------------------------------------------------------ (c) widths and E_Lob coverage, main model B
    CI, o, pair = lob_index(b, Lb)
    conds = [("obs", "-")] + [("lob", lvl) for lvl in levels]
    v_lab = o["I_P"] * A.idx_from(Lb["Rp"], Lb["Rs"]["S2A"], pair)["I_P"]
    lab_rows = []

    def hook(c):
        r, f, t = c["r"], c["f"], c["t"]
        inner = [LU[f"B__r{r}f{f}__inner{k}"] for k in range(A.INNER_K)]
        mu_k = np.stack([u[f"{t}__mu_lab"] for u in inner])
        sd_k = np.stack([u[f"{t}__sd_lab"] for u in inner])
        n = mu_k.shape[1]
        for a in C.ALPHAS:
            iv = {("cvplus", "-"): C.cvplus_interval(mu_k, c["k_of"], c["R0"], a),
                  ("cvplus_norm", "-"): C.cvplus_interval(mu_k, c["k_of"], c["Rn0"], a, sd_k + c["beta_ref"])}
            for g in A.S2_ORDER:
                ci = c["cg0"] == c["mp_ref"][g]
                iv[("ref", g)] = C.cvplus_interval(mu_k, c["k_of"][ci], c["Rn0"][ci], a, sd_k + c["beta_ref"])
                _, lab = A.labels(v_lab, np.full(n, g), *c["grp"]["I_P"])
                iv[("M1_I_P", g)] = C.mondrian_cvplus(mu_k, c["k4"], c["Rn4"], a, c["cg"]["I_P"], lab, sd_k + c["beta_m"])
            for (meth, g), (lo, hi) in iv.items():
                w = hi - lo
                lab_rows.append(pd.DataFrame(dict(repeat=r, fold=f, element=t, method=meth, assumed_s2_group=g, alpha=a,
                                                  row=np.arange(n), soil=meta.soil.values, smc=meta.smc.values, width_z=w,
                                                  ratio=w / w[Lb["dry_of"]], sigma_ratio=sd_k.mean(0) / sd_k.mean(0)[Lb["dry_of"]])))
    cal_iv, cov_iv = lob_frames(ctx, LU, CI, o, conds, hook=hook)
    keep_m = {"cvplus": "plain CV+", "cvplus_norm": "normalised CV+", "ref": "reference method (Mondrian normalised CV+, G_S2)",
              "M1_I_P": "M1 with I_P (exploratory: I_P not validated)"}
    iv = pd.concat([cov_iv[cov_iv.method.isin(["cvplus", "cvplus_norm"])], cal_iv[cal_iv.method.isin(["ref", "M1_I_P"])]],
                   ignore_index=True)
    iv["wz"] = iv.hi_z - iv.lo_z
    iv.drop(columns=[c for c in iv.columns if c.startswith(("bin_", "flag_"))]).to_parquet(an / "intervals_transfer.parquet", index=False)
    check = None
    if not args.smoke:   # the as-observed intervals must equal those of the saved A3.1 and A3.3 runs
        check = {}
        for name, stage, d in (("A3.1 coverage run", "coverage", cov_iv), ("A3.3 calib run", "calib", cal_iv)):
            last = sorted((Path(args.units_dir) / "analysis" / stage).iterdir())[-1]
            sv = pd.read_parquet(last / "intervals.parquet")
            sv = sv[sv.family == "obs"]
            key = ["repeat", "fold", "sample_index", "element", "method", "alpha"]
            mm = d[d.family == "obs"].merge(sv, on=key, suffixes=("", "_saved"))
            assert len(mm) == len(sv) == int((d.family == "obs").sum()), name
            check[f"{name} ({A.rel(last)})"] = float(max(np.abs(mm.lo_z - mm.lo_z_saved).max(), np.abs(mm.hi_z - mm.hi_z_saved).max()))
        if max(check.values()) > 1e-12:
            raise SystemExit(f"the as-observed intervals differ from the saved runs: {check}")
    n_inf = int((~np.isfinite(iv.wz)).sum())
    # transfer: width ratio and coverage
    g = (iv.groupby(["element", "method", "alpha", "family", "level", "repeat"], observed=True)
         .agg(wz=("wz", "mean"), w=("w", "mean")).reset_index())
    ob = g[g.family == "obs"][["element", "method", "alpha", "repeat", "wz", "w"]].rename(columns={"wz": "wz_obs", "w": "w_obs"})
    g = g.merge(ob, on=["element", "method", "alpha", "repeat"])
    g["ratio"] = g.wz / g.wz_obs
    Wt = (g[g.family == "lob"].groupby(["element", "method", "alpha", "level"], observed=True)
          .agg(ratio=("ratio", "mean"), width_z=("wz", "mean"), width_mgkg=("w", "mean")).reset_index())
    Wt["soil"], Wt["smc"] = Wt.level.str[1].astype(int), Wt.level.str.split("v").str[1].astype(int)
    Wt.to_csv(an / "c_width_transfer.csv", index=False)
    _, cm = A.pool(A.with_subsets(iv), ["element", "method", "alpha", "family", "level", "subset"])
    cm.to_csv(an / "elob_coverage.csv", index=False)
    # direct
    Wl = pd.concat(lab_rows, ignore_index=True)
    Wd = (Wl.groupby(["element", "method", "assumed_s2_group", "alpha", "row", "soil", "smc"], observed=True)
          .agg(ratio=("ratio", "mean"), ratio_min_fold=("ratio", "min"), ratio_max_fold=("ratio", "max"),
               width_z=("width_z", "mean"), sigma_ratio=("sigma_ratio", "mean"), n_inf=("width_z", lambda x: int((~np.isfinite(x)).sum())))
          .reset_index())
    Wd.to_csv(an / "c_width_direct.csv", index=False)
    rows_c = []
    for t in EL:
        for meth, mname in keep_m.items():
            for grp in (["-"] if meth.startswith("cvplus") else A.S2_ORDER):
                q = Wd[(Wd.element == t) & (Wd.method == meth) & (Wd.assumed_s2_group == grp) & np.isclose(Wd.alpha, 0.1)]
                x = Wt[(Wt.element == t) & (Wt.method == meth) & np.isclose(Wt.alpha, 0.1)]
                row = {"Element": t, "Method": mname.split(" (")[0],
                       "Calibration used for the laboratory spectra": {"-": "all plots", "s2_full": "S2 full-mask group",
                                                                       "s2_1px": "S2 one-pixel group"}[grp],
                       "Direct, at ~23 vol%, by soil": " / ".join(f"{float(q[q.row == n23[s]].ratio.iloc[0]):.2f}" for s in soils),
                       "Direct, largest over the whole range, by soil": " / ".join(
                           f"{float(q[q.soil == s].ratio.max()):.2f}" for s in soils),
                       "Direct, smallest over the whole range, by soil": " / ".join(
                           f"{float(q[q.soil == s].ratio.min()):.2f}" for s in soils),
                       "Transfer, at 23 vol%: mean of the four soils / Entisol":
                           f"{float(x[x.smc == 23].ratio.mean()):.3f} / {float(x[(x.smc == 23) & (x.soil == 4)].ratio.iloc[0]):.3f}",
                       "_t": t, "_meth": meth, "_grp": grp,
                       "_dir_max": float(q.ratio.max()), "_dir_min": float(q.ratio.min()),
                       "_tr23": float(x[x.smc == 23].ratio.mean())}
                rows_c.append(row)
    Sc = pd.DataFrame(rows_c)
    Sc.drop(columns=[c for c in Sc.columns if c.startswith("_")]).to_csv(an / "c_width_summary.csv", index=False)
    # E_Lob coverage, 90%, overall
    q = cm[(cm.subset == "all") & np.isclose(cm.alpha, 0.1)].copy()
    rows_e = []
    for t in EL:
        for meth, mname in keep_m.items():
            x = q[(q.element == t) & (q.method == meth)]
            ob_ = x[x.family == "obs"].iloc[0]
            lob = x[x.family == "lob"].assign(soil=lambda d: d.level.str[1].astype(int), smc=lambda d: d.level.str.split("v").str[1].astype(int))
            row = {"Element": t, "Method": mname.split(" (")[0], "As observed": A.cell(ob_)}
            for v in SMC_LEVELS:
                xv = lob[lob.smc == v]
                row[f"{v} vol%: mean of the four soils (cells below nominal)"] = f"{float(xv.coverage.mean()):.3f} ({int((xv.verdict == 'below').sum())} of {len(xv)})"
            e23 = lob[(lob.smc == 23) & (lob.soil == 4)].iloc[0]
            row["23 vol%, Entisol alone [95% CI]"] = A.cell(e23)
            row["_cov23"], row["_t"], row["_meth"] = float(lob[lob.smc == 23].coverage.mean()), t, meth
            rows_e.append(row)
    Se = pd.DataFrame(rows_e)
    Se.drop(columns=[c for c in Se.columns if c.startswith("_")]).to_csv(an / "elob_coverage_summary.csv", index=False)

    hide = lambda T: T[[c for c in T.columns if not c.startswith("_")]]  # noqa: E731
    L = ["# A3.5 Lobell & Asner (2002): (b) prediction drift and (c) interval width against moisture; E_Lob coverage", "",
         f"hv2bench {__version__}, git {git_info(ROOT)['git_hash']}. Tag prereg-v1-a3. No fit: every prediction is made with "
         f"a saved fitted model; each of the {len(LU)} models reproduced its stored as-observed predictions (max "
         f"|difference| {reload_max:.1e} mg/kg). **Only drift and relative width are reported; the predicted mg/kg values "
         "for the laboratory soils are not reported or interpreted.**"
         + (" **SMOKE RUN: labels permuted, repeat 0 only; coverage means nothing (drift and width use no label).**" if args.smoke else ""),
         "", LIMIT, "",
         f"Usable: 4 soils, {len(meta)} spectra ({', '.join(f'{sname[s]} {int((meta.soil == s).sum())}' for s in soils)}), "
         "none excluded; the driest spectrum of each soil is at SMC 0. Transfer levels 5, 9, 16, 23 vol% lie inside the "
         f"measured range of every soil ({len(levels)} of 16 soil × level copies used; none skipped). Measured level nearest "
         "23 vol%: " + ", ".join(f"{sname[s]} {meta.smc[n23[s]]:g}" for s in soils) + ".", "",
         "## (b) Drift, direct route: laboratory spectra given to the models (repeat 0, five fold models)", "",
         "D = percent change of the prediction relative to the same soil's driest spectrum (mean of the log difference "
         "over the five fold models). Soil columns: D at the measured level nearest 23 vol%. Soil order in the "
         "'by soil' columns: " + " / ".join(sname[s].split()[-1] for s in soils) + ". S2 input: S2A responses.", "",
         md_table(hide(Sd)), "", "Per soil and level (and the range over the five fold models): b_drift_direct.csv.", "",
         "## (b) Drift, transfer route: Lobell-transfer copies of the HYPERVIEW2 plots (repeat 0; every plot once)", "",
         "D = percent change relative to the same plot as observed, mean over the 1,876 plots.", "", md_table(hide(St)), "",
         "Per soil, level and S2 group: b_drift_transfer.csv.", "",
         "## (c) Width of the 90% interval relative to the driest state (target space; main model B, "
         f"{5 * len(ctx['reps'])} folds)", "",
         "Direct: width at a level / width at the same soil's driest spectrum (per fold, mean over the folds). A "
         "laboratory spectrum has no S2 group, so the reference method and M1 are shown under each group's calibration. "
         "Transfer: mean width of the copies / mean as-observed width of the same plots. Registered in A3.5 (c): the "
         "reference method and M1. Plain and normalised CV+ were asked for by the user (13 Nov 2026). Infinite widths: "
         f"{n_inf} (transfer), {int(Wd.n_inf.sum())} (direct).", "", md_table(hide(Sc)), "",
         "80% intervals and every level: c_width_direct.csv, c_width_transfer.csv.", "",
         "## E_Lob: coverage of the 90% interval on the transfer copies (label unchanged; descriptive)", "",
         "Pooled within a repeat, mean over the repeats, CI as in A3.1. Mark: ↓ CI below nominal, ↑ above, · contains "
         "nominal. **The A3.3 success rule and the A3.4 flag check have not been applied to E_Lob.** M1 is exploratory "
         "(I_P not validated).", "", md_table(hide(Se)), "", "Per soil, level and S2 group: elob_coverage.csv.", "",
         ("Check: the as-observed intervals computed here equal those of the saved runs, max |difference| "
          + "; ".join(f"{k}: {v:.1e}" for k, v in check.items()) + ".") if check else "", ""]
    (an / "table.md").write_text("\n".join(L), encoding="utf-8")
    sd = Sd.set_index(["_m", "Element"])
    st = St.set_index(["_m", "Element"])
    s = "; ".join(f"{m} {t}: direct largest |D| {sd.loc[(m, t), '_whole']:.0f}%, transfer D at 23 vol% {st.loc[(m, t), '_d23']:+.1f}%"
                  for m in MODELS for t in EL)
    return {"check_obs_intervals": check, "reload_max_abs_diff": reload_max, "n_inf_transfer": n_inf,
            "drift_direct": hide(Sd).to_dict("records"), "drift_transfer": hide(St).to_dict("records"),
            "width": hide(Sc).to_dict("records"), "elob_coverage": hide(Se).to_dict("records"),
            "summary": "A3.5 (b) drift: " + s}


# ============================================================================ lobdesc: A3.5 follow-up (descriptive)
def model_preds(ctx, LU, m, f, key):
    """(n, 2) Cu and Zn predictions (mg/kg) of the repeat-0 fold model f: key = 'obs' or a transfer level."""
    if m == "B":
        u = load_unit(ctx["units"] / f"B__r0f{f}__full.npz") if key == "obs" else LU[f"B__r0f{f}__full"]
        return np.stack([u[f"{t}__raw_te" + ("" if key == "obs" else f"@lob@{key}")] for t in EL], 1)
    if key == "obs":
        return load_unit(ctx["units"] / f"{m}__r0f{f}.npz")["P@clean@-"][:, JJ]
    return LU[f"{m}__r0f{f}"][f"P@lob@{key}"]


def lv(level):
    """"s4v23" -> (soil 4, 23 vol%). v0.15: soil via analysis_v10_a7.soil_of (was int(level[1]), one digit only)."""
    from analysis_v10_a7 import soil_of   # imported here: analysis_v10_a7 imports this module
    return soil_of(level), int(level.split("v")[1])


def check_obs(args, frames):
    """The as-observed intervals must equal those of the saved A3.1 / A3.3 runs. frames: {stage: frame}."""
    out = {}
    for stage, d in frames.items():
        last = sorted((Path(args.units_dir) / "analysis" / stage).iterdir())[-1]
        sv = pd.read_parquet(last / "intervals.parquet")
        sv = sv[sv.family == "obs"]
        key = ["repeat", "fold", "sample_index", "element", "method", "alpha"]
        mm = d[d.family == "obs"].merge(sv, on=key, suffixes=("", "_saved"))
        assert len(mm) == len(sv) == int((d.family == "obs").sum()), stage
        out[A.rel(last)] = float(max(np.abs(mm.lo_z - mm.lo_z_saved).max(), np.abs(mm.hi_z - mm.hi_z_saved).max()))
    if max(out.values()) > 1e-12:
        raise SystemExit(f"the as-observed intervals differ from the saved runs: {out}")
    return out


METH4 = {"cvplus": "plain CV+", "cvplus_norm": "normalised CV+", "ref": "reference method", "M1_I_P": "M1 with I_P (exploratory)"}


def stage_lobdesc(args, an, ctx):
    b, folds = ctx["b"], ctx["folds"]
    Lb = lob_setup(b)
    LU = load_lob_units(args, ctx, Lb)
    meta = Lb["meta"]
    levels = list(Lb["factors"])
    soils = sorted(Lb["dry"])
    sname = {s: meta.Name[meta.soil == s].iloc[0].split()[-1] for s in soils}
    lg = lambda P: np.log(np.maximum(P, 1e-12))  # noqa: E731
    # ---- (a) mean absolute per-plot change, transfer route (repeat 0; every plot once; no label)
    rows = []
    for m in MODELS:
        for lvl in levels:
            d = np.concatenate([lg(model_preds(ctx, LU, m, f, lvl)) - lg(model_preds(ctx, LU, m, f, "obs")) for f in range(5)])
            assert len(d) == len(folds[0])
            s, v = lv(lvl)
            for j, t in enumerate(EL):
                x = np.abs(d[:, j])
                rows.append(dict(model=m, element=t, soil=s, smc=v, n=len(x), mean_abs_log=float(x.mean()),
                                 mean_abs_pct=float(100 * np.expm1(x.mean())), median_abs_pct=float(100 * np.expm1(np.median(x))),
                                 p90_abs_pct=float(100 * np.expm1(np.percentile(x, 90))),
                                 mean_signed_pct=float(100 * np.expm1(d[:, j].mean()))))
    Ab = pd.DataFrame(rows)
    Ab.to_csv(an / "a_abs_change.csv", index=False)
    ta, tas = [], []
    for m in MODELS:
        for t in EL:
            q = Ab[(Ab.model == m) & (Ab.element == t)]
            mean4 = q.groupby("smc").mean_abs_pct.mean()
            ta.append({"Model": A.A38[m].split(" (")[0], "Element": t, **{f"{v} vol%": float(mean4[v]) for v in SMC_LEVELS},
                       "_m": m})
            tas.append({"Model": A.A38[m].split(" (")[0], "Element": t,
                        **{f"{v} vol%": " / ".join(f"{float(q[(q.smc == v) & (q.soil == s)].mean_abs_pct.iloc[0]):.1f}" for s in soils)
                           for v in SMC_LEVELS}})
    Ta, Tas = pd.DataFrame(ta), pd.DataFrame(tas)
    # ---- (b) coverage and width of the 90% interval on the transfer copies, by S2 group
    CI, o, _ = lob_index(b, Lb)
    conds = [("obs", "-")] + [("lob", lvl) for lvl in levels]
    cal_iv, cov_iv = lob_frames(ctx, LU, CI, o, conds)
    check = None if args.smoke else check_obs(args, {"coverage": cov_iv, "calib": cal_iv})
    iv = pd.concat([cov_iv[cov_iv.method.isin(["cvplus", "cvplus_norm"])], cal_iv[cal_iv.method.isin(["ref", "M1_I_P"])]],
                   ignore_index=True)
    iv["wz"] = iv.hi_z - iv.lo_z
    keys = ["element", "method", "alpha", "family", "level", "subset"]
    ivs = A.with_subsets(iv)
    _, cm = A.pool(ivs, keys)
    wz = ivs.groupby(keys + ["repeat"], observed=True).wz.mean().groupby(keys, observed=True).mean().rename("width_z").reset_index()
    cm = cm.merge(wz, on=keys)
    ob = cm[cm.family == "obs"][["element", "method", "alpha", "subset", "width", "width_z"]].rename(
        columns={"width": "width_obs", "width_z": "width_z_obs"})
    cm = cm.merge(ob, on=["element", "method", "alpha", "subset"])
    cm["width_ratio"], cm["width_z_ratio"] = cm.width / cm.width_obs, cm.width_z / cm.width_z_obs
    lob = cm[cm.family == "lob"].copy()
    lob["soil"], lob["smc"] = lob.level.str[1].astype(int), lob.level.str.split("v").str[1].astype(int)
    cm.to_csv(an / "b_coverage_width_by_s2.csv", index=False)
    tb = []
    for a, nom in ((0.1, "90%"),):
        for t in EL:
            for meth, mname in METH4.items():
                for sub in ("s2_full", "s2_1px", "all"):
                    x = lob[(lob.element == t) & (lob.method == meth) & np.isclose(lob.alpha, a) & (lob.subset == sub)]
                    ob_ = cm[(cm.family == "obs") & (cm.element == t) & (cm.method == meth) & np.isclose(cm.alpha, a) & (cm.subset == sub)].iloc[0]
                    row = {"Element": t, "Method": mname.split(" (")[0], "Plots": A.SUBSETS[sub], "As observed": f"{ob_.coverage:.3f}"}
                    for v in SMC_LEVELS:
                        xv = x[x.smc == v]
                        row[f"{v} vol%"] = (f"{float(xv.coverage.mean()):.3f} ({float(xv.width_ratio.mean()):.2f}×; "
                                           f"{int((xv.verdict == 'below').sum())}↓ {int((xv.verdict == 'above').sum())}↑)")
                    row.update(_t=t, _meth=meth, _sub=sub, _c5=float(x[x.smc == 5].coverage.mean()), _c23=float(x[x.smc == 23].coverage.mean()),
                               _w23=float(x[x.smc == 23].width_ratio.mean()))
                    tb.append(row)
    Tb = pd.DataFrame(tb)
    hide = lambda T: T[[c for c in T.columns if not c.startswith("_")]]  # noqa: E731
    L = ["# A3.5 follow-up (descriptive): per-plot change and S2-group split on the Lobell-transfer copies", "",
         f"hv2bench {__version__}, git {git_info(ROOT)['git_hash']}. Tags prereg-v1-a3, prereg-v1-a3-elob. From the saved "
         "prediction units only (results/v0.8/a3/lob_units; no fit, no new prediction)."
         + (" **SMOKE RUN: labels permuted, repeat 0 only; coverage means nothing.**" if args.smoke else ""), "", LIMIT, "",
         "## (a) Transfer route: mean absolute change of the prediction per plot (%), mean of the four soils", "",
         "Repeat 0, five fold models, every plot once (n = 1,876). Per plot d = log prediction of the copy − log "
         "as-observed prediction; the table gives 100·(exp(mean |d|) − 1). No label is used.", "", md_table(hide(Ta), ".1f"), "",
         "By soil (" + " / ".join(sname[s] for s in soils) + "):", "", md_table(Tas), "",
         "Median, 90th percentile and the signed mean: a_abs_change.csv.", "",
         "## (b) Transfer copies: coverage of the 90% interval and width relative to as observed, by S2 group", "",
         f"Main model B, {5 * len(ctx['reps'])} folds. Cell = mean of the four soils of the coverage (pooled within a repeat, mean "
         "over repeats); in brackets the mean width in mg/kg relative to the as-observed width of the same plots and "
         "method, and how many of the four soil cells have a Clopper–Pearson CI below (↓) or above (↑) 0.90. M1 is "
         "exploratory (I_P not validated).", "", md_table(hide(Tb)), "",
         "Per soil, 80% intervals and target-space widths: b_coverage_width_by_s2.csv.", "",
         ("Check: the as-observed intervals equal those of the saved runs, max |difference| "
          + "; ".join(f"{k}: {v:.1e}" for k, v in check.items()) + ".") if check else "", ""]
    (an / "table.md").write_text("\n".join(L), encoding="utf-8")
    g = Ta.set_index(["_m", "Element"])
    return {"check_obs_intervals": check, "abs_change": hide(Ta).to_dict("records"), "coverage_by_s2": hide(Tb).to_dict("records"),
            "summary": "A3.5 follow-up: mean |change| per plot at 23 vol% (mean of four soils): "
                       + "; ".join(f"{m} Cu {g.loc[(m, 'Cu'), '23 vol%']:.1f}%, Zn {g.loc[(m, 'Zn'), '23 vol%']:.1f}%" for m in MODELS)}


# ============================================================================ elob: A3.3 and A3.4 on E_Lob
def stage_elob(args, an, ctx):
    """Layout of the amendment tagged prereg-v1-a3-elob: 3 index bins (edges of the Kubelka-Munk run) x the four
    transfer levels, the four soils pooled within a level; an empty cell counts as a miss; per soil descriptive."""
    b = ctx["b"]
    Lb = lob_setup(b)
    LU = load_lob_units(args, ctx, Lb)
    meta = Lb["meta"]
    levels = list(Lb["factors"])
    assert len(levels) == 16
    soils = sorted(Lb["dry"])
    sname = {s: meta.Name[meta.soil == s].iloc[0].split()[-1] for s in soils}
    CI, o, _ = lob_index(b, Lb)
    status = A.index_validation(A.cond_index(b), b.s2_single_pixel())[3]
    validated = bool(status["I_P"]["V2"])
    conds = [("obs", "-")] + [("lob", lvl) for lvl in levels]
    iv, _ = lob_frames(ctx, LU, CI, o, conds, coverage=False)
    check = None if args.smoke else check_obs(args, {"calib": iv})
    is_lob = iv.family == "lob"
    iv["soil"] = np.where(is_lob, iv.level.str[1], "0").astype(int)
    iv["smc"] = np.where(is_lob, iv.level.str.split("v").str[1], "0").astype(int)
    iv.drop(columns=[c for c in iv.columns if c.startswith("flag_")]).to_parquet(an / "intervals.parquet", index=False)
    lob = iv[is_lob]
    nrep = len(ctx["reps"])
    _, ov = A.pool(iv, ["element", "method", "alpha", "family", "smc"])          # soils pooled within a level
    ov.to_csv(an / "coverage_by_level.csv", index=False)
    ovi = ov.set_index(["element", "method", "alpha", "family", "smc"])
    km_rule = None
    if not args.smoke:
        last = sorted((Path(args.units_dir) / "analysis" / "calib").iterdir())[-1]
        km_rule = pd.read_csv(last / "a33_rule.csv").set_index(["method", "Element", "Nominal"])
    rule, cells_out, soil_rows = [], [], []
    for meth, (mname, idx) in A.CAL_METHODS.items():
        d = lob[lob.method == meth].assign(bin=lambda x: x[f"bin_{idx}"])
        _, cm = A.pool(d, ["element", "alpha", "smc", "bin"])
        cells_out.append(cm.assign(method=meth))
        _, cs = A.pool(d, ["element", "alpha", "soil", "smc", "bin"])
        for t in EL:
            for a in (0.1, 0.2):
                nomtxt = f"{round(100 * (1 - a))}%"
                c = cm[(cm.element == t) & np.isclose(cm.alpha, a)]
                n_at, worst = int((c.verdict == "at").sum()), float(c.coverage.min())
                ok_a = bool(n_at >= A.A_CELLS and worst >= (1 - a) - A.A_GAP)          # an empty cell has no CI: a miss
                w_obs = float(ovi.loc[(t, meth, a, "obs", 0)].width / ovi.loc[(t, "ref", a, "obs", 0)].width)
                wk = [float(ovi.loc[(t, meth, a, "lob", v)].width) for v in SMC_LEVELS]
                wr = [float(ovi.loc[(t, "ref", a, "lob", v)].width) for v in SMC_LEVELS]
                w_lob = float(np.mean(wk) / np.mean(wr))
                ok_b = bool(w_obs <= A.B_OBS and w_lob <= A.B_KM)
                bad = c[(c.verdict != "at") | (c.coverage < (1 - a) - A.A_GAP)]
                row = {"method": meth, "Method": mname, "Element": t, "Nominal": nomtxt, "non-empty cells (of 12)": int(len(c)),
                       "(a) cells with CI containing nominal (need ≥ 11 of 12)": n_at,
                       "cells below / conservative": f"{int((c.verdict == 'below').sum())} / {int((c.verdict == 'above').sum())}",
                       "(a) lowest cell coverage": worst, "(a)": "met" if ok_a else "NOT met",
                       "(b) width × reference, E_obs (≤ 1.25)": w_obs, "(b) width × reference, E_Lob (≤ 2.0)": w_lob,
                       "(b)": "met" if ok_b else "NOT met", "E_Lob: (a) and (b)": "met" if (ok_a and ok_b) else "NOT met",
                       "E_KM: (a) and (b) (earlier run)": km_rule.loc[(meth, t, nomtxt), "(a) and (b)"] if km_rule is not None else "",
                       "cells that miss": "; ".join(f"{int(x.smc)} vol% bin {int(x.bin) + 1}: {A.cell(x)}" for x in bad.itertuples()) or "none"}
                rule.append(row)
                for s in soils:
                    q = cs[(cs.element == t) & np.isclose(cs.alpha, a) & (cs.soil == s)]
                    soil_rows.append({"method": meth, "Method": mname.split(" (")[0], "Element": t, "Nominal": nomtxt, "Soil": f"{s} {sname[s]}",
                                      "non-empty cells (of 12)": int(len(q)), "cells with CI containing nominal": int((q.verdict == "at").sum()),
                                      "below / above": f"{int((q.verdict == 'below').sum())} / {int((q.verdict == 'above').sum())}",
                                      "lowest cell coverage": float(q.coverage.min()),
                                      "overall coverage, 5 / 9 / 16 / 23 vol%": " / ".join(
                                          f"{float(d[(d.element == t) & np.isclose(d.alpha, a) & (d.soil == s) & (d.smc == v)].groupby('repeat')['cov'].mean().mean()):.3f}"
                                          for v in SMC_LEVELS)})
    Rule, Cells, Soil = pd.DataFrame(rule), pd.concat(cells_out, ignore_index=True), pd.DataFrame(soil_rows)
    Rule.to_csv(an / "a33_rule_elob.csv", index=False)
    Cells.to_csv(an / "a33_cells_elob.csv", index=False)
    Soil.to_csv(an / "a33_per_soil_elob.csv", index=False)
    verdict = {t: Rule[(Rule.method == "M1_I_P") & (Rule.Element == t) & (Rule.Nominal == "90%")].iloc[0]["E_Lob: (a) and (b)"] for t in EL}
    # cells of M1 with I_P at 90%
    c90 = Cells[(Cells.method == "M1_I_P") & np.isclose(Cells.alpha, 0.1)]
    r90 = Cells[(Cells.method == "ref") & np.isclose(Cells.alpha, 0.1)].set_index(["element", "smc", "bin"])
    Tc = pd.DataFrame([{"Element": x.element, "Level (vol%)": int(x.smc), "Index bin (1 = driest)": int(x.bin) + 1,
                        "Copies per repeat": float(x.n), "M1 with I_P": A.cell(x),
                        "reference method": A.cell(r90.loc[(x.element, x.smc, x.bin)])} for x in c90.sort_values(["element", "smc", "bin"]).itertuples()])
    # ---- A3.4 flag on E_Lob
    ref90 = lob[(lob.method == "ref") & np.isclose(lob.alpha, 0.1)]
    flag_rows, flag_rule, soil_flag = [], [], []
    for n in A.USED_IDX:
        d = ref90.assign(flag=ref90[f"flag_{n}"])
        _, fm = A.pool(d, ["element", "alpha", "smc", "flag"])
        for t in EL:
            ok_all = True
            for v in SMC_LEVELS:
                c = fm[(fm.element == t) & (fm.smc == v)].set_index("flag")
                un, fl = (c.loc[False] if False in c.index else None), (c.loc[True] if True in c.index else None)
                n_fl = float(fl.n) * float(fl.repeats) / nrep if fl is not None else 0.0
                i_ok = bool(un is not None and un.coverage >= A.F_UNFLAGGED)
                ii_app = bool(fl is not None and n_fl >= A.F_MIN)
                ii_ok = bool((not ii_app) or (un is not None and un.coverage - fl.coverage >= A.F_GAP))
                ok_all &= i_ok and ii_ok
                tot = n_fl + (float(un.n) * float(un.repeats) / nrep if un is not None else 0.0)
                flag_rows.append({"index": n, "Element": t, "Level (vol%)": v, "flag rate": n_fl / tot, "flagged per repeat": n_fl,
                                  "coverage, unflagged [95% CI]": A.cell(un) if un is not None else "no unflagged copy",
                                  "coverage, flagged [95% CI]": A.cell(fl) if fl is not None else "none flagged",
                                  "(i) unflagged ≥ 0.85": "met" if i_ok else "NOT met",
                                  "(ii) flagged ≥ 0.05 lower": ("met" if ii_ok else "NOT met") if ii_app else "n/a (< 50 flagged)"})
            flag_rule.append({"index": n, "Element": t, "Copies flagged (all levels, soils, repeats)": int(d[d.element == t].flag.sum()),
                              "Check on E_Lob": "PASSES" if ok_all else "FAILS"})
            for s in soils:
                dd = d[(d.element == t) & (d.soil == s)]
                soil_flag.append({"index": n, "Element": t, "Soil": f"{s} {sname[s]}", "flag rate": float(dd.flag.mean()),
                                  "coverage, 5 / 9 / 16 / 23 vol%": " / ".join(
                                      f"{float(dd[dd.smc == v].groupby('repeat')['cov'].mean().mean()):.3f}" for v in SMC_LEVELS)})
    Flag, FRule, SFlag = pd.DataFrame(flag_rows), pd.DataFrame(flag_rule), pd.DataFrame(soil_flag)
    Flag.to_csv(an / "a34_flag_levels_elob.csv", index=False)
    FRule.to_csv(an / "a34_flag_rule_elob.csv", index=False)
    SFlag.to_csv(an / "a34_flag_per_soil_elob.csv", index=False)
    n_flag = int(sum(int(ref90[f"flag_{n}"].sum()) for n in A.USED_IDX))
    show = [c for c in Rule.columns if c != "method"]
    cap = ("**I_P is not validated (A3.2 V2 fails): A3.3 and A3.4 are exploratory on E_Lob as on E_KM. No success is claimed, "
           "whatever the rules below give.**" if not validated else "I_P passed V2.")
    L = ["# A3.3 and A3.4 on E_Lob (Lobell-transfer copies): main model B (saved predictions, no fit)", "",
         f"hv2bench {__version__}, git {git_info(ROOT)['git_hash']}. Tags prereg-v1-a3 and prereg-v1-a3-elob (cell layout). "
         "Calibration exactly as in the Kubelka–Munk run (MARMIT copies only; same bin edges, β, τ). Cells: 3 index bins "
         "× the transfer levels 5, 9, 16, 23 vol%, **the four soils pooled within each level**; an empty cell counts as a "
         "miss. Coverage pooled within a repeat, mean over the repeats, mean of the Clopper–Pearson bounds. Mark: ↓ "
         "below, ↑ above (conservative), · CI contains nominal. Infinite bounds: "
         f"{int(iv.inf.sum())}." + (" **SMOKE RUN: labels permuted, repeat 0 only; the numbers mean nothing.**" if args.smoke else ""),
         "", cap, "",
         "**Seen before this run:** the overall coverage of the transfer copies per soil and level (A3.5 run), as stated "
         "in the amendment.", "",
         "Limitation: with the soils pooled each test plot enters a level four times; these copies are not "
         "independent, so the CIs are narrower than they should be and rule (a) is harder to meet than on E_KM. "
         + LIMIT, "",
         "## A3.3 success rule on E_Lob", "", md_table(Rule[show]), "",
         "**Rule for M1 with I_P at 90% on E_Lob: " + "; ".join(f"{t} {verdict[t]}" for t in EL) + ".** Exploratory.", "",
         "## Cells of M1 with I_P at 90% (coverage [95% CI]), with the reference method on the same cells", "", md_table(Tc, ".0f"), "",
         "## Per soil (descriptive only; not part of the rule)", "",
         md_table(Soil[(Soil.method.isin(["M1_I_P", "ref"])) & (Soil.Nominal == "90%")].drop(columns="method")), "",
         "All methods and 80%: a33_per_soil_elob.csv.", "",
         "## A3.4 flag on E_Lob (reference method, 90%; τ from the MARMIT calibration copies)", "",
         f"τ = +∞ in every fold and S2 group (Kubelka–Munk run), so no copy can be flagged: {n_flag} flagged copies in "
         "total. The check below is therefore empty: (ii) never applies and (i) is the overall coverage per level.", "",
         md_table(FRule), "", "Per level (I_P):", "", md_table(Flag[Flag["index"] == "I_P"].drop(columns="index")), "",
         "Per soil (I_P; descriptive):", "", md_table(SFlag[SFlag["index"] == "I_P"].drop(columns="index")), "",
         ("Check: the as-observed intervals equal those of the saved A3.3 run, max |difference| "
          + "; ".join(f"{k}: {v:.1e}" for k, v in check.items()) + ".") if check else "", ""]
    (an / "table.md").write_text("\n".join(L), encoding="utf-8")
    fl = FRule[FRule["index"] == "I_P"].set_index("Element")["Check on E_Lob"].to_dict()
    return {"I_P_V2": validated, "check_obs_intervals": check, "a33_rule_M1_I_P_90_E_Lob": verdict, "rule": Rule.to_dict("records"),
            "flag_rule": FRule.to_dict("records"), "flagged_copies": n_flag,
            "summary": "A3.3 rule on E_Lob (M1, I_P, 90%; soils pooled): " + ", ".join(f"{t} {v}" for t, v in verdict.items())
                       + f"; A3.4 flag on E_Lob: {n_flag} copies flagged, check " + ", ".join(f"{t} {v}" for t, v in fl.items())
                       + " (empty); exploratory (I_P not validated)"}


# ============================================================================ bands: B's highest band; file end
def stage_bands(args, an, ctx):
    """Inputs only: which PRISMA bands B uses, and how much of each band's response lies outside the file grid."""
    from hv2bench.features_invariant import transform_prisma
    b = ctx["b"]
    Lb = lob_setup(b)
    wl, wp = Lb["wl"], b.wl["prisma"]
    keep = b_input_bands(len(wp))
    fw = O.local_spacing(wp)
    sig = fw / (2 * np.sqrt(2 * np.log(2)))
    hi = stats.norm.sf((wl[-1] + 0.5 - wp) / sig)          # share of the untruncated Gaussian beyond the last file value
    lo = stats.norm.cdf((wl[0] - 0.5 - wp) / sig)
    audit = np.zeros(len(wp), bool)
    audit[PRISMA_DROP_AUDIT] = True
    picks = {}
    for p in sorted(ctx["units"].glob("B__r*f*__*.npz")):
        info = json.loads(str(load_unit(p)["info"]))
        for t in EL:
            picks.setdefault(t, []).extend(info[t]["bands"])
    zero = {k: float(np.abs(transform_prisma(Lb["Rp"], wp, k)[:, audit]).max()) for k in ("clr", "sgd1")}
    top = int(np.where(keep)[0].max())
    rows = []
    for j in range(len(wp) - 8, len(wp)):
        rows.append({"Band": j, "Centre (nm)": float(wp[j]), "FWHM used (nm)": float(fw[j]),
                     "Share of the response beyond 2490 nm": f"{hi[j]:.1e}",
                     "Input of B and augmentation only": "yes" if keep[j] else "no (removed by the A3.0 rule)",
                     "In + CLR and + SG derivative": "set to 0 by the transform" if audit[j] else "used",
                     "Handling in the direct route": ("response cut at the end of the file and renormalised; the band reaches no model"
                                                      if audit[j] else "none needed")})
    T = pd.DataFrame(rows)
    T.to_csv(an / "bands_at_file_end.csv", index=False)
    pd.DataFrame({"band": np.arange(len(wp)), "centre_nm": wp, "fwhm_nm": fw, "share_beyond_file_end": hi, "share_below_file_start": lo,
                  "input_of_B": keep, "audit_list": audit}).to_csv(an / "all_bands.csv", index=False)
    S2 = pd.DataFrame([{"S2 responses": k, "Largest share of a band's response outside 350–2490 nm": f"{max(v):.1e}",
                        "Band": S2_COLS[int(np.argmax(v))]} for k, v in Lb["outside"].items()])
    used = np.where(keep)[0]
    L = ["# Highest PRISMA band of B and band responses at the end of the laboratory file (inputs only)", "",
         f"hv2bench {__version__}, git {git_info(ROOT)['git_hash']}. Laboratory grid {wl[0]:g}–{wl[-1]:g} nm (1 nm). PRISMA "
         "responses: Gaussian, FWHM = local band spacing (A1.4), evaluated on the file grid and renormalised to sum 1 "
         "(hv2bench/hv2bench/ossl.py, gaussian_srf). Share beyond 2490 nm = the part of the untruncated Gaussian above "
         "2490.5 nm.", "",
         f"- **Highest band in B's Cu and Zn input: band {top} ({wp[top]:.1f} nm)**; {int(keep.sum())} input bands. Highest band "
         "picked as a raw band in any of the 90 saved B fits: "
         + ", ".join(f"{t} band {max(v)} ({wp[max(v)]:.1f} nm)" for t, v in picks.items()) + ".",
         f"- Largest share of a response beyond 2490 nm among B's {int(keep.sum())} input bands: {hi[used].max():.1e} (band "
         f"{int(used[np.argmax(hi[used])])}). Below 350 nm: {lo.max():.1e} at most (any band).",
         f"- Bands with more than 1e-6 of their response beyond 2490 nm: {', '.join(str(j) for j in np.where(hi > 1e-6)[0]) or 'none'}. "
         "All are on the audit list (226–229): B and augmentation only never read them, and the CLR and SG-derivative "
         f"transforms set them to 0 (largest absolute value after the transform on the 41 spectra: CLR {zero['clr']:.1e}, SG "
         f"{zero['sgd1']:.1e}).", "", md_table(T, ".1f"), "", "Sentinel-2 responses (response-weighted mean on the file grid):", "",
         md_table(S2), ""]
    (an / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {"highest_input_band": top, "highest_input_nm": float(wp[top]), "max_share_beyond_among_inputs": float(hi[used].max()),
            "bands_with_share_over_1e-6": np.where(hi > 1e-6)[0].tolist(), "zero_after_transform": zero,
            "highest_pick": {t: int(max(v)) for t, v in picks.items()},
            "summary": f"highest PRISMA band in B's input: {top} ({wp[top]:.1f} nm); largest share of an input band's response "
                       f"beyond 2490 nm {hi[used].max():.1e}; bands cut at the file end: "
                       f"{', '.join(str(j) for j in np.where(hi > 1e-6)[0])} (audit list, reach no model)"}


# ============================================================================ lobboot: plot bootstrap (descriptive)
BOOT_N, BOOT_SEED = 2000, 130_000
BOOT_METHODS = {"ref": "reference method", "cvplus": "plain CV+"}


def stage_lobboot(args, an, ctx):
    """95% intervals for the per-S2-group coverage on the transfer copies, from a bootstrap that resamples PLOTS, so
    the four soil copies of a plot (and its three repeats) stay together. Descriptive; not applied to the A3.3 rule.

    Input: the interval frame saved by the lobell stage (the latest folder; with --smoke the permuted-label one).
    Statistic, per element, method, S2 group and level: coverage of the 90% interval, pooled within a repeat and
    averaged over the repeats and the four soils. Every plot occurs once per repeat and soil, so this equals the mean
    over plots of the plot's own share of covered copies; the bootstrap resamples these plot values. Plots are drawn
    with replacement inside each S2 group (group sizes fixed); 'overall' joins the two draws. Percentile interval,
    2,000 resamples, default_rng(130000). Not captured: plots of one repeat share fitted models and folds; plots with
    identical spectra or labels (one CV group) are resampled separately."""
    src = sorted((Path(args.out if args.smoke else args.units_dir) / "analysis" / "lobell").iterdir())[-1]
    iv = pd.read_parquet(src / "intervals_transfer.parquet")
    iv = iv[iv.method.isin(list(BOOT_METHODS)) & np.isclose(iv.alpha, 0.1)]
    g_s2 = ctx["g_s2"]
    n = len(g_s2)
    grp = {"s2_full": np.where(g_s2 == "s2_full")[0], "s2_1px": np.where(g_s2 == "s2_1px")[0]}
    rng = np.random.default_rng(BOOT_SEED)
    draws = {k: v[rng.integers(0, len(v), size=(BOOT_N, len(v)))] for k, v in grp.items()}       # (B, n_group) plot ids
    draws["all"] = np.concatenate([draws["s2_full"], draws["s2_1px"]], 1)
    grp["all"] = np.arange(n)
    nrep = iv.repeat.nunique()
    rows = []
    for (t, meth), d in iv.groupby(["element", "method"], sort=False):
        lob = d[d.family == "lob"].assign(soil=lambda x: x.level.str[1].astype(int), smc=lambda x: x.level.str.split("v").str[1].astype(int))
        stats_ = {("as observed", 0, 0): d[d.family == "obs"]}
        for v in SMC_LEVELS:
            stats_[("mean of the four soils", v, 0)] = lob[lob.smc == v]
            for s in sorted(lob.soil.unique()):
                stats_[("soil", v, int(s))] = lob[(lob.smc == v) & (lob.soil == s)]
        for (what, v, s), q in stats_.items():
            cnt = np.bincount(q.sample_index.values, minlength=n)
            assert (cnt == cnt[0]).all() and cnt[0] == nrep * (4 if what == "mean of the four soils" else 1), (what, v, s)
            c = np.bincount(q.sample_index.values, weights=q["cov"].values.astype(float), minlength=n) / cnt   # per plot
            for sub in ("s2_full", "s2_1px", "all"):
                bs = c[draws[sub]].mean(1)
                lo, hi = np.percentile(bs, [2.5, 97.5])
                rows.append(dict(element=t, method=meth, subset=sub, what=what, smc=v, soil=s, n_plots=len(grp[sub]),
                                 coverage=float(c[grp[sub]].mean()), ci_lo=float(lo), ci_hi=float(hi), boot_sd=float(bs.std(ddof=1))))
    R = pd.DataFrame(rows)
    R["verdict"] = np.where(R.ci_hi < 0.9, "below", np.where(R.ci_lo > 0.9, "above", "at"))
    R.to_csv(an / "bootstrap_coverage.csv", index=False)
    check = None
    if not args.smoke:   # the point values must equal the table of the lobdesc run
        last = sorted((Path(args.units_dir) / "analysis" / "lobdesc").iterdir())[-1]
        ref = pd.read_csv(last / "b_coverage_width_by_s2.csv")
        ref = ref[np.isclose(ref.alpha, 0.1) & (ref.family == "lob")].assign(smc=lambda x: x.level.str.split("v").str[1].astype(int))
        ref = ref.groupby(["element", "method", "subset", "smc"]).coverage.mean().rename("cov_ref").reset_index()
        mm = R[R.what == "mean of the four soils"].merge(ref, on=["element", "method", "subset", "smc"])
        assert len(mm) == int((R.what == "mean of the four soils").sum())
        check = {A.rel(last): float(np.abs(mm.coverage - mm.cov_ref).max())}
        if max(check.values()) > 1e-9:
            raise SystemExit(f"the point values differ from the lobdesc table: {check}")
    cell = lambda q: f"{q.coverage:.3f} [{q.ci_lo:.3f}, {q.ci_hi:.3f}] {A.MARK[q.verdict]}"  # noqa: E731
    tb = []
    for t in EL:
        for meth, mname in BOOT_METHODS.items():
            for sub in ("s2_full", "s2_1px", "all"):
                q = R[(R.element == t) & (R.method == meth) & (R.subset == sub)]
                row = {"Element": t, "Method": mname, "Plots": f"{A.SUBSETS[sub]} ({int(q.n_plots.iloc[0])})",
                       "As observed": cell(q[q.what == "as observed"].iloc[0])}
                for v in SMC_LEVELS:
                    row[f"{v} vol%"] = cell(q[(q.what == "mean of the four soils") & (q.smc == v)].iloc[0])
                tb.append(row)
    T = pd.DataFrame(tb)
    T.to_csv(an / "table_bootstrap.csv", index=False)
    wet = R[(R.what == "mean of the four soils")]
    L = ["# A3.5 follow-up (descriptive): bootstrap intervals for the per-S2-group coverage on the transfer copies", "",
         f"hv2bench {__version__}, git {git_info(ROOT)['git_hash']}. Input: {A.rel(src)}/intervals_transfer.parquet (main model B, "
         f"{5 * nrep} folds; no fit, no new prediction). Coverage of the 90% interval, pooled within a repeat, mean over the "
         "repeats and the four soils. 95% interval: percentile bootstrap that resamples plots with replacement inside each "
         f"S2 group ({BOOT_N} resamples, seed {BOOT_SEED}); a plot's four soil copies and three repeats stay together. Mark: ↓ "
         "interval below 0.90, ↑ above, · contains 0.90."
         + (" **SMOKE RUN: labels permuted, repeat 0 only; the numbers mean nothing.**" if args.smoke else ""), "",
         "**Descriptive only. These intervals are not applied to the A3.3 rule**, whose cells and Clopper–Pearson "
         "intervals stay as registered (tag prereg-v1-a3-elob).", "",
         "Not captured by the bootstrap: the plots of a repeat share fitted models and folds; plots in one CV group "
         "(identical spectra or labels) are resampled separately. " + LIMIT, "", md_table(T), "",
         "Per soil: bootstrap_coverage.csv.", "",
         ("Check: the point values equal the table of the earlier run, max |difference| "
          + "; ".join(f"{k}: {v:.1e}" for k, v in check.items()) + ".") if check else "", ""]
    (an / "table.md").write_text("\n".join(L), encoding="utf-8")
    r = wet[(wet.method == "ref") & (wet.subset != "all")]
    return {"check_points": check, "source": A.rel(src), "table": T.to_dict("records"),
            "summary": "bootstrap (plots resampled) of the 90% coverage on the transfer copies, reference method: "
                       + "; ".join(f"{t} {A.SUBSETS[s]} {int((r[(r.element == t) & (r.subset == s)].verdict == 'below').sum())} below / "
                                   f"{int((r[(r.element == t) & (r.subset == s)].verdict == 'above').sum())} above of 4 levels"
                                   for t in EL for s in ("s2_full", "s2_1px"))}


# ============================================================================ diag: post-hoc diagnostic (not registered)
DIAG_CONDS = {"obs": "as observed", "m4": "MARMIT m4", "lob23": "Lobell-transfer 23 vol% (mean of four soils)"}


def stage_diag(args, an, ctx):
    """POST-HOC, NOT REGISTERED, descriptive: why the reference method under-covers full-mask plots and over-covers
    one-pixel plots when the input is wet. From saved predictions only (B units, Lobell prediction units).

    Reference method = Mondrian normalised CV+ by S2 group, 90%. Per outer fold and element, exactly as in A3.1:
    calibration scores |z - mu| / (sigma-hat + beta) of the as-observed training plots (inner CV+ models), beta = 0.1 x
    median sigma-hat; the group's calibrated quantile q = the k_upper-th smallest score of that S2 group.
    For a test plot (choices made for this diagnostic; CV+ itself uses the five inner models one by one):
      residual  = |z - mean over the five inner models of their target-space prediction|
      scale     = mean over the five inner models of (sigma-hat + beta)
      score     = residual / scale
    (a) per plot: residual wet / residual as observed; median over the group's plots.
    (b) per plot: scale wet / scale as observed; median.
    (c) 90th percentile of the score, wet and as observed, next to q (mean over the folds).
    Medians and percentiles are taken over the plots of a repeat (every plot once), then averaged over the repeats;
    Lobell-transfer: per soil, then the mean of the four soils. Coverage = the reference method's own interval."""
    Y, g_s2 = ctx["Y"], ctx["g_s2"]
    Lb = lob_setup(ctx["b"])
    LU = load_lob_units(args, ctx, Lb)
    conds = [("obs", None), ("m4", None)] + [(f"s{s}v23", s) for s in sorted(Lb["dry"])]
    rows = []
    for r in ctx["reps"]:
        for f in range(5):
            full, inner, te, cal, k_of = A.fold_units(ctx["units"], r, f)
            linner = [LU[f"B__r{r}f{f}__inner{k}"] for k in range(A.INNER_K)]
            mp = C.merge_groups(g_s2[cal], A.S2_ORDER)
            cg, tg = np.array([mp[x] for x in g_s2[cal]]), np.array([mp[x] for x in g_s2[te]])
            for t in EL:
                z_cal, mu_cal, sd_cal = A.obs_cal(inner, Y, cal, t)
                beta = 0.1 * float(np.median(sd_cal))
                Rn = np.abs(z_cal - mu_cal) / (sd_cal + beta)
                q = {g: float(C._kth_smallest(Rn[cg == g], C.k_upper(int((cg == g).sum()), 0.1))) for g in np.unique(cg)}
                z = C.to_target(Y[te, A.TARGETS.index(t)], t)
                for name, soil in conds:
                    if name == "obs":
                        mu_k, sd_k = A.te_k(inner, t, "obs", "-")
                    elif name == "m4":
                        mu_k, sd_k = A.te_k(inner, t, "moisture", "m4")
                    else:
                        mu_k = np.stack([u[f"{t}__mu_te@lob@{name}"] for u in linner])
                        sd_k = np.stack([u[f"{t}__sd_te@lob@{name}"] for u in linner])
                    lo, hi = C.mondrian_cvplus(mu_k, k_of, Rn, 0.1, cg, tg, sd_k + beta)
                    res, scale = np.abs(z - mu_k.mean(0)), (sd_k + beta).mean(0)
                    rows.append(pd.DataFrame(dict(repeat=r, fold=f, sample_index=te, element=t, g_s2=g_s2[te], cond=name,
                                                  res=res, scale=scale, score=res / scale, q=[q[g] for g in tg],
                                                  cov=(lo <= z) & (z <= hi), merged=len(set(mp.values())) < 2)))
    D = pd.concat(rows, ignore_index=True)
    ob = D[D.cond == "obs"][["repeat", "sample_index", "element", "res", "scale"]].rename(columns={"res": "res_obs", "scale": "scale_obs"})
    D = D.merge(ob, on=["repeat", "sample_index", "element"], validate="many_to_one")
    D["res_ratio"], D["scale_ratio"] = D.res / D.res_obs, D.scale / D.scale_obs
    D.to_parquet(an / "per_plot.parquet", index=False)
    G = (D.groupby(["element", "g_s2", "cond", "repeat"])
         .agg(n=("score", "size"), res_ratio=("res_ratio", "median"), scale_ratio=("scale_ratio", "median"),
              res_median=("res", "median"), scale_median=("scale", "median"), p90=("score", lambda x: float(np.percentile(x, 90))),
              score_median=("score", "median"), q=("q", "mean"), coverage=("cov", "mean"), share_below_q=("score", lambda x: np.nan))
         .reset_index())
    sb = D.assign(b=D.score <= D.q).groupby(["element", "g_s2", "cond", "repeat"]).b.mean().rename("share_score_le_q").reset_index()
    G = G.drop(columns="share_below_q").merge(sb, on=["element", "g_s2", "cond", "repeat"])
    M = G.groupby(["element", "g_s2", "cond"]).mean(numeric_only=True).drop(columns="repeat").reset_index()
    lob = M[M.cond.str.startswith("s")].groupby(["element", "g_s2"]).mean(numeric_only=True).reset_index().assign(cond="lob23")
    M.to_csv(an / "diag_by_condition.csv", index=False)
    T_ = pd.concat([M[M.cond.isin(["obs", "m4"])], lob], ignore_index=True)
    T_.to_csv(an / "diag_table.csv", index=False)
    rr = []
    for t in EL:
        for g in ("s2_full", "s2_1px"):
            for c, cname in DIAG_CONDS.items():
                x = T_[(T_.element == t) & (T_.g_s2 == g) & (T_.cond == c)].iloc[0]
                rr.append({"Element": t, "S2 group": A.SUBSETS[g], "Input": cname,
                           "(a) |residual|, wet / as observed (median)": "–" if c == "obs" else f"{x.res_ratio:.2f}",
                           "(b) scale, wet / as observed (median)": "–" if c == "obs" else f"{x.scale_ratio:.2f}",
                           "(c) 90th percentile of |residual| / scale": f"{x.p90:.2f}", "Calibrated quantile of the group": f"{x.q:.2f}",
                           "Coverage of the 90% interval": f"{x.coverage:.3f}",
                           "_t": t, "_g": g, "_c": c, "_a": float(x.res_ratio), "_b": float(x.scale_ratio), "_p90": float(x.p90), "_q": float(x.q)})
    T = pd.DataFrame(rr)
    show = [c for c in T.columns if not c.startswith("_")]
    T[show].to_csv(an / "table.csv", index=False)
    L = ["# Post-hoc diagnostic (NOT REGISTERED, descriptive): the reference method per S2 group when the input is wet", "",
         f"hv2bench {__version__}, git {git_info(ROOT)['git_hash']}. **This analysis is not in PREREGISTRATION.md. It was "
         "asked for after the A3.1, A3.5 and E_Lob results had been seen. No threshold, no test, no claim.** Main model B, "
         f"{5 * len(ctx['reps'])} folds, saved predictions only (no fit, no new prediction)."
         + (" **SMOKE RUN: labels permuted, repeat 0 only; the numbers mean nothing.**" if args.smoke else ""), "",
         "Reference method = Mondrian normalised CV+ by S2 group, 90%, calibrated on the as-observed training plots. The "
         "interval of a test plot is about prediction ± (calibrated quantile of its group) × scale, scale = σ̂ + β "
         "(per-tree SD plus the fold's constant). A plot is covered when its own |residual| / scale is below the "
         "calibrated quantile. So coverage under moisture depends on whether the residual grows faster (under-coverage) or "
         "slower (over-coverage) than the scale. Target space (log). For this diagnostic a test plot's residual uses the "
         "mean prediction of the five inner CV+ models and its scale their mean scale (the interval itself uses the five "
         "models one by one). Medians and percentiles over the plots of a repeat, mean over the repeats; Lobell-transfer: "
         "per soil, then the mean of the four soils.", "", md_table(T[show]), "",
         "Per soil, medians of the residual and of the scale, share of plots with score ≤ quantile: diag_by_condition.csv, "
         "diag_table.csv. Per plot: per_plot.parquet.", "",
         "Limits: descriptive and post hoc; simulated moisture on plots whose own field moisture is unknown. "
         + LIMIT, ""]
    (an / "table.md").write_text(chr(10).join(L), encoding="utf-8")
    g = T.set_index(["_t", "_g", "_c"])
    return {"table": T[show].to_dict("records"),
            "summary": "post-hoc diagnostic (not registered), reference method at m4, |residual| ratio / scale ratio: "
                       + "; ".join(f"{t} {A.SUBSETS[s]} {g.loc[(t, s, 'm4'), '_a']:.2f} / {g.loc[(t, s, 'm4'), '_b']:.2f}"
                                   for t in EL for s in ("s2_full", "s2_1px"))}


# ============================================================================ main
STAGES = {"budget": stage_budget, "lobfit": stage_lobfit, "lobell": stage_lobell, "lobdesc": stage_lobdesc,
          "elob": stage_elob, "bands": stage_bands, "lobboot": stage_lobboot,
          "diag": stage_diag}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", choices=list(STAGES) + ["lobpred"], required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--units-dir", default=str(ROOT / "results/v0.8/a3"))
    ap.add_argument("--data-dir", default=str(ROOT / "data/HYPERVIEW2"))
    ap.add_argument("--cache-dir", default=str(ROOT / "data/features/hv2bench"))
    ap.add_argument("--seed", type=int, default=0, help="budget: seed of the random orders (v0.5: 0)")
    ap.add_argument("--claim", action="store_true")
    ap.add_argument("--backend", default="threading")
    ap.add_argument("--smoke", action="store_true", help="labels permuted, repeat 0 only (code check; no real result)")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    ctx = A.setup(args)
    cfg = {"args": vars(args), "version": __version__, **git_info(ROOT), "prereg_tag": "prereg-v1-a3",
           "python": sys.version, "platform": platform.platform(),
           "label_permutation_seed": 12345 if args.smoke else None, "repeats": ctx["reps"],
           "lobell_index_sha256": LOB_SHA, "s2_srf_sha256": SRF_SHA, "smc_levels": SMC_LEVELS,
           "thresholds_V3": [V3_SOIL, V3_N, V3_POOL], "orientation_from_simulation": SV.orientation()}
    if args.stage == "lobpred":
        if args.smoke:
            raise SystemExit("lobpred uses no label; run it without --smoke")
        (out / f"config_lobpred_{time.strftime('%Y%m%d_%H%M%S')}_pid{os.getpid()}.json").write_text(json.dumps(cfg, indent=2, default=str))
        stage_lobpred(args, ctx)
    else:
        an = out / "analysis" / args.stage / time.strftime("%Y%m%d_%H%M%S")
        an.mkdir(parents=True, exist_ok=False)
        res = STAGES[args.stage](args, an, ctx)
        (an / "meta.json").write_text(json.dumps(cfg | {"seconds": round(time.time() - t0, 1), "result": res}, indent=2,
                                                 default=str), encoding="utf-8")
        (out / "run_summary.txt").write_text(("SMOKE (labels permuted): " if args.smoke else "") + res["summary"]
                                             + f" | {A.rel(an)}", encoding="utf-8")
        print((an / "table.md").read_text(encoding="utf-8"))
    print(f"done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
