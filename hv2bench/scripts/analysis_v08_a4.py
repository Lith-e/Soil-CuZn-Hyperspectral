#!/usr/bin/env python
"""v0.8: A4 (exploratory): exact Shapley attribution of the whole-spectrum moisture effect of the main model B over
six band groups (PREREGISTRATION.md, tag prereg-v1-a4). Nothing is fitted: every prediction is made with the saved
fitted model of one of the 15 full B fits. Written after the tag.

    python analysis_v08_a4.py --stage pred    --out <results folder> --claim   predictions for every coalition (resumable,
                                                                               one file per outer fold; no label is used)
    python analysis_v08_a4.py --stage shapley --out ...                        Shapley values, shares, checks
    python analysis_v08_a4.py --stage shapley --out ... --smoke                the same with PERMUTED labels, repeat 0

Groups (players), in this order; a coalition is a 6-bit mask, bit i = group i is wet:
    0 VIS (Z1)   1 NIR (Z2-Z4)   2 SWIR-1 (Z5-Z8)   3 SWIR-2 (Z9-Z13)   4 S2-VNIR   5 S2-SWIR
Games: "m4" = MARMIT m4 (primary); "s1v23".."s4v23" = Lobell-transfer at 23 vol% for each soil (second, descriptive;
reported as the mean over the four soils, "lob23"). Mask 0 = as observed; mask 63 = all six groups wet.

Details the registered text leaves open, fixed here before any real coalition was evaluated:

  wet values    m4: simulate.marmit on the test spectra clipped at 0 (as analysis_v08_a37). Lobell-transfer: the
                clipped spectrum times the soil's factor at 23 vol% (analysis_v08_a3b.lob_setup, unchanged). The
                columns of the wet groups are replaced; all other columns stay as observed (not clipped).
  v, nMSE       v(S) = (SSE(S) - SSE(empty)) / (n * D), SSE = sum of squared errors over the subset's n test plots,
                D = mean squared distance of the subset's labels from the training-fold mean (A3.7 denominator).
  v, SSE        v(S) = SSE(S) - SSE(empty), in (mg/kg)^2. Share of group i = sum over folds of phi_i / sum over folds
                of v(N), percent. Per-fold share = phi_i / v(N) of that fold.
  lob23         mean over the four soils of the per-soil Shapley values (and of every per-soil v).
  SD            sample SD (ddof 1) over the folds.
  additivity    |sum_i phi_i - v(N)| <= 1e-9 for nMSE; <= 1e-9 * max(1, |v(N)|) for SSE.
  largest       the group with the largest phi_i (nMSE) of a fold; ties to the first group in the order above.
"""
from __future__ import annotations

import argparse
import gc
import json
import math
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_v08_a3 as A  # noqa: E402
import analysis_v08_a37 as R  # noqa: E402
import analysis_v08_a3b as Q  # noqa: E402
from analysis_v07 import md_table  # noqa: E402
from run_conformal import claim, git_info, load_unit, release, save_atomic  # noqa: E402

ROOT = A.ROOT
EL, JJ = A.EL, A.JJ
GROUPS = [("VIS", [0]), ("NIR", [1, 2, 3]), ("SWIR-1", [4, 5, 6, 7]), ("SWIR-2", [8, 9, 10, 11, 12]), ("S2-VNIR", [13]),
          ("S2-SWIR", [14])]
NG = len(GROUPS)
NC = 2 ** NG
SOILS = (1, 2, 3, 4)
GAMES = ["m4"] + [f"s{s}v23" for s in SOILS]
M4 = (0.052, 1.00)
TOL = 1e-9
SUB = R.SUB


def shapley(v):
    """Exact Shapley values of a game given on all coalitions. v: (..., 2**n), index = bitmask of the coalition
    (bit i = player i is in). Returns (..., n). phi_i = sum over S without i of |S|!(n-|S|-1)!/n! (v(S+i) - v(S))."""
    v = np.asarray(v, float)
    nc = v.shape[-1]
    n = nc.bit_length() - 1
    assert 2 ** n == nc, "the last axis must hold all 2**n coalitions"
    size = np.array([bin(m).count("1") for m in range(nc)])
    w = np.array([math.factorial(k) * math.factorial(n - k - 1) / math.factorial(n) for k in range(n)])
    out = np.zeros(v.shape[:-1] + (n,))
    for i in range(n):
        without = np.array([m for m in range(nc) if not (m >> i) & 1])
        out[..., i] = ((v[..., without | (1 << i)] - v[..., without]) * w[size[without]]).sum(-1)
    return out


def group_cols(wl_p, wl_s):
    """[(name, PRISMA columns, S2 columns)] for the six groups, from the A3.7 zones."""
    Z = R.zone_list(wl_p, wl_s)
    out = []
    for name, zs in GROUPS:
        pc = np.concatenate([Z[z][2] for z in zs if Z[z][1] == "prisma"] or [np.array([], int)])
        sc = np.concatenate([Z[z][2] for z in zs if Z[z][1] == "s2"] or [np.array([], int)])
        out.append((name, pc.astype(int), sc.astype(int)))
    assert [len(p) for _, p, _ in out] == [37, 55, 32, 56, 0, 0] and [len(s) for _, _, s in out] == [0, 0, 0, 0, 10, 2]
    return out


def upath(d, r, f):
    return d / f"B__r{r}f{f}__a4.npz"


# ============================================================================ pred
def stage_pred(args, ctx):
    import joblib
    from joblib import parallel_config
    b, folds = ctx["b"], ctx["folds"]
    wl_p, wl_s = b.wl["prisma"], b.wl["s2"]
    G = group_cols(wl_p, wl_s)
    Lb = Q.lob_setup(b)
    fac = {f"s{s}v23": Lb["factors"][f"s{s}v23"] for s in SOILS}
    adir = Path(args.units_dir).parent / "a4" / "units"
    adir.mkdir(parents=True, exist_ok=True)
    lobdir = Path(args.units_dir) / "lob_units"
    git = git_info(ROOT)
    t0 = time.time()
    for r in range(3):
        for f in range(5):
            p = upath(adir, r, f)
            if p.exists() or (args.claim and not claim(p)):
                continue
            try:
                if p.exists():
                    continue
                t1 = time.time()
                te = np.where(folds[r] == f)[0]
                n = len(te)
                stored = load_unit(ctx["units"] / f"B__r{r}f{f}__full.npz")
                lobu = load_unit(lobdir / f"B__r{r}f{f}__full.npz")
                assert np.array_equal(stored["te"], te) and str(lobu["signature"]) == Lb["signature"]
                H0, M0 = b.patch["prisma"][te], b.masked["s2"][te]
                Hc, Mc = np.clip(H0, 0, None), np.clip(M0, 0, None)
                wet = {"m4": (S.marmit(Hc, wl_p, *M4), S.marmit(Mc, wl_s, *M4))}
                for g, (Fp, Fs) in fac.items():
                    wet[g] = (Hc * Fp[None, :], Mc * Fs[None, :])
                Hs, Ms, names = [H0], [M0], ["obs"]
                for g in GAMES:
                    Hw, Mw = wet[g]
                    for mask in range(1, NC):
                        H, M = H0.copy(), M0.copy()
                        for i, (_, pc, sc) in enumerate(G):
                            if (mask >> i) & 1:
                                H[:, pc] = Hw[:, pc]
                                M[:, sc] = Mw[:, sc]
                        Hs.append(H)
                        Ms.append(M)
                        names.append(f"{g}@{mask}")
                model = joblib.load(ctx["models"] / f"B__r{r}f{f}__full.joblib")
                P = np.empty((len(names), n, 2))
                with parallel_config(backend=args.backend):
                    for i in range(0, len(names), args.chunk):
                        j = min(i + args.chunk, len(names))
                        P[i:j] = model.predict_arrays(np.vstack(Hs[i:j]), np.vstack(Ms[i:j]))[:, JJ].reshape(j - i, n, 2)
                del model
                gc.collect()
                ref = lambda sfx, u: np.stack([u[f"{t}__raw_te{sfx}"] for t in EL], 1)  # noqa: E731
                d0 = float(np.abs(P[0] - ref("", stored)).max())
                dm = float(np.abs(P[names.index(f"m4@{NC - 1}")] - ref("@moisture@m4", stored)).max())
                dl = max(float(np.abs(P[names.index(f"{g}@{NC - 1}")] - ref(f"@lob@{g}", lobu)).max()) for g in fac)
                if not (d0 <= TOL and dm <= TOL and dl <= TOL):
                    raise SystemExit(f"STOP: B r{r}f{f}: the saved model differs from its stored predictions (as observed "
                                     f"{d0:.3e}, whole-spectrum m4 {dm:.3e}, Lobell-transfer 23 vol% {dl:.3e} mg/kg)")
                save_atomic(p, te=te, P=P, names=np.array(names), groups=json.dumps([(nm, pc.tolist(), sc.tolist()) for nm, pc, sc in G]),
                            signature=Lb["signature"], reload_max_abs_diff=d0, whole_m4_max_abs_diff=dm, whole_lob_max_abs_diff=dl,
                            version=__version__, git=json.dumps(git))
                print(f"B__r{r}f{f}: {len(names)} input variants × {n} plots; stored predictions reproduced: as observed {d0:.1e}, "
                      f"m4 {dm:.1e}, Lobell-transfer {dl:.1e}; {time.time() - t1:.0f}s (elapsed {(time.time() - t0) / 3600:.2f} h)",
                      flush=True)
            finally:
                if args.claim:
                    release(p)
    k = len(list(adir.glob("*.npz")))
    (Path(args.out) / "run_summary.txt").write_text(f"A4 pred: {k} of 15 coalition prediction units on disk", encoding="utf-8")
    print(f"collected {k} units", flush=True)


# ============================================================================ shapley
def stage_shapley(args, an, ctx):
    b, folds, g_s2, Y = ctx["b"], ctx["folds"], ctx["g_s2"], ctx["Y"]
    G = group_cols(b.wl["prisma"], b.wl["s2"])
    gn = [g[0] for g in G]
    adir = Path(args.units_dir).parent / "a4" / "units"
    missing = [upath(adir, r, f).name for r in ctx["reps"] for f in range(5) if not upath(adir, r, f).exists()]
    if missing:
        raise SystemExit(f"{len(missing)} A4 units missing (run --stage pred), e.g. {missing[:3]}")
    rows, coal, reload_max = [], [], 0.0
    for r in ctx["reps"]:
        for f in range(5):
            U = load_unit(upath(adir, r, f))
            te, tr = np.where(folds[r] == f)[0], np.where(folds[r] != f)[0]
            assert np.array_equal(U["te"], te)
            assert json.loads(str(U["groups"])) == [[nm, pc.tolist(), sc.tolist()] for nm, pc, sc in G], "units made with other groups"
            reload_max = max(reload_max, *(float(U[k]) for k in ("reload_max_abs_diff", "whole_m4_max_abs_diff", "whole_lob_max_abs_diff")))
            ix = {nm: i for i, nm in enumerate(U["names"].tolist())}
            P = U["P"]
            y, mu = Y[te][:, JJ], Y[tr][:, JJ].mean(0)
            masks = {"all": np.ones(len(te), bool), "s2_full": g_s2[te] == "s2_full", "s2_1px": g_s2[te] == "s2_1px"}
            for sub, m in masks.items():
                for j, t in enumerate(EL):
                    n = int(m.sum())
                    den = float(((y[m, j] - mu[j]) ** 2).mean())
                    sse0 = float(((P[ix["obs"]][m, j] - y[m, j]) ** 2).sum())
                    per_game = {}
                    for g in GAMES:
                        sse = np.array([sse0] + [float(((P[ix[f"{g}@{k}"]][m, j] - y[m, j]) ** 2).sum()) for k in range(1, NC)])
                        for k in range(NC):
                            coal.append(dict(repeat=r, fold=f, subset=sub, element=t, game=g, mask=k, sse=sse[k], n=n, denominator=den))
                        v_sse = sse - sse0
                        per_game[g] = dict(v_sse=v_sse, v=v_sse / (n * den))
                    per_game["lob23"] = {k: np.mean([per_game[f"s{s}v23"][k] for s in SOILS], 0) for k in ("v_sse", "v")}
                    for g, d in per_game.items():
                        phi, phs = shapley(d["v"]), shapley(d["v_sse"])
                        if g == "lob23":   # registered: per soil, then averaged; must equal the value of the averaged game
                            phi_s = np.mean([shapley(per_game[f"s{s}v23"]["v"]) for s in SOILS], 0)
                            assert np.abs(phi_s - phi).max() <= TOL
                            phi = phi_s
                            phs = np.mean([shapley(per_game[f"s{s}v23"]["v_sse"]) for s in SOILS], 0)
                        vN, vNs = float(d["v"][NC - 1]), float(d["v_sse"][NC - 1])
                        for i in range(NG):
                            rows.append(dict(repeat=r, fold=f, subset=sub, element=t, game=g, group=gn[i], gi=i, phi=float(phi[i]),
                                             phi_sse=float(phs[i]), alone=float(d["v"][1 << i]),
                                             last=float(vN - d["v"][(NC - 1) ^ (1 << i)]), vN=vN, vN_sse=vNs,
                                             n=n, denominator=den, nmse_as_observed=sse0 / (n * den)))
    F = pd.DataFrame(rows)
    F.to_csv(an / "per_fold.csv", index=False)
    pd.DataFrame(coal).to_csv(an / "coalitions_sse.csv", index=False)
    key = ["repeat", "fold", "subset", "element", "game"]
    # ---- additivity
    ad = F.groupby(key).agg(sum_phi=("phi", "sum"), vN=("vN", "first"), sum_sse=("phi_sse", "sum"), vN_sse=("vN_sse", "first")).reset_index()
    ad["err"] = (ad.sum_phi - ad.vN).abs()
    ad["err_sse_rel"] = (ad.sum_sse - ad.vN_sse).abs() / np.maximum(1.0, ad.vN_sse.abs())
    ad.to_csv(an / "additivity.csv", index=False)
    add = {"cases": int(len(ad)), "max_abs_nmse": float(ad.err.max()), "max_rel_sse": float(ad.err_sse_rel.max())}
    if not (add["max_abs_nmse"] <= TOL and add["max_rel_sse"] <= TOL):
        raise SystemExit(f"STOP: additivity check failed: {add}")
    # ---- agreement with A3.7 (the reliance run made with the same labels)
    src = sorted(((ROOT / "results/v0.8/a3_smoke_analysis" if args.smoke else Path(args.units_dir)) / "analysis" / "reliance").iterdir())[-1]
    I7 = pd.read_csv(src / "interaction_per_fold.csv")
    F7 = pd.read_csv(src / "per_fold.csv")
    k4 = ["repeat", "fold", "subset", "element"]
    m4 = F[F.game == "m4"]
    a = m4[m4.gi == 0].merge(I7[I7.level == "m4"], on=k4)
    assert len(a) == int((m4.gi == 0).sum())
    agree = {"whole spectrum": float((a.vN - a.whole_spectrum).abs().max())}
    for gi, z in ((0, 0), (4, 13), (5, 14)):
        q = m4[m4.gi == gi].merge(F7[(F7.kind == "wet_m4") & (F7.z == z)], on=k4)
        assert len(q) == int((m4.gi == gi).sum())
        agree[f"{gn[gi]} alone"] = float((q.alone - q.value).abs().max())
    if max(agree.values()) > TOL:
        raise SystemExit(f"STOP: disagreement with the A3.7 run {A.rel(src)}: {agree}")
    # ---- tables
    F["share_fold"] = 100 * F.phi_sse / F.vN_sse
    F["largest"] = F.gi == F.groupby(key).phi.transform(lambda x: int(np.argmax(x.values)))   # rows of a case are in group order
    nf = F[["repeat", "fold"]].drop_duplicates().shape[0]
    Gm = (F.groupby(["game", "element", "subset", "gi", "group"], sort=False)
          .agg(phi=("phi", "mean"), phi_sd=("phi", "std"), alone=("alone", "mean"), last=("last", "mean"),
               sum_sse=("phi_sse", "sum"), sum_vN_sse=("vN_sse", "sum"), share_min=("share_fold", "min"), share_max=("share_fold", "max"),
               largest=("largest", "sum"), vN=("vN", "mean"), vN_sd=("vN", "std"), base=("nmse_as_observed", "mean")).reset_index())
    Gm["share"] = 100 * Gm.sum_sse / Gm.sum_vN_sse
    Gm.to_csv(an / "shapley_mean.csv", index=False)
    game_name = {"m4": "MARMIT m4 (primary)", "lob23": "Lobell-transfer 23 vol%, mean of the four soils (second, descriptive)"}
    tables, short = {}, {}
    for g in game_name:
        rr, ss = [], []
        for t in EL:
            for sub in SUB:
                q = Gm[(Gm.game == g) & (Gm.element == t) & (Gm.subset == sub)].sort_values("gi")
                for x in q.itertuples():
                    rr.append({"Element": t, "Plots": SUB[sub], "Group": x.group, "Shapley value (Δ nMSE)": f"{x.phi:+.3f} ± {x.phi_sd:.3f}",
                               "Share of the total change (%)": f"{x.share:.1f}", "Share, range over folds (%)": f"{x.share_min:.0f} to {x.share_max:.0f}",
                               "Wetted alone": f"{x.alone:+.3f}", "Wetted last": f"{x.last:+.3f}",
                               f"Largest in (of {nf} folds)": int(x.largest)})
                rr.append({"Element": t, "Plots": SUB[sub], "Group": "**all six = whole spectrum**",
                           "Shapley value (Δ nMSE)": f"{q.vN.iloc[0]:+.3f} ± {q.vN_sd.iloc[0]:.3f}", "Share of the total change (%)": f"{q.share.sum():.1f}",
                           "Share, range over folds (%)": "", "Wetted alone": "", "Wetted last": "", f"Largest in (of {nf} folds)": ""})
                ss.append({"Element": t, "Plots": SUB[sub], **{x.group: f"{x.phi:+.3f} ± {x.phi_sd:.3f} ({x.share:.0f}%)" for x in q.itertuples()},
                           "Whole spectrum": f"{q.vN.iloc[0]:+.3f} ± {q.vN_sd.iloc[0]:.3f}"})
        tables[g], short[g] = pd.DataFrame(rr), pd.DataFrame(ss)
        tables[g].to_csv(an / f"table_{g}.csv", index=False)
    soil = Gm[Gm.game.str.startswith("s") & (Gm.subset == "all")]
    Ts = pd.DataFrame([{"Element": t, "Soil": s, **{x.group: f"{x.phi:+.3f} ({x.share:.0f}%)" for x in
                                                  soil[(soil.element == t) & (soil.game == f"s{s}v23")].sort_values("gi").itertuples()},
                        "Whole spectrum": f"{soil[(soil.element == t) & (soil.game == f's{s}v23')].vN.iloc[0]:+.3f}"} for t in EL for s in SOILS])
    L = ["# A4 (exploratory): Shapley attribution of the whole-spectrum moisture effect of B over six band groups", "",
         f"hv2bench {__version__}, git {git_info(ROOT)['git_hash']}. Tag prereg-v1-a4. {nf} outer folds (grouped 5×3), the full fit of "
         "each; saved models only, no fit. **Exploratory and descriptive: no threshold, no label, no success claim.** "
         "Value of a coalition = nMSE with those groups wet − nMSE as observed (nMSE = MSE / MSE of the training-fold mean). "
         "Shapley value: exact, from all 64 coalitions per fold. ± = sample SD over the folds. Share = the same attribution "
         "on the change in the sum of squared errors, summed over the folds, in percent (free of any denominator). Per S2 "
         "group: nMSE of that group's test plots (A3.7 denominator)."
         + (" **SMOKE RUN: labels permuted, repeat 0 only; the numbers mean nothing.**" if args.smoke else ""), "",
         "**Attribution is to input regions, not to model features:** every wet value replaces raw input columns before "
         "the model's stored S2 scaler and PCAs. A coalition is a partly wet spectrum that does not occur in nature; the "
         "result holds for these six groups only and is not divided by the number of bands in a group.", "",
         f"Checks. Saved models reproduce their stored predictions (as observed, whole-spectrum m4, Lobell-transfer 23 vol%): "
         f"max |difference| {reload_max:.1e} mg/kg. Additivity, {add['cases']} cases (fold × element × subset × game): max |Σφ − "
         f"v(N)| = {add['max_abs_nmse']:.1e} (nMSE), {add['max_rel_sse']:.1e} (squared-error sums, relative). Agreement with the A3.7 "
         f"run ({A.rel(src)}): " + "; ".join(f"{k} {v:.1e}" for k, v in agree.items()) + ".", ""]
    for g, name in game_name.items():
        L += [f"## {name}", "", "Shapley value (share) per group:", "", md_table(short[g]), "", "Details:", "", md_table(tables[g]), ""]
        if g == "lob23":
            L += [Q.LIMIT, "", "Per soil (all test plots; Shapley value and share):", "", md_table(Ts), ""]
    L += ["Per fold: per_fold.csv. Sum of squared errors, number of plots and denominator of every coalition: coalitions_sse.csv.", ""]
    (an / "table.md").write_text("\n".join(L), encoding="utf-8")
    top = {(g, t): Gm[(Gm.game == g) & (Gm.element == t) & (Gm.subset == "all")].sort_values("share", ascending=False) for g in game_name for t in EL}
    return {"folds": nf, "reload_max_abs_diff": reload_max, "additivity": add, "agreement_with_a37": agree,
            "summary": "A4 Shapley shares, all plots: " + "; ".join(
                f"{g} {t}: " + ", ".join(f"{x.group} {x.share:.0f}%" for x in top[(g, t)].itertuples()) for g in game_name for t in EL)
            + f"; additivity max {add['max_abs_nmse']:.1e}"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", choices=["pred", "shapley"], required=True)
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
    cfg = {"args": vars(args), "version": __version__, **git_info(ROOT), "prereg_tag": "prereg-v1-a4", "python": sys.version,
           "platform": platform.platform(), "label_permutation_seed": 12345 if args.smoke else None, "repeats": ctx["reps"],
           "groups": GROUPS, "games": GAMES, "marmit_m4": M4, "tolerance": TOL}
    if args.stage == "pred":
        if args.smoke:
            raise SystemExit("pred uses no label; run it without --smoke")
        (out / f"config_pred_{time.strftime('%Y%m%d_%H%M%S')}_pid{os.getpid()}.json").write_text(json.dumps(cfg, indent=2, default=str))
        stage_pred(args, ctx)
    else:
        an = out / "analysis" / "shapley" / time.strftime("%Y%m%d_%H%M%S")
        an.mkdir(parents=True, exist_ok=False)
        res = stage_shapley(args, an, ctx)
        (an / "meta.json").write_text(json.dumps(cfg | {"seconds": round(time.time() - t0, 1), "result": res}, indent=2,
                                                 default=str), encoding="utf-8")
        (out / "run_summary.txt").write_text(("SMOKE (labels permuted): " if args.smoke else "") + res["summary"]
                                             + f" | {A.rel(an)}", encoding="utf-8")
        print((an / "table.md").read_text(encoding="utf-8"))
    print(f"done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
