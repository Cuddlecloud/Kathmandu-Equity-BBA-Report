"""Independently verify the screening data, SPSS files and main estimates."""

from io import StringIO
from pathlib import Path

import numpy as np
import pandas as pd
import pyreadstat as rs
from numpy.testing import assert_allclose as ac
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import t

root = Path(__file__).resolve().parents[1]


def read(code):
    return pd.read_csv(root / "results" / (code + ".csv"))


raw = pd.read_csv(root / "data/processed/private/items_data.csv")
saved, meta = rs.read_sav(root / "spss/private/InvestorPractices.sav")
dictionary = (
    pd.read_csv(root / "data/repository/Variable_dictionary.csv")
    .set_index("Variable")
    .loc[saved.columns]
)
assert meta.column_names_to_labels == dictionary["Description"].to_dict()
assert meta.variable_measure == dictionary["Measurement level"].str.lower().to_dict()
syntax = (root / "spss/private/InvestorPractices.sps").read_text()
for variable, label in meta.column_names_to_labels.items():
    assert f"VARIABLE LABELS {variable} '{label}'." in syntax, variable
ac(raw, saved[raw.columns], atol=1.0e-12)
ac(saved, pd.read_csv(root / "data/processed/private/analysis_data.csv"), atol=1.0e-12)
assert raw.shape == (47, 21) and saved.shape == (47, 34)
sps = syntax.split("BEGIN DATA\n")[1].split("END DATA.")[0]
inline = pd.read_csv(StringIO(sps), sep=r"\s+", header=None, dtype=float)
screen = pd.read_csv(root / "data/processed/private/screening_data.csv")
ac(inline, screen)
assert len(screen) == 67
for v, n in [("earliest", 66), ("valley", 64), ("partic", 49), ("tenure", 47)]:
    screen = screen.loc[screen[v] == 1].copy()
    assert len(screen) == n
screen = screen[raw.columns].sort_values("cid").reset_index(drop=True).astype(float)
screen.iloc[:, 7:] = screen.iloc[:, 7:].mask(screen.iloc[:, 7:] == 9)
ac(raw, screen, atol=1.0e-12)
ac(raw.notna().all(axis=1).astype(int), saved.maincase)
ac(1 + (raw.monitor > 2).astype(int) + (raw.monitor > 3).astype(int), saved.mon3)
ac((raw.expgrp == 2).astype(int), saved.exp2)
ac((raw.expgrp == 3).astype(int), saved.exp3)
for v, n in [("fl", 4), ("se", 5), ("dp", 5)]:
    a = raw[[v + str(i + 1) for i in range(n)]]
    ac(a.mean(axis=1, skipna=False), saved[v])
    ac(a.mean(axis=1).where(a.notna().sum(axis=1) >= n - 1), saved[v + "p"])
for name, cols in [
    ("sealt", ["se1", "se4", "se5"]),
    ("sepair", ["se1", "se5"]),
    ("dppair", ["dp2", "dp5"]),
]:
    ac(raw[cols].mean(axis=1, skipna=False), saved[name])
assert len(raw) == 47 and len(saved) == 47 and saved.maincase.sum() == 44
x = raw.dropna().copy()
for v, n in [("fl", 4), ("se", 5), ("dp", 5)]:
    vals = x[[v + str(i + 1) for i in range(n)]].values
    x[v] = np.mean(vals, axis=1)
    ac(x[v], saved.loc[x.index, v])
    alpha = n / (n - 1) * (1 - np.var(vals, axis=0).sum() / np.var(vals.sum(axis=1)))
    ac(alpha, read("scale_statistics").set_index("scale").loc[v, "alpha"])
y = x.dp.to_numpy()
X = np.column_stack([np.ones(len(y)), x.expgrp == 2, x.expgrp == 3, x.fl, x.se])
table = read("nested_models")
for i, k in enumerate([1, 3, 4, 5]):
    W = X[:, :k]
    b = np.linalg.lstsq(W, y, rcond=None)[0]
    resid = y - W @ b
    ac(1 - resid @ resid / np.sum((y - y.mean()) ** 2), table.r2[i], atol=1e-10)
    out = []
    for j in range(len(y)):
        m = np.arange(len(y)) != j
        out.append(y[j] - W[j] @ np.linalg.lstsq(W[m], y[m], rcond=None)[0])
    ac(np.mean(np.square(out)) ** 0.5, table.loo_rmse[i])
A = np.linalg.pinv(X)
s = np.sqrt(np.diag(A @ np.diag(np.square(out)) @ A.T))
coeff = read("main_coefficients")
ac(b, coeff.b)
ac(s, coeff.hc3_se)
ac(b - t.ppf(0.975, 39) * s, coeff.lower)
ac(b + t.ppf(0.975, 39) * s, coeff.upper)
ac(2 * t.sf(abs(b / s), len(y) - X.shape[1]), coeff.p)
g = (x.monitor > 2).astype(int) + (x.monitor > 3).astype(int)


def loss(z):
    b1, b2, t0, gap = z
    p = expit(
        np.array([t0, t0 + np.exp(gap)])[None, :]
        - (b1 * x.fl + b2 * x.se).to_numpy()[:, None]
    )
    return -np.log(
        np.column_stack((p[:, 0], p[:, 1] - p[:, 0], 1 - p[:, 1]))[np.arange(len(x)), g]
    ).sum()


fit = minimize(loss, np.array([0.0, 0.0, -1.0, 0.4]), method="BFGS")
assert fit.success
ac(fit.x[:2], read("ordinal_logit").b[:2], atol=1e-5)
print(
    "Verified selection counts, SPSS data, item and scale scores, reliability, model fit, prediction errors, coefficients, HC3 inference and ordinal slopes."
)
