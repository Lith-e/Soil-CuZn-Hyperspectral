"""v0.14-figfix2 step 6: copy the new PDF + 600-dpi PNG of Figs. 1, 2, 3, 4 to docs/paper_report/figures/ as fig<N>_v2.{pdf,png},
verify each copy by sha256, and update docs/paper_report/figures/FIGURES.md: new rows (with sha256) and the old rows of these
figures marked "superseded by fig<N>_v2 (30 Nov label fixes)". Copy only: no re-render. Never overwrites a figure file:
stops if a destination exists. fig1-fig6 are left untouched (sha256 checked against FIGURES.md before and after).

    python scripts/figures_copy_figfix2_v14.py --block results/v0.14/figfix2/<TS> --out <run results folder>
"""
import argparse
import hashlib
import json
import re
import shutil
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "docs/paper_report/figures"
MD = DEST / "FIGURES.md"
FIGS = {1: ("mf1", "fig_mf1_overview", "Fig. 1 box 'Analysis model' (15-configuration benchmark; in-fold Hype-Spectral, 180 PRISMA bands), timeline '12 Nov: analysis model, coverage under moisture'"),
        2: ("mf2", "fig_mf2_spectra", "Fig. 2 panel (d) x label 'Volumetric moisture of the measured wet spectrum (vol%)'"),
        3: ("mf3", "fig_mf3_hero", "Fig. 3 y label 'Coverage of 90% intervals' in panels (a), (c)"),
        4: ("mf4", "fig_mf4_tradeoff", "Fig. 4 M1 markers at the same size as the other methods (range bars unchanged)")}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


ap = argparse.ArgumentParser()
ap.add_argument("--block", required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args()
out = Path(a.out)
out.mkdir(parents=True, exist_ok=True)
block = ROOT / a.block
md = MD.read_text(encoding="utf-8")
lines = md.split("\n")
# old copies untouched: their sha256 as recorded in FIGURES.md
old_sha = {}
for ln in lines:
    m = re.match(r"\| (\d) \| fig\d\.pdf, fig\d\.png \|.*?`([0-9a-f]{64})` / `([0-9a-f]{64})`", ln)
    if m:
        old_sha[int(m.group(1))] = (m.group(2), m.group(3))
if sorted(old_sha) != [1, 2, 3, 4, 5, 6]:
    raise SystemExit(f"STOP: FIGURES.md rows found for {sorted(old_sha)}")
for n, (hp, hn) in old_sha.items():
    if sha(DEST / f"fig{n}.pdf") != hp or sha(DEST / f"fig{n}.png") != hn:
        raise SystemExit(f"STOP: fig{n} differs from FIGURES.md before copying")
pairs = []
for n, (fid, stem, _) in FIGS.items():
    cj = json.loads((block / fid / "checks.json").read_text(encoding="utf-8"))
    if not (cj["layout_ok"] and cj["png_px"] == cj["png_px_expected"] and abs(cj["png_px"][0] / cj["size_in"][0] - 600) < 1):
        raise SystemExit(f"STOP: {fid} checks.json not ok / not 600 dpi")
    for ext in ("pdf", "png"):
        s, d = block / fid / f"{stem}.{ext}", DEST / f"fig{n}_v2.{ext}"
        if not s.exists():
            raise SystemExit(f"STOP: source {s} missing")
        if d.exists():
            raise SystemExit(f"STOP: {d} exists; never overwritten")
        pairs.append((n, ext, s, d))
rows = []
for n, ext, s, d in pairs:
    shutil.copy2(s, d)
    rows.append({"figure": n, "file": d.relative_to(ROOT).as_posix(), "source": s.relative_to(ROOT).as_posix(),
                 "sha256_source": sha(s), "sha256_copy": sha(d), "bytes": d.stat().st_size})
R = pd.DataFrame(rows)
R["match"] = R.sha256_source == R.sha256_copy
R.to_csv(out / "checks.csv", index=False)
if not R.match.all():
    raise SystemExit(f"STOP: sha256 mismatch\n{R[~R.match]}")
# FIGURES.md: mark old rows, add a v2 section (old row text otherwise kept)
new_lines, marked = [], 0
for ln in lines:
    m = re.match(r"\| (\d) \| fig\d\.pdf, fig\d\.png \|", ln)
    if m and int(m.group(1)) in FIGS:
        n = int(m.group(1))
        ln = ln.replace(f"| {n} | fig{n}.pdf, fig{n}.png |",
                        f"| {n} | fig{n}.pdf, fig{n}.png — **superseded by fig{n}_v2 (30 Nov label fixes)** |", 1)
        marked += 1
    new_lines.append(ln)
while new_lines and new_lines[-1] == "":
    new_lines.pop()
ts = Path(a.block).name
new_lines += ["", "## v2 figures (v0.14-figfix2, 30 Nov 2026: label fixes)", "",
              f"Made by hv2bench/scripts/figfix2_v14.py (one logged run per figure, runs/*_v14_figfix2_mf<N>/) and copied by "
              "scripts/figures_copy_figfix2_v14.py (copy only; sha256 of each copy equals its source). Plotting only: same "
              "plotted values as the figure each one replaces (plotted_values.csv, max |diff| 0; Fig. 1: box-text rows changed "
              "with the text), same layout, sizes, fonts, colours, markers. fig1–fig6 above are kept unchanged. Fig. 5 and "
              "Fig. 6 have no v2.", "",
              "| Figure | Files | Source | sha256 (PDF / PNG) | Change |", "|---|---|---|---|---|"]
for n, (fid, stem, what) in FIGS.items():
    hp, hn = (R[(R.figure == n) & R.file.str.endswith(e)].sha256_copy.iloc[0] for e in ("pdf", "png"))
    new_lines.append(f"| {n} | fig{n}_v2.pdf, fig{n}_v2.png | {a.block}/{fid}/{stem}.{{pdf,png}} | `{hp}` / `{hn}` | {what} |")
MD.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
for n, (hp, hn) in old_sha.items():           # old copies still untouched
    if sha(DEST / f"fig{n}.pdf") != hp or sha(DEST / f"fig{n}.png") != hn:
        raise SystemExit(f"STOP: fig{n} changed")
summary = (f"figfix2 figures copy: {len(R)} files (Figs. 1-4 v2, PDF + 600-dpi PNG) to docs/paper_report/figures/; sha256 match "
           f"{int(R.match.sum())}/{len(R)}; fig1-fig6 unchanged (sha256 = FIGURES.md); FIGURES.md: {marked} old rows marked "
           f"superseded, {len(FIGS)} v2 rows added")
(out / "run_summary.txt").write_text(summary + "\n", encoding="utf-8")
print(summary)
