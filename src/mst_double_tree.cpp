#include "mst_double_tree.h"
#include <limits>
#include "tsp_utils.h"

namespace tsp {

std::vector<int> prim_mst(const Instance& g) {
    const double INF = std::numeric_limits<double>::infinity();
    std::vector<double> key(g.n, INF);   // cheapest edge from the tree to v
    std::vector<int> parent(g.n, -1);    // tree endpoint of that edge
    std::vector<char> in_tree(g.n, 0);
    key[0] = 0.0;
    for (int step = 0; step < g.n; ++step) {
        int u = -1;                      // closest outside city, smallest index on ties
        for (int v = 0; v < g.n; ++v)
            if (!in_tree[v] && (u == -1 || key[v] < key[u])) u = v;
        in_tree[u] = 1;
        for (int v = 0; v < g.n; ++v)
            if (!in_tree[v] && g.at(u, v) < key[v]) {
                key[v] = g.at(u, v);
                parent[v] = u;
            }
    }
    return parent;
}

Tour mst_double_tree(const Instance& g) {
    const std::vector<int> parent = prim_mst(g);
    std::vector<std::vector<int>> children(g.n);  // tree adjacency, ascending index
    double mst_weight = 0.0;
    for (int v = 1; v < g.n; ++v) {
        children[parent[v]].push_back(v);
        mst_weight += g.at(parent[v], v);
    }

    // DFS preorder = the Euler walk of the doubled tree, keeping first visits only.
    std::vector<int> order, stack{0};
    order.reserve(g.n);
    while (!stack.empty()) {
        const int u = stack.back();
        stack.pop_back();
        order.push_back(u);
        for (auto it = children[u].rbegin(); it != children[u].rend(); ++it)
            stack.push_back(*it);                 // reversed: smallest child on top
    }

    const std::size_t aux = g.n * (sizeof(double) + sizeof(char) + 4 * sizeof(int) +
                                   sizeof(std::vector<int>));
    return {order, tour_cost(g, order), aux, mst_weight};
}

}  // namespace tsp
