"""Append the generated run and figure tables to docs/paper_report/00_inventory.md and write the check table of
docs/paper_report/01_verified_numbers.md (between markers). Reads only the v0.14 run CSVs."""
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[5]
RD = ROOT / "results/v0.14/report/20261124_163607"
def esc(x):
    return str(x).replace("|", "/").replace("\n", " ")
def md(df):
    lines = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
    lines += ["| " + " | ".join(esc(v) for v in r) + " |" for r in df.itertuples(index=False)]
    return "\n".join(lines)
inv = ROOT / "docs/paper_report/00_inventory.md"
txt = inv.read_text(encoding="utf-8").split("<!-- GENERATED -->")[0].rstrip() + "\n\n<!-- GENERATED -->\n"
r = pd.read_csv(RD / "inventory_runs_v2.csv").fillna("")
r["superseded"] = r.superseded.map({True: "SUPERSEDED", False: ""})
r["purpose"] = r.purpose.str.slice(0, 110)
r["outputs"] = (r.out_dirs.where(r.out_dirs != "", r.results_dir)).str.slice(0, 90)
txt += f"\n### 5.1 Run folders ({len(r)})\n\n" + md(r[["run", "version", "status", "superseded", "commit", "purpose", "outputs"]])
f = pd.read_csv(RD / "inventory_figures_v2.csv").fillna("")
def short_run(x):
    p = [s.strip() for s in x.split("|")]
    return p[-1] + (f" (+{len(p)-1} worker/earlier runs)" if len(p) > 1 else "")
f["run"] = f.run.map(short_run)
f.loc[f.path.str.startswith(("results/v0.13/condcov_detail", "results/v0.13/feasibility", "results/v0.13/drift_smoke")),
      "state"] = "EXCLUDED: uncommitted A8-prep code (permuted-label smoke); not a source"
f.loc[f.path.str.startswith("reports/audit"), "run"] = "[UNTRACED; likely 20261021_172339_audit_hyperview2 (no results_dir recorded)]"
f.loc[f.path.str.startswith("reports/zn_cu"), "run"] = "[UNTRACED; likely 20261021_180828_zn_cu_prisma_analysis (no results_dir recorded)]"
f["shows"] = f.shows.str.slice(0, 90); f["data"] = f.data.str.slice(0, 110)
f["lobell_derived"] = f.lobell_derived.str.slice(0, 80)
txt += f"\n\n### 5.2 Figure files ({len(f)}; plus 6 new v0.14 files, section 3)\n\n" + md(
    f[["path", "run", "state", "lobell_derived", "raw_lobell_spectra_shown", "shows", "data"]])
inv.write_text(txt + "\n", encoding="utf-8", newline="\n")
v = pd.read_csv(RD / "verified_numbers.csv").fillna("")
(RD / "verified_numbers_table.md").write_text(md(v[["id", "quantity", "expected", "stored", "status", "file", "where", "run"]]) + "\n",
                                               encoding="utf-8")
print("ok", len(r), len(f), len(v))
