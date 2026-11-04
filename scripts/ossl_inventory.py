"""v0.4 Task 4: inventory of the downloaded OSSL v1.2 VisNIR + soil-lab files (no resampling, no modelling).

    .venv\\Scripts\\python.exe -I scripts\\ossl_inventory.py

Counts samples with a VisNIR spectrum and each of organic carbon, clay, CaCO3 and dithionite Fe
(harmonised L1 columns, names read from the file), how many have all four, the spectral range and
step from the column names, per-wavelength missingness and the licences listed per dataset.
Output: results/v0.4/ossl/{inventory.md, inventory.json}.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runlog import ROOT, Run  # noqa: E402

RAW = ROOT / "data" / "OSSL" / "raw"
OUT = ROOT / "results" / "v0.4" / "ossl"
KEY = ["dataset.code_ascii_txt", "id.layer_uuid_txt"]
PROPS = {"organic_carbon": "oc_usda.c729_w.pct", "clay": "clay.tot_usda.a334_w.pct",
         "CaCO3": "caco3_usda.a54_w.pct", "Fe_dithionite": "fe.dith_usda.a66_w.pct"}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with Run("ossl_inventory", config={"raw": str(RAW), "props": PROPS},
             purpose="v0.4 Task 4: OSSL VisNIR + soil-lab inventory (counts, range, resolution)") as run:
        lab = pd.read_csv(RAW / "ossl_soillab_L1_v1.2.csv.gz", low_memory=False)
        vis = pd.read_csv(RAW / "ossl_visnir_L0_v1.2.csv.gz", low_memory=False)
        sc = [c for c in vis.columns if re.fullmatch(r"scan_visnir\.\d+_ref", c)]
        wl = np.array([int(c.split(".")[1].split("_")[0]) for c in sc])
        S = vis[sc].to_numpy(float)
        has_spec = np.isfinite(S).any(1)
        v = vis.loc[has_spec, KEY + [c for c in vis.columns if c.startswith("scan.visnir.license")]]
        dup_v = int(v.duplicated(KEY).sum())
        dup_l = int(lab.duplicated(KEY).sum())
        m = v.drop_duplicates(KEY).merge(lab, on=KEY, how="left")
        have = {k: m[c].notna() for k, c in PROPS.items()}
        all4 = np.logical_and.reduce(list(have.values()))
        steps = np.unique(np.diff(wl))
        miss = 1 - np.isfinite(S[has_spec]).mean(0)
        per_ds = (m.assign(**{k: h for k, h in have.items()}, all_four=all4)
                  .groupby("dataset.code_ascii_txt")[list(PROPS) + ["all_four"]].sum()
                  .assign(n_visnir=m.groupby("dataset.code_ascii_txt").size()))
        lic = (v.drop_duplicates(KEY).groupby("dataset.code_ascii_txt")["scan.visnir.license.title_ascii_txt"]
               .agg(lambda s: "; ".join(sorted(set(map(str, s.dropna()))))))
        rec = {"visnir_rows": int(len(vis)), "visnir_rows_with_spectrum": int(has_spec.sum()),
               "visnir_samples_unique": int(len(m)), "duplicate_keys_visnir": dup_v, "duplicate_keys_lab": dup_l,
               "with": {k: int(h.sum()) for k, h in have.items()}, "with_all_four": int(all4.sum()),
               "lab_columns_used": PROPS,
               "wavelength_nm": {"min": int(wl.min()), "max": int(wl.max()), "n_columns": int(len(wl)),
                                 "step_nm": steps.tolist()},
               "share_missing_per_wavelength": {"min": float(miss.min()), "max": float(miss.max()),
                                                "at_350": float(miss[0]), "at_400": float(miss[wl == 400][0]),
                                                "at_2500": float(miss[-1])},
               "licences": lic.to_dict()}
        # Fe check: lab rows with dithionite Fe vs VisNIR rows with the same key (with / without a spectrum)
        fe = PROPS["Fe_dithionite"]
        kl = lab.loc[lab[fe].notna(), KEY]
        kv = vis[KEY].assign(has_spec=has_spec)
        j = kl.merge(kv, on=KEY, how="left")
        rec["Fe_dithionite_check"] = {
            "lab_rows_with_value": int(len(kl)), "by_dataset": kl[KEY[0]].value_counts().to_dict(),
            "keys_found_in_visnir_file": int(j.has_spec.notna().sum()),
            "of_which_with_visnir_spectrum": int(j.has_spec.fillna(False).astype(bool).sum()),
            "other_fe_columns_with_visnir": {c: int(m[c].notna().sum()) for c in lab.columns if c.startswith("fe.")}}
        (OUT / "inventory.json").write_text(json.dumps(rec, indent=1))
        L = ["# OSSL v1.2 inventory (VisNIR L0 + soil-lab L1)", "",
             "Source: https://docs.soilspectroscopy.org/db-access.html (official download list, fetched 2026-11-04). "
             "Files: data/OSSL/raw/ (sha256 in MANIFEST.json). Counts read from the files; nothing resampled or modelled.", "",
             f"- VisNIR rows: {rec['visnir_rows']:,}; with at least one spectral value: {rec['visnir_rows_with_spectrum']:,}; "
             f"unique samples (dataset + layer id): {rec['visnir_samples_unique']:,} (duplicate keys: {dup_v}; lab duplicates: {dup_l})",
             f"- Spectral range {wl.min()}–{wl.max()} nm, {len(wl)} columns, step {', '.join(map(str, steps))} nm "
             "(sampling interval of the harmonised table; instrument resolution is not stated in the file)",
             f"- Missing values per wavelength (samples with a spectrum): {miss.min():.3f}–{miss.max():.3f} "
             f"(350 nm {miss[0]:.3f}, 400 nm {rec['share_missing_per_wavelength']['at_400']:.3f}, 2500 nm {miss[-1]:.3f})", "",
             "| Property (L1 column) | VisNIR samples with a value |", "|---|---|"]
        for k, c in PROPS.items():
            L.append(f"| {k} (`{c}`) | {rec['with'][k]:,} |")
        fc = rec["Fe_dithionite_check"]
        L += [f"| all four | {rec['with_all_four']:,} |", "",
              f"Dithionite Fe: {fc['lab_rows_with_value']:,} lab rows have a value ({fc['by_dataset']}); "
              f"{fc['keys_found_in_visnir_file']:,} of their keys appear in the VisNIR file, "
              f"{fc['of_which_with_visnir_spectrum']:,} of them with a VisNIR spectrum. Other Fe columns among "
              f"VisNIR samples: {fc['other_fe_columns_with_visnir']}.", "", "## Per dataset", "",
              per_ds.join(lic.rename("licence")).to_markdown(), ""]
        (OUT / "inventory.md").write_text("\n".join(L), encoding="utf-8")
        print("\n".join(L[:14]))
        run.save_json("metrics.json", rec)
        run.summary = (f"{rec['visnir_samples_unique']} VisNIR samples; OC {rec['with']['organic_carbon']}, clay "
                       f"{rec['with']['clay']}, CaCO3 {rec['with']['CaCO3']}, Fe-dith {rec['with']['Fe_dithionite']}, "
                       f"all four {rec['with_all_four']}; {wl.min()}-{wl.max()} nm step {steps.tolist()}")


if __name__ == "__main__":
    main()
