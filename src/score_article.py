"""Reconstruct the private scale and indicator table for the earlier article."""

import os
from pathlib import Path

import pandas as pd

os.umask(0o077)
private = Path(__file__).resolve().parents[1] / "data/processed/private"
d = pd.read_csv(private / "items_data.csv")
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
d.to_csv(private / "analysis_data.csv", index=False)
