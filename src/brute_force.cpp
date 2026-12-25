#include "brute_force.h"
#include <cstdint>
#include <limits>

namespace tsp {
namespace {

struct Search {
    const Instance& g;
    const Deadline& deadline;
    std::vector<int> path, best;
    std::vector<char> used;
    double best_cost = std::numeric_limits<double>::infinity();
    std::uint32_t leaves = 0;

    // `path` holds the first cities of a tour and `cost` is their path length.
    void extend(double cost) {
        const int last = path.back();
        if (static_cast<int>(path.size()) == g.n) {   // complete permutation
            const double total = cost + g.at(last, 0);  // close the tour
            if (total < best_cost) {                    // strict: first tie wins
                best_cost = total;
                best = path;
            }
            if ((++leaves & 0xFFFFu) == 0) deadline.check();
            return;
        }
        for (int c = 1; c < g.n; ++c) {               // lexicographic order
            if (used[c]) continue;
            used[c] = 1;
            path.push_back(c);
            extend(cost + g.at(last, c));              // no pruning on purpose
            path.pop_back();
            used[c] = 0;
        }
    }
};

}  // namespace

Tour brute_force(const Instance& g, const Deadline& deadline, int max_n) {
    if (g.n > max_n)
        throw Unsupported("brute force supports n <= " + std::to_string(max_n));
    if (g.n == 1) return {{0}, 0.0, 0, -1.0};
    Search s{g, deadline, {0}, {}, std::vector<char>(g.n, 0)};
    s.path.reserve(g.n);
    s.extend(0.0);
    const std::size_t aux = 2 * g.n * sizeof(int) + g.n * sizeof(char);
    return {s.best, s.best_cost, aux, -1.0};
}

}  // namespace tsp
