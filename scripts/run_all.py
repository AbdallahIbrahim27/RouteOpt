"""One command for everything: build, test, generate, benchmark, analyse, plot.

    .venv\\Scripts\\python scripts\\run_all.py --profile smoke   (quick check, writes to data/smoke)
    .venv\\Scripts\\python scripts\\run_all.py --profile full    (regenerates all submitted data and plots)
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def find_tools():
    """Put CMake and GCC on PATH for this process if winget installed them but the shell is old."""
    if shutil.which("cmake") and shutil.which("g++"):
        return
    pattern = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\BrechtSanders*\mingw64\bin")
    for folder in glob.glob(pattern):
        os.environ["PATH"] = folder + os.pathsep + os.environ["PATH"]
    if not (shutil.which("cmake") and shutil.which("g++")):
        sys.exit("CMake and g++ were not found. See README.md, section Setup.")


def run(title, *cmd):
    print(f"\n== {title}", flush=True)
    start = time.time()
    if subprocess.run([str(c) for c in cmd], cwd=ROOT).returncode:
        sys.exit(f"FAILED: {title}")
    print(f"   done in {time.time() - start:.1f} s", flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--profile", default="smoke", choices=["smoke", "full"])
    profile = p.parse_args().profile
    find_tools()
    py = sys.executable
    generator = ["-G", "Ninja"] if shutil.which("ninja") and not (ROOT / "build/CMakeCache.txt").exists() else []
    run("Configure", "cmake", "-S", ".", "-B", "build", "-DCMAKE_BUILD_TYPE=Release", *generator)
    run("Build", "cmake", "--build", "build")
    run("C++ tests", "ctest", "--test-dir", "build", "-j", "4", "--output-on-failure")
    run("Python tests", py, "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py")
    run("Generate instances", py, "generators/generate_instances.py", "--profile", profile)
    run("Benchmark", py, "benchmarks/run_benchmarks.py", "--profile", profile)
    run("Analyse and plot", py, "benchmarks/analyze_results.py", "--profile", profile)
    print(f"\nAll steps finished for profile '{profile}'.")


if __name__ == "__main__":
    main()
