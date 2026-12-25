#pragma once
#include "tsp_types.h"
namespace tsp {
constexpr int kBruteForceMaxN = 13;
// Exact. Time O(n!), auxiliary space O(n).
Tour brute_force(const Instance& g, const Deadline& deadline = {},
                 int max_n = kBruteForceMaxN);
}
