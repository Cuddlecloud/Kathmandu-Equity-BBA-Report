# Replication and verification

## Software

The analysis was reproduced with Python 3.12.11, R 4.2.1 and MASS 7.3-57. The [Python dependencies](../requirements.txt) specify the versions used. R session details appear in [R_session.txt](../results/R_session.txt). The local project has a separate Python environment. A new installation can be prepared from the repository root with the following commands.

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
Rscript --vanilla -e 'stopifnot(requireNamespace("MASS", quietly = TRUE))'
```

The Makefile selects the local Python environment when available. Tectonic is needed only for local manuscript compilation. Overleaf uses XeLaTeX and BibTeX.

## IBM SPSS Statistics

Open `spss/private/InvestorPractices.sps` in a new session and run Sections A–F. Section A starts with 67 coded submissions and reconstructs selection, missing values and scores. A second route begins by opening `spss/private/InvestorPractices.sav` and running Sections B–F. The SAV file already contains 47 eligible respondents. The executable syntax includes respondent data. The versioned file `spss/InvestorPractices.sps.in` contains a marker in place of the observations.

Consult the [analysis guide](../spss/Analysis_guide.txt) for the required procedures and comparison values. Preserve output and warnings under `spss/private/`. Section C reports conventional block tests. Section D provides HC3 inference for the primary coefficients. The reported R and Python calculations were executed independently of IBM SPSS. Reading the SAV file and comparing the inline observations verifies the data supplied to SPSS. Native IBM execution and output remain unverified.

## Numerical reconstruction

With the authorised source at `data/raw/private/Untitled form.csv`, run the following command from the project root.

```sh
make reproduce
```

1. [Market extraction](../src/market.py) reads page 11 of the Nepal Rastra Bank report. Each sector's equal-weight share is 100 times its number of companies divided by 305. The seven published capitalisation shares sum to 100.1% because of rounding. The calculations retain the published figures.
2. [Survey preparation](../src/prepare.py) standardises text for coding, orders submissions by time, retains the earliest entry for each normalised address and applies the documented eligibility criteria. Seeds 27361 and 50671 determine the order of eligible and screening records. Direct identifiers and submission times remain in the original export.
3. [SPSS preparation](../src/spss.py) writes the labelled SAV, self-contained syntax and processed scores. A complete score requires every item in its scale. Alternative scores permit one omission. Responses range from 1 to 5 with no reverse scoring.
4. [R estimation](../src/analysis.R) computes reliability, correlations, nested regressions, HC3 standard errors, prediction errors, sensitivity analyses and ordinal models. The 10,000 bootstrap draws resample whole respondents with seed 9173. The planning scenarios concern a future study.
5. [Independent verification](../src/validate.py) compares the SPSS inputs and analytical scores, refits the linear models, computes leave-one-out predictions directly and estimates ordinal slopes by maximum likelihood.
6. [Figures](../src/figures.py) and [table conversion](../src/tables.py) produce the supplementary graphics, JSON arrays and separate aggregate and restricted catalogues. Case-level graphics remain restricted.
7. [Release checks](../tests/check_release.py) compare seven manuscript tables, eight plotted estimates, source links and archive contents. They also check the Git index for prohibited paths and, when the original survey is available, respondent addresses and timestamps.

The scripts target this survey release. Sample counts, variable positions and influence thresholds are specific to it. An extension using new observations requires a review of these checks and the SPSS sensitivity conditions.

## Manuscript and aggregate checks

```sh
make check
make paper
```

The first command works from the versioned files alone. The second compiles the Overleaf project, embeds its bibliography in the single-file edition and compares the rendered pages. Set `TEX_OFFLINE=1` when using an existing Tectonic package cache without network access. The [article index](../data/repository/Article_results.csv) maps manuscript elements to their inputs. Tables and plot coordinates remain editable in the LaTeX source. Following a change to the estimates, update those entries and rerun the checks.

The local file `exports/private/Kathmandu-Investment-SPSS-and-Replication.zip` preserves the original replication package with its own directory layout. The current working scripts and the checks described here use the repository layout. The private archive contains coded responses and must remain access controlled.
