"""Check the current report against the survey audit and, when available, the coded items."""

from pathlib import Path
from zipfile import ZipFile
import csv
import re
import sys

import numpy as np
import pandas as pd
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from report import appendix


def table(name):
    return pd.read_csv(ROOT / f"data/repository/audit_{name}.csv")


items = table("items")
scales = table("scales").set_index("code")
coverage = table("coverage").set_index("measure")
quality = table("quality").set_index("indicator")
confidence = table("confidence").iloc[0]
assert list(items.column) == list(range(18, 52)) and items["item"].is_unique
assert (items.valid + items.missing == 47).all()
assert items.valid.sum() == 1560 and items.missing.sum() == 38
assert items.score.count() == 23 and scales.score_items.sum() == 23
assert (coverage.available + coverage.unavailable == 47).all()
assert quality.loc["Blank cells", "count"] == items.missing.sum()
assert quality.loc["Respondents with either flag", "count"] == 6
assert pd.isna(scales.loc["OC", "alpha"])
tex = (ROOT / "paper/main.tex").read_text()
assert (ROOT / "paper/items.tex").read_text() == appendix()
with ZipFile(ROOT / "exports/Kathmandu-Equity-BBA-Overleaf.zip") as archive:
    assert sorted(archive.namelist()) == ["items.tex", "main.tex"]
    for name in archive.namelist():
        assert archive.read(name) == (ROOT / "paper" / name).read_bytes()
with pymupdf.open(ROOT / "paper/main.pdf") as pdf:
    assert len(pdf) > 10 and pdf.metadata["author"] == "Kasis Jha"
    cover = pdf[0].get_text()
    assert all(
        value in cover
        for value in (
            "Kasis Jha",
            "Shanker Dev Campus",
            "December 2026",
            "Tribhuvan University",
        )
    )
    pages = " ".join(page.get_text() for page in pdf)
    assert "Google Forms" in pages and "consented to participate" in pages
    assert all(x in pages for x in items["item"])


def numerical_rows(number):
    lines = (
        tex.split(r"\tabtitle{" + str(number) + "}", 1)[1]
        .split(r"\end{tabularx}", 1)[0]
        .splitlines()
    )
    result = []
    for line in lines:
        if "&" not in line or line.startswith(r"\textbf{"):
            continue
        fields = line.split("&")[1:]
        result.append(
            [float(value) for value in re.findall(r"\d+(?:\.\d+)?", " ".join(fields))]
        )
    return result


with (ROOT / "data/repository/selection.csv").open() as source:
    flow = list(csv.DictReader(source))[:5]
assert numerical_rows(1) == [
    [int(x[k]) for k in ["excluded", "remaining"] if x[k]] for x in flow
]
assert (
    numerical_rows(3)
    == scales[["block_items", "complete_block", "missing_cells"]].values.tolist()
)
expected = scales.dropna()[["score_items", "complete_score", "alpha"]].round(3)
np.testing.assert_allclose(numerical_rows(4), expected)
np.testing.assert_allclose(numerical_rows(5), coverage.iloc[2:10].values)
assert f"{confidence.alpha:.3f}" in tex and f"{confidence.interitem_r:.3f}" in tex
private = ROOT / "data/processed/private/bba_scores.csv"
if private.is_file():
    scores = pd.read_csv(private)
    assert scores.shape == (47, 41) and scores.cid.is_unique
    raw = scores[items["item"]]
    assert raw.dropna().shape[0] == 38
    assert raw.nunique(axis=1).eq(1).sum() == 3
    assert raw.count().tolist() == items.valid.tolist()
    assert len(scores[["FL", "SE", "DP"]].dropna()) == 44
    assert len(scores[["SE3", "DP3"]].dropna()) == 46
    assert len(scores.dropna(subset=list(expected.index))) == 41
    for key, r in scales.iterrows():
        block = [name for name in raw if name.startswith(key)]
        assert len(raw[block].dropna()) == r.complete_block
        selected = items.loc[items.score == key, "item"].tolist()
        assert len(selected) == r.score_items
        if not selected:
            continue
        np.testing.assert_allclose(
            raw[selected].mean(axis=1, skipna=False), scores[key], equal_nan=True
        )
        complete = raw[selected].dropna()
        assert len(complete) == r.complete_score
        k = len(selected)
        covariance = np.cov(complete.values.T)
        alpha = k / (k - 1) * (1 - np.trace(covariance) / covariance.sum())
        assert abs(r.alpha - alpha) < 0.000001
    print(
        "Verified item counts, complete-case scores and six reliability estimates from the restricted records."
    )
print(
    "Verified report tables, author details, 34 questionnaire items and the editable archive."
)
