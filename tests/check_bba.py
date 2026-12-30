"""Verify the BBA manuscript and recompute R estimates when private scores exist."""
from pathlib import Path
import re

import numpy as np
import pandas as pd
import pymupdf
from numpy.testing import assert_allclose
from scipy import stats

root = Path(__file__).resolve().parents[1]
tex = (root / "paper/main.tex").read_text()


def result(name):
    return pd.read_csv(root / f"results/bba_{name}.csv", keep_default_na=False)


def check_table(number, rows):
    text = tex.split(r"\tabtitle{" + str(number) + "}")[1].split(r"\bottomrule")[0]
    data = [line for line in text.splitlines()
            if " &" in line and not line.startswith(("&", r"\textbf", r"\multicolumn"))]
    actual = [[x.strip() for x in line.split(r"\\")[0].split("&")[1:]]
              for line in data]
    assert actual == rows, (number, actual, rows)


def pvalue(p):
    return r"\(<0.001\)" if p < .001 else f"{p:.3f}"


profile = result("profile")
desc = result("descriptive").set_index("code")
pairs = result("comparison").pivot(index="ability", columns="practice", values="count")
matrix = result("matrix")
corr = result("correlations").set_index("code")
model = result("model").iloc[0]
coef = result("coefficients").set_index("term")
diagnostics = result("diagnostics").iloc[0]
assert_allclose(profile.percent, 100 * profile["count"] / profile.valid)
assert profile.groupby("question").valid.first().to_dict() == {
    "Age": 47, "Occupation": 47, "Participation": 47, "Experience": 47,
    "Information": 46, "Objective": 45,
}
assert sorted(profile[profile.question == "Experience"]["count"]) == [15, 16, 16]
demographics = profile.query("question in ['Age', 'Occupation', 'Participation', 'Experience']")
demographics = demographics.loc[[2, 0, 1, 3, 4, 5, 6, 7, 8, 9, 10, 12, 11, 13]]
for number, label in enumerate(["Age", "Occupation", "Participation", "Experience",
                                "Information", "Objective"], 7):
    frame = demographics if number <= 10 else profile
    frame = frame[frame.question == label]
    expected = [[str(x.count), f"{x.percent:.1f}"] for x in frame.itertuples()]
    if label != "Information":
        expected.append([str(frame.valid.iloc[0]), "100"])
    check_table(number, expected)

# Match the printed item tables to both the survey wording and numeric summaries.
item_tex = (root / "paper/items.tex").read_text()
items = pd.read_csv(root / "data/repository/audit_items.csv")
for row in items.itertuples():
    x = desc.loc[row.item]
    marker = r"\(^{\dagger}\)" if pd.isna(row.score) else ""
    line = f"{row.item}{marker} & {row.wording} & {row.valid} & {x['mean']:.2f} & {x.sd:.3f}"
    assert line in item_tex and item_tex.count(row.wording) == 2, row.item
assert item_tex.count(r" & & & & & \\") == 34
assert re.findall(r"\\itemtable\{\\rows([A-Z]{2})\}", tex) == list(items["item"].str[:2].unique())
check_table(20, [[f"{x.mean:.2f}", f"{x.sd:.2f}", str(x.endorsed),
                 f"{float(x.percent):.1f}"] for x in desc.loc["DP1":"DP5"].itertuples()])
order = ["Yes", "No"]
counts = pairs.loc[order, order].to_numpy()
totals = np.vstack((counts, counts.sum(axis=0)))
check_table(21, np.column_stack((totals, totals.sum(axis=1))).astype(str).tolist())
assert counts.tolist() == [[12, 5], [13, 16]]
codes = ["FL", "SE", "RT", "HB", "SM", "DP"]
rows = []
for code in codes:
    x = desc.loc[code]
    rows.append([str(x.n), f"{x['mean']:.2f}", f"{x.sd:.2f}"])
check_table(22, rows)

# The correlation matrix and the matrix of valid sample sizes use the same order.
lookup = {frozenset([x.first, x.second]): x for x in matrix.itertuples()}
assert len(lookup) == len(matrix) == 15
rows, sample_sizes = [], []
for i, code in enumerate(codes):
    row, sizes = [], []
    for j, other in enumerate(codes):
        if i <= j:
            row.append("1" if i == j else "")
            sizes.append(str(desc.loc[code, "n"]) if i == j else "")
            continue
        pair = lookup[frozenset([code, other])]
        stars = "**" if pair.p < .01 else "*" if pair.p < .05 else ""
        row.append(r"\(" + f"{pair.r:.3f}" + "^{" + stars + r"}\)")
        sizes.append(str(pair.n))
    rows.append(row)
    sample_sizes.append(sizes)
check_table(23, rows)
check_table(27, sample_sizes)
for code, x in corr.iterrows():
    pair = lookup[frozenset([code, "DP"])]
    assert_allclose([pair.n, pair.r, pair.p], [x.n, x.r, x.p])
    assert int(desc.loc[code, "n"]) == pair.n
check_table(24, [[f"{x.estimate:.3f}", f"{x.se:.3f}", f"{x.t:.3f}", pvalue(x.p)]
                 for x in coef.itertuples()] +
            [[f"{model.adjusted_r_squared:.3f}", "", "", ""],
             [f"{model.F_stat:.2f}", "", "", ""], [pvalue(model.p), "", "", ""]])
summary = tex.split(r"\tabtitle{25}")[1].split(r"\bottomrule")[0]
for number, code in enumerate(["FL", "SE", "RT", "HB", None, "SM"], 1):
    row = next(line for line in summary.splitlines() if line.startswith(f"H{number} &"))
    if code is None:
        assert "Untested" in row
        continue
    is_slope = code in coef.index
    value = coef.loc[code] if is_slope else corr.loc[code]
    estimate = value.estimate if is_slope else value.r
    assert ("b=" if is_slope else "r=") + f"{estimate:.3f}" in row
    assert ("p<0.001" if value.p < .001 else f"p={value.p:.3f}") in row
    if code == "HB":
        assert estimate > 0 and "Opposite direction" in row
    elif code == "SE":
        assert value.p < .05 < value.hc3_p and "Sensitive" in row
    else:
        assert value.p < .05 and "Supported" in row
check_table(26, [[f"{x.se:.3f}", pvalue(x.p), f"{x.hc3_se:.3f}", pvalue(x.hc3_p)]
                 for x in coef.iloc[1:].itertuples()])
assert tex.count(r"\begin{equation}") == 4
assert all(f"{x:.3f}" in tex.split(r"\widehat{\mathrm{DP}}=")[1].split(r"\end{equation}")[0]
           for x in coef.estimate)
assert re.findall(r"\\entry\{(\d+)\}\{([^}]+)\}", tex) == re.findall(
    r"\\tabtitle\{(\d+)\}\{([^}]+)\}", tex)
assert int(model.n) == 44 and model.df2 == 41 and model.df1 == 2
assert "2 and 41 degrees of freedom" in tex and model.p < .001
assert f"{100 * model.r_squared:.1f} per cent" in tex
assert all(f"{p:.3f}" in tex for p in coef.hc3_p[1:])
assert f"r={diagnostics.predictor_r:.3f}" in tex
with pymupdf.open(root / "paper/main.pdf") as pdf:
    urls = {link["uri"].lower() for page in pdf for link in page.get_links()
            if link.get("uri")}
    registry = pd.read_csv(root / "data/repository/sources.csv")
    expected = registry[~registry.key.isin(["valley_survey", "mccullagh1980"])]
    assert urls == set(expected.source_url.dropna().str.lower())
    assert all(len(p.get_text().strip()) > 100 for p in pdf)
    contents = next(p for p in pdf if "TABLE OF CONTENTS" in p.get_text())
    directory = next(p for p in pdf if p.get_text().startswith("LIST OF TABLES"))
    toc_links = [link["page"] + 1 for i in range(contents.number, directory.number)
                 for link in pdf[i].get_links()]
    assert toc_links == [page for _, _, page in pdf.get_toc()]
    captions = [(int(num), p.number) for p in pdf if p.number > directory.number
                for num in re.findall(r"(?m)^Table (\d+)$", p.get_text())]
    assert [n for n, _ in captions] == list(range(1, 28))
    assert [link["page"] for link in directory.get_links()] == [
        page for _, page in captions for _ in range(2)]
    for n, page in captions:
        assert "Source:" in pdf[page].get_text(), n
    figure = next(p.number for p in pdf if p.number > directory.number + 1
                  and "Figure 1:" in p.get_text())
    assert [link["page"] for link in pdf[directory.number + 1].get_links()] == [figure, figure]
print("Verified all table links, item statistics, Pearson matrix, regression and questionnaire grid.")

private = root / "data/processed/private/bba_scores.csv"
if private.exists():
    d = pd.read_csv(private)
    for code, row in desc.iterrows():
        v = d[code].dropna()
        assert len(v) == row.n
        assert_allclose([v.mean(), v.std()], [row["mean"], row.sd])
        if len(code) > 2:
            assert (v >= 4).sum() == int(row.endorsed)
            assert_allclose((v >= 4).mean() * 100, float(row.percent))
    paired = d[["SE3", "DP3"]].dropna()
    binary = pd.crosstab(paired.SE3 >= 4, paired.DP3 >= 4)
    assert np.array_equal(binary.values[::-1, ::-1], counts)
    unmatched = paired.loc[(paired.DP3 >= 4) & (paired.SE3 < 4), "SE3"]
    assert (unmatched == 3).sum() == 7 and (unmatched < 3).sum() == 6
    for row in matrix.itertuples():
        pair = d[[row.first, row.second]].dropna()
        assert len(pair) == row.n
        assert_allclose(stats.pearsonr(pair[row.first], pair[row.second]), [row.r, row.p])
    complete = d[["FL", "SE", "DP"]].dropna()
    y = complete.DP.to_numpy()
    X = np.column_stack([np.ones(len(y)), complete.FL, complete.SE])
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    residual = y - X @ beta
    df = len(y) - 3
    variance = residual @ residual / df
    se = np.sqrt(np.diag(np.linalg.inv(X.T @ X)) * variance)
    fit_r2 = 1 - variance * df / np.sum((y - y.mean()) ** 2)
    overall = fit_r2 * df / (2 * (1 - fit_r2))
    assert_allclose([model.r_squared, model.adjusted_r_squared, model.F_stat, model.p],
                    [fit_r2, 1 - variance / y.var(ddof=1), overall, stats.f.sf(overall, 2, df)])
    assert_allclose(coef.estimate, beta)
    assert_allclose(coef.se, se)
    assert_allclose(coef.t, beta / se)
    assert_allclose(coef.p, 2 * stats.t.sf(abs(beta / se), df))
    # Refit each omission explicitly to verify influence and HC3 independently.
    slopes = []
    for i in range(len(y)):
        take = np.arange(len(y)) != i
        slopes.append(np.linalg.lstsq(X[take], y[take], rcond=None)[0])
    slopes = np.array(slopes)
    difference = slopes - beta
    cook = np.sum((difference @ X.T) ** 2, axis=1) / (3 * variance)
    robust = np.sqrt(np.sum(difference ** 2, axis=0))
    assert_allclose(coef.hc3_se, robust)
    assert_allclose(coef.hc3_p, 2 * stats.t.sf(abs(beta / robust), df))
    assert_allclose(diagnostics, [complete.FL.corr(complete.SE), cook.max(),
                    (cook > 4 / len(y)).sum(), slopes[:, 1].min(), slopes[:, 1].max(),
                    slopes[:, 2].min(), slopes[:, 2].max()])
    print("Independently verified 40 summaries, paired counts, 15 correlations, regression and diagnostics.")
