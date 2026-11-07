"""v0.5: USGS Spectral Library Version 7 (splib07a) endmembers, PREREGISTRATION.md A1.8 selection rule.

Library: Kokaly et al. (2017), USGS Data Series 1035, https://doi.org/10.3133/ds1035; data release
https://doi.org/10.5066/F7RR1WDJ (CC0). Files: data/USGS_splib07/ASCIIdata_splib07a/ (downloaded by the user).

ASCII format (verified on the files): line 1 is the title, e.g.
  " splib07a Record=4428: Goethite WS222 Medium Gr.     BECKa AREF"
then one reflectance value per line on the wavelength grid of the instrument (separate wavelength files);
-1.23e34 marks deleted channels. The instrument code is followed by the spectral purity code
(DS 1035, pp. 8-9): a pure, b appears pure, c weak contaminant features, d significant contamination,
u not evaluated (NIC4 has one letter per wavelength range).

A1.8 rule, applied mechanically to the titles (tokens are case-insensitive, matched on the sample-name part):
  * instrument BECK, ASDFR, ASDHR, ASDNG or AVIRIS (0.2-3.0 / 0.35-2.5 / 0.37-2.5 um), and every channel in
    400-2500 nm finite (no deleted channels): "covering 400-2500 nm without gaps";
  * purity code c or d -> excluded ("contaminated");
  * a title with "+", "%", "mix" or "AMX" (deliberate mixture) -> excluded ("mixed");
  * goethite / hematite: chapter M, first word of the sample name is exactly "Goethite" / "Hematite";
  * green vegetation: chapter V, name has a green/leaf/canopy token and no dry/non-green token;
  * dry plant material: chapter V, name has a dry token and no non-plant token.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

import numpy as np

FULL_RANGE = {"BECK": "splib07a_Wavelengths_BECK_Beckman_0.2-3.0_microns.txt",
              "ASDFR": "splib07a_Wavelengths_ASD_0.35-2.5_microns_2151_ch.txt",
              "ASDHR": "splib07a_Wavelengths_ASD_0.35-2.5_microns_2151_ch.txt",
              "ASDNG": "splib07a_Wavelengths_ASD_0.35-2.5_microns_2151_ch.txt",
              "AVIRIS": "splib07a_Wavelengths_AVIRIS_1996_0.37-2.5_microns.txt"}
BAD = -1.0e30
GREEN_TOKENS = ("green", "grn", "leaf", "leaves", "needle", "needles", "needls", "bush", "canopy", "forest",
                "frst", "forst", "fresh")
NOT_GREEN = ("dry", "dried", "npv", "dead", "yellow", "stem", "stems", "branch", "flower", "lichen", "bark")
DRY_TOKENS = ("dry", "dried", "npv", "straw", "residue", "stubble")
NOT_PLANT = ("sediment", "soil", "water")
MIXED = ("+", "%", "mix", "amx")
TITLE_RE = re.compile(r"splib07a Record=(\d+):\s+(.*?)\s+(BECK|ASDFR|ASDHR|ASDNG|AVIRIS|NIC4)([a-z]+)\s+(\S+)\s*$")


def read_values(path: Path) -> tuple[str, np.ndarray]:
    lines = path.read_text(encoding="latin-1").splitlines()
    return lines[0], np.array([float(v) for v in lines[1:] if v.strip()])


def wavelengths_nm(root: Path, instrument: str) -> np.ndarray:
    _, v = read_values(root / FULL_RANGE[instrument])
    return v * 1000.0


def _tokens(name: str) -> list[str]:
    return [t for t in re.split(r"[^a-z]+", name.lower()) if t]


def classify(chapter: str, name: str):
    """Returns (type or None, reason)."""
    low, tok = name.lower(), _tokens(name)
    if any(m in low for m in MIXED):
        return None, "mixed (title has +, %, mix or AMX)"
    first = re.split(r"[_\s]+", name.strip())[0].lower()
    if chapter.startswith("ChapterM"):
        if first == "goethite":
            return "goethite", "first word Goethite"
        if first == "hematite":
            return "hematite", "first word Hematite"
        return None, "mineral, not goethite/hematite"
    if chapter.startswith("ChapterV"):
        has = lambda ts: [t for t in tok if t in ts]  # noqa: E731
        if has(DRY_TOKENS):
            if has(NOT_PLANT):
                return None, f"dry token but non-plant token {has(NOT_PLANT)}"
            return "dry_plant", f"dry token {has(DRY_TOKENS)}"
        if has(GREEN_TOKENS):
            if has(NOT_GREEN):
                return None, f"green token but non-green token {has(NOT_GREEN)}"
            return "green_vegetation", f"green/leaf/canopy token {has(GREEN_TOKENS)}"
        return None, "vegetation title without a green or dry token"
    return None, "chapter not used"


def scan(root: str | Path):
    """All splib07a spectra in chapters M and V with their A1.8 decision. Returns a list of dicts."""
    root = Path(root)
    wl_cache, rows = {}, []
    for chapter in ("ChapterM_Minerals", "ChapterV_Vegetation"):
        for f in sorted((root / chapter).glob("splib07a_*.txt")):
            title, vals = read_values(f)
            m = TITLE_RE.search(title)
            if not m:
                rows.append(dict(file=f.name, chapter=chapter, title=title.strip(), type=None, included=False,
                                 reason="title not parsed"))
                continue
            rec, name, inst, purity, kind = m.groups()
            typ, why = classify(chapter, name)
            row = dict(file=f.name, chapter=chapter, record=int(rec), name=name, instrument=inst, purity=purity,
                       measurement=kind, type=typ, reason=why)
            if typ is None:
                rows.append(row | dict(included=False))
                continue
            if inst not in FULL_RANGE:
                rows.append(row | dict(included=False, reason=f"{why}; instrument {inst} does not cover 400-2500 nm"))
                continue
            wl = wl_cache.setdefault(inst, wavelengths_nm(root, inst))
            if len(wl) != len(vals):
                rows.append(row | dict(included=False, reason=f"{why}; {len(vals)} values vs {len(wl)} wavelengths"))
                continue
            win = (wl >= 400) & (wl <= 2500)
            n_bad = int((~np.isfinite(vals[win]) | (vals[win] < BAD)).sum())
            if n_bad:
                rows.append(row | dict(included=False, reason=f"{why}; {n_bad} deleted channels in 400-2500 nm"))
                continue
            if purity[0] in "cd":
                rows.append(row | dict(included=False, reason=f"{why}; purity {purity} (contaminated)"))
                continue
            rows.append(row | dict(included=True, sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
                                   wl_min=float(wl[np.isfinite(vals) & (vals > BAD)].min()),
                                   wl_max=float(wl[np.isfinite(vals) & (vals > BAD)].max())))
    return rows


def load_endmember(root: str | Path, file: str, chapter: str, wl_out: np.ndarray) -> np.ndarray:
    """Reflectance of one selected spectrum, linearly interpolated to wl_out (nm)."""
    root = Path(root)
    title, vals = read_values(root / chapter / file)
    inst = TITLE_RE.search(title).group(3)
    wl = wavelengths_nm(root, inst)
    ok = np.isfinite(vals) & (vals > BAD)
    if wl_out.min() < wl[ok].min() or wl_out.max() > wl[ok].max():
        raise ValueError(f"{file}: requested range outside the valid channels")
    return np.interp(wl_out, wl[ok], vals[ok])
