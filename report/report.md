# RouteOpt: Exact, Approximation and Heuristic Algorithms for the Travelling Salesman Problem

CS612 Advanced Algorithms, MSc, Fall 2026 · Cairo University, Faculty of Computers and AI<br>
**Student:** [FULL NAME] · **ID:** [STUDENT ID] · **Email:** [UNIVERSITY EMAIL]

**Abstract.** We study how four algorithms for the symmetric Travelling Salesman Problem trade solution quality for time and memory: brute-force enumeration, Held–Karp dynamic programming, the MST double-tree 2-approximation and the nearest neighbor heuristic. All were implemented in C++17 and measured in 6,310 runs on uniform, clustered, grid and non-metric inputs. Held–Karp matched the brute-force optimum on all 150 shared instances and was 126 times faster at n = 10 and 603 times faster at n = 11, but its table doubles with every city. On 240 metric instances with known optimum, the median ratio of the double-tree was between 1.09 and 1.22 per family, well below its proven bound of 2. Nearest neighbor was faster and had lower median ratios (1.06 to 1.12), without any constant guarantee. On a non-metric family that we construct and analyse, the double-tree ratio grows without limit; the measured median reached 52. The triangle inequality is therefore essential to the guarantee.

## 1. Introduction

A maintenance team must visit n locations once each, starting and ending at a depot, at minimum travel cost. This is the Travelling Salesman Problem (TSP). Known exact methods need exponential time, while fast methods give up optimality, with or without a proven limit on the loss. This project implements one method of each kind and studies the following question.

> How do exact, approximation and greedy algorithms for symmetric TSP trade off runtime, memory and solution quality across instance sizes and distance structures, and how does violating the triangle inequality affect the MST double-tree guarantee?

All four algorithms were written from scratch in C++17. From the standard library they use only containers and basic utilities (`vector`, `min`, `numeric_limits`, `chrono`).

## 2. Problem formulation and assumptions

**Input.** The size parameter is the number of cities n ≥ 1. City 0 is the depot. The distance matrix d has real entries with d(i,i) = 0, d(i,j) = d(j,i), and d(i,j) > 0 for i ≠ j, because locations are distinct.

**Output.** An order (0, c₁, …, c₍ₙ₋₁₎) containing every city once, with cost

    cost = d(0,c₁) + d(c₁,c₂) + … + d(c₍ₙ₋₂₎,c₍ₙ₋₁₎) + d(c₍ₙ₋₁₎,0)

OPT is the minimum cost over all (n-1)! orders. For n ≥ 2, OPT > 0, so ratios are defined. The case n = 1 has cost 0 and is excluded from ratios.

**Metric assumption.** An instance is *metric* if d(i,j) ≤ d(i,k) + d(k,j) for all i, j, k. Only the double-tree guarantee needs this. The program tests all triples and reports whether the guarantee applies.

**Numerical model.** Distances are doubles. Symmetry and triangle checks use the tolerance 10⁻⁹·max(1, max d), because rounding can break exact equalities such as three collinear grid points. Malformed matrices are rejected and never repaired.

## 3. Hypotheses

The hypotheses were committed to the Git repository before the benchmark code and any measurement (`docs/research_hypotheses.md`). Decisions use the median; no post hoc hypothesis was added.

| | Statement | Refuted if |
|---|---|---|
| H1 | Held–Karp has a lower median runtime than brute force at n = 10 and at n = 11 | its median is equal or higher at either size |
| H2 | The median double-tree ratio is at most 1.5 in each metric family | the median exceeds 1.5 in any family |
| H3 | The largest difference between the family medians of the nearest neighbor gap is at least 5 percentage points | the largest difference is below 5 points |
| H4 | On adversarial non-metric inputs the double-tree ratio exceeds 2 and increases with the edge weight M | for some n the median is ≤ 2 at some M ≥ 5, or does not strictly increase with M |

H2 and H3 use n = 10, 12, 14, 16 with 20 instances per family and size. The bound cost ≤ 2·OPT is a theorem, not a hypothesis; it is checked separately on every metric run. H4 is also backed by a proof (Section 5.4), so it tests theory and implementation together.

## 4. Algorithm design

The four methods cover the design space of the question: exhaustive search (exact, almost no memory), dynamic programming (exact, buys time with memory), approximation (polynomial with a proven bound) and greedy (polynomial, no optimality guarantee). All share one matrix type, one cost function and one tour checker. Ties are always broken by the smallest index, so results are deterministic.

### 4.1 Brute force

```
EXTEND(path, cost):
    if path contains all cities:
        total = cost + d(last, 0)
        if total < best: best = total; bestTour = path
        return
    for c = 1 .. n-1 with c unused:
        mark c;  EXTEND(path + c, cost + d(last, c));  unmark c
start: best = infinity;  EXTEND((0), 0)
```

There is no pruning on purpose. This solver is the oracle for Held–Karp, so simplicity matters more than speed.

### 4.2 Held–Karp

```
for u = 1 .. n-1:  C({u}, u) = d(0, u)
for each set S of non-depot cities, |S| >= 2, in increasing bitmask order:
    for u in S:
        C(S, u) = min over v in S∖{u} of  C(S∖{u}, v) + d(v, u);   store the best v
OPT = min over u of  C(all, u) + d(u, 0);   follow stored predecessors backwards
```

This is the classic subset dynamic program [1, 2]. A set is an integer whose bit i represents city i+1. The depot is not part of the mask, which halves the table. Each entry has an 8-byte cost and a 1-byte predecessor. The default limit is n = 20 (86 MiB); larger inputs are reported as unsupported instead of exhausting memory.

### 4.3 MST double-tree

```
T    = PRIM(d, root 0)                          (array version)
walk = Euler circuit of T with all edges doubled    (implicit)
tour = first visits of walk = DFS preorder of T;    close at 0
```

The complete graph is dense, so Prim's algorithm [4] with an array is the right choice: O(n²) instead of O(n² log n) with a binary heap. The preorder is exactly the shortcut Euler walk, so doubled edges are never stored. The analysis in Section 5.3 is the standard one [5].

### 4.4 Nearest neighbor

```
tour = (0);  current = 0
repeat n-1 times:
    c = nearest unvisited city to current;   append c;   current = c
close the tour at 0
```

## 5. Correctness

### 5.1 Brute force

*Every tour is examined.* Induction on the number r of unused cities: with r = 0 the complete path is evaluated. With r > 0 the loop tries every unused city c next, and by the induction hypothesis the call with r-1 unused cities reaches every completion that starts with c. *The best is kept*, because `best` changes exactly when a strictly smaller cost appears. Fixing the depot loses nothing, since a closed tour can be written from any of its cities. ∎

### 5.2 Held–Karp

Let C(S,u) be the minimum cost of a path from 0 that visits exactly the set S and ends at u ∈ S. We prove the recurrence of Section 4.2 by induction on |S|. For |S| = 1 the only path is 0 → u. For |S| ≥ 2:

- (≥) Take an optimal path for (S,u) and let v precede u. Its prefix is a feasible path for (S∖{u}, v), so it costs at least C(S∖{u},v). Hence C(S,u) ≥ C(S∖{u},v) + d(v,u) ≥ the minimum.
- (≤) For every v ∈ S∖{u}, an optimal path for (S∖{u},v) followed by the edge (v,u) is feasible for (S,u). Hence C(S,u) is at most every candidate.

Clearing a bit makes the mask smaller, so increasing mask order computes S∖{u} before S. Every tour is a path over all non-depot cities ending at some u plus the edge (u,0), so the final minimum is OPT. Stored predecessors attain each minimum, and each backward step removes one city from the set, so the reconstructed tour is valid and costs OPT. The triangle inequality is never used. ∎

### 5.3 MST double-tree: 2-approximation

**Prim is correct.** Suppose the chosen edges lie in some MST T, and e is the cheapest edge leaving the current tree. If e ∉ T, the cycle in T + e contains another edge f leaving the tree with w(f) ≥ w(e), and T - f + e is an MST containing all chosen edges and e.

**Lemma 1.** w(MST) ≤ OPT. Removing one edge from an optimal tour leaves a spanning tree of cost at most OPT.

**Lemma 2.** The depth-first walk around the tree uses every tree edge twice, once in each direction. By symmetry it costs exactly 2·w(MST). It is an Euler circuit of the doubled tree.

**Lemma 3 (needs the triangle inequality).** Removing a repeated visit x between a and b replaces d(a,x) + d(x,b) by d(a,b), which is not larger. Repeating this until each city appears once gives a tour that costs at most the walk.

**Theorem.** For symmetric metric inputs, cost(tour) ≤ 2·w(MST) ≤ 2·OPT. ∎

The triangle inequality is used only in Lemma 3. Without it the output is still a valid tour and Lemmas 1 and 2 still hold, but the factor 2 is lost.

### 5.4 The guarantee fails without the triangle inequality

*Construction* (n ≥ 6, M ≥ 3, m = n-2). Depot edges have weights in [1, 1.2]. A random Hamiltonian path P over the leaves 1..n-1, in which neighbours never have consecutive indices, has edges in [1.5, 2]. All other leaf pairs have weight M.

1. *Non-metric:* d(i,j) = M ≥ 3 > 2.4 ≥ d(i,0) + d(0,j) for expensive pairs.
2. *The star at the depot is the unique MST:* any leaf-leaf edge in a spanning tree can be exchanged for a strictly cheaper depot edge.
3. *The preorder is 0, 1, …, n-1.* None of the pairs (i,i+1) is in P, so all m leaf edges cost M. The tour costs H + mM, where H ∈ [2, 2.4] is the sum of its two depot edges.
4. *OPT ≤ 2.4 + 2m,* the cost bound of the tour 0 → P → 0.

Therefore ratio ≥ (2 + mM)/(2.4 + 2m). It is above 2 whenever M > 4 + 2.8/m and grows without limit, so this algorithm has no constant factor on non-metric inputs. For n = 8, 10, 12 the threshold is below 4.5.

*The ratio strictly increases with M.* A tour with j expensive edges costs a + jM with a ≥ 2 + 1.5(m-j). A tour with j = m is never optimal, because 2 + mM ≥ 2 + 3m > 2.4 + 2m. For j ≤ m-1, (H + mM)/(a + jM) is strictly increasing, since m·a - j·H ≥ 3.5m - 2.4(m-1) > 0. The ratio is the maximum of finitely many such functions. ∎

### 5.5 Nearest neighbor: valid, not optimal

Before step s the tour holds s distinct cities and `visited` marks exactly these. As s < n, an unvisited city exists and is appended. After n-1 steps every city appears once, and the cost sums the chosen edges and the return edge. ∎

*Counterexample to optimality.* Four points on a line at 0, 1, -1.5, 3.5 (depot at 0). The greedy tour visits 1, -1.5, 3.5 and costs 1 + 2.5 + 5 + 3.5 = 12, while OPT = 10 (cover the interval once in each direction). Early cheap choices can force expensive edges later. We claim no approximation factor for our solver; for metric inputs, the literature bounds the ratio by a logarithmic function of n [3], not by a constant.

## 6. Time and space complexity

All bounds are worst case. No algorithm is randomized, so no expected bounds are needed. **The input matrix is counted separately:** Θ(n²) space, 8n² bytes (1.9 MiB for n = 500). The optional Θ(n³) triangle check is outside all timings.

| Algorithm | Time | Auxiliary space | Derivation |
|---|---|---|---|
| Brute force | Θ(n!) | Θ(n) | fewer than e·(n-1)! recursion nodes, each scanning at most n cities |
| Held–Karp | Θ(n² 2ⁿ) | Θ(n 2ⁿ) | (n-1)·2ⁿ⁻² states, each scanning n-1 predecessors; table of 9(n-1)2ⁿ⁻¹ bytes |
| MST double-tree | Θ(n²) | Θ(n) | n Prim steps with two scans of n cities; DFS is Θ(n) |
| Nearest neighbor | Θ(n²) | Θ(n) | n-1 steps, each scanning n-1 candidates |

*Brute-force count.* There are m!/r! nodes with r cities unused, where m = n-1, and Σ m!/r! < e·m!. The m! nodes with r = 1 each scan m cities, which gives the matching lower bound. *Held–Karp count.* There are m·2^(m-1) pairs (S,u) with u ∈ S. The operation counts depend on n and hardly on the distances, so best and worst cases have the same order.

## 7. Experimental methodology

**Instances.** All generators are seeded, and each saved file is listed with its seed and SHA-256 hash.

| Family | Construction | Verified property |
|---|---|---|
| uniform | uniform points in [0,100]², Euclidean | metric |
| clustered | 4 random centres, Gaussian spread σ = 2.5, Euclidean | metric |
| grid | random nodes of a square lattice with at least 1.5n nodes, Euclidean | metric |
| nonmetric | symmetric weights uniform in [1,100] | at least one violated triangle |
| adversarial | construction of Section 5.4 | star MST, expensive preorder, violated triangle |

**Design.** The *scaling* block has 5 instances × 5 repeats per family and size: brute force up to n = 11, Held–Karp up to n = 18, the polynomial methods up to n = 500. The *quality* block (H2, H3) has 20 instances per family and size, with one run each because costs are deterministic; its first five instances per family and size are also used in the scaling block. The *adversarial* block (H4) has 5 base instances × 5 repeats for n = 8, 10, 12 and M = 3, 5, 10, 30, 100; the same base instance is reused for every M. A *limits* block demonstrates a timeout and unsupported sizes.

**Measurement.** Every measurement runs in a new process, one at a time, in one random order over all blocks. An untimed warm-up call comes first. The timed region contains solver calls only: parsing, validation, metric check, tour verification and output are excluded. Fast solvers are repeated for at least 2 ms and the mean per call is recorded. Memory is the peak working set kept by Windows for the whole process, so it has no sampling error but includes the runtime, the matrix and parsing buffers. We therefore also report the calculated size of the solver's arrays.

**Statistics.** Repeats are reduced to a median per instance; instances are summarized by median and interquartile range (IQR). Hypothesis tables include 95% bootstrap intervals over instances.

**Verification.** Each tour is checked and its cost recomputed twice, in C++ and independently in Python. The analysis stops if the exact solvers disagree, or if a metric instance violates w(MST) ≤ OPT or cost ≤ 2·w(MST).

**Environment.** Intel Core i5-8265U (4 cores, 8 threads, 1.6 GHz base), 15.9 GB RAM (2.7 GB free at the start), Windows 11 build 26300, AC power. GCC 16.2.0 with `-std=c++17 -O2`; Python 3.12.10, NumPy 2.5.5, Matplotlib 3.11.2. Other programs were open and the CPU load was 22% just before the start, so timings contain background noise.

## 8. Results

All 6,310 planned runs left a row in the raw data: 6,295 succeeded and 15 were the intended limit demonstrations (5 brute-force timeouts at n = 13 with a 2 s limit, 5 brute-force runs at n = 14 and 5 Held–Karp runs at n = 21 reported as unsupported). All returned tours were valid. Held–Karp and brute force gave equal costs on all 150 shared instances. On all metric runs the double-tree cost was at most 1.962·w(MST), so the theorem check never failed.

### 8.1 Runtime

<div class="fig small" markdown="1">
![Runtime](../plots/runtime_vs_n.png)
<p class="cap"><b>Figure 1.</b> Runtime per solver call. Exponential growth curves upwards even on log-log axes; polynomial growth approaches a straight line.</p>
</div>

**Table 1.** Runtime in µs per call, median of instance medians [IQR], four families together.

{{evidence:Runtime (µs per call)}}

*Brute force* grew by a factor of 10.6 from n = 10 to 11, close to the factor 11 of n!. At this rate n = 13 would need about 20 s, which agrees with the timeout at 2 s. *Held–Karp* grew by 5.1 from n = 14 to 16 and by 4.7 from 16 to 18; n²·2ⁿ predicts 5.2 and 5.1. It avoids recomputing the best path over the same set of cities for each order, which explains the widening gap to brute force. It is still exponential: each extra city slightly more than doubles the time.

The two polynomial methods took about 1.2 ms and 0.36 ms at n = 500. From n = 50 to 100 they grew by 3.7 and 3.8, near the quadratic factor 4. Below n = 20 the growth is slower than quadratic, because constant costs such as memory allocation still matter. Nearest neighbor scans the cities once per step and Prim's algorithm twice, plus tree building and traversal, which fits the measured factor of 3 to 5 between them.

### 8.2 Memory

<div class="fig" markdown="1">
![Memory](../plots/memory_vs_n.png)
<p class="cap"><b>Figure 2.</b> Left: measured peak of the whole process (brute force, double-tree and nearest neighbor coincide). Right: calculated size of the solver arrays, compared with the input matrix.</p>
</div>

The process needs about 4.6 MiB before any solver starts. Only Held–Karp rises visibly above this level: 23.7 MiB at n = 18, an increase of 19.1 MiB that equals the calculated table size of 9(n-1)2ⁿ⁻¹ bytes. The other solvers use at most 24 KiB of arrays, too little to see in a process-level measurement. The increase to 6.5 MiB at n = 500 is due to the matrix (1.9 MiB), not to the solvers.

### 8.3 Solution quality on metric inputs

**Table 2.** Quality block, n = 10, 12, 14, 16, median [IQR].

{{evidence:Quality with known optimum (quality block)}}

<div class="fig" markdown="1">
![Ratio by family](../plots/ratio_by_family.png)
<p class="cap"><b>Figure 3.</b> Every instance of the quality block. No double-tree ratio exceeds 1.45, although the theorem only promises 2.</p>
</div>

The median double-tree ratio is far below 2. The proof is pessimistic in two places: it bounds OPT by w(MST), although OPT was typically 1.2 to 1.6 times larger (Table 3), and it ignores what shortcuts save. Nearest neighbor had the lower median in every family and was cheaper on 158 of the 240 instances, against 66 for double-tree. The method with the guarantee is therefore not the better one on typical inputs. The guarantee limits the worst case, which nearest neighbor cannot offer.

<div class="fig" markdown="1">
![Gap by family and size](../plots/gap_by_family_and_n.png)
<p class="cap"><b>Figure 4.</b> Median optimality gap by family and size. The wide bars show that single instances differ more than families do.</p>
</div>

**Table 3.** Exploratory description, computed after the results were seen.

{{evidence:Exploratory description (post hoc, no hypothesis tested)}}

<div class="fig" markdown="1">
![Quality against n](../plots/quality_vs_n.png)
<p class="cap"><b>Figure 5.</b> Scaling block, metric families together. Left: true ratio. Right: ratio to the MST weight, a lower bound on OPT; these values overstate the true ratio and must not be compared with the left panel.</p>
</div>

For n ≥ 20 the optimum is unknown, so we divide by w(MST). From n = 50 to 500 the medians stay between 1.49 and 1.75 for double-tree and between 1.36 and 1.63 for nearest neighbor, with no upward trend. Clustered inputs seem worst here but were best in Table 2. Table 3 explains this: OPT is about 1.61·w(MST) on clustered inputs and only 1.25 to 1.33 on the others. At least for small n, the lower bound is weaker on clusters, so a high value need not mean a bad tour.

### 8.4 Breaking the triangle inequality

<div class="fig" markdown="1">
![Metric and non-metric](../plots/metric_vs_nonmetric.png)
<p class="cap"><b>Figure 6.</b> Double-tree without its assumption. Left: random inputs. Right: adversarial star of Section 5.4.</p>
</div>

**Table 4.** Median ratio to the optimum on the adversarial star.

{{adversarial}}

On random non-metric matrices the double-tree ratio exceeded 2 on 12 of 45 instances, with a maximum of 3.32; on metric inputs this never happened. On the adversarial star the ratio grows linearly with M, as the proof predicts, up to a median of 52. The control M = 3 stays below 2, as expected. Tours remain valid, and Held–Karp remains exact because it never uses the triangle inequality. Nearest neighbor also gets worse, but it often finds cheap leaf edges, because it looks at actual distances. The preorder ignores the lengths of its shortcuts.

## 9. Hypotheses and discussion

**Table 5.** Decisions under the registered rules.

{{evidence:Registered hypotheses}}

- **H1 is supported** with a large margin; Held–Karp was faster on every shared instance at both sizes.
- **H2 is supported**; all intervals lie far below 1.5.
- **H3 is supported only weakly.** The estimate of 6.1 points passes the threshold of 5, but the interval [2.8, 10.5] also contains smaller differences. By size, the difference was 2.5, 5.6, 2.9 and 8.7 points, so it passed at only two of four sizes. The direction is steadier: clustered inputs had the smallest median gap at every size. A plausible reason is that most steps stay inside a cluster, where all choices are cheap, but we did not test this.
- **H4 is supported** for all three sizes, as the proof requires.

**Which algorithm when?** Up to about n = 11 brute force is usable, but Held–Karp is the better exact choice from n = 7 on. Up to about n = 20 Held–Karp is practical: 63 ms at n = 18, and by extrapolation about 0.3 s at n = 20, where its table already needs 86 MiB. Beyond that, nearest neighbor is the fastest and was usually better on our metric inputs, while double-tree is the choice when a worst-case bound is required and the input is metric. On non-metric inputs neither fast method has a constant bound.

**Anomalies.** (1) Double-tree was slower at n = 5 than at n = 7 (1.38 and 1.17 µs). Such calls last about a microsecond, and we could not identify the cause. (2) Nearest neighbor grew by 5.5 instead of 4 from n = 100 to 200. The matrix then grows from 78 KiB to 313 KiB and no longer fits the 256 KiB level-2 cache of one core. This may be the reason, but we did not measure cache misses. (3) Held–Karp and brute force are equally fast at n = 5, where neither asymptotic bound is informative.

## 10. Limitations and threats to validity

- **Timing noise.** The laptop ran other programs and changes its clock speed with temperature. The spread of five repeats (maximum minus minimum) was typically 33% to 69% of the median. Random order, medians and separate processes reduce the influence. Large factors are reliable; small differences are not.
- **Small sizes for quality.** True ratios are known only for n ≤ 18. We cannot conclude how they behave for larger n.
- **Synthetic inputs.** Three generators with fixed parameters do not represent road networks or real maintenance routes. Another cluster count or spread could change H3.
- **Fixed tie-breaking and depot.** Grid inputs contain many ties; a different rule or depot could change both fast methods.
- **Memory.** The process peak hides small arrays, and the calculated size leaves out allocator overhead.
- **One machine and compiler.** Absolute times do not transfer; growth and quality should.

## 11. Conclusion

Each algorithm pays in a different way. Brute force pays with time, Held–Karp with memory as well, and the fast methods with quality. Held–Karp extends exact solutions from about 11 to about 20 cities on this laptop. The double-tree guarantee is safe but pessimistic on metric inputs, and the unguarded greedy method was usually better. The guarantee depends entirely on the triangle inequality: when we removed it, the ratio grew as far as the edge weight allowed. Checking the assumption is therefore part of using the algorithm.

## AI-use statement

This project was produced with substantial help from an AI assistant, Claude Code (Anthropic, model Claude Opus 5.6). The assistant wrote the source code, tests, scripts, proofs, documentation and the text of this report, including the first version of the interpretation, and it ran the experiments on the student's computer. The assistant proposed the hypotheses; the student revised and fixed them before the experiments, supplied the requirements, and approved the design. All data come from real executed runs; none were invented or removed. The bibliographic details of the references were checked online.

[STUDENT TO COMPLETE TRUTHFULLY BEFORE SUBMISSION: which parts you checked, changed or rewrote yourself, and any other tools or sources you used.]


## References

1. M. Held and R. M. Karp. A dynamic programming approach to sequencing problems. *Journal of the Society for Industrial and Applied Mathematics*, 10(1):196–210, 1962. doi:10.1137/0110015
2. R. Bellman. Dynamic programming treatment of the travelling salesman problem. *Journal of the ACM*, 9(1):61–63, 1962. doi:10.1145/321105.321111
3. D. J. Rosenkrantz, R. E. Stearns and P. M. Lewis. An analysis of several heuristics for the traveling salesman problem. *SIAM Journal on Computing*, 6(3):563–581, 1977. doi:10.1137/0206041
4. R. C. Prim. Shortest connection networks and some generalizations. *Bell System Technical Journal*, 36(6):1389–1401, 1957. doi:10.1002/j.1538-7305.1957.tb01515.x
5. T. H. Cormen, C. E. Leiserson, R. L. Rivest and C. Stein. *Introduction to Algorithms*, 4th edition. MIT Press, 2022.

<div class="appendix" markdown="1">

## Appendix A. Reproduction and evidence

One command rebuilds the program, runs all tests and regenerates every instance, measurement, table and plot:

```
.venv\Scripts\python scripts\run_all.py --profile full
```

`README.md` describes setup, input format, JSON output and exit codes. Raw data: `data/raw/results.csv` (one row per run) and `data/raw/environment.json`. Seeds and hashes: `data/instances/full/manifest.json`. The automated tests comprise 30 C++ tests (3,843 checks) and 8 Python tests; all passed.

### A.1 Run status

{{evidence:Run status}}

### A.2 Growth compared with theory

{{evidence:Growth compared with theory}}

### A.3 Memory

{{evidence:Memory}}

### A.4 Ratio to the MST lower bound (optimum unknown)

{{evidence:Quality with unknown optimum: ratio to the MST lower bound}}

### A.5 Non-metric inputs

{{evidence:Non-metric inputs}}

</div>
