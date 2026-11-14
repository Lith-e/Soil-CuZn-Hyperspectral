# Citation keys used in methods.tex

Status on 2026-11-14. **No reference in this list was confirmed from a PDF in this step**, so every entry
carries VERIFY for the details that go into the bibliography (authors, year, volume, pages, DOI).

Two levels of confidence are marked:

- **DOI in project**: the DOI is recorded in PREREGISTRATION.md, where it was checked against Crossref or
  arXiv by `scripts/verify_refs.py`. Title and DOI are therefore likely right; volume and pages still need
  checking.
- **From memory**: the reference is not in the project documents. Every detail is unverified and must be
  looked up before it goes into the `.bib` file. Search terms are given.

`methods.tex` also needs a `\todo` macro in the preamble, for example
`\newcommand{\todo}[1]{\textbf{[TODO: #1]}}`, and the packages `amsmath`, `amssymb` and `booktabs`.

| Key | Should point to | Source of the details | Status |
|---|---|---|---|
| `hyperview2` | The HYPERVIEW2 dataset / challenge, cited as its README asks | `data/HYPERVIEW2/README.md` (not read in this step) | VERIFY: exact citation text from the README |
| `prisma` | A reference for the PRISMA mission and its sensor | not in the project documents | VERIFY all; search: "PRISMA hyperspectral mission ASI overview" |
| `hypespectral` | The winning method "Hype-Spectral" (code: github.com/a-banze/hyperview2_hype-spectral) | repository named in the code comments | VERIFY: whether a paper or report exists; otherwise cite the repository with access date |
| `lobell2002` | Lobell, Asner (2002). Moisture effects on soil reflectance. *Soil Sci. Soc. Am. J.* doi:10.2136/sssaj2002.7220 | DOI in project | VERIFY volume, pages |
| `bablet2018` | Bablet et al. (2018). MARMIT: A multilayer radiative transfer model of soil reflectance to estimate surface soil moisture content in the solar domain. *Remote Sens. Environ.* doi:10.1016/j.rse.2018.07.031 | DOI in project; title from memory | VERIFY title, authors, volume, pages. The equations used come from Bablet's 2018 thesis; decide whether to cite the thesis as well |
| `dupiau2022` | Dupiau, Jacquemoud, Briottet et al. (2022). MARMIT-2. *Remote Sens. Environ.* doi:10.1016/j.rse.2022.112951 | DOI in project; co-author list marked unverified there | VERIFY authors, volume, pages |
| `sadeghi2015` | Sadeghi, Jones, Philpot (2015). *Remote Sens. Environ.* 164:66–76. doi:10.1016/j.rse.2015.04.007 | DOI and pages in a code comment | VERIFY title, pages |
| `segelstein1981` | Segelstein (1981). Refractive index of water (thesis) | named in the code docstring only | VERIFY all; search: "Segelstein 1981 complex refractive index of water thesis" |
| `buiteveld1994` | Buiteveld et al. (1994). Absorption of pure water, 400–784 nm | named in the code docstring only | VERIFY all; search: "Buiteveld Hakvoort Donze 1994 optical properties of pure water" |
| `kou1993` | Kou et al. (1993). Absorption of water, 785–1350 nm | named in the code docstring only | VERIFY all; search: "Kou Labrie Chylek 1993 refractive indices of water and ice" |
| `wieliczka1989` | Wieliczka et al. (1989). Absorption of water, 1351–2500 nm | named in the code docstring only | VERIFY all; search: "Wieliczka Weng Querry 1989 wedge shaped cell water" |
| `esa_s2srf` | ESA (2024). Sentinel-2 Spectral Response Functions, COPE-GSEG-EOPG-TN-15-0007, v4.0. https://sentiwiki.copernicus.eu/web/s2-documents | recorded in PREREGISTRATION.md | VERIFY citation form and access date |
| `fabre2015` | Fabre, Briottet, Lesaignoux (2015). Estimation of soil moisture content from the spectral reflectance of bare soils in the 0.4–2.5 µm domain. *Sensors* 15(2):3262–3281. doi:10.3390/s150203262 | DOI in project (open access; content read by the project) | VERIFY against the PDF |
| `haubrock2008` | Haubrock, Chabrillat, Lemmnitz, Kaufmann (2008). Surface soil moisture quantification models from reflectance data under field conditions. *Int. J. Remote Sens.* doi:10.1080/01431160701294695 | DOI in project (paper not read by the project) | VERIFY volume, pages |
| `barber2021` | Barber, Candès, Ramdas, Tibshirani (2021). Predictive inference with the jackknife+. *Ann. Statist.* doi:10.1214/20-AOS1965 | DOI in project | VERIFY volume, pages |
| `lei2018` | Lei, G'Sell, Rinaldo, Tibshirani, Wasserman (2018). Distribution-free predictive inference for regression. *J. Am. Stat. Assoc.* doi:10.1080/01621459.2017.1307116 | DOI in project | VERIFY volume, pages |
| `papadopoulos2011` | Papadopoulos, Vovk, Gammerman (2011). Regression conformal prediction with nearest neighbours. *J. Artif. Intell. Res.* doi:10.1613/jair.3198 | DOI in project (title checked only) | VERIFY volume, pages |
| `vovk2013` | Vovk (2013). Conditional validity of inductive conformal predictors. *Machine Learning*. doi:10.1007/s10994-013-5355-6 | DOI in project | VERIFY volume, pages |
| `clopper1934` | Clopper, Pearson (1934). *Biometrika*. doi:10.1093/biomet/26.4.404 | DOI in project | VERIFY title, volume, pages |
| `nadeau2003` | Nadeau, Bengio (2003). Inference for the generalization error. *Machine Learning*. doi:10.1023/A:1024068626366 | DOI in project | VERIFY volume, pages |
| `ilg2018` | Ilg et al. (2018). Uncertainty estimates and multi-hypotheses networks for optical flow. *ECCV*. doi:10.1007/978-3-030-01234-2_40 | DOI in project | VERIFY authors, pages |
| `breiman2001` | Breiman (2001). Random forests. *Machine Learning*. doi:10.1023/A:1010933404324 | DOI in project | VERIFY volume, pages |
| `gregorutti2015` | Gregorutti, Michel, Saint-Pierre (2015). Grouped variable importance with random forests and application to multiple functional data analysis. *Comput. Stat. Data Anal.* doi:10.1016/j.csda.2015.04.002 | DOI in project | VERIFY volume, pages |
| `shapley1953` | Shapley (1953). A value for n-person games. In *Contributions to the Theory of Games II*, pp. 307–317. doi:10.1515/9781400881970-018 | DOI in project; page numbers marked unverified there | VERIFY pages |
| `strumbelj2014` | Štrumbelj, Kononenko (2014). Explaining prediction models and individual predictions with feature contributions. *Knowl. Inf. Syst.* doi:10.1007/s10115-013-0679-x | DOI in project (title checked only) | VERIFY volume, pages |
| `aitchison1982` | Aitchison (1982). The statistical analysis of compositional data. *J. R. Stat. Soc. B*. doi:10.1111/j.2517-6161.1982.tb01195.x | DOI in project | VERIFY volume, pages |
| `savitzky1964` | Savitzky, Golay (1964). *Anal. Chem.* doi:10.1021/ac60214a047 | DOI in project | VERIFY title, volume, pages |
| `geurts2006` | Geurts, Ernst, Wehenkel (2006). Extremely randomized trees. *Machine Learning* | **from memory** | VERIFY all; search: "Geurts Ernst Wehenkel extremely randomized trees 2006" |
| `guyon2002` | Guyon, Weston, Barnhill, Vapnik (2002). Gene selection for cancer classification using support vector machines. *Machine Learning* (recursive feature elimination) | **from memory** | VERIFY all; search: "Guyon 2002 recursive feature elimination" |
| `sklearn` | Pedregosa et al. (2011). Scikit-learn: Machine learning in Python. *J. Mach. Learn. Res.* | **from memory** | VERIFY all; search: "Pedregosa scikit-learn JMLR 2011" |
| `friedman1937` | Friedman (1937). The use of ranks to avoid the assumption of normality implicit in the analysis of variance. *J. Am. Stat. Assoc.* | **from memory** | VERIFY all; search: "Friedman 1937 use of ranks" |
| `wilcoxon1945` | Wilcoxon (1945). Individual comparisons by ranking methods. *Biometrics Bulletin* | **from memory** | VERIFY all; search: "Wilcoxon 1945 individual comparisons by ranking methods" |
| `holm1979` | Holm (1979). A simple sequentially rejective multiple test procedure. *Scand. J. Stat.* | **from memory** | VERIFY all; search: "Holm 1979 sequentially rejective multiple test procedure" |

## Open `\todo` items in methods.tex

| # | Where | What is missing |
|---|---|---|
| 1 | Data | A citable statement of the label extraction method (Mehlich-3 is a personal communication) |
| 2 | Data, band selection | Wavelength ranges of the three runs of low-signal bands (the report gives band numbers only) |
| 3 | Data, laboratory spectra | Wording of the permission for the Lobell and Asner data |
| 4 | Regression model | Software versions in the final text |
| 5 | Comparison models | Window length and polynomial order of the Savitzky–Golay filter (not in the report) |
| 6 | Comparison models | Band set used by the log-ratio and derivative variants (not stated in the report) |
| 7 | Metrics | Description of the model-family benchmark (the report covers it in outline only) |
| 8 | Moisture simulation | Source or limitation statement for the transfer assumption |
| 9 | Analyses | Where the pre-registration is archived |
| 10 | Analyses | List of post hoc analyses, to be marked as such in the results |

Not in methods.tex by choice: the LUCAS analysis (registered, not carried out), the concept-bottleneck and
EPO work of the earlier amendments, the site-shift test, split conformal and CQR. Whether they belong in the
paper's methods or its supplement is your decision.
