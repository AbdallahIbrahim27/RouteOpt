#include "nearest_neighbor.h"

namespace tsp {

Tour nearest_neighbor(const Instance& g) {
    std::vector<char> visited(g.n, 0);
    std::vector<int> order{0};
    order.reserve(g.n);
    visited[0] = 1;
    double cost = 0.0;
    int current = 0;
    for (int step = 1; step < g.n; ++step) {
        int next = -1;                   // nearest unvisited, smallest index on ties
        for (int c = 1; c < g.n; ++c)
            if (!visited[c] && (next == -1 || g.at(current, c) < g.at(current, next)))
                next = c;
        cost += g.at(current, next);     // greedy choice, never revised
        visited[next] = 1;
        order.push_back(next);
        current = next;
    }
    cost += g.at(current, 0);            // forced return edge (0 when n = 1)
    return {order, cost, g.n * (sizeof(char) + sizeof(int)), -1.0};
}

}  // namespace tsp
