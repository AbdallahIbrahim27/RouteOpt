# Algorithm explanations

All solvers read the same `Instance` (dense matrix) and return the same `Tour`. The comparisons are strict
(`<`), so ties are always resolved the same way.

| Algorithm | File | Tie rule |
|---|---|---|
| Brute force | `src/brute_force.cpp` | first optimal tour in lexicographic order |
| Held–Karp | `src/held_karp.cpp` | smallest predecessor index, smallest last city |
| MST double-tree | `src/mst_double_tree.cpp` | smallest city index in Prim; children in ascending order |
| Nearest neighbor | `src/nearest_neighbor.cpp` | smallest city index |

## Brute force
```
EXTEND(path, cost):
    if path contains all cities:
        total = cost + d(last, 0)
        if total < best: best = total; bestTour = path
        return
    for c = 1 .. n-1, c not used:
        mark c; EXTEND(path + c, cost + d(last, c)); unmark c
start: best = infinity; EXTEND((0), 0)
```
There is deliberately no pruning. The solver serves as the oracle for Held–Karp, so it should be simple enough
to trust.

## Held–Karp
```
for u = 1 .. n-1: C({u}, u) = d(0, u)
for each set S of non-depot cities with |S| >= 2, subsets first:
    for u in S:
        C(S, u) = min over v in S\{u} of C(S\{u}, v) + d(v, u);  store the best v
OPT = min over u of C(all, u) + d(u, 0)
follow the stored predecessors backwards
```
A set is an integer whose bit i stands for city i+1. Removing a city clears a bit, which makes the integer
smaller, so counting upwards visits every subset before its supersets.

## MST double-tree
```
T = PRIM(d, root 0)
walk = Euler circuit of T with every edge doubled      (implicit)
tour = first visits of walk = DFS preorder of T from 0
return tour closed at 0
```
The preorder equals the shortcut Euler walk, so the doubled edges never need to be stored.

## Nearest neighbor
```
tour = (0); current = 0
repeat n-1 times:
    c = nearest unvisited city to current
    append c; current = c
return tour closed at 0
```
Each choice is final. The return edge is never considered, which is one source of bad tours.

## Why these four
They cover the design space of the research question: exhaustive search (exact, no memory), dynamic programming
(exact, memory for time), approximation (polynomial, proven bound under assumptions) and greedy (polynomial,
no bound). No optional extension was added, because none is needed to answer the question.
