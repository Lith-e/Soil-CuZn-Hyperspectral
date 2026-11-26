"""v0.14-touchup follow-up: copy the final PDF + 600-dpi PNG of Figs. 1-6 to docs/paper_report/figures/ as fig<N>.{pdf,png},
verify each copy by sha256 against its source, and write docs/paper_report/figures/FIGURES.md. Copy only: no refit, no new
analysis, no re-render. Never overwrites: stops if any destination file exists.

    python scripts/figures_copy_v14.py --out <run results folder>
"""
import argparse
import hashlib
import shutil
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "docs/paper_report/figures"
CAPTIONS = "docs/paper_report/figure_captions_v2.md"
# figure number -> (source folder, file stem, render note); final renders per docs/HANDOFF.md items 24, 26, 27
FIGS = {
    1: ("results/v0.14/touchup/20261126_151557/mf1", "fig_mf1_overview", "v0.14-touchup run 20261126_151602_v14_touchup_mf1"),
    2: ("results/v0.14/figfix/20261125_104258/mf2", "fig_mf2_spectra", "v0.14-figfix run 20261125_104303_v14_figfix_mf2"),
    3: ("results/v0.14/touchup/20261126_151557/mf3", "fig_mf3_hero", "v0.14-touchup run 20261126_151607_v14_touchup_mf3"),
    4: ("results/v0.14/close/20261126_111053/mf4", "fig_mf4_tradeoff", "v0.14-close run 20261126_111053_v14_close_mf4"),
    5: ("results/v0.14/figfix/20261125_110234/mf5", "fig_mf5_is2_quintiles", "v0.14-figfix touch-up run 20261125_110242_v14_figfix_mf5"),
    6: ("results/v0.14/figfix/20261125_110234/mf6", "fig_mf6_budget", "v0.14-figfix touch-up run 20261125_110245_v14_figfix_mf6"),
}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
a = ap.parse_args()
out = Path(a.out)
out.mkdir(parents=True, exist_ok=True)

cap_lines = (ROOT / CAPTIONS).read_text(encoding="utf-8").splitlines()
pairs = []
for n, (src, stem, note) in FIGS.items():
    for ext in ("pdf", "png"):
        s, d = ROOT / src / f"{stem}.{ext}", DEST / f"fig{n}.{ext}"
        if not s.exists():
            raise SystemExit(f"STOP: source {s} missing")
        if d.exists():
            raise SystemExit(f"STOP: {d} exists; never overwritten")
        pairs.append((n, ext, s, d, note))
if DEST.exists() and any(DEST.iterdir()):
    raise SystemExit(f"STOP: {DEST} is not empty; never overwritten")
DEST.mkdir(parents=True, exist_ok=True)
rows = []
for n, ext, s, d, note in pairs:
    shutil.copy2(s, d)
    hs, hd = sha(s), sha(d)
    rows.append({"figure": n, "file": d.relative_to(ROOT).as_posix(), "source": s.relative_to(ROOT).as_posix(),
                 "sha256_source": hs, "sha256_copy": hd, "match": hs == hd, "bytes": d.stat().st_size, "render": note})
R = pd.DataFrame(rows)
R.to_csv(out / "checks.csv", index=False)
if not R.match.all():
    raise SystemExit(f"STOP: sha256 mismatch\n{R[~R.match]}")
# PNG dpi check (600 dpi): pixel width = figure width in inches x 600, from the source render's checks.json
import json  # noqa: E402
dpi = {}
for n, (src, stem, note) in FIGS.items():
    cj = json.loads((ROOT / src / "checks.json").read_text(encoding="utf-8"))
    dpi[n] = cj["png_px"] == cj["png_px_expected"] and abs(cj["png_px"][0] / cj["size_in"][0] - 600) < 1
if not all(dpi.values()):
    raise SystemExit(f"STOP: PNG not 600 dpi: {dpi}")

cap_ln = {}
for n in FIGS:
    i = next(k for k, ln in enumerate(cap_lines, 1) if ln.startswith(f"## Fig. {n} "))
    cap_ln[n] = (i, cap_lines[i - 1][3:])
md = ["# Final figures (copies)", "",
      "Copies of the final renders, made by scripts/figures_copy_v14.py (26 Nov 2026; copy only, no re-render). Each copy "
      "equals its source byte for byte (sha256 below, checked after copying). PNG at 600 dpi; PDF vector. The source "
      "folders are in results/ (git-ignored; backed up on D: and C:).", "",
      "Captions: docs/paper_report/figure_captions_v2.md (caption text unchanged). For Fig. 1 and Fig. 3 the files now come "
      "from the v0.14-touchup run (reader-facing method names in the figure); the \"Figure file\" lines and the notes on the "
      "older labels in figure_captions_v2.md refer to the earlier v0.14-figfix renders.", "",
      "| Figure | Files | Source | sha256 (PDF / PNG) | Caption |", "|---|---|---|---|---|"]
for n, (src, stem, note) in FIGS.items():
    hp, hn = (R[(R.figure == n) & R.file.str.endswith(e)].sha256_copy.iloc[0] for e in ("pdf", "png"))
    ln, title = cap_ln[n]
    extra = "; files from the v0.14-touchup run" if n in (1, 3) else ""
    md.append(f"| {n} | fig{n}.pdf, fig{n}.png | {src}/{stem}.{{pdf,png}} ({note}) | `{hp}` / `{hn}` | "
              f"figure_captions_v2.md line {ln}, \"{title}\"{extra} |")
(DEST / "FIGURES.md").write_text("\n".join(md) + "\n", encoding="utf-8")
summary = (f"figures copy: {len(R)} files (Figs. 1-6, PDF + 600-dpi PNG) to docs/paper_report/figures/; sha256 match "
           f"{int(R.match.sum())}/{len(R)}; FIGURES.md written")
(out / "run_summary.txt").write_text(summary + "\n", encoding="utf-8")
print(summary)
