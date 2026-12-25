# RouteOpt

Exact, approximation and heuristic algorithms for the symmetric Travelling Salesman Problem (CS612 Advanced
Algorithms, Cairo University). Four solvers written from scratch in C++17, with tests, instance generators and a
reproducible benchmark.

| Algorithm | Time | Extra space | Guarantee |
|---|---|---|---|
| Brute force | Θ(n!) | Θ(n) | optimal |
| Held–Karp | Θ(n² 2ⁿ) | Θ(n 2ⁿ) | optimal |
| MST double-tree | Θ(n²) | Θ(n) | cost ≤ 2·OPT on symmetric metric inputs |
| Nearest neighbor | Θ(n²) | Θ(n) | none |

## Setup (Windows, PowerShell)

Needs CMake ≥ 3.16, a C++17 compiler and Python 3.12.

```powershell
winget install --id BrechtSanders.WinLibs.POSIX.UCRT --exact --scope user   # GCC, CMake, Ninja
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

On Linux or macOS use `python3 -m venv .venv` and `.venv/bin/python`. Only Windows was tested.

## Reproduce everything

```powershell
.venv\Scripts\python scripts\run_all.py --profile full    # all submitted data, tables and plots
.venv\Scripts\python scripts\run_all.py --profile smoke   # quick check, writes only to data/smoke
```

Steps: build, C++ tests, Python tests, generate instances, benchmark, analyse, plot. The run stops at the first
failing step. A full run overwrites `data/raw`, `data/processed`, `plots` and `docs/experimental_results.md`.
Instances, tours and costs are identical every time. Runtimes vary with machine, temperature and load; compare
medians and trends, not single values. Close other programs and stay on AC power.

`.venv\Scripts\python report\build_report.py` rebuilds the PDF report (uses Microsoft Edge for printing).

## Build and test by hand

```powershell
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build
ctest --test-dir build -j 4 --output-on-failure          # or build\routeopt_tests.exe for every test name
.venv\Scripts\python -m unittest discover -s tests -v
```

## Command line

```powershell
build\routeopt --algorithm held-karp --input data\instances\example4.txt --json
build\routeopt --algorithm all --input data\instances\example4.txt
build\routeopt --algorithm mst-double-tree --input data\instances\adversarial_n10_M50.txt
build\routeopt --validate --input data\instances\example4.txt
```

Algorithms: `brute-force`, `held-karp`, `mst-double-tree`, `nearest-neighbor`, `all`.
Options: `--timeout-ms X` (default 60000 per algorithm), `--max-n N`, `--warmup K`, `--min-batch-ms X`.
Default size limits: brute force n ≤ 13, Held–Karp n ≤ 20 (at most 24 with `--max-n`), input n ≤ 5000.

**Input.** Text. Lines starting with `#` and blank lines are ignored. First the number of cities n, then n rows
of n numbers. The matrix must be finite, nonnegative, symmetric, zero on the diagonal and positive elsewhere.
City 0 is the depot. Invalid input is rejected, never repaired. Non-metric input is accepted and flagged.

**JSON output.** One object, or an array for `all`:

| Field | Meaning |
|---|---|
| `algorithm`, `n` | solver and number of cities |
| `status` | `ok`, `invalid_input`, `unsupported`, `timeout`, `internal_error` |
| `tour` | closed tour, starts and ends with 0 |
| `cost`, `cost_recomputed`, `tour_valid` | solver's cost, cost recomputed from the matrix, permutation check |
| `runtime_ms`, `iterations` | mean time per solver call and number of timed calls |
| `aux_bytes` | calculated size of the solver's main arrays |
| `peak_rss_before_kb`, `peak_rss_kb` | peak memory of the process before and after solving (KiB) |
| `mst_weight` | MST weight, a lower bound on OPT (double-tree only) |
| `is_metric`, `worst_triangle_violation` | result of the triangle test |
| `guarantee_applies`, `guarantee` | `optimal`, `cost <= 2*OPT` or null |
| `error` | reason if the status is not `ok` |

Fields without a value are `null`. Exit codes: 0 ok, 1 internal error, 2 usage, 3 invalid input, 4 unsupported,
5 timeout. With `all`, limits appear only in the record of the affected algorithm.

## Layout

| Path | Content |
|---|---|
| `include/`, `src/` | solvers, validation, command line |
| `tests/` | C++ tests with a small framework, Python tests for generators and command line |
| `generators/` | seeded instance generators |
| `benchmarks/` | configuration, runner, analysis |
| `data/instances/full/` | instances and `manifest.json` (seeds, SHA-256) |
| `data/raw/` | `results.csv` (one row per run) and `environment.json` |
| `data/processed/`, `plots/` | summaries and figures made from the raw data |
| `docs/`, `report/` | proofs, analysis, hypotheses, method, results; report source and PDF |

Instance files with n ≥ 200 are not stored because of their size. The generator recreates them and checks them
against the hashes in the manifest.
