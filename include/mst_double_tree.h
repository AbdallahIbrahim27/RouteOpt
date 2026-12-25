#pragma once
#include "tsp_types.h"
namespace tsp {
// parent[v] of Prim's minimum spanning tree rooted at 0; parent[0] = -1.
std::vector<int> prim_mst(const Instance& g);
// cost <= 2*OPT if g is symmetric and metric. Time O(n^2), auxiliary space O(n).
Tour mst_double_tree(const Instance& g);
}
