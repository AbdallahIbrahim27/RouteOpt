# Research question and hypotheses

**Status: fixed before any benchmark was run.** The Git commit that adds this file precedes
every commit that contains benchmark data. Later ideas may only be added under "Post hoc".

## Research question

How do exact, approximation and greedy algorithms for symmetric TSP trade off runtime, memory and
solution quality across instance sizes and distance structures, and how does violating the triangle
inequality affect the MST double-tree guarantee?

## Definitions used by every test

- *Instance value*: the median over the repeated runs of one algorithm on one instance.
  Tour costs are deterministic, so repeats matter only for runtime and memory.
- *Ratio* = cost / OPT. *Gap* = 100 (cost - OPT) / OPT. OPT comes from Held–Karp.
- The decision uses the point estimate (the median). A 95% bootstrap interval is reported as
  well, to show how secure the decision is.

## H1 — exact algorithm runtime

- **Statement.** Held–Karp has a lower median runtime than brute force at both n = 10 and n = 11.
- **Motivation.** Brute force visits (n-1)! complete tours. Held–Karp makes O(n² 2ⁿ) transitions.
  The asymptotic order says nothing certain about n = 10, so constants could reverse it.
- **Test.** Both solvers on the same instances: four families, 5 instances each, 5 repeats.
  Compare the medians of the 20 instance values at each n.
- **Refuted if** the Held–Karp median is greater than or equal to the brute-force median at n = 10 or at n = 11.

## H2 — MST double-tree empirical quality

- **Statement.** The median approximation ratio is at most 1.5 in each of the uniform, clustered
  and grid families.
- **Motivation.** The theorem gives a worst-case factor of 2. Its proof charges every tree edge
  twice, while a shortcut normally saves length, so typical ratios should be clearly smaller.
- **Test.** Matched sizes n = 10, 12, 14, 16 with 20 independent instances per family and size
  (80 per family). Median of the 80 ratios for each family.
- **Refuted if** the median exceeds 1.5 in at least one family.

The bound cost <= 2 OPT is a **theorem**, not this hypothesis. It is checked separately on every
metric run; a violation would mean a software or input error.

## H3 — nearest neighbor input sensitivity

- **Statement.** The largest pairwise difference between the family medians of the nearest
  neighbor gap (uniform, clustered, grid) is at least 5 percentage points.
- **Motivation.** Clusters may be finished cheaply before a long jump, while a grid creates many
  ties that are broken by index, so greedy mistakes should differ in size.
- **Test.** The same 80 instances per family as H2.
- **Refuted if** the largest difference is below 5 percentage points.

## H4 — non-metric adversarial behaviour

- **Statement.** On the adversarial star family, the MST double-tree ratio exceeds 2 and increases
  with the expensive edge weight M.
- **Motivation.** The construction in `correctness_proofs.md` forces every shortcut between leaves
  onto an edge of weight M. The proof gives ratio > 2 whenever M > 4 + 2.8/(n-2), which is below 5
  for all tested n.
- **Test.** n = 8, 10, 12 and M = 3, 5, 10, 30, 100, with 5 independent base instances per n. The
  same base instance is reused for every M, so only M changes. M = 3 lies below the proven
  threshold and is a control: a ratio above 2 is not predicted there.
- **Refuted if**, for any tested n, the median ratio is 2 or less at some M >= 5, or does not
  strictly increase from one M to the next.
- **Note.** This prediction is backed by a proof, so a refutation would point to an error in the
  proof, generator or solver. Unlike H1–H3 it is a check of theory rather than an open question.

## Post hoc

None at the time of registration.
