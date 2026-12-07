# Data licence confirmations

Written confirmations given by the user for data that may be used only under a licence. The approval emails
themselves are kept by the user, outside the repository. One section per dataset; additions are dated.

## LUCAS topsoil heavy metals (ESDAC, JRC licence)

- **Confirmation (user, in the session of 13 Nov 2026, recorded word for word):** "ESDAC granted us access to
  the LUCAS topsoil heavy metals data on 11.11.2026 under the JRC licence: non-commercial research, no
  wholesale redistribution, cite the source. The approval email is kept outside the repository."
- **Date of access granted:** 11 Nov 2026 (ESDAC, European Soil Data Centre, Joint Research Centre).
- **Terms as stated by the user:** non-commercial research; no wholesale redistribution; cite the source.
  *Unverified by Claude:* the approval email and the licence text were not seen; the terms above are the
  user's statement.
- **What this confirmation covers in the registration:** A1.2 (LUCAS rows of OSSL are used only after the
  user's written confirmation of the JRC licence), A2.9 and A3.6 (PREREGISTRATION.md).
- **Handling in this project:**
  - raw files stay in `data/LUCAS/` (git-ignored: `.gitignore` line `data/`); never committed, never
    redistributed, never sent to an outside service;
  - the SHA-256, size and name of every file are recorded before the file is parsed (runs/RUNS.md and the
    run's folder);
  - outputs that leave the machine or enter git contain aggregates only: no per-sample value, no point
    identifier, no coordinate (A3.6);
  - the same terms apply to the LUCAS rows of OSSL v1.2 (`LUCAS.SSL`, `LUCAS.WOODWELL.SSL`: "JRC License
    Agreement" in the OSSL soil-site file; results/v0.6/prep/inventory_summary.md, 4a).
- **Citation:** as the file's documentation asks; none was provided with the file, so the citation is
  *unsourced* until the ESDAC page or documentation is checked. Candidates named in A3.6: Tóth et al. 2016
  (https://doi.org/10.1016/j.envint.2015.12.017; listed in PREREGISTRATION.md, references of A3).

## Hick et al. (2026) laboratory moisture spectra (MIT licence; added 7 Dec 2026, v0.15-a9prep)

| Item | Record |
|---|---|
| Source | https://github.com/DeniseHck/soil-moisture-reflectance-spectroscopy, commit `5297661042708e1a484870d14a3988a722420945` (2026-04-08T00:42:18+02:00), cloned 2026-12-07 into `data/Hick_2026/raw/` (git-ignored) |
| Licence | MIT, "Copyright (c) 2026 Denise Hick" (LICENSE, sha256 `8b748e2bd7eb69d252f4e5444ce3ef2fe7f9532ddf68147a2d777ab8b5135ba6`; *verified (file)*). MIT allows reuse and redistribution if the copyright and permission notice are kept |
| Cite | Hick, D., Chapman, P. J., Breure, T. S., & Ziv, G. (2026). Organic Carbon and Texture control Moisture Dependence of Soil Shortwave Infrared Reflectance. *European Journal of Soil Science*. Data/code: Zenodo, https://doi.org/10.5281/zenodo.19461911 |
| Open | **The README's article DOI is a placeholder** (`https://doi.org/[insert DOI here]`): check the journal DOI later (search: the title + "European Journal of Soil Science" 2026, or the Zenodo record's related identifiers) |
| Handling | CSV files read only. The notebook is not run, SM_environment.yml / requirements.txt are not installed, nothing is imported from the repository (treated as untrusted). samples_LUCASID_lookuptable.csv holds LUCAS POINT IDs and coordinates: not reproduced in committed outputs |
| File hashes | runs/RUNS.md row `v15_a9prep_hashes`; results/v0.15/a9prep/20261207_115209/hashes/hashes.csv |

## Other datasets

See docs/HANDOFF.md, section 9 (HYPERVIEW2, Lobell & Asner 2002 database, Sentinel-2 response functions,
OSSL, USGS).
