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

## Analysis of the questionnaire

The [participant profile](../results/bba_profile.csv) uses valid responses as denominators. Multiple information sources may be selected. Each person counts once per source category. Infrequent educational and other responses are grouped to avoid disclosing free text. Tables 13–19 present the items by variable. The [descriptive statistics](../results/bba_descriptive.csv) give the sample standard deviation and mean of each item and retained score. Endorsement percentages apply to individual items only.

The [paired comparison](../results/bba_comparison.csv) uses all 46 complete pairs of SE3 and DP3. “Yes” indicates agreement or strong agreement. “No” combines neutral responses and disagreement. Of the 13 who endorsed practice alone, seven were neutral on ability and six disagreed. One additional respondent endorsed practice but left ability blank. This explains the difference between the 26 endorsements in Table 20 and the 25 in Table 21.

The [full Pearson matrix](../results/bba_matrix.csv) contains one row per distinct pair of six scores. Each row gives the two variable codes, the pairwise sample size, the correlation and its two-sided probability. Table 23 shows the coefficients below the diagonal with a unit diagonal. Table 27 in Appendix B lists the corresponding sample sizes. The [five correlations with practices](../results/bba_correlations.csv) are a subset of the same calculations. Sample sizes range from 43 to 47. The [item register](../data/repository/audit_items.csv) defines each code.

Table 25 distinguishes the two hypotheses assessed in the regression from the three assessed using correlations. H4 predicts a negative relationship, so the positive correlation contradicts that prediction. H5 is untested because the survey provides no independent measure of forecasting accuracy. Table 26 in Appendix B explains why the evidence for H2 is qualified.

The [joint regression](../results/bba_coefficients.csv) estimates both slopes simultaneously with an intercept, holding the other predictor fixed. It has 44 complete observations and 41 residual degrees of freedom. This establishes feasibility, with limited precision for small associations. The two-sided tests are exploratory. Earlier work used the same survey, and the reported probabilities have no multiple-testing adjustment.

## Regression checks

The residual plot showed a slight bend with few observations at the lower end. The spread of residuals tended to decrease as fitted scores rose. Table 24 reports the planned ordinary least squares estimates. The same regression was checked using HC3 standard errors, which account for unequal residual variance and the influence of observations with unusual predictor values. Both methods use a t reference with 41 residual degrees of freedom. The conventional overall F test assumes constant error variance.

| Predictor | Coefficient | Ordinary standard error | Ordinary p | HC3 standard error | HC3 p |
| --- | ---: | ---: | ---: | ---: | ---: |
| Perceived literacy | 0.429 | 0.104 | <0.001 | 0.161 | 0.011 |
| Self-efficacy | 0.304 | 0.120 | 0.015 | 0.175 | 0.090 |

Four observations exceeded the reference value of 4/44 for Cook’s distance. The [largest value](../results/bba_diagnostics.csv) was 0.490. This threshold prompts review and does not determine exclusion. Omitting each observation in turn gave literacy coefficients from 0.345 to 0.532 and self-efficacy coefficients from 0.241 to 0.436. All eligible complete responses contributed to the reported model. Its [fit statistics](../results/bba_model.csv) describe variation within this sample.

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

To rebuild all BBA results from an authorised export, use base R (version 4.2.1 used here) and Python. The [R analysis](../src/bba.R) fits the model, produces the aggregate estimates and saves the residual and influence plots locally under the ignored directory `build/private/`. The [verification script](../tests/check_bba.py) independently recalculates the estimates in Python when restricted scores are available. Public checks verify the tables, equation coefficients, hypothesis summary, linked contents and page references in the manuscript. An authorised export is necessary for full replication.

```sh
make bba SURVEY="/path/to/Untitled form.csv"
make check
```

The earlier article has a separate [exhibit index](../data/repository/Article_results.csv). Its seven tables and coefficient plot refer to the previous analysis. The earlier estimates were computed in R 4.2.1 with MASS 7.3-57. Use `make reproduce` with the original survey to reproduce that analysis and `make article` to typeset it. The current report is built by `make paper`.
