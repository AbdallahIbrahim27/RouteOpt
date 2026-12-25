# Rubric compliance

Self-audit against the specification. "Verified" means that the evidence was produced by running or inspecting it.
It does not predict a mark.

## Project, 15 marks

| Criterion | Marks | Addressed by | Evidence | Status | Remaining gap |
|---|---:|---|---|---|---|
| Problem formulation and assumptions | 1.50 | Report 2; `src/tsp_utils.cpp` | 10 validation tests; metric status checked for all 545 instances | Verified | – |
| Algorithm choice and design | 2.25 | Report 4; `docs/algorithm_explanations.md`; `src/` | Four solvers, pseudocode, tie rules, reasons for each design | Verified | Be able to defend the choices |
| Correctness and theoretical analysis | 3.00 | Report 5 and 6; `docs/correctness_proofs.md`; `docs/complexity_analysis.md` | Proofs for all four; the theorem's inequalities held on all metric runs; closed form of the adversarial star tested for n = 6 to 12 | Proofs written, consequences tested | **Read and check every proof yourself** |
| Implementation quality | 1.50 | `src/`, `tests/`, `CMakeLists.txt` | 30 C++ tests (3,843 checks) and 8 Python tests pass; no compiler warnings with -Wall -Wextra -Wpedantic | Verified on Windows only | Not tested on Linux or macOS |
| Experimental methodology | 2.25 | Report 7; `docs/experimental_methodology.md`; `benchmarks/` | Hypotheses committed first; 5 × 5 design, warm-up, random order, environment record, 6,310 traceable rows | Verified | Other programs were running (22% CPU load at the start) |
| Results and interpretation | 3.00 | Report 8 to 11; `plots/` | Tables inserted from generated evidence; H3 reported as weak; anomalies named | Data verified | **The interpretation is an AI draft; the specification requires your own reasoning** |
| Reproducibility and report quality | 1.50 | `scripts/run_all.py`; README; report PDF | Full command completed; 545 instances regenerated with identical hashes; 11 pages before the appendix | Verified | Name, ID, email and AI statement are placeholders |

## Specification requirements

| Requirement | Where | Status |
|---|---|---|
| Four algorithms, own implementation, containers declared | `src/`, report 1 | done |
| Separate non-metric family | `nonmetric` and `adversarial`, violations verified | done |
| Matrix cost counted separately | report 6, memory table | done |
| Hypotheses first, with test and refutation condition | `docs/research_hypotheses.md`, first Git commit | done |
| Timeouts and memory limits reported | `limits` block, status column | done |
| Known optimum: ratio and gap; unknown: labelled lower bound | report 8.3 | done |
| Median, spread, labelled plots with units | `plots/` | done |
| Brute-force oracle | 150 instances, largest difference 0 | done |
| Machine-readable interface | README, JSON output and exit codes | done |
| One command regenerates all data and plots | `scripts/run_all.py --profile full` | done |
| Optional extension | not attempted; not required | – |
| Video | plan in `docs/video_script.md` | **open, student** |
| Submission form, links, Classroom | `docs/submission_checklist.md` | **open, student** |
| Staff approval of the proposed format | – | **open, unconfirmed** |

## Individual defense, 5 marks (1 each)

These depend only on you. AI help is not allowed during the viva.

- [ ] **Problem and assumptions:** define metric, and say which algorithm needs it
- [ ] **Correctness and complexity:** prove the recurrence and the factor 2; derive all four bounds
- [ ] **Implementation:** explain each solver file, including the bitmask and parent reconstruction
- [ ] **Interpreting results:** explain each plot, the lower-bound ratio and the weak support for H3
- [ ] **Decisions and a changed assumption:** non-metric, asymmetric, other depot (table in `viva_prep_ar.md`)
