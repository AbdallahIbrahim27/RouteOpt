"""Build the PDF report from report.md with Microsoft Edge (headless printing).

A line {{evidence:Heading}} is replaced by that section of docs/experimental_results.md, so the
tables in the report always come from the raw data. Usage: python report/build_report.py [StudentID]
"""
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import markdown
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
CSS = """
@page { size: A4; margin: 18mm 18mm 18mm 18mm; @bottom-center { content: counter(page); font: 9pt Cambria; } }
body { font: 10.5pt/1.38 Cambria, Georgia, serif; color: #191919; }
h1 { font-size: 18pt; line-height: 1.2; margin: 0 0 4pt; } h2 { font-size: 13.5pt; margin: 14pt 0 4pt; }
h3 { font-size: 11pt; margin: 9pt 0 3pt; } h2, h3 { break-after: avoid; } p { margin: 4pt 0 6pt; }
ul, ol { margin: 3pt 0 6pt; padding-left: 18pt; }
table { border-collapse: collapse; margin: 6pt auto 9pt; font-size: 8.6pt; line-height: 1.25; break-inside: avoid; }
th { border-bottom: 1.2px solid #333; border-top: 1.2px solid #333; text-align: left; } td, th { padding: 2pt 7pt; }
tr:last-child td { border-bottom: 1.2px solid #333; }
pre { font: 8.6pt/1.3 Consolas, monospace; background: #f5f5f5; padding: 5pt 8pt; break-inside: avoid; }
code { font: 9pt Consolas, monospace; } pre code { font: inherit; }
img { display: block; max-width: 100%; margin: 6pt auto 2pt; } .small img { max-width: 74%; }
.cap { font-size: 9pt; text-align: center; margin: 0 8mm 9pt; } figure, .fig { break-inside: avoid; margin: 0; }
.appendix { break-before: page; }
"""


def evidence(name):
    text = (ROOT / "docs/experimental_results.md").read_text(encoding="utf-8")
    m = re.search(rf"^## {re.escape(name)}\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    if not m:
        sys.exit(f"no evidence section named {name!r}")
    return m.group(1).strip()


def main():
    student = sys.argv[1] if len(sys.argv) > 1 else "StudentID"
    text = (ROOT / "report/report.md").read_text(encoding="utf-8")
    text = re.sub(r"\{\{evidence:(.+?)\}\}", lambda m: evidence(m.group(1)), text)
    text = text.replace("{{adversarial}}", evidence("Non-metric inputs").split("Adversarial star")[1].split("\n", 1)[1])
    body = markdown.markdown(text, extensions=["tables", "fenced_code", "md_in_html", "attr_list", "sane_lists"])
    page = ROOT / "report/report.html"
    page.write_text(f"<!doctype html><html lang='en'><meta charset='utf-8'><title>RouteOpt report</title>"
                    f"<style>{CSS}</style><body>{body}</body></html>", encoding="utf-8")
    pdf = ROOT / f"report/CS612_{student}_Report.pdf"
    edge = next((p for p in (Path(os.environ.get(v, "")) / "Microsoft/Edge/Application/msedge.exe"
                             for v in ("ProgramFiles(x86)", "ProgramFiles")) if p.exists()), None)
    if edge is None:
        sys.exit("Microsoft Edge not found; open report/report.html in any browser and print it to PDF")
    pdf.unlink(missing_ok=True)  # generated file
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        subprocess.run([str(edge), "--headless=new", "--disable-gpu", f"--user-data-dir={profile}",
                        "--no-pdf-header-footer", f"--print-to-pdf={pdf}", page.as_uri()],
                       check=True, capture_output=True, timeout=90)
        # Edge may return before the file is complete: wait for the PDF end marker.
        for _ in range(60):
            if pdf.exists() and b"%%EOF" in pdf.read_bytes()[-1024:]:
                break
            time.sleep(0.5)
        else:
            sys.exit("Edge did not produce a PDF")
    doc = pymupdf.open(pdf)
    first_appendix = next((i for i, p in enumerate(doc) if re.search(r"^Appendix A", p.get_text(), re.M)), len(doc))
    print(f"{pdf.name}: {len(doc)} pages, {first_appendix} before the appendices (limit 15)")
    if first_appendix > 15:
        sys.exit("report is too long")


if __name__ == "__main__":
    main()
