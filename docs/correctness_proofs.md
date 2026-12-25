# Correctness proofs

**Setting.** Cities 0, …, n-1; d is symmetric, nonnegative, d(i,i) = 0 and d(i,j) > 0 for i ≠ j. A tour
is an order (0, c₁, …, c₍ₙ₋₁₎) of all cities, with cost d(0,c₁) + Σ d(cᵢ,cᵢ₊₁) + d(c₍ₙ₋₁₎,0). OPT is the
minimum cost. "Metric" means d(i,j) ≤ d(i,k) + d(k,j) for all i, j, k. Take n ≥ 3 unless noted; the
cases n = 1 (cost 0) and n = 2 (cost 2d(0,1)) are immediate. Proofs use exact arithmetic; the effect of
floating point is discussed at the end.

## 1. Brute force

**Claim.** The algorithm returns a tour of cost OPT.

*Every tour is examined.* We show by induction on the number r of unused cities that `extend`, called
with a path P, reaches a complete tour for every ordering of the unused cities placed after P. If r = 0,
the path is complete and is evaluated. If r > 0, the loop tries every unused city c as the next city,
and the recursive call has r-1 unused cities, so by the induction hypothesis every ordering that starts
with c is reached. The first call has P = (0), so all (n-1)! tours are reached.

*The best is kept.* `best_cost` always equals the minimum cost of the tours evaluated so far, because it
is replaced exactly when a strictly smaller cost appears. At the end it is the minimum over all tours. ∎

Fixing city 0 loses nothing: every closed tour is a cycle and can be written starting from 0.

## 2. Held–Karp

For a nonempty set S of non-depot cities and u ∈ S, let C(S,u) be the minimum cost of a path that starts
at 0, visits exactly the cities of S once each, and ends at u.

    C({u}, u) = d(0,u)
    C(S, u)   = min over v ∈ S∖{u} of  C(S∖{u}, v) + d(v,u)      for |S| ≥ 2
    OPT       = min over u of  C({1..n-1}, u) + d(u,0)

**Claim.** After a mask is processed, `dp[mask][u]` = C(S,u) for the set S it represents.

*Proof by induction on |S|.* For |S| = 1 the only path is 0 → u, which is the base case. Let |S| ≥ 2.

(≥) Take an optimal path for C(S,u) and let v be the city before u. Removing u leaves a path from 0 that
visits exactly S∖{u} and ends at v, so it costs at least C(S∖{u},v). Hence
C(S,u) ≥ C(S∖{u},v) + d(v,u), which is at least the minimum in the recurrence.

(≤) For any v ∈ S∖{u}, an optimal path for C(S∖{u},v) followed by the edge (v,u) is a feasible path for
(S,u). Hence C(S,u) is at most every term in the minimum.

So the recurrence is exact. By the induction hypothesis the smaller values are correct, and they are
ready in time: the mask of S∖{u} is numerically smaller than the mask of S, and masks are processed in
increasing order. ∎

**Final step.** Every tour is a path through all non-depot cities that ends at some u, plus the edge
(u,0). Minimizing over u gives OPT.

**Reconstruction.** `parent[mask][u]` stores a v that attains the minimum. Going back from the best last
city, each step removes one city from the mask, so the walk visits every city exactly once and ends at a
one-city mask. Its cost telescopes to the stored value, which is OPT. ∎

The triangle inequality is not used, so both exact algorithms are also correct on non-metric inputs.

## 3. MST double-tree

**Prim's algorithm returns a minimum spanning tree.** Invariant: the chosen edges are contained in some
MST T. Let A be the set of cities already in the tree and e = (parent[u],u) the edge added next, which is
a cheapest edge leaving A. If e ∈ T we are done. Otherwise T + e has a cycle, and this cycle contains
another edge f leaving A, with w(f) ≥ w(e). Then T - f + e is a spanning tree of weight at most w(T), so
it is an MST that contains all chosen edges and e. ∎

**Lemma 1 (lower bound; any nonnegative weights).** w(MST) ≤ OPT.
*Proof.* Remove one edge from an optimal tour. The result is a path through all cities, which is a
spanning tree. So w(MST) ≤ OPT - (removed edge) ≤ OPT. ∎

**Lemma 2 (Euler walk; any weights).** Doubling each tree edge makes every degree even and keeps the graph
connected, so an Euler circuit exists. The depth-first walk is one: it goes down and back up each edge
once. Its cost is exactly 2 w(MST). ∎

**Lemma 3 (shortcutting; needs the triangle inequality).** Let W be a closed walk visiting all cities.
Keeping only the first visit of each city (and the final return to 0) gives a tour of cost at most cost(W).
*Proof.* Deleting one repeated visit x between neighbours a and b replaces d(a,x) + d(x,b) by d(a,b), and
d(a,b) ≤ d(a,x) + d(x,b) by the triangle inequality. (If a = b the replacement costs 0.) Repeat until no
repeated visit remains. ∎

The first visits of the depth-first walk, in order, are exactly the DFS preorder. That is why the code
computes the preorder and never stores the doubled edges.

**Theorem.** If d is symmetric and metric, the returned tour costs at most 2·OPT.
*Proof.* cost(tour) ≤ 2 w(MST) by Lemmas 2 and 3, and 2 w(MST) ≤ 2 OPT by Lemma 1. ∎

**Where each assumption is used.** Symmetry: the walk uses each tree edge in both directions at the same
price. Nonnegativity: Lemma 1. Triangle inequality: **only in Lemma 3**. Without it the output is still a
valid tour (the preorder lists each city once), and Lemmas 1 and 2 still hold, but the bound is lost.

## 4. The bound really fails without the triangle inequality

**Construction** (`adversarial` in `generators/instance_utils.py`; n ≥ 6, M ≥ 3). Let m = n-2.

- Depot edges: d(0,v) = hᵥ ∈ [1, 1.2].
- Choose a Hamiltonian path P over the leaves 1..n-1 in which no two neighbours have consecutive indices.
  Edges of P have weights in [1.5, 2]. (P exists for n ≥ 6: list the odd leaves, then the even leaves.)
- Every other leaf pair has weight M.

**(a) Non-metric.** A pair with weight M has d = M ≥ 3 > 2.4 ≥ d(i,0) + d(0,j).

**(b) The unique MST is the star at the depot.** Every depot edge (≤ 1.2) is cheaper than every leaf-leaf
edge (≥ 1.5). A spanning tree with a leaf-leaf edge e misses at least one depot edge. Removing e splits the
tree in two; the part without the depot contains a leaf v, and adding (0,v) reconnects it at lower weight.
So no MST contains a leaf-leaf edge.

**(c) The returned tour is 0, 1, 2, …, n-1, 0.** All leaves are children of 0 and are visited in ascending
order. The m leaf edges (i,i+1) are never in P, so each costs M. With H = h₁ + h₍ₙ₋₁₎ ∈ [2, 2.4], the cost is
H + mM.

**(d) Upper bound on OPT.** The tour 0 → P → 0 costs at most 2.4 + 2m. Therefore

    ratio ≥ (2 + mM) / (2.4 + 2m)

This exceeds 2 whenever M > 4 + 2.8/m, and it grows without limit as M grows. So **no constant-factor
guarantee holds for this algorithm on non-metric inputs**. For n = 8, 10, 12 the thresholds are 4.47, 4.35
and 4.28, all below M = 5.

**(e) The ratio strictly increases with M** when everything else is fixed. A tour with j edges of weight M
costs a + jM, where a is the cost of its other edges. It has two depot edges and m-j path edges, so
a ≥ 2 + 1.5(m-j). For M ≥ 3 a tour with j = m is never optimal, since 2 + mM ≥ 2 + 3m > 2.4 + 2m. For j ≤ m-1
the function (H + mM)/(a + jM) is strictly increasing in M, because the sign of its derivative is that of

    m·a - j·H ≥ m(2 + 1.5(m-j)) - 2.4j ≥ 3.5m - 2.4(m-1) > 0

(the middle expression decreases in j, so j = m-1 is the worst case). The ratio is the maximum of these
functions over finitely many tours, and a maximum of strictly increasing functions is strictly
increasing. ∎

**Unweighted special case used in the C++ tests.** With depot edges 1 and path edges 2, OPT = 2(n-1): any tour
has two depot edges of cost 1 and n-2 leaf edges of cost at least 2, and P attains this. The returned tour
costs 2 + (n-2)M, so the ratio is (2 + (n-2)M) / (2(n-1)), and it exceeds 2 exactly when M > 4 + 2/(n-2).

## 5. Nearest neighbor

**Claim (validity only).** The algorithm returns a valid tour with the reported cost. Before step s
(1 ≤ s ≤ n-1), `order` holds s distinct cities starting with 0, and `visited` marks exactly these. Since
s < n, an unvisited city exists; one is appended and marked. After n-1 steps all cities appear exactly once.
`cost` adds each chosen edge and finally the return edge. ∎

**It is not optimal.** Put four points on a line at 0, 1, -1.5 and 3.5 (cities 0 to 3). From 0 the nearest is
1, then -1.5 (distance 2.5, tied with 3.5 and chosen by smaller index), then 3.5. Cost: 1 + 2.5 + 5 + 3.5 = 12.
Any tour must cover the interval [-1.5, 3.5] twice, and 0, 1, 3.5, -1.5 does exactly that, so OPT = 10. An
exchange argument fails because an early cheap edge can force an expensive edge later, and the greedy choice
is never revised. We therefore claim **no approximation guarantee** for this algorithm.

## 6. Floating-point note

Distances are doubles, so a mathematically exact triangle equality (three collinear grid points) can be
violated by rounding. The metric check accepts violations up to ε = 10⁻⁹·max(1, max d). The Euler walk has
2(n-1) steps and the tour has n, so Lemma 3 is applied n-2 times. The theorem then weakens to
cost ≤ 2 OPT + (n-2)ε (up to rounding in the sums), which is negligible here.
