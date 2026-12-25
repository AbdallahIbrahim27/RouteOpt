#include "brute_force.h"
#include <algorithm>
#include "test_framework.h"
using namespace tsp;

TEST(brute_force, one_two_three_cities) {
    CHECK(brute_force(matrix(1, {0})).cost == 0);
    CHECK_NEAR(brute_force(matrix(2, {0, 7, 7, 0})).cost, 14);
    const Tour t = brute_force(matrix(3, {0, 3, 4, 3, 0, 5, 4, 5, 0}));
    CHECK_NEAR(t.cost, 12);
    CHECK((t.order == std::vector<int>{0, 1, 2}));
}
TEST(brute_force, known_optimum_square) {   // crossing order given on purpose
    const Tour t = brute_force(euclid({{0, 0}, {1, 1}, {1, 0}, {0, 1}}));
    CHECK_NEAR(t.cost, 4);
    CHECK((t.order == std::vector<int>{0, 2, 1, 3}));
}
TEST(brute_force, ties_pick_first_lexicographic) {
    const Instance g = matrix(4, {0, 1, 1, 1, 1, 0, 1, 1, 1, 1, 0, 1, 1, 1, 1, 0});
    CHECK((brute_force(g).order == std::vector<int>{0, 1, 2, 3}));
}
TEST(brute_force, matches_next_permutation_enumeration) {  // checks the oracle itself
    for (int kind = 0; kind < 4; ++kind)
        for (unsigned s = 1; s <= 5; ++s)
            for (int n = 2; n <= 8; ++n) {
                const Instance g = random_instance(kind, n, s);
                std::vector<int> p(n);
                for (int i = 0; i < n; ++i) p[i] = i;
                double best = 1e300;
                do {
                    double c = g.at(p[n - 1], 0);
                    for (int i = 1; i < n; ++i) c += g.at(p[i - 1], p[i]);
                    best = std::min(best, c);
                } while (std::next_permutation(p.begin() + 1, p.end()));
                const Tour t = brute_force(g);
                check_tour(g, t);
                CHECK_NEAR(t.cost, best);
            }
}
TEST(brute_force, limits_are_explicit) {
    CHECK_THROWS(brute_force(random_instance(0, 14, 1)), Unsupported);
    CHECK_THROWS(brute_force(random_instance(0, 13, 1), Deadline(20)), Timeout);
}
