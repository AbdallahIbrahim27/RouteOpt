#include "mst_double_tree.h"
#include <algorithm>
#include <numeric>
#include "held_karp.h"
#include "test_framework.h"
using namespace tsp;

static double kruskal(const Instance& g) {   // independent MST weight
    std::vector<std::vector<double>> e;
    for (int i = 0; i < g.n; ++i) for (int j = i + 1; j < g.n; ++j) e.push_back({g.at(i, j), double(i), double(j)});
    std::sort(e.begin(), e.end());
    std::vector<int> root(g.n);
    std::iota(root.begin(), root.end(), 0);
    const std::function<int(int)> find = [&](int x) { return root[x] == x ? x : root[x] = find(root[x]); };
    double w = 0;
    for (const auto& x : e) {
        const int a = find(int(x[1])), b = find(int(x[2]));
        if (a != b) { root[a] = b; w += x[0]; }
    }
    return w;
}

TEST(mst_double_tree, one_two_three_cities) {
    CHECK(mst_double_tree(matrix(1, {0})).cost == 0);
    CHECK_NEAR(mst_double_tree(matrix(2, {0, 7, 7, 0})).cost, 14);
    CHECK_NEAR(mst_double_tree(matrix(3, {0, 3, 4, 3, 0, 5, 4, 5, 0})).cost, 12);
}
TEST(mst_double_tree, known_tree_and_preorder) {   // edges 0-1, 0-3, 1-2
    const Instance g = matrix(4, {0, 1, 2, 2, 1, 0, 1, 3, 2, 1, 0, 4, 2, 3, 4, 0});
    CHECK((prim_mst(g) == std::vector<int>{-1, 0, 1, 0}));
    const Tour t = mst_double_tree(g);
    CHECK((t.order == std::vector<int>{0, 1, 2, 3}));
    CHECK_NEAR(t.mst_weight, 4);
    CHECK_NEAR(t.cost, 8);
}
TEST(mst_double_tree, prim_matches_kruskal) {
    for (int kind = 0; kind < 4; ++kind)
        for (unsigned s = 1; s <= 10; ++s) {
            const Instance g = random_instance(kind, 20, s);
            CHECK_NEAR(mst_double_tree(g).mst_weight, kruskal(g));
        }
}
TEST(mst_double_tree, theorem_bounds_on_metric_inputs) {   // MST <= OPT, cost <= 2 MST
    for (int kind = 0; kind < 3; ++kind)
        for (unsigned s = 1; s <= 15; ++s)
            for (int n = 3; n <= 11; n += 2) {
                const Instance g = random_instance(kind, n, s);
                const double opt = held_karp(g).cost;
                const Tour t = mst_double_tree(g);
                check_tour(g, t);
                CHECK(t.mst_weight <= opt + 1e-7);
                CHECK(t.cost <= 2 * t.mst_weight + 1e-7);
                CHECK(t.cost <= 2 * opt + 1e-7);
            }
}
TEST(mst_double_tree, non_metric_tours_stay_valid) {   // no ratio is asserted here
    for (unsigned s = 1; s <= 20; ++s) {
        const Instance g = random_instance(3, 12, s);
        CHECK(!check_metric(g).is_metric);
        check_tour(g, mst_double_tree(g));
    }
}
TEST(mst_double_tree, adversarial_star_matches_closed_form) {
    for (int n = 6; n <= 12; ++n) {
        double previous = 0;
        for (double M : {3.0, 5.0, 10.0, 100.0}) {
            const Instance g = adversarial_star(n, M);
            validate_instance(g);
            const std::vector<int> parent = prim_mst(g);
            for (int v = 1; v < n; ++v) CHECK(parent[v] == 0);
            const Tour t = mst_double_tree(g);
            for (int v = 0; v < n; ++v) CHECK(t.order[v] == v);
            const double opt = held_karp(g).cost;
            CHECK_NEAR(opt, 2.0 * (n - 1));
            CHECK_NEAR(t.cost, 2 + (n - 2) * M);
            CHECK(t.cost / opt > previous);
            CHECK((t.cost / opt > 2) == (M > 4 + 2.0 / (n - 2)));
            previous = t.cost / opt;
        }
    }
}
