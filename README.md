# Factors Associated with Stock Investment Decisions among Young Adults in Kathmandu Valley

**Kasis Jha**<br>
Shanker Dev Campus, Faculty of Management, Tribhuvan University<br>
Bachelor in Business Administration-Finance · December 2026

[Project work report](paper/main.pdf) · [LaTeX manuscript](paper/main.tex) · [Overleaf archive](exports/Kathmandu-Equity-BBA-Overleaf.zip) · [Survey audit](docs/replication.md)

The three chapters cover the research design, survey findings and implications for investor education. The [manuscript guide](paper/README.txt) explains the editable cover and optional campus forms. The public edition leaves university identifiers blank and excludes signature pages.

## Research question

How closely does a young adult’s confidence in comparing investments correspond to the practice of comparing shares before making a decision? The study examines this question alongside perceived financial literacy, risk tolerance, herding, social media influence and respondents’ assessments of their own judgement.

## Survey and measurement

Respondents received the questionnaire through Google Forms and consented to participate. The survey recorded 67 submissions from 23 to 27 December 2026. Sequential screening identified 47 eligible respondents. Of these, 31 participated through primary-market applications alone, 13 reported both applications and secondary trading, and three reported secondary trading alone.

| Evidence | Respondents |
| --- | ---: |
| Eligible participants | 47 |
| All 34 questionnaire statements completed | 38 |
| All six retained scores available | 41 |
| Perceived literacy, self-efficacy and investment practices available jointly | 44 |
| Both comparison questions answered | 46 |
| All five investment practice statements completed | 47 |

The measurement review retained 23 items in six scores. Eleven statements remain available for individual description. Respondents assessed their own judgement, but the survey recorded no independent measure of prediction accuracy. The study therefore leaves the overconfidence hypothesis untested.

## Findings

Among the [46 respondents who answered both comparison questions](results/bba_comparison.csv), 12 endorsed both statements. A further 13 reported comparing investments without endorsing the statement about their ability. Seven of those 13 expressed a neutral view of their ability.

The [two-predictor regression](results/bba_coefficients.csv) used 44 respondents. A one-point difference in perceived literacy corresponded to a 0.43-point difference in reported practices at the same self-efficacy score. The estimated difference for self-efficacy was 0.30 points. Evidence for the latter association weakened when the calculation allowed for unequal residual variation. [Herding correlated positively with reported practices](results/bba_correlations.csv), contrary to the proposed negative relationship. These exploratory associations describe survey responses and cannot establish investment performance or causation.

## Research materials

- [Participation, sources and objectives](results/bba_profile.csv), [item and scale summaries](results/bba_descriptive.csv) and [paired comparison](results/bba_comparison.csv)
- [Full Pearson matrix](results/bba_matrix.csv), [correlations with practices](results/bba_correlations.csv), [regression coefficients](results/bba_coefficients.csv), [model statistics](results/bba_model.csv), [diagnostic summary](results/bba_diagnostics.csv) and [analysis in R](src/bba.R)
- [Survey selection](data/repository/selection.csv), [questionnaire wording and coding](data/repository/audit_items.csv) and [sample coverage](data/repository/audit_coverage.csv)
- [Internal consistency](data/repository/audit_scales.csv), [confidence indicators](data/repository/audit_confidence.csv) and [response checks](data/repository/audit_quality.csv)
- [Data catalogue](data/repository/catalog.json), [source register](data/repository/sources.csv) and [literature review](docs/literature.md)
- [Preparation and typesetting procedures](src/) and [verification instructions](docs/replication.md)

## Project sequence

| Phase | Scope | Status |
| --- | --- | --- |
| 1 | [Research questions, objectives, hypotheses and conceptual framework](docs/phase-1/research-design.pdf) | Completed |
| 2 | Eligibility, coding, item selection, missing responses and sample adequacy | Completed |
| 3 | Expanded theoretical and empirical literature review | Completed |
| 4 | Complete Chapter I and integrate the literature review | Completed |
| 5 | Descriptive analysis, paired responses, correlations and multiple regression | Completed |
| 6 | Full correlation matrix, hypothesis assessment and discussion in Chapter II | Completed |
| 7 | Summary, conclusions and implications | Completed |
| 8 | Final typesetting, verification and submission materials | Completed |

The [earlier article](paper/article/main.pdf) examined a narrower set of questions. Its [exhibit index](data/repository/Article_results.csv) and [source materials](paper/article/) are preserved for replication. The current project uses its own scoring decisions and analysis samples. Public files contain aggregate statistics. Respondent records remain restricted.
