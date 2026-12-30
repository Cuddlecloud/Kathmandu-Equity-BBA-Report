"""Prepare the questionnaire appendix and typeset the current project report."""

import argparse
import csv
import os
from pathlib import Path
import re
import shutil
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper"
BUILD = ROOT / "build/report"
EXPORTS = ROOT / "exports"


def escape_tex(text):
    return re.sub(r"([%&#_$])", r"\\\1", text)


def appendix():
    with (ROOT / "data/repository/audit_items.csv").open(encoding="utf8") as source:
        rows = list(csv.DictReader(source))
    with (ROOT / "results/bba_descriptive.csv").open(encoding="utf8") as data:
        stats = {row["code"]: row for row in csv.DictReader(data)}
    tables = []
    for start, stop in [(18, 32), (32, 42), (42, 52)]:
        if tables:
            tables.append(
                r"\clearpage"
                + "\n"
                + r"\begin{center}\textbf{APPENDIX A (continued)}\end{center}"
            )
        tables.extend(
            [
                r"{\compact",
                r"\begin{tabularx}{\linewidth}{@{}L{12mm}Yrrr@{}}",
                r"\toprule \textbf{Code} & \textbf{Statement} & \textbf{Valid} & \textbf{Mean} & \textbf{SD}\\ \midrule",
            ]
        )
        previous = None
        for row in rows:
            if not start <= int(row["column"]) < stop:
                continue
            if row["block"] != previous:
                previous = row["block"]
                tables.append(
                    r"\addlinespace[4pt]\multicolumn{5}{@{}l}{\textit{"
                    + previous
                    + r"}}\\[2pt]"
                )
            marker = "" if row["score"] else r"\(^{\dagger}\)"
            tables.append(
                row["item"]
                + marker
                + " & "
                + escape_tex(row["wording"])
                + " & "
                + row["valid"]
                + f" & {float(stats[row['item']]['mean']):.2f} & {float(stats[row['item']]['sd']):.2f}"
                + r"\\[2pt]"
            )
        tables.append(r"\bottomrule\end{tabularx}\par}")
        if start > 18:
            tables.append(
                r"\note{\(^{\dagger}\) Statement retained for individual description. Responses are drawn from the December 2026 survey.}"
            )
    return "\n".join(tables) + "\n"


def compile_project(directory):
    flags = ["--only-cached"] if os.environ.get("TEX_OFFLINE") == "1" else []
    subprocess.run(
        [
            "tectonic",
            "-X",
            "compile",
            *flags,
            "--untrusted",
            "--keep-logs",
            "--keep-intermediates",
            "main.tex",
        ],
        cwd=directory,
        check=True,
    )
    log = (directory / "main.log").read_text()
    if re.search(r"Overfull|Missing character|There were undefined|LaTeX Error", log):
        raise RuntimeError(f"Read the typesetting warnings in {directory}/main.log")


def build():
    BUILD.mkdir(exist_ok=True, parents=True)
    EXPORTS.mkdir(exist_ok=True)
    (PAPER / "items.tex").write_text(appendix(), encoding="utf8")
    projects = [
        (
            "Kathmandu-Equity-BBA-Overleaf.zip",
            {"main.tex": PAPER / "main.tex", "items.tex": PAPER / "items.tex"},
            PAPER / "main.pdf",
        ),
        (
            "Phase-1-Research-Design.zip",
            {"main.tex": ROOT / "docs/phase-1/research-design.tex"},
            ROOT / "docs/phase-1/research-design.pdf",
        ),
    ]
    for name, entries, target in projects:
        directory = BUILD / target.stem
        directory.mkdir(exist_ok=True)
        with ZipFile(BUILD / name, "w", compression=ZIP_DEFLATED) as project:
            for key, source in entries.items():
                project.write(source, key)
        with ZipFile(BUILD / name) as project:
            project.extractall(directory)
        compile_project(directory)
        with pymupdf.open(directory / "main.pdf") as doc:
            assert doc.metadata["author"] == "Kasis Jha"
            print(target.name, len(doc), "pages")
        shutil.copy2(directory / "main.pdf", target)
        shutil.copy2(BUILD / name, EXPORTS / name)


def campus():
    """Typeset optional blank forms from the public package, outside version control."""
    destination = EXPORTS / "private"
    destination.mkdir(exist_ok=True, parents=True, mode=0o700)
    directory = BUILD / "campus"
    directory.mkdir(exist_ok=True, parents=True, mode=0o700)
    with ZipFile(EXPORTS / "Kathmandu-Equity-BBA-Overleaf.zip") as project:
        for name in ("main.tex", "items.tex"):
            data = project.read(name)
            assert data == (PAPER / name).read_bytes()
            if name == "main.tex":
                assert data.count(rb"\campusformsfalse") == 1
                data = data.replace(rb"\campusformsfalse", rb"\campusformstrue")
            (directory / name).write_bytes(data)
    compile_project(directory)
    with pymupdf.open(directory / "main.pdf") as doc, pymupdf.open(PAPER / "main.pdf") as public:
        assert len(doc) == len(public) + 2
        assert doc[0].get_pixmap().samples == public[0].get_pixmap().samples
        assert "DECLARATION" in doc[1].get_text()
        assert "RECOMMENDATION" in doc[2].get_text()
        start = next(page - 1 for _, title, page in public.get_toc() if title.startswith("CHAPTER I "))
        for i in range(start, len(public)):
            assert doc[i + 2].get_text() == public[i].get_text()
    target = destination / "Kasis-Jha-BBA-Campus.pdf"
    shutil.copyfile(directory / "main.pdf", target)
    print(f"Verified unsigned campus copy at {target.relative_to(ROOT)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--campus", action="store_true", help="Typeset blank campus forms")
    if parser.parse_args().campus:
        campus()
    else:
        build()
