"""Build the report PDF and the code ZIP with the required names.

    .venv\\Scripts\\python scripts\\package.py --student-id 12345
The ZIP contains exactly the committed files, so commit first.
"""
import argparse
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


p = argparse.ArgumentParser()
p.add_argument("--student-id", default="StudentID")
sid = p.parse_args().student_id
if not re.fullmatch(r"[A-Za-z0-9_-]+", sid):
    sys.exit("the student ID may contain only letters, digits, '-' and '_'")
if git("status", "--porcelain"):
    sys.exit("there are uncommitted changes; commit them first so that the ZIP matches a commit")
out = ROOT / "dist"
out.mkdir(exist_ok=True)
subprocess.run([sys.executable, "report/build_report.py", sid], cwd=ROOT, check=True)
pdf = ROOT / f"report/CS612_{sid}_Report.pdf"
shutil.copy2(pdf, out / pdf.name)
archive = out / f"CS612_{sid}_Code.zip"
git("archive", "--format=zip", f"--prefix=CS612_{sid}_Code/", "-o", str(archive), "HEAD")
with zipfile.ZipFile(archive) as z:
    print(f"{archive.name}: {len(z.namelist())} entries, {archive.stat().st_size / 2**20:.1f} MiB")
print(f"commit: {git('rev-parse', 'HEAD')}\noutput: {out}")
text = (ROOT / "report/report.md").read_text(encoding="utf-8")
for mark in re.findall(r"\[(?:FULL NAME|STUDENT ID|UNIVERSITY EMAIL|STUDENT TO COMPLETE)", text):
    print("still a placeholder in report.md:", mark + "...")
