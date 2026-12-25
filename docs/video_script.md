# Video plan (12 minutes)

You record this yourself: your real face, voice and screen, one continuous take at normal speed. The points below
are cues. Say them in your own words; the specification asks you not to just read code.

**Before recording:** 1080p, webcam at bottom right (about 25% of the width), editor font 16 or larger, line
numbers on, notifications off. Open the four files in `src/`, `docs/experimental_results.md`, the plots and one
PowerShell window in the project folder. Build first. Practise the 7-minute code part with a timer.

## 0:00–1:00 Introduction
Show the title page of the report.
- Name, student ID, the maintenance team and depot.
- Input: symmetric matrix, zero diagonal, distinct cities. Output: closed tour of minimum cost.
- Metric means the direct way is never longer. Only one of the four algorithms needs it.

## 1:00–8:00 The four algorithms

**1:00–2:15 `src/brute_force.cpp`**
| Lines | Explain |
|---|---|
| 11–14 | state: path, used flags, best tour |
| 19–27 | complete tour: add the return edge, keep if strictly better, check the time limit |
| 28–34 | try every unused city, recurse, undo (backtracking); no pruning, because it is the oracle |
| 41–49 | size limit, n = 1, start from the depot |

**2:15–4:45 `src/held_karp.cpp`** (the longest part)
| Lines | Explain |
|---|---|
| 21–27 | bit u is city u+1; table size (n-1)·2ⁿ⁻¹; `dp` and `parent` |
| 29–30 | base case |
| 32–36 | masks in increasing order, `prev` removes u, skip invalid states |
| 37–45 | the recurrence: best city v before u, store the predecessor |
| 49–54 | close the tour |
| 56–63 | walk back through the parents |

**4:45–6:45 `src/mst_double_tree.cpp`**
| Lines | Explain |
|---|---|
| 9–12 | `key`, `parent`, `in_tree` |
| 13–23 | Prim: take the closest city, update the keys |
| 29–34 | children lists and MST weight |
| 36–45 | DFS preorder with a stack; this equals the shortcut Euler walk |
| 49 | cost of the closed tour |

**6:45–8:00 `src/nearest_neighbor.cpp`**
| Lines | Explain |
|---|---|
| 6–11 | visited, order, cost, current |
| 12–21 | nearest unvisited city, smallest index on ties, choice is final |
| 22 | forced return edge, often the expensive one |

## 8:00–10:00 Run it
```powershell
build\routeopt --algorithm all --input data\instances\example4.txt
build\routeopt --algorithm mst-double-tree --input data\instances\adversarial_n10_M50.txt
build\routeopt --algorithm brute-force --input data\instances\full\uniform_n013_i00.txt --timeout-ms 1000 --json
build\routeopt_tests
```
- Small case: all four find cost 8. The exact tours are the same cycle in opposite directions.
- Stress case: the program says the guarantee does not apply.
- Edge case: a timeout is reported, not hidden.
- Tests: 30 pass, including the comparison of Held–Karp with brute force.
- Open `benchmarks/run_benchmarks.py`, function `run_job`: new process per run, only the solver is timed, tour and
  cost checked again in Python. `build_jobs` shuffles the order with a fixed seed.

A full benchmark takes about 7 minutes, so show the finished `data/raw/results.csv`, not a live run.

## 10:00–12:00 Theory, results, changed assumption
- **Correctness:** MST ≤ OPT; the walk costs 2·MST; shortcuts do not increase the cost because of the triangle inequality.
- **Complexity:** n!, n²2ⁿ, n², n². Held–Karp also needs n2ⁿ memory.
- `plots/runtime_vs_n.png`: 603 times faster than brute force at n = 11.
- `plots/ratio_by_family.png`: medians 1.09 to 1.22, far below 2. Nearest neighbor is usually better, without a guarantee.
- **Be honest about H3:** 6.1 points, but the interval [2.8, 10.5] includes values below the threshold of 5.
- **Changed assumption**, `plots/metric_vs_nonmetric.png`: without the triangle inequality the ratio grows with M, up to 52.
- **Limitations:** synthetic inputs, one laptop, optimum known only up to n = 18.

## After recording
Check that the length is 10–15 minutes, code is readable and voice is clear. Save as `CS612_StudentID_Video.mp4`
(H.264), upload it as private, give reviewers access, and note the timestamps for the form.
