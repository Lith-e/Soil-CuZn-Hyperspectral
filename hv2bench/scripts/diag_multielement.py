"""UNREGISTERED, EXPLORATORY DIAGNOSTIC: could the other four elements (B, Fe, S, Mn) help predict Cu and Zn?

    python diag_multielement.py --out results/v0.9/diag_multielement [--smoke]

Not in PREREGISTRATION.md. No threshold, no test, no claim. No new model family for the paper, no refit of the
main model B, no change of any threshold or method. Steps 1 and 3 fit nothing. Step 2 fits the small oracle
ExtraTrees the user asked for (true labels as inputs; not a usable model).

Readings of open details (written before the run):
  * Folds: cv.make_groups + cv.repeated_folds(groups, 5, 3, 0), as everywhere (15 outer folds). Stop rule: the test
    plots of every saved unit used here must equal the test plots of these folds, and the B units must reproduce
    the published accuracy of B (Cu 0.534, Zn 0.372; PREREGISTRATION.md, "A3 outcome, part 1") to 3 decimals.
  * S2 groups: one-pixel = n_soil(S2) <= 2 (data.py, Bundle.s2_single_pixel), else full-mask.
  * Step 1 (labels only): Spearman rho and Pearson r between each of Cu, Zn and each of B, Fe, S, Mn, on the mg/kg
    labels, and Pearson r on log labels (both sides logged). Spearman is a rank statistic, so it is the same for
    the log versions and is given once. All 1,876 plots, and within each S2 group. scipy.stats.spearmanr / pearsonr
    (https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.spearmanr.html).
  * Step 2 (oracle): per outer fold and per element (Cu, Zn; one model each, as the winner fits elements
    separately), sklearn ExtraTreesRegressor(n_estimators=500, random_state=1), every other setting the sklearn
    default (https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.ExtraTreesRegressor.html; Geurts,
    Ernst, Wehenkel 2006, doi:10.1007/s10994-006-6226-1, DOI from memory, not checked). Inputs: the TRUE mg/kg
    labels of B, Fe, S, Mn of the same plot, nothing else (no spectra). Target: mg/kg, as for B. nMSE = MSE / MSE
    of the training-fold mean (item 1), mean and sample SD over the 15 folds. Per S2 group: MSE over the group's
    test plots / MSE of the training-fold mean (whole training fold) over the same plots (the A3.7 / A4
    denominator). Shown next to it for context, from the saved units on the same folds: B.
  * Step 3 (saved predictions only): "the saved six-element in-fold winner units in results/v0.6/a2/units" =
    nozero__r{r}f{f}.npz, the only six-element units there that cover all 15 folds. That is model A of A2.3 (zero
    bands removed, 183 bands), not B and not the v0.4.1 winner. Its as-observed predictions ("P@clean@-", columns
    in TARGETS order, mg/kg) of B (boron), Fe, S, Mn are used. Residuals of the main model B: observed - predicted,
    mg/kg, from B__r{r}f{f}__full.npz ("<t>__raw_te"), as observed. Also written to the CSV: the log residual
    (log observed - "<t>__mu_te"). Both units of a fold hold the same test plots (checked), so each residual is
    paired with predictions that were also made out of fold for that plot. Correlation: pooled over the 1,876
    plots of one repeat (every plot is tested once per repeat), all plots and within each S2 group; reported as
    the mean over the 3 repeats, with the smallest and largest repeat in the CSV.
  * --smoke (code check, no real result): repeat 0 only; the label rows are permuted against the plots (seed
    12345, as in A3) AND the Cu and Zn columns are permuted against the other four elements (seed 12346), because
    steps 1 and 2 use only the relation between labels, which a row permutation alone would leave intact. The
    accuracy stop rule is skipped in the smoke run.
  * Limits, stated in the output: the 15 folds are 5 folds x 3 repeats of the same plots (not independent); the
    oracle uses labels that are not available at prediction time; correlations carry no test.

Writes <out>/<timestamp>/{table.md, step1_label_corr.csv, step2_oracle_folds.csv, step2_oracle_summary.csv,
step3_resid_corr.csv, checks.json, meta.json} and <out>/run_summary.txt.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import scipy
import sklearn
from scipy import stats
from sklearn.ensemble import ExtraTreesRegressor

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hv2bench import TARGETS, __version__  # noqa: E402
from hv2bench.cv import make_groups, repeated_folds  # noqa: E402
from hv2bench.data import load_bundle  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_conformal import git_info, load_unit  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
LABEL = "UNREGISTERED, EXPLORATORY DIAGNOSTIC"
EL = ["Cu", "Zn"]
OTHER = ["B", "Fe", "S", "Mn"]
SUBSETS = {"all": "all plots", "s2_full": "S2 full-mask", "s2_1px": "S2 one-pixel"}
B_PUBLISHED = {"Cu": 0.534, "Zn": 0.372}
N_TREES, SEED = 500, 1


def rel(p):
    return str(Path(p).resolve().relative_to(ROOT)).replace("\\", "/")


def masks(g_s2, idx=None):
    g = g_s2 if idx is None else g_s2[idx]
    return {"all": np.ones(len(g), bool), "s2_full": g == "s2_full", "s2_1px": g == "s2_1px"}


def corr(a, b):
    return float(stats.spearmanr(a, b)[0]), float(stats.pearsonr(a, b)[0])


def msd(v):
    v = np.asarray(v, float)
    return f"{v.mean():.3f} ± {v.std(ddof=1):.3f}" if len(v) > 1 else f"{v.mean():.3f}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--data-dir", default=str(ROOT / "data/HYPERVIEW2"))
    ap.add_argument("--cache-dir", default=str(ROOT / "data/features/hv2bench"))
    ap.add_argument("--b-units", default=str(ROOT / "results/v0.8/a3/units"))
    ap.add_argument("--six-units", default=str(ROOT / "results/v0.6/a2/units"))
    ap.add_argument("--n-jobs", type=int, default=6)
    ap.add_argument("--smoke", action="store_true", help="labels permuted, repeat 0 only (code check; no real result)")
    a = ap.parse_args()
    t0 = time.time()
    out = Path(a.out)
    an = out / time.strftime("%Y%m%d_%H%M%S")
    an.mkdir(parents=True, exist_ok=False)

    b = load_bundle(a.data_dir, "train", cache_dir=a.cache_dir)
    groups = make_groups(b.y, b.patch["prisma"])
    folds = repeated_folds(groups, 5, 3, 0)
    g_s2 = np.where(b.s2_single_pixel(), "s2_1px", "s2_full")
    Y = b.y.copy()
    if a.smoke:
        Y = Y[np.random.default_rng(12345).permutation(len(Y))]
        p2 = np.random.default_rng(12346).permutation(len(Y))
        for t in EL:
            Y[:, TARGETS.index(t)] = Y[p2, TARGETS.index(t)]
    reps = [0] if a.smoke else [0, 1, 2]
    N = len(Y)
    col = {t: TARGETS.index(t) for t in TARGETS}
    assert (Y > 0).all(), "a label is <= 0: the log versions are undefined"
    M = masks(g_s2)
    n_sub = {s: int(m.sum()) for s, m in M.items()}

    # ------------------------------------------------------------------ step 1: label correlations
    r1 = []
    for t in EL:
        for o in OTHER:
            for s, m in M.items():
                y, x = Y[m, col[t]], Y[m, col[o]]
                rho, r = corr(y, x)
                r1.append(dict(element=t, other=o, subset=s, n=int(m.sum()), spearman=rho, pearson=r,
                               pearson_log=corr(np.log(y), np.log(x))[1]))
    S1 = pd.DataFrame(r1)
    S1.to_csv(an / "step1_label_corr.csv", index=False)

    # ------------------------------------------------------------------ steps 2 and 3, fold by fold
    X = Y[:, [col[o] for o in OTHER]]
    r2, frames, problems = [], [], []
    for r in reps:
        for f in range(5):
            te = np.where(folds[r] == f)[0]
            tr = np.where(folds[r] != f)[0]
            UB = load_unit(Path(a.b_units) / f"B__r{r}f{f}__full.npz")
            U6 = load_unit(Path(a.six_units) / f"nozero__r{r}f{f}.npz")
            if not (np.array_equal(UB["te"], te) and np.array_equal(U6["te"], te)):
                problems.append(f"r{r}f{f}: test plots of the saved units differ from the folds")
                continue
            P6 = U6["P@clean@-"]
            fr = pd.DataFrame({"repeat": r, "fold": f, "plot": te, "g_s2": g_s2[te]})
            for o in OTHER:
                fr[f"pred_{o}"] = P6[:, col[o]]
            mt = masks(g_s2, te)
            for t in EL:
                y, mu = Y[te, col[t]], Y[tr, col[t]].mean()
                et = ExtraTreesRegressor(n_estimators=N_TREES, random_state=SEED, n_jobs=a.n_jobs)
                p_or = et.fit(X[tr], Y[tr, col[t]]).predict(X[te])
                p_b = UB[f"{t}__raw_te"]
                fr[f"res_{t}"] = y - p_b
                fr[f"logres_{t}"] = np.log(y) - UB[f"{t}__mu_te"]
                for s, m in mt.items():
                    den = ((y[m] - mu) ** 2).mean()
                    r2.append(dict(repeat=r, fold=f, element=t, subset=s, n=int(m.sum()),
                                   nmse_oracle=float(((p_or[m] - y[m]) ** 2).mean() / den),
                                   nmse_B=float(((p_b[m] - y[m]) ** 2).mean() / den)))
            frames.append(fr)
            print(f"r{r}f{f} done ({time.time() - t0:.0f}s)", flush=True)
    F2 = pd.DataFrame(r2)
    if not problems and not a.smoke:
        for t in EL:
            v = F2[(F2.element == t) & (F2.subset == "all")].nmse_B.mean()
            if abs(v - B_PUBLISHED[t]) > 6e-4:
                problems.append(f"B {t}: nMSE from the saved units {v:.4f}, published {B_PUBLISHED[t]}")
    checks = dict(folds=len(frames), n_plots=N, n_subset=n_sub, problems=problems,
                  nmse_B_from_units={t: float(F2[(F2.element == t) & (F2.subset == "all")].nmse_B.mean()) for t in EL}
                  if len(F2) else None)
    (an / "checks.json").write_text(json.dumps(checks, indent=2), encoding="utf-8")
    if problems:
        msg = f"STOP ({LABEL}): " + "; ".join(problems)
        (out / "run_summary.txt").write_text(msg, encoding="utf-8")
        print(msg)
        sys.exit(2)
    F2.to_csv(an / "step2_oracle_folds.csv", index=False)
    S2 = (F2.groupby(["element", "subset"], sort=False)[["nmse_oracle", "nmse_B"]].agg(["mean", "std"]))
    S2.columns = [f"{c}_{k}" for c, k in S2.columns]
    S2 = S2.reset_index()
    S2.to_csv(an / "step2_oracle_summary.csv", index=False)

    D = pd.concat(frames, ignore_index=True)
    r3 = []
    for t in EL:
        for o in OTHER:
            for s in SUBSETS:
                per = []
                for r in reps:
                    d = D[D.repeat == r]
                    d = d if s == "all" else d[d.g_s2 == s]
                    rho, pr = corr(d[f"res_{t}"], d[f"pred_{o}"])
                    per.append((rho, pr, corr(d[f"logres_{t}"], d[f"pred_{o}"])[0], len(d)))
                per = np.array(per)
                r3.append(dict(residual_of=t, predicted=o, subset=s, n=int(per[0, 3]), repeats=len(reps),
                               spearman=per[:, 0].mean(), spearman_min=per[:, 0].min(), spearman_max=per[:, 0].max(),
                               pearson=per[:, 1].mean(), pearson_min=per[:, 1].min(), pearson_max=per[:, 1].max(),
                               spearman_logres=per[:, 2].mean()))
    S3 = pd.DataFrame(r3)
    S3.to_csv(an / "step3_resid_corr.csv", index=False)

    # ------------------------------------------------------------------ tables
    def g1(t, o, s):
        q = S1[(S1.element == t) & (S1.other == o) & (S1.subset == s)].iloc[0]
        return f"{q.spearman:+.2f} / {q.pearson:+.2f} / {q.pearson_log:+.2f}"

    def g3(t, o, s):
        q = S3[(S3.residual_of == t) & (S3.predicted == o) & (S3.subset == s)].iloc[0]
        return f"{q.spearman:+.2f} / {q.pearson:+.2f}"

    head = " | ".join(f"{SUBSETS[s]} (n = {n_sub[s]:,})" for s in SUBSETS)
    L = [f"# {LABEL}: could B, Fe, S, Mn help predict Cu and Zn?", "",
         "**Not registered (not in PREREGISTRATION.md). Exploratory and descriptive: no threshold, no test, no claim.**"
         + (" **SMOKE RUN: labels permuted (rows against plots; Cu and Zn against the other four), repeat 0 only; "
            "the numbers mean nothing.**" if a.smoke else ""), "",
         f"Data: the {N:,} training plots of HYPERVIEW2 (labels in mg/kg). Folds: grouped 5 folds × {len(reps)} "
         f"repeat(s) (cv.repeated_folds(groups, 5, 3, 0)), {len(frames)} outer folds. No refit of B; steps 1 and 3 fit "
         "nothing.", "",
         f"## Step 1 ({LABEL}). Label correlations", "",
         "Cell: Spearman ρ / Pearson r (mg/kg) / Pearson r (log–log). Spearman is the same for the log versions.", "",
         f"| Pair | {head} |", "|---|---|---|---|"]
    for t in EL:
        for o in OTHER:
            L.append(f"| {t} – {o} | " + " | ".join(g1(t, o, s) for s in SUBSETS) + " |")
    L += ["", f"## Step 2 ({LABEL}). Oracle upper bound: ExtraTrees on the TRUE labels of B, Fe, S, Mn", "",
          f"ExtraTreesRegressor({N_TREES} trees, random_state={SEED}, other settings sklearn defaults), one model per "
          "element and outer fold; inputs = the true mg/kg labels of B, Fe, S, Mn only (no spectra). **Not a usable "
          "model: these labels do not exist at prediction time.** nMSE = MSE / MSE of the training-fold mean, mean ± "
          f"SD over {len(frames)} folds. Last column, for context only: the saved main model B (spectra) on the same "
          "folds.", "",
          "| Element | Plots | Oracle nMSE | B nMSE (saved units) |", "|---|---|---|---|"]
    for t in EL:
        for s in SUBSETS:
            q = F2[(F2.element == t) & (F2.subset == s)]
            L.append(f"| {t} | {SUBSETS[s]} | {msd(q.nmse_oracle)} | {msd(q.nmse_B)} |")
    L += ["", "S2-group rows: MSE over the group's test plots / MSE of the training-fold mean over the same plots.", "",
          f"## Step 3 ({LABEL}). Residuals of B against the predicted B (boron), Fe, S, Mn", "",
          "Residual = observed − predicted (mg/kg), main model B, out of fold, as observed (results/v0.8/a3/units, "
          "full units). Predicted B (boron), Fe, S, Mn: the saved six-element in-fold winner units "
          "results/v0.6/a2/units/nozero__r*f*.npz (model A of A2.3: zero bands removed, 183 bands; not B, not the "
          "v0.4.1 winner), as observed, out of fold, same test plots. No refit. Cell: Spearman ρ / Pearson r, pooled "
          f"over the plots of a repeat, mean over {len(reps)} repeat(s).", "",
          f"| Residual of | Predicted element | {head} |", "|---|---|---|---|---|"]
    for t in EL:
        for o in OTHER:
            L.append(f"| {t} | {o}{' (boron)' if o == 'B' else ''} | " + " | ".join(g3(t, o, s) for s in SUBSETS) + " |")
    L += ["", "Limits: the 15 folds are 5 folds × 3 repeats of the same 1,876 plots, so fold SDs describe folds that "
          "share plots; no test is attached to any correlation or difference. The oracle uses true labels as inputs. "
          "Step 3 pairs residuals of B with predictions of another fitted model (A). The residual contains B's own "
          "prediction (observed − predicted), and the predictions of all elements are made from the same spectra, "
          "so a step-3 correlation can be non-zero without any link between the labels: in the permuted-label code "
          "check (labels meaningless) the step-3 cells reached |ρ| 0.47 (runs/*_v09_diag_multielement_smoke). Spearman of the log residual, "
          "and the smallest and largest repeat, are in step3_resid_corr.csv.",
          "", f"Code: hv2bench/scripts/diag_multielement.py, git {git_info(ROOT)}.", ""]
    (an / "table.md").write_text("\n".join(L), encoding="utf-8")

    def o2(t):
        return msd(F2[(F2.element == t) & (F2.subset == "all")].nmse_oracle)

    def top3(t):
        q = S3[(S3.residual_of == t) & (S3.subset == "all")]
        q = q.loc[q.spearman.abs().idxmax()]
        return f"{t} residual: largest |rho| {q.spearman:+.2f} (predicted {q.predicted})"

    summary = (f"{LABEL} (not registered): oracle ExtraTrees on true B, Fe, S, Mn labels, nMSE Cu {o2('Cu')}, Zn "
               f"{o2('Zn')} ({len(frames)} folds; B from saved units: Cu "
               f"{msd(F2[(F2.element == 'Cu') & (F2.subset == 'all')].nmse_B)}, Zn "
               f"{msd(F2[(F2.element == 'Zn') & (F2.subset == 'all')].nmse_B)}); step 3, all plots: {top3('Cu')}; "
               f"{top3('Zn')}; no test, no claim")
    (an / "meta.json").write_text(json.dumps(dict(
        label=LABEL, registered=False, smoke=a.smoke, args=vars(a), version=__version__, **git_info(ROOT),
        label_permutation_seeds=[12345, 12346] if a.smoke else None, repeats=reps, n_trees=N_TREES, random_state=SEED,
        sklearn=sklearn.__version__, scipy=scipy.__version__, numpy=np.__version__, pandas=pd.__version__,
        python=sys.version, seconds=round(time.time() - t0, 1), summary=summary), indent=2, default=str),
        encoding="utf-8")
    (out / "run_summary.txt").write_text(("SMOKE (labels permuted): " if a.smoke else "") + summary + f" | {rel(an)}",
                                         encoding="utf-8")
    print((an / "table.md").read_text(encoding="utf-8"))
    print(f"done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
