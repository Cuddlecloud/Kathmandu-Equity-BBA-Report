# Equity investment practices among young adults in Kathmandu Valley

**Tribhuvan University · Faculty of Management · BBA Finance**

[Article in PDF](paper/main.pdf) · [LaTeX source](paper/main.tex) · [Overleaf project](exports/Kathmandu-Equity-Overleaf.zip) · [Index of statistical results](data/repository/Article_results.csv) · [Data catalogue](data/repository/catalog.json) · [SPSS guide](spss/Analysis_guide.txt)

## Research question

Does financial self-efficacy explain variation in reported equity investment practices after accounting for perceived financial literacy and investing experience? The analysis also examines whether similar wording across the self-efficacy and practice scales affects the estimate.

The survey yielded 67 submissions, 47 eligible respondents and 44 complete observations. The unit of analysis is an individual respondent. The questionnaire measures perceived knowledge and reported practices. It provides no direct evidence of realised returns, portfolio quality or causation.

| Predictor in the final model | Estimated slope | 95% HC3 interval | Two-sided p |
| --- | ---: | ---: | ---: |
| Perceived financial literacy | 0.424 | 0.089 to 0.759 | 0.015 |
| Financial self-efficacy | 0.320 | −0.065 to 0.705 | 0.101 |

Adding self-efficacy raised the proportion of variation explained from 49.6% to 56.4%. The robust interval includes zero. Omitting the two efficacy items on information search and comparison reduced the increment from 6.8 to 3.2 percentage points. The results warrant caution about whether the two scales measure distinct aspects of investment behaviour.

The [Nepal Rastra Bank report](data/raw/market/NRB-2026-11.pdf) supplies a separate market comparison. In mid-November 2026 hydropower companies represented 36.7% of NEPSE listings and 17.8% of total market capitalisation. The [sector table](data/processed/sector_weights.csv) shows the implications of weighting all companies equally. The individual regressions use survey data alone.

## Repository contents

| Location | Research materials |
| --- | --- |
| [paper](paper/) | Article, editable tables and coefficient plot, bibliography and typesetting instructions |
| [exports](exports/) | Overleaf archive and [single-file XeLaTeX edition](exports/Kathmandu-Equity-Article.tex) |
| [data/raw](data/raw/) | Original survey in a restricted directory and the published market report |
| [data/processed](data/processed/) | Derived sector weights and restricted screening, item and scored records |
| [data/repository](data/repository/) | Questionnaire, variable definitions, sample composition, source register and table index in CSV and JSON |
| [src](src/) | Preparation, market extraction, SPSS file generation, estimation, independent verification, figures and article compilation |
| [spss](spss/) | IBM SPSS Statistics guide, syntax template and local executable files |
| [results](results/) | Model estimates, bootstrap intervals, classification counts, sensitivity analyses and supplementary plots |
| [references](references/) | [RIS bibliography](references/References.ris) and local copies of the eight Nepalese studies cited in the article |
| [docs](docs/) | [Replication procedure](docs/replication.md) and [evidence from Nepal](docs/literature.md) |
| [tests](tests/) | Comparison of tabular files, manuscript values, citation links, export contents and Git exclusions |

## Reproduction

From the project root, run `make check` to compare the manuscript and aggregate outputs. Run `make reproduce` to reconstruct the numerical analysis with authorised access to the original survey. Run `make paper` to regenerate the PDF and Overleaf files. The [replication procedure](docs/replication.md) lists software versions, file locations and the sequence of operations.

Python prepared the survey and independently checked the principal estimates obtained in R. IBM SPSS Statistics execution remains unverified. The [SPSS guide](spss/Analysis_guide.txt) gives expected values for comparison with an IBM run.

## Confidentiality and provenance

Git contains the manuscript, aggregate data, market report, documentation and source code. The original survey includes direct identifiers. All respondent records, case diagnostics, executable SPSS files containing observations and restricted archives remain local. A Git clone therefore supports article compilation and aggregate checks. Reconstructing the individual analyses requires access to the restricted records.

The local directory `archive/original-export/` preserves the original materials, including earlier proposals and Word versions. The archival inventory is in `archive/SHA256SUMS`. The current manuscript is `paper/main.tex`. The publication name remains blank. The available survey records do not establish the recruitment procedure, consent terms, instrument provenance or ethics review status. These details require confirmation before submission or dissemination of respondent records.
