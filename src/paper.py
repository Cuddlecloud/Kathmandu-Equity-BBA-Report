"""Compile and compare the Overleaf project and its self-contained XeLaTeX export."""

import os
import re
import shutil
import subprocess
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import pymupdf

root = Path(__file__).resolve().parents[1]
paper = root / "paper/article"
build = root / "build/paper"
exports = root / "exports"
build.mkdir(parents=True, exist_ok=True)
exports.mkdir(exist_ok=True)
files = ["README.txt", "main.tex", "references.bib"]
name = "Kathmandu-Equity-Article"
zipname = "Kathmandu-Equity-Overleaf.zip"


def compile_tex(file):
    flags = ["--only-cached"] if os.getenv("TEX_OFFLINE") == "1" else []
    subprocess.run(
        [
            "tectonic",
            "-X",
            "compile",
            *flags,
            "--untrusted",
            "--keep-logs",
            "--keep-intermediates",
            file.name,
        ],
        cwd=file.parent,
        check=True,
    )
    log = file.with_suffix(".log").read_text()
    if re.search(
        "Overfull|Missing character|There were undefined|Citation .*undefined|LaTeX Error",
        log,
    ):
        raise RuntimeError(
            f"Inspect {file.with_suffix('.log')} before replacing the manuscript."
        )


with ZipFile(build / zipname, "w", compression=ZIP_DEFLATED) as project:
    for file in files:
        project.write(paper / file, file)
with ZipFile(build / zipname) as project:
    assert project.testzip() is None
    project.extractall(build / "overleaf")
main = build / "overleaf/main.tex"
compile_tex(main)
bib = main.with_suffix(".bbl").read_text().strip()
tex = main.read_text().replace(
    "% Overleaf: select XeLaTeX and recompile. BibTeX processes references.bib.",
    "% Single-file article for XeLaTeX. The complete bibliography is embedded below.",
)
tex = tex.replace(
    r"\bibliographystyle{plainnat}" + "\n" + r"\bibliography{references}", bib
)
assert bib in tex and r"\bibliography{" not in tex
standalone = build / (name + ".tex")
standalone.write_text(tex)
compile_tex(standalone)
with (
    pymupdf.open(main.with_suffix(".pdf")) as doc,
    pymupdf.open(standalone.with_suffix(".pdf")) as check,
):
    assert len(doc) == len(check)
    for a, b in zip(doc, check, strict=True):
        assert (
            a.get_text() == b.get_text()
            and a.get_pixmap().samples == b.get_pixmap().samples
        )
    print(f"Both manuscripts match on all {len(doc)} pages.")
    existing = paper / "main.pdf"
    same = False
    if existing.exists():
        with pymupdf.open(existing) as prev:
            same = (
                len(doc) == len(prev)
                and all(
                    x.get_text() == y.get_text()
                    and x.get_links() == y.get_links()
                    and x.get_pixmap().samples == y.get_pixmap().samples
                    for x, y in zip(doc, prev)
                )
                and doc.metadata["author"] == prev.metadata["author"]
                and doc.metadata["title"] == prev.metadata["title"]
            )
if not same:
    shutil.copy2(main.with_suffix(".pdf"), paper / "main.pdf")
shutil.copy2(standalone, exports / standalone.name)
if (
    not (exports / zipname).exists()
    or (exports / zipname).read_bytes() != (build / zipname).read_bytes()
):
    shutil.copy2(build / zipname, exports / zipname)
