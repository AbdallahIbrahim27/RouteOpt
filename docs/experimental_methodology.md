# Experimental methodology

Configuration: `benchmarks/benchmark_config.json`. Environment of the submitted run: `data/raw/environment.json`.

## Instances
| Family | Construction | Checked property |
|---|---|---|
| uniform | points uniform in [0,100]², Euclidean | metric |
| clustered | 4 centres in [10,90]², Gaussian σ = 2.5, Euclidean | metric |
| grid | random nodes of a square lattice (spacing 10, at least 1.5n nodes), Euclidean | metric |
| nonmetric | symmetric weights uniform in [1,100] | at least one triangle violation |
| adversarial | star construction of `correctness_proofs.md`, section 4 | star MST, expensive preorder, violation |

Each instance has its own seed string `master:family:n:index`. For the adversarial family M is not part of the
seed, so only M changes between related instances. The manifest stores a SHA-256 hash of every file, and
regeneration stops if a hash differs.

## Blocks
| Block | Purpose | Instances × repeats |
|---|---|---|
| scaling | runtime, memory, quality against n; H1 | 5 × 5 per family and n |
| quality | H2, H3 at n = 10, 12, 14, 16 | 20 × 1 per family and n |
| adversarial | H4 | 5 × 5 per n and M |
| limits | shows a timeout (brute force n = 13, 2 s) and unsupported sizes | 5 × 1 |

The first five quality instances of each family and size are the scaling instances. The quality block uses one run because costs are deterministic; the scaling block confirms that repeated runs
return identical tours. Its timings are not used. The limits block is not used for any timing statement.

## Measurement
- Every measurement is a new process. All jobs of all blocks are shuffled together with a fixed seed and run
  one at a time, so slow drift (temperature, background load) is spread over all configurations.
- One untimed warm-up call precedes the measurement.
- **Timed region:** solver calls only. Fast solvers are repeated for at least 2 ms and the mean per call is
  stored, because the clock resolution would otherwise dominate. `iterations` records the count.
- **Memory:** Windows `PeakWorkingSetSize`, a maximum kept by the operating system, so nothing is missed between
  samples. It covers the whole process, including the runtime, matrix and parsing buffers. The peak before the
  solver starts is stored too. Small solver arrays disappear below that level, so the calculated array size is
  reported next to it.
- **Statistics:** repeats are reduced to a median per instance; instances are summarized by median and
  interquartile range. Intervals for hypotheses are 95% percentile bootstrap intervals (4000 resamples of
  whole instances).

## Checks on every run
C++ checks that the tour is a permutation starting at the depot and recomputes its cost. Python reads the
instance file again and repeats both checks. The analysis stops if Held–Karp differs from brute force, if the
MST weight exceeds the optimum on a metric instance, or if a metric double-tree tour costs more than twice the
MST weight.

## Quality measures
Ratio = cost/OPT and gap = 100(cost-OPT)/OPT, only where Held–Karp gives OPT. For larger n the tables show
cost/w(MST), labelled as a ratio to a lower bound. Since w(MST) ≤ OPT, it overstates the true ratio.

## Failures
Timeouts, unsupported sizes, crashes and failed checks are written as rows with a status. The results file gets
its final name only when all jobs have a row.
