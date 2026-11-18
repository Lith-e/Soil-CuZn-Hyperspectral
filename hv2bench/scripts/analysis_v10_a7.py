#!/usr/bin/env python
"""v0.10: amendment A7 analysis (PREREGISTRATION.md, Amendment A7; tag prereg-v1-a7). No fit, no new prediction.

Inputs (all saved): B units, MARMIT calibration copies, Lobell units (results/v0.8/a3/{units, calib_units, lob_units});
the A7 pre-step outputs (results/v0.10/a7/{p0_checks, lob_cal_units, test_copy_units}, run_v10_a7.py).

    python analysis_v10_a7.py --out results/v0.10/a7 [--smoke]

--smoke permutes the labels (default_rng(12345), as analysis_v08_a3) and uses repeat 0 only: the permuted-label
check, which must run before the real run (no real result is produced). Every run writes a NEW folder
<out>/analysis/<rule|smoke>/<timestamp>/.

Methods (90% only; Mondrian by S2 group with the item-4 merge rule; notation of A7.2):
  cvplus       plain CV+ (as-observed calibration)
  ref          reference: Mondrian normalised CV+, beta = 0.1 x median as-observed sigma-hat
  A7a          per calibration plot S_i = max over states c in {as observed} + W_s of |z - mu_c| / (sigma_c + beta),
               beta of the reference; test side as the reference
  A7b          sigma_tot = sqrt(sigma^2 + s_wet^2), s_wet = SD (ddof 0) of mu over exactly the copies W_s of the input as
               presented (calibration: the as-observed plot; test: the input itself, P2 copies); beta = 0.1 x median
               sigma_tot of the calibration plots
  M1_IS2_W     M1 (A3.3 form: states pooled as calibration points, beta_m over all states, tercile bins of o * I_S2 per
               S2 group) on the as-observed plots + W_s
  M1_IP_reg    registered M1: as-observed + the 3 MARMIT copies, index I_P (= A3.3 M1_I_P)
  A7a_M, A7b_M sensitivity check: W = the 3 MARMIT copies only (one calibration set for every test set)
  W_s = 3 MARMIT copies (A3.3) + the Lobell copies of the 3 soils other than the held-out soil s, at every level
  available for those soils (12 copies). Copies of soil s never enter a calibration score or an s_wet of fold s.

Readings of details the registration leaves open (fixed here before any A7 analysis has been run):
  fold coverage   held-out-soil fold s: coverage pooled over plots of the S2 group, the 3 repeats and the levels
                  available for soil s (each level weighted equally; every plot occurs once per repeat and level), i.e.
                  the mean over levels; K-M: the same over k1-k4 under the calibration set of fold s.
  bootstrap       plots drawn with replacement within the S2 group (2,000 resamples, default_rng(130000), one draw
                  matrix shared by all cells, as analysis_v08_a3b.stage_lobboot); statistic = mean of per-plot
                  coverage (mean over repeats and levels); 97.5% percentile interval [1.25, 98.75].
  verdict         "contains or above": the 97.5% interval's upper bound >= 0.90.
  width rule (c)  per fold: median width (mg/kg) of the method over all its test copies of the cell divided by the
                  reference's median width on the same copies; the median over the 4 folds must be <= 1.25, on the
                  held-out-soil copies and on the K-M copies separately.
  worst slab      the lowest per-level coverage of a cell and fold.
  interval score  Gneiting & Raftery 2007 (conformal.winkler), mean in mg/kg.
  secondary       reference on the as-observed plots; quintile edges of o * I_S2 per S2 group over all 1,876 plots; bin
                  = number of edges strictly below the value; coverage pooled within a repeat, mean of the per-repeat
                  Clopper-Pearson 95% bounds (analysis_v08_a3.pool).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis_v08_a3 as A  # noqa: E402
import analysis_v08_a3b as AB  # noqa: E402
from hv2bench import TARGETS, __version__  # noqa: E402
from hv2bench import conformal as C  # noqa: E402
from hv2bench.cv import make_groups, repeated_folds  # noqa: E402
from hv2bench.data import load_bundle  # noqa: E402
from run_conformal import git_info, load_unit  # noqa: E402

ROOT = A.ROOT
A3 = ROOT / "results/v0.8/a3"
EL = A.EL
ALPHA, NOM = 0.1, 0.9
BOOT_N, BOOT_SEED, CI_PCT = 2000, 130_000, (1.25, 98.75)     # A7.5
FOLDS_NEEDED, WIDTH_MAX = 3, 1.25                            # A7.6
N_MC = 3
S2_ORDER = A.S2_ORDER
METHODS = {"cvplus": "plain CV+", "ref": "reference", "M1_IS2_W": "M1 with I_S2 on W_s",
           "M1_IP_reg": "registered M1 (I_P, MARMIT copies)", "A7a": "A7a (max score)", "A7b": "A7b (spread in the scale)",
           "A7a_M": "A7a, MARMIT only (sensitivity)", "A7b_M": "A7b, MARMIT only (sensitivity)"}
RULED = ("A7a", "A7b")
HERO = ("cvplus", "ref", "M1_IS2_W", "A7a", "A7b")


# ============================================================================ pure functions (unit-tested)
def soil_of(level):
    """'s3v16' -> 3."""
    return int(level[1:].split("v")[0])


def copy_set(copies, heldout):
    """Indices of W_s in the list of copy names: the MARMIT copies and the Lobell copies of every soil except
    `heldout` (None: MARMIT only, the sensitivity set)."""
    return [i for i, c in enumerate(copies)
            if c.startswith("mc") or (heldout is not None and soil_of(c) != heldout)]


def ref_beta(sd0):
    return 0.1 * float(np.median(sd0))


def ref_interval(z, mu0, sd0, k_of, cg, tg, mu_k, sd_k):
    beta = ref_beta(sd0)
    return C.mondrian_cvplus(mu_k, k_of, np.abs(z - mu0) / (sd0 + beta), ALPHA, cg, tg, sd_k + beta)


def a7a_scores(z, mu_states, sd_states, beta):
    """mu_states, sd_states: (n_states, n); state 0 = as observed. Each state normalised by its own sigma-hat."""
    return (np.abs(z[None, :] - mu_states) / (sd_states + beta)).max(0)


def a7a_interval(z, mu_states, sd_states, k_of, cg, tg, mu_k, sd_k):
    beta = ref_beta(sd_states[0])
    return C.mondrian_cvplus(mu_k, k_of, a7a_scores(z, mu_states, sd_states, beta), ALPHA, cg, tg, sd_k + beta)


def s_wet(mu_copies, axis=0):
    """SD (ddof 0) over the copies; no copy -> 0."""
    mu_copies = np.asarray(mu_copies, float)
    if mu_copies.shape[axis] == 0:
        return np.zeros(np.delete(mu_copies.shape, axis))
    return mu_copies.std(axis=axis, ddof=0)


def sigma_tot(sd, sw):
    return np.sqrt(sd ** 2 + sw ** 2)


def a7b_interval(z, mu0, sd0, sw_cal, k_of, cg, tg, mu_k, sd_k, sw_te_k):
    st = sigma_tot(sd0, sw_cal)
    beta = ref_beta(st)
    return C.mondrian_cvplus(mu_k, k_of, np.abs(z - mu0) / (st + beta), ALPHA, cg, tg, sigma_tot(sd_k, sw_te_k) + beta)


def m1_interval(z, mu_states, sd_states, v_states, g_cal, k_of, mu_k, sd_k, v_te, g_te):
    """A3.3 M1 with the given states (rows of mu_states; state 0 = as observed) and index values (same shape)."""
    ns = mu_states.shape[0]
    g4, k4, z4 = np.tile(g_cal, ns), np.tile(k_of, ns), np.tile(z, ns)
    mu4, sd4, v4 = mu_states.ravel(), sd_states.ravel(), v_states.ravel()
    beta_m = 0.1 * float(np.median(sd4))
    edges, mp = A.tercile_groups(v4, g4)
    cg = A.labels(v4, g4, edges, mp)[1]
    tb = A.labels(v_te, g_te, edges, mp)[1]
    return C.mondrian_cvplus(mu_k, k4, np.abs(z4 - mu4) / (sd4 + beta_m), ALPHA, cg, tb, sd_k + beta_m)


def boot_ci(plot_vals, draws):
    """plot_vals: (n_plots_in_group,), draws: (B, n) positions -> (point, lo, hi)."""
    bs = plot_vals[draws].mean(1)
    lo, hi = np.percentile(bs, CI_PCT)
    return float(plot_vals.mean()), float(lo), float(hi)


# ============================================================================ data
def setup(args):
    b = load_bundle(ROOT / "data/HYPERVIEW2", "train", cache_dir=ROOT / "data/features/hv2bench")
    folds = repeated_folds(make_groups(b.y, b.patch["prisma"]), 5, 3, 0)
    Y = b.y.copy()
    if args.smoke:
        Y = Y[np.random.default_rng(12345).permutation(len(Y))]
    g_s2 = np.where(b.s2_single_pixel(), "s2_1px", "s2_full")
    Lb = AB.lob_setup(b)
    CI, o, pair = AB.lob_index(b, Lb)
    levels = list(Lb["factors"])
    soils = sorted({soil_of(l) for l in levels})
    avail = {s: [l for l in levels if soil_of(l) == s] for s in soils}
    return dict(b=b, folds=folds, Y=Y, g_s2=g_s2, Lb=Lb, CI=CI, o=o, pair=pair, levels=levels, soils=soils, avail=avail,
                reps=[0] if args.smoke else [0, 1, 2], pre=Path(args.out))


def fold_data(ctx, r, f):
    pre = ctx["pre"]
    U = [load_unit(A3 / "units" / f"B__r{r}f{f}__inner{k}.npz") for k in range(A.INNER_K)]
    CU = [load_unit(A3 / "calib_units" / f"B__r{r}f{f}__inner{k}__calcopies.npz") for k in range(A.INNER_K)]
    LU = [load_unit(A3 / "lob_units" / f"B__r{r}f{f}__inner{k}.npz") for k in range(A.INNER_K)]
    P1 = [load_unit(pre / "lob_cal_units" / f"B__r{r}f{f}__inner{k}__lobcal.npz") for k in range(A.INNER_K)]
    P2 = [load_unit(pre / "test_copy_units" / f"B__r{r}f{f}__inner{k}__compound.npz") for k in range(A.INNER_K)]
    te = U[0]["te"]
    cal = np.concatenate([u["cal"] for u in U])
    k_of = np.concatenate([np.full(len(u["cal"]), k) for k, u in enumerate(U)])
    tr = np.where(ctx["folds"][r] != f)[0]
    assert np.array_equal(np.sort(cal), tr) and np.array_equal(te, np.where(ctx["folds"][r] == f)[0])
    for k in range(A.INNER_K):
        assert np.array_equal(CU[k]["cal"], U[k]["cal"]) and np.array_equal(P1[k]["cal"], U[k]["cal"])
        assert np.array_equal(LU[k]["te"], te) and np.array_equal(P2[k]["te"], te), "P2 must cover all test plots"
        assert json.loads(str(P1[k]["levels"])) == ctx["levels"]
    copies, inputs = json.loads(str(P2[0]["copies"])), json.loads(str(P2[0]["inputs"]))
    # index values of the MARMIT calibration copies (inputs only), rows as in analysis_v08_a3.calib_fold
    w = A.cal_copies(ctx["b"], tr, r, f)
    pos = np.searchsorted(tr, cal)
    rows_c = [c * len(tr) + pos for c in range(N_MC)]
    assert all(np.array_equal(np.concatenate([u["L"][c] for u in CU]), w["L"][rows_c[c]]) for c in range(N_MC))
    iw = A.idx_from(w["Hw"], w["Mw"], ctx["pair"])
    return dict(U=U, CU=CU, LU=LU, P1=P1, P2=P2, te=te, cal=cal, k_of=k_of, copies=copies, inputs=inputs,
                iw={n: [iw[n][rc] for rc in rows_c] for n in ("I_P", "I_S2")})


def fold_frames(ctx, r, f):
    D = fold_data(ctx, r, f)
    g_s2, CI, o, levels = ctx["g_s2"], ctx["CI"], ctx["o"], ctx["levels"]
    te, cal, k_of, copies, inputs = D["te"], D["cal"], D["k_of"], D["copies"], D["inputs"]
    mp = C.merge_groups(g_s2[cal], S2_ORDER)
    cg, tg = np.array([mp[x] for x in g_s2[cal]]), np.array([mp[x] for x in g_s2[te]])
    cat = lambda key, src: np.concatenate([u[key] for u in src])          # noqa: E731
    frames = []
    for t in EL:
        z = C.to_target(ctx["Y"][cal, TARGETS.index(t)], t)
        zt = C.to_target(ctx["Y"][te, TARGETS.index(t)], t)
        mu0, sd0 = cat(f"{t}__mu_cal", D["U"]), cat(f"{t}__sd_cal", D["U"])
        R0 = np.abs(z - mu0)
        # calibration states in copy order (mc0-2, then the 16 Lobell levels)
        muC = np.stack([cat(f"{t}__mu_c{c}", D["CU"]) for c in range(N_MC)] + [cat(f"{t}__mu_cal@lob@{l}", D["P1"]) for l in levels])
        sdC = np.stack([cat(f"{t}__sd_c{c}", D["CU"]) for c in range(N_MC)] + [cat(f"{t}__sd_cal@lob@{l}", D["P1"]) for l in levels])
        assert copies == [f"mc{c}" for c in range(N_MC)] + levels
        vS2 = np.stack([o["I_S2"] * v for v in D["iw"]["I_S2"]] + [o["I_S2"] * CI[("lob", l)]["I_S2"][cal] for l in levels])
        vP_obs, vS_obs = o["I_P"] * CI[("obs", "-")]["I_P"][cal], o["I_S2"] * CI[("obs", "-")]["I_S2"][cal]
        vP_mc = np.stack([o["I_P"] * v for v in D["iw"]["I_P"]])
        P2mu = np.stack([u[f"{t}__mu"] for u in D["P2"]])                     # (K, 21, 19, m)

        def test_input(name):
            if name == "obs":
                return ("obs", "-"), np.stack([u[f"{t}__mu_te"] for u in D["U"]]), np.stack([u[f"{t}__sd_te"] for u in D["U"]])
            if name in levels:
                return ("lob", name), np.stack([u[f"{t}__mu_te@lob@{name}"] for u in D["LU"]]), \
                    np.stack([u[f"{t}__sd_te@lob@{name}"] for u in D["LU"]])
            return ("km", name), np.stack([u[f"{t}__mu_te@km@{name}"] for u in D["U"]]), \
                np.stack([u[f"{t}__sd_te@km@{name}"] for u in D["U"]])

        for s in ctx["soils"]:
            W = copy_set(copies, s)
            M = copy_set(copies, None)
            assert not any(copies[i] in ctx["avail"][s] for i in W)
            sw_cal_W, sw_cal_M = s_wet(muC[W]), s_wet(muC[M])
            st_W = np.concatenate([[mu0], muC[W]]), np.concatenate([[sd0], sdC[W]])
            st_M = np.concatenate([[mu0], muC[M]]), np.concatenate([[sd0], sdC[M]])
            vW = np.concatenate([[vS_obs], vS2[W]])
            st_reg = np.concatenate([[mu0], muC[:N_MC]]), np.concatenate([[sd0], sdC[:N_MC]]), np.concatenate([[vP_obs], vP_mc])
            tests = ctx["avail"][s] + list(A.K_ALL) + ["obs"]
            for name in tests:
                (fam, lvl), mu_k, sd_k = test_input(name)
                j = inputs.index(name)
                sw_te_W, sw_te_M = s_wet(P2mu[:, j][:, W], axis=1), s_wet(P2mu[:, j][:, M], axis=1)   # (K, m)
                vt = {n: o[n] * CI[(fam, lvl)][n][te] for n in ("I_P", "I_S2")}
                iv = {"cvplus": C.cvplus_interval(mu_k, k_of, R0, ALPHA),
                      "ref": ref_interval(z, mu0, sd0, k_of, cg, tg, mu_k, sd_k),
                      "A7a": a7a_interval(z, *st_W, k_of, cg, tg, mu_k, sd_k),
                      "A7b": a7b_interval(z, mu0, sd0, sw_cal_W, k_of, cg, tg, mu_k, sd_k, sw_te_W),
                      "A7a_M": a7a_interval(z, *st_M, k_of, cg, tg, mu_k, sd_k),
                      "A7b_M": a7b_interval(z, mu0, sd0, sw_cal_M, k_of, cg, tg, mu_k, sd_k, sw_te_M),
                      "M1_IS2_W": m1_interval(z, *st_W, vW, g_s2[cal], k_of, mu_k, sd_k, vt["I_S2"], g_s2[te]),
                      "M1_IP_reg": m1_interval(z, *st_reg, g_s2[cal], k_of, mu_k, sd_k, vt["I_P"], g_s2[te])}
                for meth, (lo, hi) in iv.items():
                    lo_y, hi_y, y = C.from_target(lo, t), C.from_target(hi, t), C.from_target(zt, t)
                    frames.append(pd.DataFrame(dict(
                        repeat=r, fold=f, element=t, heldout=s, method=meth, family=fam, level=lvl, sample_index=te,
                        g_s2=g_s2[te], lo_z=lo, hi_z=hi, z=zt, cov=(lo <= zt) & (zt <= hi), w=hi_y - lo_y,
                        iscore=C.winkler(lo_y, hi_y, y, ALPHA))))
    return pd.concat(frames, ignore_index=True)


# ============================================================================ summaries
def plot_values(d, n):
    """Per-plot coverage (mean over its rows) for all n plots (NaN where absent)."""
    cnt = np.bincount(d.sample_index.values, minlength=n)
    s = np.bincount(d.sample_index.values, weights=d["cov"].values.astype(float), minlength=n)
    with np.errstate(invalid="ignore"):
        return s / np.where(cnt > 0, cnt, np.nan), cnt


def summarise(iv, ctx):
    g_s2 = ctx["g_s2"]
    n = len(g_s2)
    grp = {g: np.where(g_s2 == g)[0] for g in S2_ORDER}
    rng = np.random.default_rng(BOOT_SEED)
    draws = {g: rng.integers(0, len(v), size=(BOOT_N, len(v))) for g, v in grp.items()}
    nrep = len(ctx["reps"])
    cells, folds_, widths = [], [], []
    for (t, meth, s), d in iv.groupby(["element", "method", "heldout"], sort=False):
        ref = iv[(iv.element == t) & (iv.method == "ref") & (iv.heldout == s)]
        sets = {"heldout": d[d.family == "lob"], "km": d[d.family == "km"], "obs": d[d.family == "obs"]}
        rsets = {"heldout": ref[ref.family == "lob"], "km": ref[ref.family == "km"], "obs": ref[ref.family == "obs"]}
        for g in S2_ORDER:
            for set_, q in sets.items():
                qg, rg = q[q.g_s2 == g], rsets[set_][rsets[set_].g_s2 == g]
                lv = sorted(qg.level.unique(), key=str)
                per_level = {}
                for l in lv:
                    ql, rl = qg[qg.level == l], rg[rg.level == l]
                    pv, cnt = plot_values(ql, n)
                    assert (cnt[grp[g]] == nrep).all()
                    point, lo, hi = boot_ci(pv[grp[g]], draws[g])
                    per_level[l] = point
                    cells.append(dict(element=t, method=meth, heldout=s, set=set_, g_s2=g, level=l, coverage=point,
                                      ci_lo=lo, ci_hi=hi, median_width=float(ql.w.median()),
                                      width_ratio=float(ql.w.median() / rl.w.median()), interval_score=float(ql.iscore.mean()),
                                      n_inf=int((~np.isfinite(ql.w)).sum())))
                if set_ == "heldout" and not lv:          # A7.5: a fold with no available level counts as a miss
                    folds_.append(dict(element=t, method=meth, heldout=s, set=set_, g_s2=g, levels="", coverage=np.nan,
                                       ci_lo=np.nan, ci_hi=np.nan, verdict_ok=False, worst_slab=np.nan))
                    continue
                pv, cnt = plot_values(qg, n)
                assert (cnt[grp[g]] == nrep * len(lv)).all()
                point, lo, hi = boot_ci(pv[grp[g]], draws[g])
                folds_.append(dict(element=t, method=meth, heldout=s, set=set_, g_s2=g, levels=",".join(map(str, lv)),
                                   coverage=point, ci_lo=lo, ci_hi=hi, verdict_ok=bool(hi >= NOM),
                                   worst_slab=float(min(per_level.values()))))
                widths.append(dict(element=t, method=meth, heldout=s, set=set_, g_s2=g,
                                   width_ratio=float(qg.w.median() / rg.w.median()), median_width=float(qg.w.median())))
    return pd.DataFrame(cells), pd.DataFrame(folds_), pd.DataFrame(widths)


def pass_map(F, Wd):
    rows = []
    for meth in RULED:
        for t in EL:
            for g in S2_ORDER:
                f = F[(F.method == meth) & (F.element == t) & (F.g_s2 == g)]
                w = Wd[(Wd.method == meth) & (Wd.element == t) & (Wd.g_s2 == g)]
                na = int(f[f.set == "heldout"].verdict_ok.sum())
                nb = int(f[f.set == "km"].verdict_ok.sum())
                wh = float(w[w.set == "heldout"].width_ratio.median())
                wk = float(w[w.set == "km"].width_ratio.median())
                ok_a, ok_b, ok_c = na >= FOLDS_NEEDED, nb >= FOLDS_NEEDED, (wh <= WIDTH_MAX) and (wk <= WIDTH_MAX)
                worst = f[f.set == "heldout"].sort_values("coverage").head(1)
                rows.append(dict(method=meth, element=t, g_s2=g, a_folds_ok=na, a=ok_a, b_folds_ok=nb, b=ok_b,
                                 width_heldout=wh, width_km=wk, c=ok_c, cell_pass=bool(ok_a and ok_b and ok_c),
                                 worst_fold=int(worst.heldout.iloc[0]) if len(worst) else None))
    P = pd.DataFrame(rows)
    verdict = {m: ("success" if P[P.method == m].cell_pass.all() else "partial") for m in RULED}
    return P, verdict


def secondary(iv, ctx):
    """Reference on the as-observed plots by o * I_S2 quintile within each S2 group (descriptive)."""
    g_s2, o, CI = ctx["g_s2"], ctx["o"], ctx["CI"]
    v = o["I_S2"] * CI[("obs", "-")]["I_S2"]
    q = np.zeros(len(v), int)
    edges = {}
    for g in S2_ORDER:
        m = g_s2 == g
        edges[g] = np.quantile(v[m], [0.2, 0.4, 0.6, 0.8])
        q[m] = (v[m][:, None] > edges[g][None, :]).sum(1)
    s0 = ctx["soils"][0]
    d = iv[(iv.method == "ref") & (iv.family == "obs") & (iv.heldout == s0)].copy()
    d["quintile"] = q[d.sample_index.values] + 1
    d["alpha"], d["inf"] = ALPHA, ~np.isfinite(d.w)
    _, m = A.pool(d, ["element", "g_s2", "quintile"])
    return m, edges


def hero(cells, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    d = cells[(cells.set == "heldout") & cells.method.isin(HERO)].copy()
    d["smc"] = d.level.str.split("v").str[1].astype(int)
    fig, axes = plt.subplots(len(EL), len(S2_ORDER), figsize=(9, 6.5), sharex=True, sharey=True)
    for i, t in enumerate(EL):
        for j, g in enumerate(S2_ORDER):
            ax = axes[i, j]
            for meth in HERO:
                q = d[(d.element == t) & (d.g_s2 == g) & (d.method == meth)].groupby("smc").coverage.mean()
                ax.plot(q.index, q.values, marker="o", label=METHODS[meth])
            ax.axhline(NOM, color="k", lw=0.8, ls="--")
            ax.set_title(f"{t}, {'S2 one-pixel' if g == 's2_1px' else 'S2 full-mask'}", fontsize=10)
            ax.set_xticks([5, 9, 16, 23])
            if i == len(EL) - 1:
                ax.set_xlabel("held-out soil moisture level (vol%)")
            if j == 0:
                ax.set_ylabel("90% interval coverage")
    axes[0, 0].legend(fontsize=7, loc="lower left")
    fig.suptitle("A7: coverage on held-out-soil copies (mean over the 4 leave-one-soil-out folds)", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ============================================================================ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "results/v0.10/a7"))
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()
    stamp = time.strftime("%Y%m%d_%H%M%S")
    an = Path(args.out) / "analysis" / ("smoke" if args.smoke else "rule") / stamp
    an.mkdir(parents=True, exist_ok=False)
    ctx = setup(args)
    p0 = [ctx["pre"] / "p0_checks" / f"B__r{r}f{f}__inner{k}__p0.json" for r in ctx["reps"] for f in range(5)
          for k in range(A.INNER_K)]
    if not all(p.exists() and json.loads(p.read_text(encoding="utf-8"))["passed"] for p in p0):
        raise SystemExit("A7 pre-step P0 incomplete or failed for the units needed")
    t0 = time.time()
    iv = pd.concat([fold_frames(ctx, r, f) for r in ctx["reps"] for f in range(5)], ignore_index=True)
    # checks: methods that do not depend on the held-out soil give identical intervals in every fold
    for meth in ("cvplus", "ref", "M1_IP_reg", "A7a_M", "A7b_M"):
        base = iv[(iv.method == meth) & (iv.heldout == ctx["soils"][0]) & (iv.family != "lob")]
        for s in ctx["soils"][1:]:
            other = iv[(iv.method == meth) & (iv.heldout == s) & (iv.family != "lob")]
            assert np.array_equal(base.lo_z.values, other.lo_z.values) and np.array_equal(base.hi_z.values, other.hi_z.values), meth
    iv.to_parquet(an / "intervals.parquet")
    cells, F, Wd = summarise(iv, ctx)
    P, verdict = pass_map(F, Wd)
    sec, edges = secondary(iv, ctx)
    cells.to_csv(an / "coverage_cells.csv", index=False)
    F.to_csv(an / "fold_coverage.csv", index=False)
    Wd.to_csv(an / "width_ratio.csv", index=False)
    P.to_csv(an / "pass_map.csv", index=False)
    sec.to_csv(an / "secondary_is2_quintiles.csv", index=False)
    hero(cells, an / "hero_coverage_vs_level.png")
    head = ("# A7 results — PERMUTED LABELS (smoke; no real result)" if args.smoke else "# A7 results (Amendment A7, tag prereg-v1-a7)")
    L = [head, "", f"Version {__version__}; git {git_info(ROOT)}; repeats {ctx['reps']}; 90% intervals.", "",
         "## Pass map (A7.6)", "", A.md_table(P), "",
         "Verdict: " + "; ".join(f"{m}: **{v}**" for m, v in verdict.items()), "",
         "## Fold coverage (97.5% plot bootstrap)", "", A.md_table(F[F.method.isin(list(RULED) + ["ref"])]), "",
         "## Width ratios (median width / reference)", "",
         A.md_table(Wd[Wd.method.isin(list(RULED) + ["M1_IS2_W", "cvplus"])]), "",
         "## As observed (reported, not ruled)", "", A.md_table(F[F.set == "obs"]), "",
         "## Sensitivity: MARMIT copies only", "", A.md_table(F[F.method.isin(["A7a_M", "A7b_M"])]), "",
         "## Secondary (descriptive): reference coverage on as-observed plots by o·I_S2 quintile", "",
         A.md_table(sec), "", f"Quintile edges: {json.dumps({k: v.tolist() for k, v in edges.items()})}"]
    (an / "table.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    meta = dict(version=__version__, git=git_info(ROOT), smoke=args.smoke, reps=ctx["reps"], levels=ctx["levels"],
                avail={str(k): v for k, v in ctx["avail"].items()}, boot=[BOOT_N, BOOT_SEED, CI_PCT], verdict=verdict,
                seconds=time.time() - t0)
    (an / "meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    msg = f"A7 {'smoke (permuted labels)' if args.smoke else 'rule'}: " + "; ".join(f"{m} {v}" for m, v in verdict.items())
    (an / "run_summary.txt").write_text(msg, encoding="utf-8")
    print(msg)


if __name__ == "__main__":
    main()
