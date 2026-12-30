"""Prepare de-identified survey records and aggregate participant characteristics."""

import argparse
import collections
import csv
import os
import random

from audit import audit_survey
from datetime import datetime
from pathlib import Path

os.umask(0o077)
root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "--survey", type=Path, default=root / "data/raw/private/Untitled form.csv"
)
p = parser.parse_args().survey
out = root / "data/processed/private"
pub = root / "data/repository"
pub.mkdir(parents=True, exist_ok=True)
out.mkdir(parents=True, exist_ok=True)
with p.open(encoding="utf-8-sig") as f:
    h, *rows = csv.reader(f)


def norm(x):
    return x.strip().lower()


rows = [[norm(x) for x in r] for r in rows]
assert (
    len(h) == 54
    and "financial literacy" in norm(h[17])
    and "financial self-efficacy" in norm(h[41])
    and "rumors" in norm(h[50])
)
assert all(len(x) == 54 and x[1] for x in rows)
rows.sort(
    key=lambda r: datetime.strptime(r[0].split(" gmt")[0], "%Y/%m/%d %I:%M:%S %p")
)
c = collections.Counter(x[1] for x in rows)
u = {}
for r in rows:
    u.setdefault(r[1], r)
v = [r for r in u.values() if r[8] in ("kathmandu", "bhaktapur", "lalitpur")]
keep = [
    r
    for r in v
    if r[11]
    in (
        "ipo/primary-market applications",
        "both ipo and secondary market",
        "buying/selling shares in the secondary market",
    )
    and r[12] in ("less than 1 year", "1–3 years", "more than 3 years")
]
assert (len(rows), len(u), len(v), len(keep)) == (67, 66, 64, 47), (
    "Unexpected survey release"
)
print(
    "Submissions, distinct addresses, recorded residence and eligible respondents",
    len(rows),
    len(u),
    len(v),
    len(keep),
)
assert all(
    r[3] in ("18–20 years", "21–23 years", "24–26 years", "27–30 years") for r in keep
)
print(
    "Numbers of students and participants aged 21 to 23 among eligible respondents",
    sum(r[4] == "student" for r in keep),
    sum(r[3] == "21–23 years" for r in keep),
)
print(
    "Conflicting responses to the optional investment amount item",
    sum(r[14] == "not yet invested" for r in keep),
)
cols = list(range(17, 21)) + list(range(41, 51))
names = (
    ["fl" + str(i) for i in range(1, 5)]
    + ["se" + str(i) for i in range(1, 6)]
    + ["dp" + str(i) for i in range(1, 6)]
)


def score(x):
    return {
        "strong disagree": 1,
        "strongly disagree": 1,
        "disagree": 2,
        "neutral": 3,
        "agree": 4,
        "strongly agree": 5,
        "": "",
    }[x]


def fmt(x):
    return x.split("[")[-1].strip().rstrip("]").strip()


with (pub / "items.csv").open("w", newline="", encoding="utf8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["Variable", "Position", "Original item"])
    for n, j in zip(["expgrp", "monitor"] + names, [12, 13] + cols):
        w.writerow([n, j + 1, fmt(h[j])])
random.Random(27361).shuffle(keep)
audit_survey(h, keep, out, pub, score)
with (out / "items_data.csv").open("w", newline="", encoding="utf8") as f:
    w = csv.writer(f)
    w.writerow(
        ["cid", "expgrp", "monitor", "repeatid", "amtflag", "uniform", "secpart"]
        + names
    )
    for j, r in enumerate(keep, 1):
        w.writerow(
            [
                j,
                1 + ["less than 1 year", "1–3 years", "more than 3 years"].index(r[12]),
                1
                + [
                    "never",
                    "monthly or less",
                    "weekly",
                    "several times a week",
                    "daily",
                ].index(r[13]),
                int(c[r[1]] > 1),
                int(r[14] == "not yet invested"),
                int(len(set(score(x) for x in r[17:54] if x)) == 1),
                int("secondary market" in r[11]),
            ]
            + [score(r[i]) for i in cols]
        )

# Suppress all fields except selection indicators for excluded submissions.
# Ineligible submissions contribute to the selection counts only.
ids = {id(row): j for j, row in enumerate(keep, 1)}
with (out / "items_data.csv").open() as f:
    coded = {int(a[0]): a for a in list(csv.reader(f))[1:]}
mask = []
for r in rows:
    indicators = [
        int(u[r[1]] is r),
        int(r[8] in ("kathmandu", "bhaktapur", "lalitpur")),
        int(r[11] != "i have not invested yet"),
        int(r[12] != "not yet invested"),
    ]
    if id(r) in ids:
        x = coded[ids[id(r)]]
        mask.append(indicators + [int(z) if z != "" else 9 for z in x])
    else:
        mask.append(indicators + [0] * 7 + [9] * 14)
random.Random(50671).shuffle(mask)
with (out / "screening_data.csv").open("w", newline="", encoding="utf8") as f:
    w = csv.writer(f)
    w.writerow(
        [
            "earliest",
            "valley",
            "partic",
            "tenure",
            "cid",
            "expgrp",
            "monitor",
            "repeatid",
            "amtflag",
            "uniform",
            "secpart",
        ]
        + names
    )
    w.writerows(mask)

# Aggregate counts for the article. No demographic record is exported at individual level.
complete = [r for r in keep if all(r[j] for j in cols)]
with (pub / "sample_profile.csv").open("w", newline="", encoding="utf8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["Measure", "Eligible respondents", "Complete cases"])
    for label, check in [
        ("Respondents", lambda r: True),
        ("Students", lambda r: r[4] == "student"),
        ("Age 21 to 23", lambda r: r[3] == "21–23 years"),
        ("Primary market only", lambda r: r[11] == "ipo/primary-market applications"),
        (
            "Primary and secondary markets",
            lambda r: r[11] == "both ipo and secondary market",
        ),
        (
            "Secondary market only",
            lambda r: r[11] == "buying/selling shares in the secondary market",
        ),
    ]:
        w.writerow(
            [label] + [sum(check(r) for r in sample) for sample in (keep, complete)]
        )


# Derive the aggregate selection table directly from the four indicators.
with (pub / "selection.csv").open("w", newline="", encoding="utf8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["criterion", "excluded", "remaining"])
    w.writerow(["All submissions", None, len(mask)])
    retained = mask.copy()
    for j, label in enumerate(
        [
            "Earliest submission per address",
            "Recorded Valley residence",
            "Equity participation",
            "Positive investing tenure",
        ]
    ):
        before = len(retained)
        retained = [record for record in retained if record[j] == 1]
        w.writerow([label, before - len(retained), len(retained)])
    assert len(retained) == len(keep) and len(complete) == 44
    w.writerow(
        ["Complete responses to 14 items", len(retained) - len(complete), len(complete)]
    )

# Survey profile. Count a source at most once per respondent. Group write-ins
# with infrequent educational sources to avoid publishing free text.
source_labels = {
    "nepse/company disclosures": "NEPSE or company disclosures",
    "news/websites": "News or websites",
    "social media (e.g., facebook, youtube, tiktok)": "Social media",
    "online investor groups": "Online investor groups",
    "broker or financial adviser": "Broker or financial adviser",
    "friends/family/colleagues": "Friends, family or colleagues",
}
with (root / "results/bba_profile.csv").open("w", newline="", encoding="utf8") as f:
    writer = csv.writer(f, lineterminator="\n")
    writer.writerow(["question", "category", "count", "valid", "percent"])
    for question, index in [
        ("Age", 3), ("Occupation", 4), ("Participation", 11),
        ("Experience", 12), ("Information", 15), ("Objective", 16)
    ]:
        counts = collections.Counter()
        valid = 0
        for r in keep:
            if index == 15:
                labels = {source_labels.get(a.strip(), "Classes, books or other sources")
                          for a in r[index].split(";") if a.strip()}
            else:
                labels = {r[index]} if r[index] else set()
            if labels:
                valid += 1
                counts.update(labels)
        for label, count in sorted(counts.items(), key=lambda entry: (-entry[1], entry[0])):
            writer.writerow([question, label, count, valid, 100 * count / valid])
