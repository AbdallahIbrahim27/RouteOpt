#pragma once
#include "tsp_types.h"
namespace tsp {
constexpr int kHeldKarpMaxN = 20;   // default practical limit (about 90 MB)
constexpr int kHeldKarpHardMaxN = 24;  // never exceeded, even if max_n is larger
std::size_t held_karp_bytes(int n);
// Exact. Time O(n^2 2^n), auxiliary space O(n 2^n).
Tour held_karp(const Instance& g, const Deadline& deadline = {},
               int max_n = kHeldKarpMaxN);
}
