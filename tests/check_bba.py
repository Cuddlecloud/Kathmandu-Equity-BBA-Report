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
    data = [line.split(" & ")[1:] for line in text.splitlines()
            if " & " in line and not line.startswith("\\")]
    actual = [[x.removesuffix(r"\\") for x in row] for row in data]
    assert actual == rows, (number, actual, rows)


def pvalue(p):
    return r"\(<0.001\)" if p < .001 else f"{p:.3f}"


profile = result("profile")
desc = result("descriptive").set_index("code")
pairs = result("comparison").pivot(index="ability", columns="practice", values="count")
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
check_table(6, [[str(x.count), f"{x.percent:.1f}"] for x in profile.itertuples()
                if x.question in ("Information", "Objective")])
check_table(7, [[f"{x.mean:.2f}", f"{x.sd:.2f}", str(x.endorsed),
                 f"{float(x.percent):.1f}"] for x in desc.loc["DP1":"DP5"].itertuples()])
order = ["Yes", "No"]
counts = pairs.loc[order, order].to_numpy()
totals = np.vstack((counts, counts.sum(axis=0)))
check_table(8, np.column_stack((totals, totals.sum(axis=1))).astype(str).tolist())
assert counts.tolist() == [[12, 5], [13, 16]]
rows = []
for code in ["FL", "SE", "RT", "HB", "SM", "DP"]:
    x = desc.loc[code]
    row = [str(x.n), f"{x['mean']:.2f}", f"{x.sd:.2f}"]
    if code != "DP":
        assert int(x.n) == corr.loc[code, "n"]
        row += [f"{corr.loc[code, 'r']:.3f}", pvalue(corr.loc[code, "p"])]
    else:
        row += ["---", "---"]
    rows.append(row)
check_table(9, rows)
check_table(10, [[f"{x.estimate:.3f}", f"{x.se:.3f}", f"{x.t:.3f}", pvalue(x.p)]
                 for x in coef.itertuples()])
assert int(model.n) == 44 and model.df2 == 41 and model.df1 == 2
assert f"F(2,41)={model.F_stat:.2f}" in tex and model.p < .001
assert f"R^2={model.adjusted_r_squared:.3f}" in tex
assert f"{100 * model.r_squared:.1f} per cent" in tex
assert all(f"{p:.3f}" in tex for p in coef.hc3_p[1:])
assert f"r={diagnostics.predictor_r:.3f}" in tex
with pymupdf.open(root / "paper/main.pdf") as pdf:
    urls = {link["uri"].lower() for page in pdf for link in page.get_links()
            if link.get("uri")}
    registry = pd.read_csv(root / "data/repository/sources.csv")
    expected = registry[~registry.key.isin(["valley_survey", "mccullagh1980"])]
    assert urls == set(expected.source_url.dropna().str.lower())
    assert all(len(p.get_text().strip()) > 300 for p in pdf)
    assert re.findall(r"Table (\d+)\n", "\n".join(p.get_text() for p in pdf)) == [
        str(i) for i in range(1, 11)]
print("Verified Tables 6–10, key statistics, citations and PDF layout checks.")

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
    for code, row in corr.iterrows():
        pair = d[[code, "DP"]].dropna()
        assert len(pair) == row.n
        assert_allclose(stats.pearsonr(pair[code], pair.DP), [row.r, row.p])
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
    print("Independently verified 40 summaries, paired counts, correlations, regression and diagnostics.")
