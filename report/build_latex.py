"""Prepare the LaTeX report for Overleaf: tables from docs/experimental_results.md, figures from plots/.

Writes report/latex/tables, report/latex/figures and dist/CS612_<ID>_Report_LaTeX.zip.
The text in report/latex/main.tex is edited by hand. Usage: python report/build_latex.py [StudentID]
"""
import re
import shutil
import sys
import zipfile
from pathlib import Path

from build_report import ROOT, evidence

OUT = ROOT / "report/latex"
# file name: (evidence section, index of the table in that section, column specification)
TABLES = {
    "runtime": ("Runtime (µs per call)", 0, "rllll"),
    "quality": ("Quality with known optimum (quality block)", 0, "llrllrr"),
    "cheaper": ("Quality with known optimum (quality block)", 1, "lrrr"),
    "exploratory": ("Exploratory description (post hoc, no hypothesis tested)", 0,
                    "l l *{4}{>{\\raggedleft\\arraybackslash}p{2.3cm}}"),
    "adversarial": ("Non-metric inputs", 1, "rlrrrrr"),
    "hypotheses": ("Registered hypotheses", 0, "l l L{0.70\\textwidth}"),
    "status": ("Run status", 0, "llllr"),
    "growth": ("Growth compared with theory", 0, "llrl"),
    "memory": ("Memory", 0, "l r *{4}{>{\\raggedleft\\arraybackslash}p{2.5cm}}"),
    "lower_bound": ("Quality with unknown optimum: ratio to the MST lower bound", 0, "rlll"),
    "nonmetric": ("Non-metric inputs", 0, "rll"),
}
SYMBOLS = {"n² 2ⁿ": "$n^2 2^n$", "n²": "$n^2$", "n!": "$n!$", "<=": "$\\le$", "→": "$\\to$",
           "×": "$\\times$", "–": "--", "µ": "\\textmu "}


def tex(cell):
    cell = re.sub(r"([%&#_$])", r"\\\1", cell.strip())
    for symbol, code in SYMBOLS.items():
        cell = cell.replace(symbol, code)
    cell = re.sub(r"\b([nM]) ?= ?(\d+)", r"$\1=\2$", cell)
    if not cell.isascii():
        sys.exit(f"no LaTeX translation for {cell!r}")
    return "{" + cell + "}" if cell.startswith("[") else cell


def main():
    (OUT / "tables").mkdir(parents=True, exist_ok=True)
    (OUT / "figures").mkdir(exist_ok=True)
    for name, (section, index, columns) in TABLES.items():
        block = re.findall(r"(?:^\|.*\n?)+", evidence(section), re.M)[index]
        rows = [" & ".join(map(tex, line.strip().strip("|").split("|"))) + r" \\"
                for i, line in enumerate(block.strip().splitlines()) if i != 1]
        (OUT / f"tables/{name}.tex").write_text("\n".join(
            [f"\\begin{{tabular}}{{@{{}}{columns}@{{}}}}", r"\toprule", rows[0], r"\midrule", *rows[1:],
             r"\bottomrule", r"\end{tabular}"]) + "\n", encoding="ascii", newline="\n")
    main_tex = (OUT / "main.tex").read_text(encoding="ascii")
    figures = re.findall(r"\\includegraphics\[.*?\]\{(.+?)\}", main_tex)
    for figure in figures:
        shutil.copyfile(ROOT / "plots" / figure, OUT / "figures" / figure)
    student = sys.argv[1] if len(sys.argv) > 1 else "StudentID"
    target = ROOT / f"dist/CS612_{student}_Report_LaTeX.zip"
    target.parent.mkdir(exist_ok=True)
    files = [OUT / "main.tex", *(OUT / f"tables/{t}.tex" for t in TABLES), *(OUT / "figures" / f for f in figures)]
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, f.relative_to(OUT).as_posix())
    print(f"{target.name}: {len(files)} files")


if __name__ == "__main__":
    main()
