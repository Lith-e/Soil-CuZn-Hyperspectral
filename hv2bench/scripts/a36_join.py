"""A3.6 / A2.9 LUCAS lab ceiling: file record, inventory and join check. NO MODEL IS FITTED HERE.

    python a36_join.py --stage hash      --out ...   name, size and SHA-256 of every file in data/LUCAS/ (bytes only:
                                                     no file is parsed); checks that data/LUCAS/ is git-ignored
    python a36_join.py --stage inventory --out ...   every file and sheet: rows, columns, column types; is any column a
                                                     LUCAS point identifier or a coordinate?
    python a36_join.py --stage join      --out ...   Cu and Zn samples that join to the LUCAS VisNIR spectra of OSSL
                                                     v1.2 by <survey year>.<point id>; join rate; the >= 1,000 rule

Registered in PREREGISTRATION.md, A2.9 and A3.6: join by LUCAS point id (and survey year where the file gives it);
the analysis runs only if at least 1,000 joined samples remain. Licence: docs/DATA_LICENCES.md (JRC licence,
non-commercial research, no redistribution). Raw files stay in data/LUCAS/ (git-ignored).

Readings of open details (written before the file was opened):
  * "Point identifier": a column whose name contains POINT, or equals ID / SAMPLE_ID / LUCAS_ID (any case), OR, whatever
    its name, a column of which at least half of the non-empty values are integers equal to a LUCAS point id of OSSL
    (the part after the dot of `id.layer_local_c`, dataset LUCAS.SSL). The second test is there so that an
    identifier under another name is not missed; it is a test for an identifier, not a join on another variable.
  * "Coordinates": a column whose name contains LAT, LON, GPS, COORD, or equals X / Y / TH_LAT / TH_LONG / EASTING /
    NORTHING (any case), OR a pair of numeric columns whose values lie in the latitude range 30..75 and the
    longitude range -35..45 with at least 4 decimals of resolution (reported as a candidate only).
  * No other column is used for matching (NUTS region, texture, land cover, pH or OC class): the registration names
    the point id only.
  * OSSL side: dataset LUCAS.SSL, upper depth 0 cm, at least one finite scan_visnir value (the 4a definition,
    hv2bench/scripts/inventory_v06.py:96-103). The survey year is the part before the dot of `id.layer_local_c`.
  * If the file has a point id but no year, a row joins when its point id occurs in OSSL in any year (A2.9: "if
    the file states the survey year, the spectrum of the same year is used").
  * Outputs: aggregates only (counts, column names, types, category counts of columns with at most 60 distinct
    text values, quantiles). No per-sample value, point id or coordinate is written anywhere.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LUCAS = ROOT / "data/LUCAS"
OSSL_RAW = ROOT / "data/OSSL/raw"
KEY = ["dataset.code_ascii_txt", "id.layer_uuid_txt"]
ID_NAME = re.compile(r"point|^id$|^sample_?id$|^lucas_?id$", re.I)
XY_NAME = re.compile(r"lat|lon|gps|coord|^x$|^y$|easting|northing", re.I)
MIN_JOIN = 1000


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def file_records():
    return [{"name": p.relative_to(LUCAS).as_posix(), "bytes": p.stat().st_size, "sha256": sha256(p),
             "modified": datetime.fromtimestamp(p.stat().st_mtime).isoformat(timespec="seconds")}
            for p in sorted(LUCAS.rglob("*")) if p.is_file()]


def md_table(rows):
    cols = list(rows[0])
    L = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    L += ["| " + " | ".join(str(r[c]).replace("|", "\\|") for c in cols) + " |" for r in rows]
    return chr(10).join(L)


def new_dir(out, stage):
    an = Path(out) / "analysis" / stage / datetime.now().strftime("%Y%m%d_%H%M%S")
    an.mkdir(parents=True, exist_ok=False)
    return an


def finish(out, an, summary, payload):
    (an / "result.json").write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    rel = an.relative_to(ROOT).as_posix() if an.is_relative_to(ROOT) else str(an)
    (Path(out) / "run_summary.txt").write_text(f"{summary} | {rel}", encoding="utf-8")
    print(summary)
    print("written:", rel)


# ============================================================================ hash
def stage_hash(args):
    an = new_dir(args.out, "hash")
    recs = file_records()
    ign = subprocess.run(["git", "check-ignore", "-v", "data/LUCAS/"] + [f"data/LUCAS/{r['name']}" for r in recs],
                         cwd=ROOT, capture_output=True, text=True)
    ignored = [ln for ln in ign.stdout.splitlines() if ln.strip()]
    tracked = subprocess.run(["git", "ls-files", "data/LUCAS"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    ok = len(ignored) == len(recs) + 1 and not tracked
    L = ["# A3.6: files in data/LUCAS/ before parsing (bytes only; nothing parsed)", "",
         md_table([{"File": r["name"], "Bytes": r["bytes"], "SHA-256": r["sha256"], "Modified": r["modified"]} for r in recs])
         if recs else "No file.", "",
         f"git-ignored: {'yes' if ok else 'NO'} (`git check-ignore -v`: {'; '.join(ignored) or 'no rule'}; "
         f"tracked files under data/LUCAS: {tracked or 'none'}).", ""]
    (an / "table.md").write_text(chr(10).join(L), encoding="utf-8")
    assert ok, "data/LUCAS is not fully git-ignored: stop"
    finish(args.out, an, "A3.6 file record before parsing (no file parsed): "
           + "; ".join(f"{r['name']} {r['bytes']} bytes SHA-256 {r['sha256']}" for r in recs)
           + "; data/LUCAS git-ignored: yes, nothing tracked", {"files": recs, "git_check_ignore": ignored})


# ============================================================================ shared readers
def ossl_lucas():
    """LUCAS.SSL rows of OSSL: year, point id, upper depth, has VisNIR. Returns a DataFrame (in memory only)."""
    import numpy as np
    import pandas as pd
    site = pd.read_csv(OSSL_RAW / "ossl_soilsite_L0_v1.2.csv.gz", low_memory=False,
                       usecols=KEY + ["id.layer_local_c", "layer.upper.depth_usda_cm"])
    site = site[site[KEY[0]] == "LUCAS.SSL"].copy()
    hdr = pd.read_csv(OSSL_RAW / "ossl_visnir_L0_v1.2.csv.gz", nrows=0).columns
    sc = [c for c in hdr if re.fullmatch(r"scan_visnir\.\d+_ref", c)]
    parts = []
    for ch in pd.read_csv(OSSL_RAW / "ossl_visnir_L0_v1.2.csv.gz", low_memory=False, usecols=KEY + sc, chunksize=5000):
        ch = ch[ch[KEY[0]] == "LUCAS.SSL"]
        if len(ch):
            parts.append(pd.DataFrame({KEY[0]: ch[KEY[0]].to_numpy(), KEY[1]: ch[KEY[1]].to_numpy(),
                                       "visnir": np.isfinite(ch[sc].to_numpy(float)).any(1)}))
    v = pd.concat(parts, ignore_index=True)
    m = site.merge(v, on=KEY, how="left", validate="one_to_one")
    m["visnir"] = m.visnir.fillna(False).astype(bool)
    s = m["id.layer_local_c"].astype(str).str.split(".", n=1, expand=True)
    m["year"], m["point"] = s[0], s[1]
    return m


def read_tables():
    """Every table of every file in data/LUCAS: list of (file, sheet, DataFrame)."""
    import pandas as pd
    T = []
    for p in sorted(LUCAS.rglob("*")):
        if not p.is_file():
            continue
        ext = p.suffix.lower()
        name = p.relative_to(LUCAS).as_posix()
        if ext in (".xlsx", ".xlsm", ".xls"):
            for sh, d in pd.read_excel(p, sheet_name=None, header=None, dtype=object).items():
                T.append((name, sh, d))
        elif ext in (".csv", ".txt", ".tsv"):
            T.append((name, "-", pd.read_csv(p, header=None, dtype=object, sep=None, engine="python")))
        else:
            T.append((name, "(not a table: not parsed)", None))
    return T


def with_header(d):
    """First row with at least half of its cells filled is the header. Returns (header row index, DataFrame)."""
    import pandas as pd
    d = d.dropna(how="all").dropna(axis=1, how="all")
    if d.empty:
        return None, d
    fill = d.notna().sum(1)
    h = fill[fill >= max(1, d.shape[1] / 2)].index[0]
    body = d.loc[d.index > h].copy()
    body.columns = [str(x).strip() if pd.notna(x) else f"(unnamed {i})" for i, x in enumerate(d.loc[h])]
    return int(h), body.dropna(how="all")


def as_int_strings(s):
    """Values that are whole numbers, as strings without decimals; others NaN."""
    import pandas as pd
    x = pd.to_numeric(s, errors="coerce")
    ok = x.notna() & (x == x.round())
    return x[ok].astype("int64").astype(str)


def column_info(body, points):
    import numpy as np
    import pandas as pd
    rows = []
    for c in body.columns:
        s = body[c]
        s = s.iloc[:, 0] if isinstance(s, pd.DataFrame) else s
        nn = s.dropna()
        num = pd.to_numeric(nn, errors="coerce")
        numeric = len(nn) > 0 and num.notna().mean() >= 0.9
        ints = as_int_strings(nn)
        share_pt = float(ints.isin(points).mean()) if len(ints) and len(ints) >= 0.5 * len(nn) else 0.0
        dec = 0
        if numeric:
            t = num.dropna().astype(float)
            dec = int(max((len(f"{v:.8f}".rstrip("0").split(".")[1]) for v in t.head(2000)), default=0))
        info = {"Column": c, "Type": "number" if numeric else "text", "Filled": int(len(nn)),
                "Distinct": int(nn.astype(str).nunique()),
                "Range (numbers)": f"{num.min():.4g} to {num.max():.4g}" if numeric else "–",
                "Categories (text, at most 60 distinct)": "–",
                "Name suggests point id": "yes" if ID_NAME.search(c) else "no",
                "Name suggests coordinate": "yes" if XY_NAME.search(c) else "no",
                "Share of values equal to an OSSL LUCAS point id": f"{share_pt:.3f}",
                "_id": bool(ID_NAME.search(c)) or share_pt >= 0.5, "_xy_name": bool(XY_NAME.search(c)),
                "_lat": bool(numeric and dec >= 4 and num.min() >= 30 and num.max() <= 75),
                "_lon": bool(numeric and dec >= 4 and num.min() >= -35 and num.max() <= 45), "_share": share_pt}
        if not numeric and info["Distinct"] <= 60:
            vc = nn.astype(str).str.strip().value_counts()
            info["Categories (text, at most 60 distinct)"] = "; ".join(f"{k} ({v})" for k, v in vc.items())
        rows.append(info)
    return rows


def find_element(cols, el):
    """Columns that hold the element: name is the symbol or the element's name, with or without a unit."""
    full = {"Cu": "copper", "Zn": "zinc"}[el]
    pat = re.compile(rf"(^|[^a-z]){el.lower()}([^a-z]|$)|{full}", re.I)
    return [c for c in cols if pat.search(str(c))]


# ============================================================================ inventory
def stage_inventory(args):
    an = new_dir(args.out, "inventory")
    recs = file_records()
    O = ossl_lucas()
    points = set(O.point.dropna())
    sheets, cols_out, payload = [], [], []
    for fname, sh, d in read_tables():
        if d is None:
            sheets.append({"File": fname, "Sheet": sh, "Header row": "–", "Data rows": "–", "Columns": "–",
                           "Point identifier column": "–", "Coordinate columns": "–"})
            continue
        h, body = with_header(d)
        if h is None:
            sheets.append({"File": fname, "Sheet": sh, "Header row": "–", "Data rows": 0, "Columns": 0,
                           "Point identifier column": "none (empty sheet)", "Coordinate columns": "none"})
            continue
        ci = column_info(body, points)
        ids = [r["Column"] for r in ci if r["_id"]]
        xy = [r["Column"] for r in ci if r["_xy_name"]]
        cand = [r["Column"] for r in ci if (r["_lat"] or r["_lon"]) and not r["_xy_name"]]
        sheets.append({"File": fname, "Sheet": sh, "Header row": h + 1, "Data rows": len(body), "Columns": body.shape[1],
                       "Point identifier column": ", ".join(ids) or "none",
                       "Coordinate columns": (", ".join(xy) or "none")
                       + (f" (numeric range fits lat/lon, to check: {', '.join(cand)})" if cand else "")})
        for r in ci:
            cols_out.append({"File": fname, "Sheet": sh, **{k: v for k, v in r.items() if not k.startswith("_")}})
        payload.append({"file": fname, "sheet": sh, "header_row": h + 1, "rows": len(body),
                        "columns": [r["Column"] for r in ci], "id_columns": ids, "coordinate_columns": xy,
                        "coordinate_candidates_by_range": cand,
                        "cu_columns": find_element(body.columns, "Cu"), "zn_columns": find_element(body.columns, "Zn")})
    L = ["# A3.6 inventory of data/LUCAS/ (no model, aggregates only)", "",
         "Files (SHA-256 as recorded before parsing, recomputed here):", "",
         md_table([{"File": r["name"], "Bytes": r["bytes"], "SHA-256": r["sha256"]} for r in recs]), "",
         "## Files and sheets", "", md_table(sheets), "", "## Columns", "", md_table(cols_out) if cols_out else "none", "",
         f"OSSL v1.2 side: {len(O)} LUCAS.SSL rows, {int(O.visnir.sum())} with a VisNIR spectrum, "
         f"{len(points)} distinct point ids; survey years in the layer ids: "
         + ", ".join(f"{k} ({v})" for k, v in O.year.value_counts().sort_index().items()) + ".", ""]
    (an / "table.md").write_text(chr(10).join(L), encoding="utf-8")
    n_id = sum(bool(p["id_columns"]) for p in payload)
    n_xy = sum(bool(p["coordinate_columns"]) for p in payload)
    finish(args.out, an, f"A3.6 inventory: {len(recs)} file(s), {len(sheets)} sheet(s): "
           + "; ".join(f"{s['Sheet']} {s['Data rows']} rows x {s['Columns']} columns" for s in sheets)
           + f"; sheets with a point identifier column: {n_id}; with a coordinate column: {n_xy}",
           {"files": recs, "sheets": payload})


# ============================================================================ join
def stage_join(args):
    import pandas as pd
    an = new_dir(args.out, "join")
    recs = file_records()
    O = ossl_lucas()
    surf = O[(O["layer.upper.depth_usda_cm"] == 0) & O.visnir]
    points = set(O.point.dropna())
    rows, joined_total = [], {"Cu": 0, "Zn": 0}
    for fname, sh, d in read_tables():
        if d is None:
            continue
        h, body = with_header(d)
        if h is None:
            continue
        ci = column_info(body, points)
        ids = [r["Column"] for r in ci if r["_id"]]
        yr = [c for c in body.columns if re.search(r"year|survey|date", str(c), re.I)]
        for el in ("Cu", "Zn"):
            ec = find_element(body.columns, el)
            if not ec:
                rows.append({"File": fname, "Sheet": sh, "Element": el, "Value column": "none", "Rows with a value": 0,
                             "Join key in the file": "–", "Joined to an OSSL LUCAS VisNIR surface spectrum": 0,
                             "Join rate (heavy-metal rows)": "–", "Join rate (OSSL spectra)": "–"})
                continue
            col = ec[0]
            val = pd.to_numeric(body[col], errors="coerce")
            have = body[val.notna()]
            if not ids:
                nj, key = 0, "none: no point identifier column"
            else:
                pid = as_int_strings(have[ids[0]])
                if yr:
                    y = pd.to_numeric(have.loc[pid.index, yr[0]], errors="coerce").round().astype("Int64").astype(str)
                    k = y + "." + pid
                    nj, key = int(k.isin(set(surf.year + "." + surf.point)).sum()), f"{yr[0]}.{ids[0]}"
                else:
                    nj, key = int(pid.isin(set(surf.point)).sum()), f"{ids[0]} (no year column: any survey year)"
            joined_total[el] = max(joined_total[el], nj)
            rows.append({"File": fname, "Sheet": sh, "Element": el, "Value column": col + (f" (also: {', '.join(ec[1:])})" if ec[1:] else ""),
                         "Rows with a value": int(len(have)), "Join key in the file": key,
                         "Joined to an OSSL LUCAS VisNIR surface spectrum": nj,
                         "Join rate (heavy-metal rows)": f"{nj / len(have):.1%}" if len(have) else "–",
                         "Join rate (OSSL spectra)": f"{nj / len(surf):.1%}"})
    run = all(joined_total[e] >= MIN_JOIN for e in joined_total)
    verdict = (f"at least {MIN_JOIN:,} joined samples for Cu and Zn: A3.6 may run" if run else
               f"fewer than {MIN_JOIN:,} joined samples (Cu {joined_total['Cu']}, Zn {joined_total['Zn']}): by the registered rule "
               "(A3.6, 'the analysis runs only if at least 1,000 joined samples remain') A3.6 is NOT RUN")
    L = ["# A3.6 join check (no model fitted; aggregates only)", "",
         "Join key as registered (A2.9, A3.6): LUCAS point id, with the survey year where the file gives it; OSSL layer id "
         "= `<survey year>.<point id>`. No other column is used for matching.", "",
         f"OSSL v1.2, dataset LUCAS.SSL: {len(O)} rows; upper depth 0 cm and a VisNIR spectrum: {len(surf)}.", "",
         md_table(rows) if rows else "No table found in data/LUCAS/.", "", f"**Rule: {verdict}.**", "",
         "LUCAS Cu and Zn are aqua regia (near-total) values; the HYPERVIEW2 labels are Mehlich-3 (extractable) (A3.6).",
         "Files: " + "; ".join(f"{r['name']} (SHA-256 {r['sha256']})" for r in recs), ""]
    (an / "table.md").write_text(chr(10).join(L), encoding="utf-8")
    finish(args.out, an, f"A3.6 join check (no model): OSSL LUCAS VisNIR surface spectra {len(surf)}; joined Cu "
           f"{joined_total['Cu']}, Zn {joined_total['Zn']}; {verdict}",
           {"files": recs, "ossl_lucas_rows": int(len(O)), "ossl_lucas_visnir_surface": int(len(surf)), "table": rows,
            "joined": joined_total, "min_join": MIN_JOIN, "a36_runs": run})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["hash", "inventory", "join"])
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    {"hash": stage_hash, "inventory": stage_inventory, "join": stage_join}[a.stage](a)
    sys.exit(0)
