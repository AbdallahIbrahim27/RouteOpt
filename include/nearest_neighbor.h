#pragma once
#include "tsp_types.h"
namespace tsp {
// Greedy heuristic, no optimality guarantee. Time O(n^2), auxiliary space O(n).
Tour nearest_neighbor(const Instance& g);
}
