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

## Other datasets

See docs/HANDOFF.md, section 9 (HYPERVIEW2, Lobell & Asner 2002 database, Sentinel-2 response functions,
OSSL, USGS).
