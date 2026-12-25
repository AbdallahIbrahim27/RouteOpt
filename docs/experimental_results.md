# Experimental evidence (generated file, do not edit)

Profile `full`, 6310 runs, started 2026-12-26T00:55:41+02:00, 312.8 s.

Produced by `benchmarks/analyze_results.py` from the raw CSV. Values are medians of instance values [first quartile, third quartile].

## Run status

| Algorithm | n | Status | Reason | Runs |
|---|---|---|---|---|
| Brute force | all other | ok | – | 750 |
| Brute force | 13 | timeout | time limit exceeded | 5 |
| Brute force | 14 | unsupported | brute force supports n <= 13 | 5 |
| Held–Karp | all other | ok | – | 1515 |
| Held–Karp | 21 | unsupported | Held-Karp supports n <= 20 | 5 |
| MST double-tree | all other | ok | – | 2015 |
| Nearest neighbor | all other | ok | – | 2015 |

## Validation

| Check | Value |
|---|---|
| runs | 6310 |
| runs_ok | 6295 |
| all_tours_valid | True |
| oracle_instances | 150 |
| oracle_max_relative_difference | 0.0 |
| metric_instances_with_optimum | 315 |
| max_ratio_metric_mst | 1.448106028751446 |
| max_cost_over_mst_weight_metric | 1.9617591372930634 |
| mst_lower_bound_violations | 0 |

Timing noise, (max - min) / median of the repeats, median over instances: Brute force 46%, Held–Karp 33%, MST double-tree 69%, Nearest neighbor 52%.

## Runtime (µs per call)

| n | Brute force | Held–Karp | MST double-tree | Nearest neighbor |
|---|---|---|---|---|
| 5 | 0.763 [0.718, 0.847] | 0.681 [0.59, 0.754] | 1.38 [1.31, 1.46] | 0.326 [0.308, 0.344] |
| 7 | 17 [15.7, 17.4] | 2.26 [2.2, 2.42] | 1.17 [1.07, 1.26] | 0.361 [0.339, 0.371] |
| 9 | 1,448 [1,390, 1,505] | 36.1 [33.8, 38.9] | 1.48 [1.36, 1.59] | 0.365 [0.352, 0.397] |
| 10 | 12,795 [12,184, 13,553] | 102 [96.6, 107] | 1.63 [1.59, 1.76] | 0.397 [0.369, 0.425] |
| 11 | 136,141 [132,938, 143,999] | 226 [216, 238] | 1.79 [1.69, 1.95] | 0.417 [0.396, 0.443] |
| 12 | – | 534 [500, 562] | 1.94 [1.87, 2.21] | 0.425 [0.398, 0.462] |
| 14 | – | 2,604 [2,424, 2,784] | 2.24 [2.04, 2.45] | 0.497 [0.463, 0.528] |
| 16 | – | 13,376 [12,942, 13,593] | 2.64 [2.48, 2.95] | 0.555 [0.525, 0.603] |
| 18 | – | 62,992 [62,327, 64,671] | 2.98 [2.86, 3.07] | 0.621 [0.574, 0.648] |
| 20 | – | – | 3.41 [3.1, 3.62] | 0.66 [0.628, 0.73] |
| 50 | – | – | 14.1 [12.5, 14.6] | 2.95 [2.81, 3.13] |
| 100 | – | – | 52.6 [50.4, 58.1] | 11.2 [10.7, 12.1] |
| 200 | – | – | 210 [199, 241] | 61.4 [56.2, 68.5] |
| 500 | – | – | 1,192 [1,139, 1,280] | 359 [330, 403] |

## Growth compared with theory

| Algorithm | Step in n | Measured growth | Growth of the bound |
|---|---|---|---|
| Brute force | 9 → 10 | 8.84× | 10× (n!) |
| Brute force | 10 → 11 | 10.6× | 11× (n!) |
| Held–Karp | 9 → 10 | 2.82× | 2.47× (n² 2ⁿ) |
| Held–Karp | 10 → 11 | 2.22× | 2.42× (n² 2ⁿ) |
| Held–Karp | 11 → 12 | 2.36× | 2.38× (n² 2ⁿ) |
| Held–Karp | 12 → 14 | 4.88× | 5.44× (n² 2ⁿ) |
| Held–Karp | 14 → 16 | 5.14× | 5.22× (n² 2ⁿ) |
| Held–Karp | 16 → 18 | 4.71× | 5.06× (n² 2ⁿ) |
| MST double-tree | 9 → 10 | 1.11× | 1.23× (n²) |
| MST double-tree | 10 → 11 | 1.1× | 1.21× (n²) |
| MST double-tree | 11 → 12 | 1.08× | 1.19× (n²) |
| MST double-tree | 12 → 14 | 1.15× | 1.36× (n²) |
| MST double-tree | 14 → 16 | 1.18× | 1.31× (n²) |
| MST double-tree | 16 → 18 | 1.13× | 1.27× (n²) |
| MST double-tree | 18 → 20 | 1.14× | 1.23× (n²) |
| MST double-tree | 20 → 50 | 4.13× | 6.25× (n²) |
| MST double-tree | 50 → 100 | 3.73× | 4× (n²) |
| MST double-tree | 100 → 200 | 4× | 4× (n²) |
| MST double-tree | 200 → 500 | 5.67× | 6.25× (n²) |
| Nearest neighbor | 9 → 10 | 1.09× | 1.23× (n²) |
| Nearest neighbor | 10 → 11 | 1.05× | 1.21× (n²) |
| Nearest neighbor | 11 → 12 | 1.02× | 1.19× (n²) |
| Nearest neighbor | 12 → 14 | 1.17× | 1.36× (n²) |
| Nearest neighbor | 14 → 16 | 1.12× | 1.31× (n²) |
| Nearest neighbor | 16 → 18 | 1.12× | 1.27× (n²) |
| Nearest neighbor | 18 → 20 | 1.06× | 1.23× (n²) |
| Nearest neighbor | 20 → 50 | 4.46× | 6.25× (n²) |
| Nearest neighbor | 50 → 100 | 3.8× | 4× (n²) |
| Nearest neighbor | 100 → 200 | 5.49× | 4× (n²) |
| Nearest neighbor | 200 → 500 | 5.85× | 6.25× (n²) |

## Memory

| Algorithm | n | Peak process (MiB) | Peak before solver (MiB) | Solver arrays, calculated (KiB) | Matrix (KiB) |
|---|---|---|---|---|---|
| Brute force | 5 | 4.59 | 4.59 | 0.04 | 0.20 |
| Brute force | 10 | 4.58 | 4.58 | 0.09 | 0.78 |
| Brute force | 11 | 4.58 | 4.58 | 0.10 | 0.95 |
| Held–Karp | 5 | 4.59 | 4.59 | 0.56 | 0.20 |
| Held–Karp | 10 | 4.62 | 4.58 | 40.50 | 0.78 |
| Held–Karp | 14 | 5.51 | 4.59 | 936.00 | 1.53 |
| Held–Karp | 16 | 8.81 | 4.58 | 4,320.00 | 2.00 |
| Held–Karp | 18 | 23.72 | 4.59 | 19,584.00 | 2.53 |
| MST double-tree | 5 | 4.58 | 4.58 | 0.24 | 0.20 |
| MST double-tree | 10 | 4.59 | 4.59 | 0.48 | 0.78 |
| MST double-tree | 14 | 4.59 | 4.59 | 0.67 | 1.53 |
| MST double-tree | 16 | 4.58 | 4.58 | 0.77 | 2.00 |
| MST double-tree | 500 | 6.52 | 6.52 | 23.93 | 1,953.12 |
| Nearest neighbor | 5 | 4.59 | 4.59 | 0.02 | 0.20 |
| Nearest neighbor | 10 | 4.59 | 4.59 | 0.05 | 0.78 |
| Nearest neighbor | 14 | 4.58 | 4.58 | 0.07 | 1.53 |
| Nearest neighbor | 16 | 4.59 | 4.59 | 0.08 | 2.00 |
| Nearest neighbor | 500 | 6.52 | 6.52 | 2.44 | 1,953.12 |

## Quality with known optimum (quality block)

| Family | Algorithm | N | Ratio | Gap (%) | Worst ratio | Optimal tours found |
|---|---|---|---|---|---|---|
| uniform | MST double-tree | 80 | 1.223 [1.146, 1.274] | 22.3 [14.6, 27.4] | 1.448 | 2 |
| uniform | Nearest neighbor | 80 | 1.095 [1.033, 1.176] | 9.5 [3.3, 17.6] | 1.468 | 6 |
| clustered | MST double-tree | 80 | 1.087 [1.049, 1.165] | 8.7 [4.9, 16.5] | 1.328 | 0 |
| clustered | Nearest neighbor | 80 | 1.056 [1.029, 1.084] | 5.6 [2.9, 8.4] | 1.265 | 1 |
| grid | MST double-tree | 80 | 1.220 [1.147, 1.287] | 22.0 [14.7, 28.7] | 1.437 | 3 |
| grid | Nearest neighbor | 80 | 1.118 [1.034, 1.195] | 11.8 [3.4, 19.5] | 1.452 | 13 |

Which method was cheaper on the same instance (descriptive, not a registered hypothesis):

| Family | Nearest neighbor | MST double-tree | Equal |
|---|---|---|---|
| uniform | 57 | 17 | 6 |
| clustered | 44 | 31 | 5 |
| grid | 57 | 18 | 5 |

## Exploratory description (post hoc, no hypothesis tested)

| Family | OPT / MST weight | NN median gap (%), n = 10 | NN median gap (%), n = 12 | NN median gap (%), n = 14 | NN median gap (%), n = 16 |
|---|---|---|---|---|---|
| uniform | 1.33 [1.25, 1.39] | 6.8 | 8.0 | 8.8 | 15.4 |
| clustered | 1.61 [1.50, 1.71] | 4.7 | 4.5 | 7.1 | 6.7 |
| grid | 1.25 [1.20, 1.28] | 7.1 | 10.0 | 9.9 | 13.3 |

## Quality with unknown optimum: ratio to the MST lower bound

MST ≤ OPT, so these values overstate the true ratio. They are not optimality gaps.

| n | Family | MST double-tree | Nearest neighbor |
|---|---|---|---|
| 20 | uniform | 1.491 [1.323, 1.694] | 1.449 [1.441, 1.483] |
| 20 | clustered | 1.793 [1.792, 1.818] | 1.706 [1.603, 1.795] |
| 20 | grid | 1.510 [1.466, 1.563] | 1.433 [1.382, 1.477] |
| 50 | uniform | 1.555 [1.539, 1.674] | 1.416 [1.355, 1.427] |
| 50 | clustered | 1.754 [1.706, 1.780] | 1.627 [1.591, 1.700] |
| 50 | grid | 1.513 [1.510, 1.527] | 1.404 [1.386, 1.417] |
| 100 | uniform | 1.575 [1.561, 1.613] | 1.443 [1.391, 1.485] |
| 100 | clustered | 1.724 [1.659, 1.725] | 1.620 [1.521, 1.663] |
| 100 | grid | 1.511 [1.505, 1.516] | 1.363 [1.324, 1.434] |
| 200 | uniform | 1.559 [1.546, 1.592] | 1.413 [1.407, 1.457] |
| 200 | clustered | 1.684 [1.669, 1.685] | 1.599 [1.561, 1.622] |
| 200 | grid | 1.493 [1.477, 1.521] | 1.429 [1.407, 1.500] |
| 500 | uniform | 1.568 [1.559, 1.573] | 1.409 [1.404, 1.424] |
| 500 | clustered | 1.646 [1.643, 1.661] | 1.573 [1.519, 1.578] |
| 500 | grid | 1.485 [1.482, 1.512] | 1.376 [1.354, 1.391] |

## Non-metric inputs

Random non-metric matrices: the double-tree ratio exceeded 2 on 12 of 45 instances (maximum 3.32). Ratio to the optimum:

| n | MST double-tree | Nearest neighbor |
|---|---|---|
| 5 | 1.12 [1.03, 1.25] | 1.00 [1.00, 1.03] |
| 7 | 1.21 [1.14, 1.34] | 1.32 [1.24, 1.45] |
| 9 | 1.39 [1.13, 1.60] | 1.38 [1.27, 1.48] |
| 10 | 1.33 [1.26, 1.86] | 1.26 [1.12, 1.30] |
| 11 | 1.68 [1.47, 1.79] | 1.27 [1.23, 1.33] |
| 12 | 1.34 [1.29, 1.57] | 1.35 [1.18, 1.35] |
| 14 | 1.96 [1.82, 2.35] | 1.35 [1.29, 1.48] |
| 16 | 2.26 [1.74, 2.37] | 1.37 [1.33, 1.49] |
| 18 | 2.75 [2.40, 2.95] | 1.59 [1.39, 1.72] |

Adversarial star, median ratio to the optimum:

| n | Algorithm | M = 3 | M = 5 | M = 10 | M = 30 | M = 100 |
|---|---|---|---|---|---|---|
| 8 | MST double-tree | 1.57 | 2.50 | 4.81 | 14.09 | 46.54 |
| 8 | Nearest neighbor | 1.08 | 1.24 | 1.61 | 3.16 | 8.57 |
| 10 | MST double-tree | 1.62 | 2.60 | 5.06 | 14.92 | 49.43 |
| 10 | Nearest neighbor | 1.14 | 1.38 | 1.99 | 4.43 | 12.97 |
| 12 | MST double-tree | 1.66 | 2.70 | 5.30 | 15.67 | 52.00 |
| 12 | Nearest neighbor | 1.13 | 1.34 | 1.86 | 3.96 | 11.32 |

## Registered hypotheses

| Hypothesis | Decision | Evidence [95% bootstrap interval] |
|---|---|---|
| H1 | supported | n=10: brute force 12.8 ms, Held–Karp 0.102 ms, speed-up 125.6× [116.8, 137.6]; n=11: brute force 136 ms, Held–Karp 0.226 ms, speed-up 603.2× [581.0, 645.3] |
| H2 | supported | median ratio uniform 1.223 [1.188, 1.246]; clustered 1.087 [1.063, 1.109]; grid 1.220 [1.187, 1.241] |
| H3 | supported | median gap uniform 9.5% [7.3, 13.2]; clustered 5.6% [4.2, 6.9]; grid 11.8% [6.2, 15.9]; largest difference 6.1 points [2.8, 10.5] |
| H4 | supported | median ratio at the largest M: n=8: 46.5; n=10: 49.4; n=12: 52.0 |
