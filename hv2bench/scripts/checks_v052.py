#!/usr/bin/env python
"""hv2bench v0.5.2 checks C1-C6 (no regression model refitted; published outputs only read).

    python scripts/checks_v052.py --check C1 --out results/v0.5.2/checks/C1_metadata/<timestamp>
    python scripts/checks_v052.py --check summary --root results/v0.5.2/checks

Every run writes to a NEW folder (the script refuses an existing non-empty --out).
C1  acquisition metadata (catalog.v2.parquet, README, npz keys, wavelengths.json, train_gt / submission columns);
    batch proxies (file order, upload time, file size) vs the S2 one-pixel group, train and test.
C2  test-set composition (inputs only): D1 mask statistics for the 1,888 test plots; the D1 / Task 4 shift
    classifier (52 PCA features, transformers and classifier fitted on the TRAINING plots only) applied to the
    test inputs. Descriptive, transductive check.
C3  MARMIT levels m1-m7: parameters, relative reflectance drop at 550 / 1650 / 2200 nm (PRISMA) and the nearest
    S2 bands, vs the spread of those bands within the training plots; SMC mapping from the thesis figure.
C4  PRISMA bands with exact zeros (train and test raw files); survival through each band-removal set; raw-band
    picks recorded in every saved winner unit (`info`). RFE selections are not saved; not refitted.
C5  Task 7 moisture attribution: Δ prediction = Δf + λΔg from the saved bottleneck units.
C6  robustness figure redrawn from results/v0.5/robustness/robustness.csv only (fig_v05.figure_v2).
"""
from __future__ import annotations

import argparse
import glob
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "hv2bench"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hv2bench import FOCUS, __version__  # noqa: E402
from diagnostics_v051 import md_table  # noqa: E402

DATA = ROOT / "data/HYPERVIEW2"
CACHE = ROOT / "data/features/hv2bench"
V052_CACHE = ROOT / "data/features/hv2bench_v052"
GROUP = {False: "S2 full-mask", True: "S2 one-pixel"}


def git_info():
    from run_conformal import git_info as gi
    return gi(ROOT)


def bundle(split):
    from hv2bench.data import load_bundle
    return load_bundle(DATA, split, cache_dir=CACHE)


# ----------------------------------------------------------------------------- shared: mask stats and zero bands
def mask_stats(split: str) -> pd.DataFrame:
    """D1 per-plot mask statistics (diagnostics_v051._mask_stats_one) for a split; cached, never recomputed."""
    from diagnostics_v051 import MASK_CACHE, _mask_stats_one
    from hv2bench.data import SENSORS
    cache = MASK_CACHE if split == "train" else V052_CACHE / f"mask_stats_{split}.parquet"
    files = sorted((DATA / split / "msi_satellite").glob("*.npz"))
    if cache.exists():
        df = pd.read_parquet(cache)
        if len(df) == len(files):
            return df
    rows = []
    for i in range(len(files)):
        r = {"sample_index": i}
        for tag, sensor in (("s2", "s2"), ("pr", "prisma")):
            folder, _, scale = SENSORS[sensor]
            r |= _mask_stats_one(DATA / split / folder / f"{i:04d}.npz", scale, tag)
        rows.append(r)
    df = pd.DataFrame(rows)
    cache.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(cache)
    return df


def zero_bands(split: str) -> dict:
    """Per plot and PRISMA band: any pixel exactly 0 / all pixels exactly 0 (raw files; cached)."""
    cache = V052_CACHE / f"prisma_zero_bands_{split}.npz"
    if cache.exists():
        with np.load(cache) as z:
            return {k: z[k] for k in z.files}
    files = sorted((DATA / split / "hsi_satellite").glob("*.npz"))
    anyz, allz = [], []
    for f in files:
        with np.load(f) as z:
            d = z["data"]
        anyz.append((d == 0).any((1, 2)))
        allz.append((d == 0).all((1, 2)))
    out = {"any_zero": np.array(anyz), "all_zero": np.array(allz)}
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(cache, **out)
    return out


def auc(score, lab):
    from scipy.stats import mannwhitneyu
    lab = np.asarray(lab, bool)
    u = mannwhitneyu(np.asarray(score, float)[lab], np.asarray(score, float)[~lab]).statistic
    return float(u / (lab.sum() * (~lab).sum()))


def runs_z(lab):
    """Wald-Wolfowitz runs test along the file order: z < 0 means the group comes in blocks."""
    lab = np.asarray(lab, bool)
    n1, n2 = lab.sum(), (~lab).sum()
    r = 1 + int((lab[1:] != lab[:-1]).sum())
    mu = 2 * n1 * n2 / (n1 + n2) + 1
    var = 2 * n1 * n2 * (2 * n1 * n2 - n1 - n2) / ((n1 + n2) ** 2 * (n1 + n2 - 1))
    return r, float(mu), float((r - mu) / np.sqrt(var))


# ============================================================================ C1
def check_c1(args, out):
    cat = pd.read_parquet(DATA / "catalog.v2.parquet")
    fields = []
    for c in cat.columns:
        v = cat[c]
        if c == "assets":
            keys = sorted({k for a in v for k in a["asset"].keys()})
            desc = "per-file asset record with keys " + ", ".join(keys)
        elif c == "bbox":
            nz = int(v.map(lambda b: any(x != 0 for x in b.values())).sum())
            desc = f"{nz} of {len(v)} non-zero"
        elif c == "geometry":
            desc = f"{v.map(bytes).nunique()} distinct value (empty polygon)"
        elif c in ("stac_extensions", "links"):
            desc = f"{int(v.map(len).gt(0).sum())} non-empty"
        elif c == "datetime":
            desc = f"{v.min()} to {v.max()} (catalogue upload time)"
        else:
            desc = f"{v.astype(str).nunique()} distinct: " + ", ".join(sorted(v.astype(str).unique())[:3])
        fields.append(dict(field=c, content=desc))
    F = pd.DataFrame(fields)
    other = []
    for split in ("train", "test"):
        for fol in ("hsi_satellite", "msi_satellite"):
            fs = sorted((DATA / split / fol).glob("*.npz"))
            keys = set()
            for f in fs:
                with np.load(f) as z:
                    keys |= set(z.files)
            other.append(dict(source=f"{split}/{fol}/*.npz ({len(fs)} files)", content="keys: " + ", ".join(sorted(keys))))
    other += [dict(source="wavelengths.json", content="keys: " + ", ".join(json.loads((DATA / "wavelengths.json").read_text()).keys())),
              dict(source="train_gt.csv", content="columns: " + ", ".join(pd.read_csv(DATA / "train_gt.csv", nrows=1).columns)),
              dict(source="submission.csv", content="columns: " + ", ".join(pd.read_csv(DATA / "submission.csv", nrows=1).columns)),
              dict(source="README.md / README.md-71197", content="dataset description only (no per-plot metadata); "
                   "the two files differ in line endings and one typo")]
    O = pd.DataFrame(other)
    # batch proxies
    href = cat.assets.map(lambda a: a["asset"]["href"].split("/stage/")[-1])
    meta = pd.DataFrame({"path": href, "upload_ts": cat.assets.map(lambda a: a["asset"]["timestamp"]),
                         "size": cat.assets.map(lambda a: a["asset"]["size"])})
    rows = []
    for split in ("train", "test"):
        M = mask_stats(split)
        one = (M.s2_n_soil <= 2).to_numpy()
        idx = M.sample_index.to_numpy()
        r_, mu, z = runs_z(one)
        rec = {"split": split, "plots": len(M), "S2 one-pixel": int(one.sum()),
               "AUC sample_index": auc(idx, one), "runs along file order (expected)": f"{r_} ({mu:.0f})", "runs z": z}
        for fol, tag in (("msi_satellite", "S2"), ("hsi_satellite", "PRISMA")):
            m = meta[meta.path.str.startswith(f"{split}/{fol}/")].copy()
            m["i"] = m.path.str.extract(r"(\d+)\.npz$")[0].astype(int)
            m = m.set_index("i").loc[idx]
            ts = m.upload_ts.map(lambda t: t.timestamp()).to_numpy()
            rec[f"AUC upload time ({tag})"] = auc(ts, one)
            rec[f"AUC file size ({tag})"] = auc(m["size"].to_numpy(float), one)
        rows.append(rec)
    B = pd.DataFrame(rows)
    B.to_csv(out / "batch_proxies.csv", index=False)
    F.to_csv(out / "catalog_fields.csv", index=False)
    O.to_csv(out / "other_metadata.csv", index=False)
    L = ["## C1. Acquisition metadata", "",
         "**No scene ID, acquisition date, tile or batch field exists** in the downloaded data. "
         "catalog.v2.parquet is a STAC file list (one row per file, 9,409 rows): its datetime and asset "
         "timestamps are the catalogue upload time (all within one second on 2025-05-22), bbox is zero and "
         "geometry empty for every row, and there are no links or extensions.", "",
         md_table(F), "", md_table(O), "",
         "Batch proxies vs the S2 one-pixel group (S2 soil pixels ≤ 2; AUC 0.5 = no separation; "
         "runs z < 0 = the group comes in blocks along the file order). File size follows patch size, so it "
         "is a mask proxy, not a batch:", "", md_table(B), ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return B.to_dict("records")


# ============================================================================ C2
def check_c2(args, out):
    from run_site_shift import shift_classifier
    from hv2bench.cv import make_groups
    from hv2bench.models_classical import HypeSpectral
    btr, bte = bundle("train"), bundle("test")
    Mtr, Mte = mask_stats("train"), mask_stats("test")
    assert np.array_equal(Mte.s2_n_soil.to_numpy(), bte.n_soil["s2"])
    Ztr, Zte = zero_bands("train"), zero_bands("test")
    one_tr, one_te = btr.s2_single_pixel(), bte.s2_single_pixel()
    stats = []
    for split, M, Z, one, b in (("train", Mtr, Ztr, one_tr, btr), ("test", Mte, Zte, one_te, bte)):
        for g in (False, True):
            k = one == g
            m = M[k]
            stats.append({"split": split, "group (mask rule)": GROUP[g], "plots": int(k.sum()),
                          "S2 soil px, median [min, max]": f"{m.s2_n_soil.median():g} [{m.s2_n_soil.min()}, {m.s2_n_soil.max()}]",
                          "S2 patch px, median [min, max]": f"{m.s2_n_pix.median():g} [{m.s2_n_pix.min()}, {m.s2_n_pix.max()}]",
                          "PRISMA: plots with any exact 0": f"{int(Z['any_zero'][k].any(1).sum())}",
                          "PRISMA patch mean: plots with a 0 band": f"{int((b.patch['prisma'][k] == 0).any(1).sum())}"})
    S = pd.DataFrame(stats)
    # D1 / Task 4 classifier: transformers and classifier fitted on the training plots only
    src, tgt = np.where(~one_tr)[0], np.where(one_tr)[0]
    groups = make_groups(btr.y, btr.patch["prisma"])
    hs = HypeSpectral()
    hsi, msi = HypeSpectral._raw(btr, src)
    hs.fit_transformers(hsi, msi)

    def feats(b):
        H, Mm = HypeSpectral._raw(b, np.arange(b.n))
        return np.hstack([hs.pca_hsi.transform(H), hs.pca_hsi_f.transform(H[:, hs.keep]),
                          hs.pca_msi.transform(hs.msi_scaler.transform(Mm))])
    Ftr, Fte = feats(btr), feats(bte)
    saved = np.load(ROOT / "results/v0.5/site_shift/units/winner__full.npz")["pca_features"]
    assert np.max(np.abs(Ftr - saved)) < 1e-8
    _, info, clf = shift_classifier(Ftr, src, tgt, groups)
    p = clf.predict_proba(Fte)[:, 1]
    pred = p >= 0.5
    ct = pd.crosstab(pd.Series(np.where(one_te, GROUP[True], GROUP[False]), name="test: mask rule"),
                     pd.Series(np.where(pred, "classifier: one-pixel-like", "classifier: full-mask-like"), name=""))
    ct.to_csv(out / "test_crosstab.csv")
    pd.DataFrame({"sample_index": np.arange(bte.n), "s2_one_pixel_mask_rule": one_te, "p_target": p}).to_csv(
        out / "test_classifier_probabilities.csv", index=False)
    S.to_csv(out / "mask_stats_by_split_group.csv", index=False)
    q = np.quantile(p, [0.01, 0.05, 0.5, 0.95, 0.99])
    L = ["## C2. Test-set composition (descriptive, transductive check: test inputs only, no labels)", "",
         f"Test plots: {bte.n}. Mask rule (S2 soil pixels ≤ 2, data.py:88-89): {int(one_te.sum())} S2 one-pixel, "
         f"{int((~one_te).sum())} S2 full-mask (train: {int(one_tr.sum())} / {int((~one_tr).sum())}).", "",
         md_table(S), "",
         f"D1 / Task 4 classifier (52 PCA features; PCA, scaler and classifier fitted on the training plots only, "
         f"C = {info['C']:g}, training out-of-fold AUC {info['auc_oof_bestC']:.3f}) applied to the test inputs, "
         f"threshold p = 0.5:", "", ct.reset_index().to_markdown(index=False), "",
         f"Test probabilities: 1st / 5th / 50th / 95th / 99th percentile {q[0]:.2g} / {q[1]:.2g} / {q[2]:.2g} / "
         f"{q[3]:.2g} / {q[4]:.2g}; plots with 0.05 < p < 0.95: {int(((p > .05) & (p < .95)).sum())}.", ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {"test_one_pixel": int(one_te.sum()), "test_n": int(bte.n), "crosstab": ct.to_dict()}


# ============================================================================ C3
SMC_FIG35B = {"m1": 5, "m2": 9, "m3": 16, "m4": 23, "m5": 35, "m6": 44}  # vol%, thesis Fig. 3.5b legend (p. 54)


def check_c3(args, out):
    from hv2bench import simulate as S
    from run_robustness_v05 import moisture
    b = bundle("train")
    targets = {"prisma": (550, 1650, 2200), "s2": (560, 1610, 2190)}
    sel = {s: [int(np.argmin(np.abs(b.wl[s] - w))) for w in ws] for s, ws in targets.items()}
    spread = []
    for s, store in (("prisma", b.patch), ("s2", b.masked)):
        for j in sel[s]:
            v = store[s][:, j]
            med = np.median(v)
            q1, q3, p5, p95 = np.percentile(v, [25, 75, 5, 95])
            spread.append(dict(sensor="PRISMA patch mean" if s == "prisma" else "S2 soil mean", band_nm=round(float(b.wl[s][j]), 1),
                               median_R=med, IQR_rel=(q3 - q1) / med, P5_P95_rel=(p95 - p5) / med))
    SP = pd.DataFrame(spread)
    rows = []
    for name, L_, eps in S.MOISTURE_LEVELS[1:]:
        nb = moisture(b, L_, eps, ("prisma", "s2"))
        r = dict(level=name, L_mm=L_, eps=eps, phi_mm=round(L_ * eps, 4),
                 SMC_vol_pct=(f"≈ {SMC_FIG35B[name]} (Lob02 Entisol only)" if name in SMC_FIG35B else "not mappable"))
        for s, store, nstore in (("prisma", b.patch, nb.patch), ("s2", b.masked, nb.masked)):
            for j in sel[s]:
                d = 1 - nstore[s][:, j] / store[s][:, j]
                tag = f"{'P' if s == 'prisma' else 'S2'} {b.wl[s][j]:.0f}"
                r[f"drop {tag}"] = float(np.median(d))
        rows.append(r)
    D = pd.DataFrame(rows)
    D.to_csv(out / "moisture_drop.csv", index=False)
    SP.to_csv(out / "training_spread.csv", index=False)
    show = D.copy()
    for c in [c for c in show.columns if c.startswith("drop")]:
        show[c] = show[c].map(lambda v: f"{100 * v:.1f} %")
    sp = SP.assign(IQR_rel=lambda d: d.IQR_rel.map(lambda v: f"{100 * v:.1f} %"),
                   P5_P95_rel=lambda d: d.P5_P95_rel.map(lambda v: f"{100 * v:.1f} %"))
    L = ["## C3. Moisture levels (MARMIT, Task 7)", "",
         "Parameters: hv2bench/hv2bench/simulate.py:25-27 (PREREGISTRATION.md A1.5). Drop = 1 − R_wet / R_dry, "
         "median over the 1,876 training plots, through the Task 7 code path (run_robustness_v05.moisture; "
         "PRISMA whole-patch mean and S2 soil-pixel mean, at band centres). φ = L × ε (thesis p. 61).", "",
         md_table(show), "",
         "Spread of the same bands across the training plots (relative to the median):", "", md_table(sp), "",
         "SMC mapping: the thesis says the φ–SMC relation is soil-specific (p. 61, Fig. 3.14; a logistic fit per "
         "soil, eq. 3.14), so there is no general mapping. The m1–m6 pairs are the MARMIT fits of one soil "
         "(Lob02 Entisol, Fig. 3.5b, p. 54), whose measured volumetric SMC by legend colour is 5, 9, 16, 23, 35 "
         "and 44 % (verified on the rendered page). That is a one-soil reference only. m7 (L = 0.205 mm) comes "
         "from another soil (30PrairieB, Fig. 3.5a, gravimetric SMC 87 %, fitted ε = 0.83) and was registered "
         "with ε = 1, so it has no SMC.", ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {"rows": len(D)}


# ============================================================================ C4
def check_c4(args, out):
    from hv2bench.data import PRISMA_DROP_AUDIT, PRISMA_DROP_WINNER, load_wavelengths
    from hv2bench.models_classical import HS_DOMAIN_BAND, HS_NO_FILTER, HS_ORDER, HS_RAW_BANDS
    wl = load_wavelengths(DATA)["prisma"]
    Ztr, Zte = zero_bands("train"), zero_bands("test")
    btr, bte = bundle("train"), bundle("test")
    zb = sorted(set(np.where(Ztr["any_zero"].any(0) | Zte["any_zero"].any(0))[0]))
    audit, winner = set(PRISMA_DROP_AUDIT), set(PRISMA_DROP_WINNER)
    rows = []
    for j in zb:
        rows.append({"band": j, "wl_nm": round(float(wl[j]), 1),
                     "train plots: any pixel 0": int(Ztr["any_zero"][:, j].sum()),
                     "train plots: patch mean 0": int((btr.patch["prisma"][:, j] == 0).sum()),
                     "test plots: any pixel 0": int(Zte["any_zero"][:, j].sum()),
                     "test plots: patch mean 0": int((bte.patch["prisma"][:, j] == 0).sum()),
                     "audit water-band set (removed?)": "removed" if j in audit else "KEPT",
                     "winner water-band set (removed?)": "removed" if j in winner else "KEPT",
                     "winner PCA inputs": ("pca_hsi (all bands) + pca_hsi_f" if j not in winner else "pca_hsi only (all bands)"),
                     "fixed winner raw bands (HS_RAW_BANDS)": ", ".join(HS_ORDER[w] for w, v in HS_RAW_BANDS.items() if j in v) or "–"})
    Zt = pd.DataFrame(rows)
    # raw-band picks recorded in every saved winner-type unit
    picks = []
    pats = {"v0.4 conformal (winner, 3 repeats)": "results/v0.4/conformal/units/*.npz",
            "v0.4 invariant (winner variants)": "results/v0.4/invariant/units/*.npz",
            "v0.5 site shift (winner)": "results/v0.5/site_shift/units/*.npz",
            "v0.5 bottleneck g (residual winner)": "results/v0.5/bottleneck/units/*.npz"}
    for src_name, pat in pats.items():
        for f in sorted(glob.glob(str(ROOT / pat))):
            with np.load(f) as z:
                if "info" not in z.files:
                    continue
                info = json.loads(str(z["info"]))
            for t, v in info.items():
                if not isinstance(v, dict) or "bands" not in v:
                    continue
                bands = json.loads(v["bands"]) if isinstance(v["bands"], str) else v["bands"]
                for bnd in bands:
                    picks.append(dict(source=src_name, unit=Path(f).name, element=t, band=int(bnd), k=v.get("k")))
    P = pd.DataFrame(picks)
    P.to_csv(out / "winner_band_picks.csv", index=False)
    hits = P[P.band.isin(zb)]
    summ = (P.groupby("source").agg(units=("unit", "nunique"), band_picks=("band", "size"))
            .join(hits.groupby("source").agg(picks_of_zero_bands=("band", "size"),
                                             zero_bands_picked=("band", lambda v: ", ".join(map(str, sorted(set(v))))),
                                             elements=("element", lambda v: ", ".join(sorted(set(v))))))
            .fillna({"picks_of_zero_bands": 0, "zero_bands_picked": "–", "elements": "–"}).reset_index())
    summ["picks_of_zero_bands"] = summ.picks_of_zero_bands.astype(int)
    nunits = P.groupby(["source", "element"]).unit.nunique()
    per_el = (hits.groupby(["source", "element"])
              .apply(lambda d: pd.Series({"units with a zero-band pick": d.unit.nunique(),
                                          "zero bands picked (band: picks)": ", ".join(
                                              f"{k}: {v}" for k, v in d.band.value_counts().sort_index().items())}),
                     include_groups=False).reset_index())
    per_el.insert(3, "units", [int(nunits.loc[(s, e)]) for s, e in zip(per_el.source, per_el.element)])
    per_el.to_csv(out / "zero_band_picks_by_element.csv", index=False)
    Zt.to_csv(out / "zero_bands.csv", index=False)
    summ.to_csv(out / "picks_summary.csv", index=False)
    L = ["## C4. PRISMA exact zeros", "",
         "Bands with an exact 0 in any pixel of any plot (raw files, train 1,876 and test 1,888 plots), and whether "
         "each band survives the band-removal sets (hv2bench/hv2bench/data.py:21-24: audit set, winner set). The "
         "winner's PCA block pca_hsi uses all 230 bands; pca_hsi_f uses the bands kept by the winner set "
         "(models_classical.py:218-227). In-fold raw-band candidates: all bands for B and Mn (HS_NO_FILTER), "
         "winner-set kept bands otherwise (models_classical.py:322), plus band "
         f"{HS_DOMAIN_BAND} always.", "", md_table(Zt, ".0f"), "",
         "Raw bands picked into the design in every saved winner-type unit (`info.bands`; in-fold "
         "hypespectral_infold and the Task 6 residual model; results/v0.4/_unseeded_pca, the pre-v0.4.1 run, "
         "is not included):", "", md_table(summ), "", "By element (only elements with a zero-band pick):", "",
         md_table(per_el), "",
         "Bands 100–103 and 149–156 can only be picked for B and Mn (all bands are candidates); for the other "
         "elements only 227–229 (kept by the winner set) can be.", "",
         "RFE: the units save the picked bands and the chosen k but not which design columns RFE kept, so whether "
         "RFE selected a picked zero band cannot be read from saved outputs; it would need a refit (not done). "
         "A band that is never picked cannot be selected as a raw column; it still enters through the PCA "
         "components.", ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {"zero_bands": [int(j) for j in zb], "picks_of_zero_bands": int(len(hits))}


# ============================================================================ C5
def check_c5(args, out):
    from hv2bench.cv import make_groups, repeated_folds
    b = bundle("train")
    folds = repeated_folds(make_groups(b.y, b.patch["prisma"]), 5, 3, 0)[0]
    lam = pd.read_csv(ROOT / "results/v0.5/bottleneck/accuracy.csv")
    lam = lam[(lam.variant == "a") & (lam.repeat == 0) & np.isclose(lam.kappa, args.kappa)]
    rows, per = [], []
    for lvl in [f"m{i}" for i in range(1, 8)]:
        for t in FOCUS:
            df_, dg_ = [], []
            for f in range(5):
                with np.load(ROOT / f"results/v0.5/robustness/units/bottleneck__f{f}.npz") as z:
                    assert np.array_equal(z["te"], np.where(folds == f)[0])
                    P, P0 = z[f"P@moisture@{lvl}@{t}"], z[f"P@clean@-@{t}"]
                lm = float(lam[(lam.fold == f) & (lam.element == t)].lam.iloc[0])
                df_.append(P[0] - P0[0])
                dg_.append(lm * (P[1] - P0[1]))
            dF, dG = np.concatenate(df_), np.concatenate(dg_)
            dT = dF + dG
            a, g_ = np.abs(dF), np.abs(dG)
            with np.errstate(invalid="ignore", divide="ignore"):
                sh = a / (a + g_)
            rows.append(dict(level=lvl, element=t, median_dpred=float(np.median(dT)), median_df=float(np.median(dF)),
                             median_lam_dg=float(np.median(dG)), share_abs_from_f=float(a.sum() / (a.sum() + g_.sum())),
                             median_plot_share_f=float(np.nanmedian(sh)),
                             same_sign_frac=float(np.mean(np.sign(dF) == np.sign(dG)))))
    R = pd.DataFrame(rows)
    R.to_csv(out / "attribution.csv", index=False)
    T = R.rename(columns={"median_dpred": "median Δ pred", "median_df": "median Δf", "median_lam_dg": "median λΔg",
                          "share_abs_from_f": "share of Σ|Δ| from f", "median_plot_share_f": "median per-plot share from f",
                          "same_sign_frac": "Δf and λΔg same sign"})
    L = ["## C5. Moisture attribution (bottleneck, Task 7)", "",
         "Saved Task 7 units store f and g separately (`P@moisture@<level>@<element>`, shape (2, n): f, g; log "
         f"mg/kg). Δ = (f + λg)_moist − (f + λg)_clean = Δf + λΔg; λ from Task 6 (variant a, repeat 0, κ = "
         f"{args.kappa:g}; 1.0 in every fold). 1,876 plots (repeat-0 test folds). Share of Σ|Δ| from f = Σ|Δf| / "
         "(Σ|Δf| + Σ|λΔg|).", "", md_table(T), ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {"rows": len(R)}


# ============================================================================ C6
def check_c6(args, out):
    from hv2bench.fig_v05 import figure_v2
    src = ROOT / "results/v0.5/robustness"
    agg = pd.read_csv(src / "robustness.csv", dtype={"level": str})
    kappas = json.loads(sorted(src.glob("config_analyse_*.json"))[-1].read_text())["kappas"]
    models = [f"bottleneck_k{k:g}" for k in kappas] + ["winner_raw", "winner_proxies", "winner_sgd1", "winner_clr"]
    assert not set(models) - set(agg.model)
    has_el = {"d_Cu_mean", "d_Zn_mean"} <= set(agg.columns)
    figure_v2(agg, models, out / "fig_robustness_v05_score.png", "score")
    if has_el:
        figure_v2(agg, models, out / "fig_robustness_v05_cuzn.png", "cuzn")
    L = ["## C6. Robustness figure", "",
         "Redrawn from results/v0.5/robustness/robustness.csv only (hv2bench/hv2bench/fig_v05.py `figure_v2`): "
         "paper legend names, clean point (Δ = 0) in the offset and gain panels, markers only in the "
         "window-removal panel, full window names.", "",
         "- fig_robustness_v05_score.png: Δ six-element score, mean ± SD over 5 folds.",
         ("- fig_robustness_v05_cuzn.png: Δ mean nMSE of Cu and Zn = (d_Cu_mean + d_Zn_mean) / 2. No error bars: "
          "the fold-level SD of the Cu + Zn mean is not in robustness.csv (it is in robustness_folds.csv, not "
          "used here)." if has_el else "- robustness.csv has no per-element deltas; no Cu + Zn version."), ""]
    (out / "table.md").write_text("\n".join(L), encoding="utf-8")
    return {"cuzn_version": has_el}


# ============================================================================ summary
CHECKS = {"C1": "C1_metadata", "C2": "C2_test_composition", "C3": "C3_moisture_levels", "C4": "C4_prisma_zeros",
          "C5": "C5_moisture_attribution", "C6": "C6_robustness_figure"}


def summary(args):
    root = Path(args.root)
    L = ["# hv2bench v0.5.2 checks (C1–C6)", "",
         f"hv2bench {__version__}, git {git_info()['git_hash']}. No regression model refitted; published outputs "
         "only read. Fitted here: the D1 shift classifier in C2 (logistic regression, training plots only). Each "
         "check folder holds one sub-folder per run (timestamp); the newest is used below.", ""]
    for c, folder in CHECKS.items():
        runs = sorted(p for p in (root / folder).glob("*") if (p / "table.md").exists())
        if not runs:
            L += [f"## {c}: no run found", ""]
            continue
        L += [(runs[-1] / "table.md").read_text(encoding="utf-8").rstrip(), "",
              f"Output: {folder}/{runs[-1].name}/.", ""]
    (root / "checks_summary.md").write_text("\n".join(L), encoding="utf-8")
    print(f"wrote {root / 'checks_summary.md'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", choices=list(CHECKS) + ["summary"], required=True)
    ap.add_argument("--out", default=None)
    ap.add_argument("--root", default=str(ROOT / "results/v0.5.2/checks"))
    ap.add_argument("--kappa", type=float, default=0.5)
    args = ap.parse_args()
    if args.check == "summary":
        return summary(args)
    out = Path(args.out)
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"{out} exists and is not empty: every run needs a new folder")
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    git = git_info()
    res = {"C1": check_c1, "C2": check_c2, "C3": check_c3, "C4": check_c4, "C5": check_c5, "C6": check_c6}[args.check](args, out)
    (out / "meta.json").write_text(json.dumps({"args": vars(args), "version": __version__, **git,
                                               "seconds": round(time.time() - t0, 1), "result": res}, indent=2, default=str))
    (out / "run_summary.txt").write_text(f"{args.check}: " + json.dumps(res, default=str)[:400], encoding="utf-8")
    print((out / "table.md").read_text(encoding="utf-8"))
    print(f"done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
