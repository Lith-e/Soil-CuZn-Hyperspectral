# Working rules for this project

These rules apply to every session in this folder. Follow all of them, every time.
Project background: [TEEP_Research_Context (1).md](TEEP_Research_Context%20(1).md).

## User's rules

1. **Cite sources for every suggestion.** When I suggest a method, setting, number or claim, I link the paper, docs page, dataset file or code it comes from (DOI, URL, or `file:line`).
2. **If I can't find a source, say so.** I mark the claim as *unsourced* and suggest what the user should search for (search terms, likely venue or author). I never make up a citation.
3. **Use Playwright + Chromium for web checks.** They are installed in `.venv`. I use them to verify websites, papers, leaderboards and docs, especially pages that need JavaScript, along with plain fetch and search.
4. **Be gentle with website APIs.** I send requests in small batches with pauses between them (default: ≤5 requests per batch, ≥2 s between batches). I respect rate limits and `Retry-After`, back off on errors, cache responses, and never re-download what is already on disk.
5. **Point to the code when quoting.** Whenever I quote or describe code, a result or a dataset detail, I give the exact file and line as a link, e.g. [audit_hyperview2.py:42](scripts/audit_hyperview2.py#L42).
6. **Log every experiment.** Each run writes to `runs/<timestamp>_<name>/`:
   - `config.json`: all arguments, the seed, and data paths
   - `env.json`: Python and package versions, OS, GPU
   - `log.txt`: the full console output
   - `metrics.json` / CSVs: the results
   - the command used, start/end time, and the exit status

   I add a single line for each run to `runs/RUNS.md` (date, name, purpose, main result, folder).

   *Note (17 Nov 2026):* since v0.4 the result files (units, models, `table.md`, CSVs, `meta.json`) go to
   `results/<version>/…` through the `--results` argument; the `runs/<timestamp>_<name>/` folder holds the record
   (config, env, log, command, status), and its `metrics.json` can be empty. A few read-only checks still keep their
   results inside the run folder. See docs/IMPLEMENTATION_REPORT.md §13.2 (D11).
7. **Pause and resume.** Long jobs save checkpoints or partial results as they go, and skip work that is already done when restarted. A crash or Ctrl+C never loses finished work. Downloads resume too.
8. **Understand before suggesting.** I read the prompt carefully and look at the relevant code and data before I propose anything. If the request is ambiguous, I ask.

## Claude's additional rules

9. **Verify, don't trust docs.** Dataset facts come from the files themselves, not READMEs or papers. For example, the HYPERVIEW2 README swaps the train/test counts. I label each claim as *verified (file/line)* or *unverified (source)*.
10. **One environment.** Use only `.venv` (Python 3.12, created with `uv`). Install packages with `uv pip install --python .venv\Scripts\python.exe ...` and record them in `requirements.txt`. Never create a second environment.
11. **Fair evaluation.** I never tune on the hidden test set; HYPERVIEW2 test labels are not public. Every split is checked for leakage (duplicate spectra, neighbouring fields). Results are reported as mean ± SD over ≥5 seeds with the CV scheme stated. The strong classical baseline (feature engineering + tree ensemble) is always included.
12. **Reproducible.** Fix all random seeds, put settings in config files rather than hard-coded values, and never overwrite a previous run's outputs.

   *Note (18 Nov 2026):* in practice there is one config file (`scripts/phase0_final_config.json`). Other settings are
   command-line arguments in the launchers (`scripts/v0*_*.sh`) and module-level constants (thresholds, seeds, band
   lists); every run records them in its `meta.json` / `config_*.json`. See docs/IMPLEMENTATION_REPORT.md §13.2 (D12).
13. **Ask before destructive actions.** I don't delete or overwrite data, results or user files without asking, unless the user has explicitly told me to.
14. **Respect the data licence.** HYPERVIEW2 is licensed for non-commercial use only. The dataset is cited as the README asks.
15. **Plain-language reporting.** Results come first, in simple words, with any important caveat.

## Project layout

| Path | Contents |
|---|---|
| `data/HYPERVIEW2/` | raw dataset (downloaded from EOTDL; never edit) |
| `data/features/` | cached derived features (`data/features/hv2bench/` for the package) |
| `hv2bench/` | the Python package (`hv2bench/hv2bench/`), its runners (`hv2bench/scripts/`) and tests (`hv2bench/tests/`); most code since v0.4 |
| `scripts/` | wrappers (`run_hv2bench.py`), shell launchers (`v0*_*.sh`), downloads, Phase-0 scripts |
| `runs/` | one folder per experiment run (the record) + `RUNS.md` index |
| `results/` | result outputs since v0.4, one folder per version (`results/v0.4/` … `results/v0.9/`); git-ignored |
| `docs/` | HANDOFF.md, IMPLEMENTATION_REPORT.md, paper_assets.md, DATA_LICENCES.md (working documents) |
| `docs/paper/` | paper drafts (LaTeX: `methods.tex`, `spaces_table.tex`, `refs_todo.md`) |
| `reports/` | figures, amendment drafts and earlier write-ups |
| `PREREGISTRATION.md` | registered analysis plan, amendments and outcome notes (additions only) |
