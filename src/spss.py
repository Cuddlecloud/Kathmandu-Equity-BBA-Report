"""Construct labelled SPSS data and self-contained syntax from the coded survey."""

import os
from pathlib import Path

import pandas as pd
import pyreadstat as rs

os.umask(0o077)
root = Path(__file__).resolve().parents[1]
private = root / "data/processed/private"
target = root / "spss/private"
target.mkdir(parents=True, exist_ok=True)
d = pd.read_csv(private / "items_data.csv")
names = d.columns.tolist()
d["maincase"] = d.notna().all(axis=1).astype(int)
d["exp2"] = (d.expgrp == 2).astype(int)
d["exp3"] = (d.expgrp == 3).astype(int)
d["mon3"] = d.monitor.map({1: 1, 2: 1, 3: 2, 4: 3, 5: 3})
for v, k in [("fl", 4), ("se", 5), ("dp", 5)]:
    a = d[[v + str(i + 1) for i in range(k)]]
    d[v] = a.mean(axis=1, skipna=False)
    d[v + "p"] = a.mean(axis=1).where(a.count(axis=1) >= k - 1)
d["sealt"] = (d.se1 + d.se4 + d.se5) / 3
d["sepair"] = (d.se1 + d.se5) / 2
d["dppair"] = (d.dp2 + d.dp5) / 2
labels = {
    "expgrp": {
        1: "Less than one year",
        2: "One to three years",
        3: "More than three years",
    },
    "monitor": {
        1: "Never",
        2: "Monthly or less",
        3: "Weekly",
        4: "Several times a week",
        5: "Daily",
    },
    "mon3": {
        1: "Monthly or less, including never",
        2: "Weekly",
        3: "Several times a week or daily",
    },
}
for n in names[7:]:
    labels[n] = {
        1: "Strongly disagree",
        2: "Disagree",
        3: "Neutral",
        4: "Agree",
        5: "Strongly agree",
    }
for n in "repeatid amtflag uniform secpart exp2 exp3 maincase".split():
    labels[n] = {0: "No", 1: "Yes"}
dictionary = (
    pd.read_csv(root / "data/repository/Variable_dictionary.csv")
    .set_index("Variable")
    .loc[d.columns]
)
lab = dictionary["Description"].to_dict()
meas = dictionary["Measurement level"].str.lower().to_dict()
rs.write_sav(
    d,
    str(target / "InvestorPractices.sav"),
    file_label="Kathmandu Valley equity investment practices",
    column_labels=lab,
    variable_value_labels=labels,
    variable_measure=meas,
    variable_format={n: "F8.3" if meas[n] == "scale" else "F3.0" for n in d},
)

d.to_csv(private / "analysis_data.csv", index=False)
screen = pd.read_csv(private / "screening_data.csv")
assert screen.shape == (67, 25) and list(screen.columns[4:]) == names
records = screen.to_csv(index=False, header=False, sep=" ").rstrip()
template = (root / "spss/InvestorPractices.sps.in").read_text()
assert template.count("{{SCREENING_RECORDS}}") == 1
(target / "InvestorPractices.sps").write_text(
    template.replace("{{SCREENING_RECORDS}}", records), encoding="ascii"
)
