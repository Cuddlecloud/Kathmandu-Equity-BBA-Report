"""Check data correspondence, article exhibits, bibliography and version-control boundaries."""

import csv
import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from tables import records


def read(name):
    return records(ROOT / name)


def result(name):
    return read(f"results/{name}.csv")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def catalog(directory):
    path = ROOT / directory / "catalog.json"
    tables = json.loads(path.read_text())["tables"]
    for t in tables:
        file = ROOT / t["csv"]
        data = records(file)
        assert hashlib.sha256(file.read_bytes()).hexdigest() == t["sha256_csv"], file
        assert list(data[0]) == t["columns"] and len(data) == t["rows"], file
        assert data == json.loads((ROOT / t["json"]).read_text()), file
    return {t["csv"] for t in tables}


pairs = catalog("data/repository")
if (ROOT / "data/processed/private/catalog.json").exists():
    pairs.update(catalog("data/processed/private"))
for directory in ("data/repository", "data/processed", "results"):
    for file in (ROOT / directory).rglob("*.csv"):
        assert str(file.relative_to(ROOT)) in pairs, file

for row in read("data/repository/Article_results.csv"):
    path = ROOT / row["Repository source"]
    assert path.is_file() or "private" in path.parts, path

# Seven manuscript tables and the editable coefficient plot.
tex = (ROOT / "paper/article/main.tex").read_text()
assert tex.count(r"\begin{table}") == 7


def row(label):
    text = next(line for line in tex.splitlines() if line.startswith(label + " & "))
    return [float(s) for s in re.findall(r"-?\d+(?:\.\d+)?", text.split(" & ", 1)[1])]


def match(actual, expected):
    assert len(actual) == len(expected) and all(
        math.isclose(a, b, abs_tol=1e-8) for a, b in zip(actual, expected)
    ), (actual, expected)


def rounded(r, fields, places=3):
    return [round(r[k], places) for k in fields.split()]


flow = read("data/repository/selection.csv")
for desc, record in zip(
    [
        "All survey submissions",
        "Earliest response for each distinct email address",
        "Recorded residence in a Kathmandu Valley district",
        "Reported participation in equity investment",
        "Positive duration of investing experience",
        "Complete responses to the 14 selected items",
    ],
    flow,
    strict=True,
):
    match(
        row(desc),
        [v for v in [record["excluded"], record["remaining"]] if v is not None],
    )
bootstrap = {r["parameter"]: r for r in result("bootstrap")}
for desc, r, n in zip(
    [
        "Perceived financial literacy",
        "Financial self-efficacy",
        "Reported decision practices",
    ],
    result("scale_statistics"),
    [4, 5, 5],
    strict=True,
):
    match(
        row(desc),
        [n]
        + rounded(r, "mean sd median", 2)
        + rounded(r, "alpha")
        + rounded(bootstrap["alpha_" + r["scale"]], "lower upper"),
    )
cells = {
    (r["efficacy_endorsed"], r["practice_endorsed"]): r["Freq"]
    for r in result("paired_comparison")
}
for level, label in [(1, "Endorses"), (0, "Does not endorse")]:
    c = [cells[level, i] for i in (1, 0)]
    match(row(label), c + [sum(c)])
for label, r in zip(
    ["1. Experience", "2. Perceived literacy", "3. Self-efficacy"],
    result("nested_models")[1:],
    strict=True,
):
    match(
        row(label),
        rounded(r, "r2 adj_r2 delta")
        + rounded(r, "F_change", 2)
        + [max(0.001, round(r["p_classic"], 3)), round(r["loo_rmse"], 3)],
    )
for label, r in zip(
    [
        "Intercept",
        "One to three years",
        "More than three years",
        "Perceived literacy",
        "Self-efficacy",
    ],
    result("main_coefficients"),
    strict=True,
):
    match(
        row(label),
        rounded(r, "b" if label == "Intercept" else "b beta")
        + rounded(r, "hc3_se lower upper p")
        + ([] if label == "Intercept" else rounded(r, "vif", 2)),
    )
sensitivity = {
    r["specification"]: r for r in result("sensitivity") if r["term"] == "se"
}
plot = [line for line in tex.splitlines() if line.strip().startswith(r"\effectrow{")]
for line, key in zip(
    plot,
    [
        "main",
        "remove_search_and_comparison",
        "confidence_and_composure",
        "adjust_participation",
        "resolve_amount",
        "remove_uniform",
        "available_items",
        "remove_highest_cook",
    ],
    strict=True,
):
    r = sensitivity[key]
    match(
        [float(x) for x in re.findall(r"\{([^{}]*)\}", line)[2:6]],
        [r["n"]] + rounded(r, "lower b upper"),
    )
for label, r in zip(
    ["Perceived literacy", "Self-efficacy"], result("ordinal_logit")[:2], strict=True
):
    line = next(
        x
        for x in tex.split(r"\label{tab:monitor}")[1].splitlines()
        if x.startswith(label + " & ")
    )
    match(
        [float(x) for x in re.findall(r"-?\d+\.\d+", line)],
        rounded(r, "b se odds lower upper p"),
    )
endorse = {r["item"]: r["endorsed"] for r in result("endorsement")}
for r in result("item_statistics"):
    match(row(r["item"].upper()), rounded(r, "mean sd", 2) + [endorse[r["item"]]])
with pymupdf.open(ROOT / "paper/article/main.pdf") as pdf:
    urls = {li["uri"] for p in pdf for li in p.get_links() if li.get("uri")}
    assert len(urls) == 14 and urls == {
        r["source_url"] for r in read("data/repository/sources.csv") if r["source_url"]
    }
with ZipFile(ROOT / "exports/Kathmandu-Equity-Overleaf.zip") as z:
    assert sorted(z.namelist()) == ["README.txt", "main.tex", "references.bib"]
    for name in z.namelist():
        assert z.read(name) == (ROOT / "paper/article" / name).read_bytes()

with ZipFile(ROOT / "exports/Phase-1-Research-Design.zip") as z:
    assert z.namelist() == ["main.tex"]
    assert z.read("main.tex") == (ROOT / "docs/phase-1/research-design.tex").read_bytes()
with pymupdf.open(ROOT / "docs/phase-1/research-design.pdf") as brief:
    assert len(brief) == 3 and brief.metadata["author"] == "Kasis Jha"

# Versioned files may include aggregate statistics only. Check the actual Git index.
if (ROOT / ".git").exists():
    paths = [p for p in git("ls-files", "-z").decode().split("\0") if p]
    for path in paths:
        assert not {"private", "archive", "library", "chromadb"}.intersection(Path(path).parts), (
            path
        )
        assert not path.endswith((".sav", ".spv", ".sps", ".docx")), path
        assert "/" in path or path in (
            ".gitignore",
            ".gitattributes",
            "Makefile",
            "requirements.txt",
            "README.md",
        ), path
        if path.endswith(".zip"):
            assert path in {
                "exports/Kathmandu-Equity-Overleaf.zip",
                "exports/Phase-1-Research-Design.zip",
                "exports/Kathmandu-Equity-BBA-Overleaf.zip",
            }, path
    source = ROOT / "data/raw/private/Untitled form.csv"
    if source.exists():
        with source.open(encoding="utf-8-sig") as f:
            addresses = {
                x.strip().lower().encode()
                for r in list(csv.reader(f))[1:]
                for x in r[:2]
                if x.strip()
            }
        for path in paths:
            data = git("show", ":" + path)
            if path.endswith(".pdf"):
                with pymupdf.open(stream=data, filetype="pdf") as doc:
                    data += b"".join(p.get_text().encode() for p in doc)
            assert not any(value in data.lower() for value in addresses), path
    print(f"Checked {len(paths)} files in the Git index.")
print(
    f"Verified {len(pairs)} pairs of CSV and JSON files, all seven tables, eight plotted estimates, 14 source links and the earlier source packages."
)
