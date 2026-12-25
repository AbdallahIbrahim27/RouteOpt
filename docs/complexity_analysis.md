# Time and space complexity

n is the number of cities and m = n-1 the number of non-depot cities. All bounds are **worst case** in the
unit-cost RAM model. No algorithm uses randomness, so no expected bounds are needed. Auxiliary space excludes
the input.

**Input storage, separate from every row below:** the distance matrix takes Θ(n²) space, 8n² bytes as
doubles (about 1.9 MiB for n = 500). Reading it takes Θ(n²) time. The optional triangle check takes Θ(n³) time
and is never part of a measured runtime.

| Algorithm | Time | Auxiliary space | Result |
|---|---|---|---|
| Brute force | Θ(n!) | Θ(n) | optimal |
| Held–Karp | Θ(n² 2ⁿ) | Θ(n 2ⁿ) | optimal |
| MST double-tree | Θ(n²) | Θ(n) | at most 2·OPT if symmetric and metric |
| Nearest neighbor | Θ(n²) | Θ(n) | no guarantee |

For the exact solvers and nearest neighbor the operation count depends only on n, not on the distances
(except for the number of times a minimum is updated), so best and worst case have the same order. The same
holds for MST double-tree.

## Brute force
A recursion node with r unused cities corresponds to an ordered choice of m-r cities, so there are m!/r! such
nodes. The total is Σ m!/r! < e·m!. Each node scans at most n cities: O(n·m!) = O(n!). There are m!/1! nodes
with r = 1 and each scans m cities, so the time is also Ω(n!). Space: the path, the best path, the `used` flags
and a recursion depth of n, so Θ(n).

## Held–Karp
States: pairs (S,u) with u ∈ S, so m·2^(m-1) useful states. The table reserves m·2^m entries for direct
indexing. Transitions: Σₖ C(m,k)·k·(k-1) = m(m-1)·2^(m-2). The code also skips over absent cities, so its
inner loop runs m times for each of the m·2^(m-1) states: Θ(m² 2^m) = Θ(n² 2ⁿ).

Space: each entry has a double and a one-byte parent, so exactly 9·m·2^m bytes, Θ(n 2ⁿ).

| n | 10 | 14 | 16 | 18 | 20 | 22 | 24 |
|---|---|---|---|---|---|---|---|
| Table (MiB) | 0.04 | 0.91 | 4.2 | 19.1 | 85.5 | 378 | 1656 |

One more city roughly doubles time and memory. The default limit is n = 20; `--max-n` can raise it to 24.

**Compared with brute force:** n!/(n² 2ⁿ) tends to infinity, because brute force recomputes the best way to
visit the same set of cities for every order, while Held–Karp stores it once per (set, last city).

## MST double-tree
Prim with an array: n steps, each with two scans of n cities, so Θ(n²). The complete graph has Θ(n²) edges, so
a binary heap would cost O(n² log n) and would not help. Building the child lists, the DFS and the tour cost
each take Θ(n). Space: a constant number of arrays of length n, and child lists with n-1 entries in total.

## Nearest neighbor
n-1 steps, each scanning n-1 candidates and doing constant work for each: Θ(n²). Space: `visited` and the
tour, Θ(n).

## Theory and measurements
These bounds describe growth for large n. Measured times also contain constants, cache effects and lower-order
terms, so they can support a bound but cannot prove it.
