# Processed data

Each table has a CSV file and a JSON array of records. A blank CSV cell corresponds to JSON null. Numeric zero is a recorded value.

| Table | Rows | Unit and interpretation |
| --- | ---: | --- |
| [sector_weights](sector_weights.csv) | 7 | One NEPSE sector. The percentage point difference equals the equal-weight allocation less the published capitalisation share. |
| `private/bba_scores` | 47 | Current report. Shuffled identifier, 34 item scores and six complete-item means. The [item register](../repository/audit_items.csv) defines score membership. |
| `private/screening_data` | 67 | One submission. Apply the four screening indicators in order before interpreting any item. |
| `private/items_data` | 47 | One eligible respondent. The file contains 21 variables including the 14 agreement items. |
| `private/analysis_data` | 47 | One eligible respondent. The 34 fields include the original article’s indicators and calculated scores. Restrict the primary analysis to the 44 records with maincase equal to 1. |
| `../../results/private/influence` | 44 | One complete observation. The file contains diagnostic statistics and slopes obtained by deleting each case in turn. |

The screening file uses 9 for unanswered agreement items. Excluded records contain zeros in the administrative fields and nines in the item fields. After selection, missing items are blank in CSV and null in JSON. The shuffled respondent identifier joins the eligible tables. It has no chronological interpretation.

The [aggregate catalogue](../repository/catalog.json) and the local file `private/catalog.json` list the table dimensions, fields and CSV checksums. The market figures are national aggregates for a single date. They do not identify any respondent's holdings.
