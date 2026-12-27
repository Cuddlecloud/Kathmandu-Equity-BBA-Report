"""Serialise the study tables as UTF-8 JSON and maintain an inventory for each access level."""

import csv
import hashlib
import json
import os
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]


def decode(value):
    if not value:
        return None
    if re.fullmatch(r"-?(0|[1-9]\d*)", value):
        return int(value)
    if re.fullmatch(r"-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", value):
        return float(value)
    return value


def records(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        table = csv.DictReader(f)
        assert len(table.fieldnames) == len(set(table.fieldnames))
        rows = [{key: decode(v) for key, v in row.items()} for row in table]
        assert rows and all(None not in r for r in rows)
        return rows


def write_json(path, data):
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )


def publication(restricted):
    if restricted:
        folders = ["data/processed/private", "results/private"]
        catalog = root / "data/processed/private/catalog.json"
    else:
        folders = ["data/repository", "data/processed", "results"]
        catalog = root / "data/repository/catalog.json"
    tables = []
    for name in folders:
        for path in sorted((root / name).glob("*.csv")):
            table = records(path)
            target = path.with_suffix(".json")
            write_json(target, table)
            tables.append(
                dict(
                    csv=path.relative_to(root).as_posix(),
                    json=target.relative_to(root).as_posix(),
                    rows=len(table),
                    columns=list(table[0]),
                    sha256_csv=hashlib.sha256(path.read_bytes()).hexdigest(),
                )
            )
    if tables:
        write_json(
            catalog,
            {
                "access": "restricted"
                if restricted
                else "aggregate and reference material",
                "tables": tables,
            },
        )
        print(
            f"{len(tables)} CSV and JSON pairs indexed in {catalog.relative_to(root)}"
        )


if __name__ == "__main__":
    os.umask(0o077)
    publication(False)
    publication(True)
