#include "nearest_neighbor.h"
#include "held_karp.h"
#include "test_framework.h"
using namespace tsp;

TEST(nearest_neighbor, one_two_three_cities) {
    CHECK(nearest_neighbor(matrix(1, {0})).cost == 0);
    CHECK_NEAR(nearest_neighbor(matrix(2, {0, 7, 7, 0})).cost, 14);
    CHECK_NEAR(nearest_neighbor(matrix(3, {0, 3, 4, 3, 0, 5, 4, 5, 0})).cost, 12);
}
TEST(nearest_neighbor, ties_pick_smallest_index) {
    const Instance g = matrix(4, {0, 1, 1, 1, 1, 0, 1, 1, 1, 1, 0, 1, 1, 1, 1, 0});
    CHECK((nearest_neighbor(g).order == std::vector<int>{0, 1, 2, 3}));
}
TEST(nearest_neighbor, greedy_can_be_suboptimal) {   // points 0, 1, -1.5, 3.5 on a line
    const Instance g = euclid({{0, 0}, {1, 0}, {-1.5, 0}, {3.5, 0}});
    const Tour t = nearest_neighbor(g);
    CHECK((t.order == std::vector<int>{0, 1, 2, 3}));   // zig-zag: 1 + 2.5 + 5 + 3.5
    CHECK_NEAR(t.cost, 12);
    CHECK_NEAR(held_karp(g).cost, 10);
}
TEST(nearest_neighbor, valid_on_every_family) {
    for (int kind = 0; kind < 4; ++kind)
        for (unsigned s = 1; s <= 20; ++s) {
            const Instance g = random_instance(kind, 12, s);
            const Tour t = nearest_neighbor(g);
            check_tour(g, t);
            CHECK(t.cost >= held_karp(g).cost - 1e-7);
        }
}
