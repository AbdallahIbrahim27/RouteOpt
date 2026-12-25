#include "held_karp.h"
#include <algorithm>
#include <cstdint>
#include <limits>

namespace tsp {

// (n-1) * 2^(n-1) states, each one double (cost) and one byte (parent).
std::size_t held_karp_bytes(int n) {
    if (n < 2) return 0;
    const std::size_t m = n - 1;
    return (m << m) * (sizeof(double) + sizeof(std::uint8_t));
}

Tour held_karp(const Instance& g, const Deadline& deadline, int max_n) {
    const int limit = std::min(max_n, kHeldKarpHardMaxN);
    if (g.n > limit)
        throw Unsupported("Held-Karp supports n <= " + std::to_string(limit));
    if (g.n == 1) return {{0}, 0.0, 0, -1.0};

    // Bit u of a mask stands for city u+1; the depot is never in the mask.
    const int m = g.n - 1;
    const std::uint32_t full = (1u << m) - 1;
    const double INF = std::numeric_limits<double>::infinity();
    // dp[mask*m + u]: cheapest path 0 -> ... -> u+1 visiting exactly `mask`.
    std::vector<double> dp(static_cast<std::size_t>(m) << m, INF);
    std::vector<std::uint8_t> parent(dp.size(), 0);

    for (int u = 0; u < m; ++u)                        // base: one city visited
        dp[(std::size_t{1} << u) * m + u] = g.at(0, u + 1);

    for (std::uint32_t mask = 1; mask <= full; ++mask) {  // subsets come first
        if ((mask & 1023u) == 0) deadline.check();
        for (int u = 0; u < m; ++u) {
            const std::uint32_t prev = mask ^ (1u << u);
            if (!(mask >> u & 1u) || prev == 0) continue;  // u not in mask / base
            double best = INF;
            int arg = 0;
            for (int v = 0; v < m; ++v) {              // v = city before u
                if (!(prev >> v & 1u)) continue;
                const double c = dp[std::size_t{prev} * m + v] + g.at(v + 1, u + 1);
                if (c < best) { best = c; arg = v; }   // strict: smallest v wins
            }
            dp[std::size_t{mask} * m + u] = best;
            parent[std::size_t{mask} * m + u] = static_cast<std::uint8_t>(arg);
        }
    }

    double opt = INF;                                  // close the tour
    int last = 0;
    for (int u = 0; u < m; ++u) {
        const double c = dp[std::size_t{full} * m + u] + g.at(u + 1, 0);
        if (c < opt) { opt = c; last = u; }
    }

    std::vector<int> order(g.n, 0);                    // follow parents backwards
    std::uint32_t mask = full;
    for (int pos = m; pos >= 1; --pos) {
        order[pos] = last + 1;
        const int before = parent[std::size_t{mask} * m + last];
        mask ^= 1u << last;
        last = before;
    }
    return {order, opt, held_karp_bytes(g.n), -1.0};
}

}  // namespace tsp
