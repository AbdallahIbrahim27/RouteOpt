#include "held_karp.h"
#include "brute_force.h"
#include "test_framework.h"
using namespace tsp;

TEST(held_karp, one_two_three_cities) {
    CHECK(held_karp(matrix(1, {0})).cost == 0);
    CHECK_NEAR(held_karp(matrix(2, {0, 7, 7, 0})).cost, 14);
    CHECK_NEAR(held_karp(matrix(3, {0, 3, 4, 3, 0, 5, 4, 5, 0})).cost, 12);
}
TEST(held_karp, known_optimum_circle) {   // points on a circle: optimum is the polygon
    const int n = 12;
    Points p(n);
    for (int i = 0; i < n; ++i) {
        const double a = 2 * 3.14159265358979323846 * ((i * 5) % n) / n;
        p[i] = {std::cos(a), std::sin(a)};
    }
    const Instance g = euclid(p);
    const Tour t = held_karp(g);
    check_tour(g, t);
    CHECK_NEAR(t.cost, n * 2 * std::sin(3.14159265358979323846 / n));
}
TEST(held_karp, all_tied) {
    std::vector<double> d(36, 1.0);
    for (int i = 0; i < 6; ++i) d[i * 7] = 0;
    CHECK_NEAR(held_karp(matrix(6, d)).cost, 6);
}
TEST(held_karp, matches_brute_force_oracle) {   // 4 families x 8 seeds x n=2..9
    for (int kind = 0; kind < 4; ++kind)
        for (unsigned s = 1; s <= 8; ++s)
            for (int n = 2; n <= 9; ++n) {
                const Instance g = random_instance(kind, n, 100 * s + n);
                const Tour a = brute_force(g), b = held_karp(g);
                check_tour(g, a);
                check_tour(g, b);
                CHECK_NEAR(a.cost, b.cost);
            }
}
TEST(held_karp, limits_are_explicit) {
    CHECK(held_karp_bytes(18) == std::size_t{17} * 131072 * 9);
    CHECK_THROWS(held_karp(random_instance(0, 21, 1)), Unsupported);
    CHECK_THROWS(held_karp(random_instance(0, 25, 1), {}, 100), Unsupported);
    CHECK_THROWS(held_karp(random_instance(0, 20, 1), Deadline(1)), Timeout);
}
