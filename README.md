# Equity investment decisions in Kathmandu Valley

**Kasis Jha · BBA Finance · Faculty of Management, Tribhuvan University**

[Phase 1 research design (PDF)](docs/phase-1/research-design.pdf) · [Editable LaTeX](docs/phase-1/research-design.tex) · [Overleaf project](exports/Phase-1-Research-Design.zip)

## Phase 1 · Research direction

**Proposed title**

Factors Associated with Stock Investment Decisions among Young Adults in Kathmandu Valley

A respondent can feel capable of comparing investments and still follow a recommendation without checking alternatives. How closely does confidence in a financial task correspond to the way respondents say they perform it? The project examines this question alongside financial literacy, risk tolerance, herding, overconfidence indicators and social media influence.

The [three-page design brief](docs/phase-1/research-design.pdf) presents the research problem, four questions with corresponding objectives, the conceptual framework, six proposed hypotheses and the planned analysis. The working title applies to the brief. The original article retains its title page.

## Proposed analysis

| Research question | Evidence | Proposed procedure |
| --- | --- | --- |
| How do respondents participate and obtain information? | Participation channel, investing experience, information sources and investment objectives | Frequencies and percentages |
| Which practices receive the strongest agreement? | Six questionnaire blocks and five reported investment practices | Item means, standard deviations and reliability for coherent scales |
| Do respondents who feel capable of comparing investments also report doing so? | Survey columns 44 and 49 | A two-by-two table of paired responses |
| How do financial and behavioural factors relate to practices? | Two measures of financial capability and four behavioural or social factors | One simultaneous regression for perceived literacy and self-efficacy, plus exploratory correlations |

The original survey yielded [67 submissions and 47 eligible respondents](data/repository/selection.csv). The earlier article used 44 complete responses to 14 items. Phase 2 will establish how many observations are available for each measure across the proposed 34 items. The original sample includes [31 primary-market applicants, 13 respondents participating in both markets and three trading exclusively in the secondary market](data/repository/sample_profile.csv).

[Sunar (2026)](https://doi.org/10.3126/kvmrj.v7i1.99600) studied the same six factors in Nepal. The paired questions on confidence and practice provide a more specific focus for this report. The survey records perceived knowledge and reported behaviour. The analysis will describe associations within this sample.

## Report structure and sequence

The project follows a three-chapter BBA report structure. Chapter I develops the research problem, Nepalese literature, framework and methodology. Chapter II presents survey evidence, hypothesis assessments and discussion. Chapter III draws conclusions and considers implications for investors and financial education.

| Phase | Output | Status |
| --- | --- | --- |
| 1 | Research questions, objectives, scope, conceptual framework and hypotheses | Prepared for review |
| 2 | Eligibility, missing responses, item wording, scoring and available sample | Next |
| 3 | Theoretical and empirical literature review | Planned |
| 4 | Chapter I, including the agreed methodology | Planned |
| 5 | Survey summaries and SPSS analysis | Planned |
| 6 | Chapter II, including tables and discussion | Planned |
| 7 | Chapter III, including conclusions and implications | Planned |
| 8 | Final typesetting, references, appendices and verification | Planned |

## Earlier study and reproducibility

This repository preserves the Git history of the [original research article](https://github.com/Cuddlecloud/Kathmandu-Equity-Investment-Research/tree/54a143a35e8fdf063885b996ec4bdcc3557fed7c). The [article](paper/main.pdf), its [statistical outputs](results/), [replication instructions](docs/replication.md) and [SPSS materials](spss/) document the earlier study. Its estimates were computed in R and independently checked in Python. The proposed Phase 1 framework has yet to be estimated. IBM SPSS execution remains pending.

For the design brief, open the linked Overleaf project with XeLaTeX or compile the standalone source in `docs/phase-1/`. The original article and its build process are preserved separately. The public repository contains aggregate data and excludes identifiable survey records, case-level data and SPSS files containing observations.
