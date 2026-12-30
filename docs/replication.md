# Survey audit and replication

## Fieldwork and confidentiality

Respondents received a structured questionnaire through Google Forms and consented to participate. The fieldwork account establishes the collection method and consent. The recorded dates span 23–27 December 2026. The export contains no invitation count, selection probabilities, consent script or ethics review record. The response rate and probability of inclusion are unknown.

The original export contains 54 fields. Email addresses and timestamps support duplicate screening. Only shuffled study numbers identify analytical records. The public files contain aggregate counts and question text. The input file and all respondent-level outputs remain under restricted access.

## Eligibility

The preparation script standardises case and whitespace, sorts submissions chronologically and retains the first submission per email address. Residence in Kathmandu, Bhaktapur or Lalitpur, reported market participation and positive investing tenure determine eligibility. All eligible respondents fall within the stated age range of 18–30.

| Selection step | Excluded | Remaining |
| --- | ---: | ---: |
| Recorded submissions | — | 67 |
| Earliest submission per address | 1 | 66 |
| Recorded residence in Kathmandu Valley | 2 | 64 |
| Equity participation | 15 | 49 |
| Positive investing tenure | 2 | 47 |

Four respondents reported no investment on the optional amount question despite positive participation and tenure. Three supplied uniform ratings across the answered statements, with one person in both groups. Six respondents therefore carried at least one flag. All six satisfy the eligibility criteria. Applications may result in no allotment, and uniform answers alone cannot establish inattention.

## Questionnaire coding

The [item register](../data/repository/audit_items.csv) gives one-based source positions, original wording, valid counts and score membership. The five agreement categories receive values 1 through 5 in ascending order. Both recorded variants of strong disagreement receive code 1. Empty cells remain missing. Columns 52–54 address future intentions or recommendations and fall outside the present outcome.

| Measure | Retained positions | Reason for the selection |
| --- | --- | --- |
| FL · Perceived literacy | 18–21 | All four concern self-assessed financial understanding. |
| RT · Risk tolerance | 22, 23, 25 | Willingness to bear losses differs from setting a budget and assessing loss capacity in 24 and 26. |
| HB · Herding | 27–30 | Column 31 concerns independent information seeking. Verification can coexist with reliance on others. |
| OC · Overconfidence indicators | Individual items 32–36 | Predictive confidence, reliance on judgement, reactions to profit, perceived accuracy and recognition of uncertainty cover different behaviours. |
| SM · Social media influence | 37, 39 | Information affecting consideration and opinions is distinct from discovery, verification and urgency in 38, 40 and 41. |
| SE · Self-efficacy | 42–46 | All five ask about perceived capability in an investment task. |
| DP · Investment practices | 47–51 | All five describe reported decision processes. |

Scores use unweighted means of all retained statements in each measure. Directions are preserved. A blank answer invalidates only scores requiring that item. No values are imputed. Each coefficient of internal consistency uses respondents who answered all retained items in that measure. The [coverage table](../data/repository/audit_coverage.csv) distinguishes original questionnaire sections, retained scores and combinations of variables. The [scale table](../data/repository/audit_scales.csv) reports raw Cronbach coefficients.

Columns 32 and 35 were examined as a possible pair. Their inter-item correlation was 0.429 and alpha was 0.596 among 44 respondents. The decisive limitation is the absence of an independent accuracy benchmark. H5 remains untested. Each statement can still be described separately.

## Sample adequacy and subsequent analysis

The joint model has 44 complete observations on FL, SE and DP, allowing 41 residual degrees of freedom with an intercept and two linearly independent predictors. Precision will depend on residual dispersion, predictor correlation and influential observations. This arithmetic establishes feasibility only. No power target has been established for the available sample.

Use the 46 responses to both comparison items for the paired table, preserving all five response categories in the underlying scores. Use the available pairs of RT, HB and SM with DP for the three exploratory correlations. The original analysis of the two core predictors makes subsequent tests exploratory. Further recruitment would require a dated update to the selection counts and analysis plan.

## Reproduction

Run the commands below from the project root with Python 3.12 and the packages listed in the requirements file. Tectonic compiles the report locally. Overleaf uses XeLaTeX and the two source files supplied in the report archive.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
make check
make paper
```

With authorised access to the original export, the following command rebuilds the aggregate audit and the restricted score file. The default source path is `data/raw/private/Untitled form.csv`.

```sh
make audit SURVEY="/path/to/Untitled form.csv"
```

The [preparation script](../src/prepare.py) applies the common screening criteria. The [measurement script](../src/audit.py) creates the five aggregate audit tables and a restricted file of 34 item scores plus six calculated scores. The public check reads CSV and JSON copies and tests agreement with the manuscript. When the private data are present, the checks also reconstruct counts, scores and reliability from the coded items.

The earlier article has a separate [exhibit index](../data/repository/Article_results.csv). Its seven tables and coefficient plot refer to the previous analysis. The earlier estimates were computed in R 4.2.1 with MASS 7.3-57. Use `make reproduce` with the original survey to reproduce that analysis and `make article` to typeset it. The current report is built by `make paper`.
