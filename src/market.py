"""Extract published aggregates and calculate the illustrative portfolio weights."""

import csv
import re
from pathlib import Path

import pymupdf

root = Path(__file__).resolve().parents[1]
report = root / "data/raw/market/NRB-2026-11.pdf"
repo = root / "data/repository"
repo.mkdir(exist_ok=True, parents=True)
processed = root / "data/processed"
processed.mkdir(exist_ok=True, parents=True)
url = next(
    line[6:]
    for line in (root / "references/References.ris").read_text().splitlines()
    if line.startswith("UR  - https://www.nrb.org.np/")
)
with pymupdf.open(report) as doc:
    text = " ".join(doc[10].get_text().split()).replace("mid- November", "mid-November")
    text = text[text.index("64. The NEPSE") : text.index("68. The paid-up")]
paragraphs = {
    int(n): s for n, s in re.findall(r"(6[4-7])\. (.+?)(?= 6[4-7]\. |$)", text)
}


def match(n, pattern):
    found = re.search(pattern, paragraphs[n])
    if not found:
        raise ValueError(f"Expected market observation absent from paragraph {n}")
    return found.groups()


index, old_index = match(
    64,
    r"stood at ([\d.]+) in mid-November 2026 compared to ([\d.]+) in mid-November 2025",
)
cap, old_cap = match(65, r"Rs\.([\d.]+) billion compared to Rs\.([\d.]+) billion")
listed, old_listed = match(
    66, r"stood at (\d+) in mid-November 2026.*was (\d+) in mid-November 2025"
)
counts = [int(n) for n in re.findall(r"(\d+) are ", paragraphs[66])]
weights = [float(n) for n in re.findall(r"(\d+\.\d+) percent", paragraphs[67])]
assert len(counts) == len(weights) == 7 and sum(counts) == int(listed)
assert abs(sum(weights) - 100) <= 0.35  # Seven shares rounded to 0.1 percentage point.
# The two paragraphs list hotels, investment and trading in different orders.
sectors = [
    "Banks, financial institutions and insurers",
    "Hydropower",
    "Manufacturing and processing",
    "Hotels",
    "Investment",
    "Trading",
    "Other",
]
assert "9 are hotels" in paragraphs[66] and "of hotels is 3.1 percent" in paragraphs[67]
with (processed / "sector_weights.csv").open("w", newline="", encoding="utf8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(
        [
            "sector",
            "listed_companies",
            "capitalisation_pct",
            "equal_weight_pct",
            "difference_pp",
        ]
    )
    for sector, n, j in zip(sectors, counts, [0, 1, 2, 5, 3, 4, 6], strict=True):
        equal = 100 * n / int(listed)
        w.writerow(
            [sector, n, weights[j], round(equal, 6), round(equal - weights[j], 6)]
        )
with (repo / "Market_context.csv").open("w", newline="", encoding="utf8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(
        [
            "Indicator",
            "Unit",
            "Mid-November 2025",
            "Mid-November 2026",
            "Page",
            "Paragraph",
            "Source",
        ]
    )
    for row in [
        ("NEPSE index", "points", old_index, index, 64),
        ("Market capitalisation", "NPR billion", old_cap, cap, 65),
        ("Listed companies", "count", old_listed, listed, 66),
        ("Hydropower companies", "count", None, counts[1], 66),
        ("Hydropower market capitalisation share", "percent", None, weights[1], 67),
        (
            "Banks, financial institutions and insurance market capitalisation share",
            "percent",
            None,
            weights[0],
            67,
        ),
    ]:
        w.writerow([*row[:-1], 11, row[-1], url])
print(
    f"Verified {listed} companies across seven sectors. Published capitalisation shares sum to {sum(weights):.1f}%."
)
