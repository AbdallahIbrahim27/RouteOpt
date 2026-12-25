// Minimal test framework plus shared instance builders.
#pragma once
#include <algorithm>
#include <cmath>
#include <functional>
#include <random>
#include <sstream>
#include <string>
#include <utility>
#include <vector>
#include "tsp_utils.h"

struct TestCase { std::string suite, name; std::function<void()> body; };
std::vector<TestCase>& registry();
void check(bool ok, const char* expr, const char* file, int line);

struct Register {
    Register(const char* s, const char* n, std::function<void()> f) { registry().push_back({s, n, std::move(f)}); }
};
#define TEST(suite, name)                                          \
    static void suite##_##name();                                  \
    static Register reg_##suite##_##name(#suite, #name, suite##_##name); \
    static void suite##_##name()
#define CHECK(e) check(static_cast<bool>(e), #e, __FILE__, __LINE__)
#define CHECK_NEAR(a, b) check(std::fabs((a) - (b)) <= 1e-7, #a " ~= " #b, __FILE__, __LINE__)
#define CHECK_THROWS(e, T)                                         \
    do { bool hit = false; try { (void)(e); } catch (const T&) { hit = true; } \
         check(hit, #e " throws " #T, __FILE__, __LINE__); } while (0)

using Points = std::vector<std::pair<double, double>>;

inline tsp::Instance matrix(int n, std::vector<double> d) { return tsp::Instance{n, std::move(d)}; }

inline tsp::Instance euclid(const Points& p) {
    const int n = static_cast<int>(p.size());
    tsp::Instance g{n, std::vector<double>(static_cast<std::size_t>(n) * n)};
    for (int i = 0; i < n; ++i)
        for (int j = 0; j < n; ++j)
            g.d[i * n + j] = std::sqrt((p[i].first - p[j].first) * (p[i].first - p[j].first) +
                                       (p[i].second - p[j].second) * (p[i].second - p[j].second));
    return g;
}

// kind: 0 uniform, 1 clustered, 2 grid, 3 random non-metric matrix
inline tsp::Instance random_instance(int kind, int n, unsigned seed) {
    std::mt19937 rng(seed);
    std::uniform_real_distribution<double> U(0, 100);
    if (kind == 3) {
        tsp::Instance g{n, std::vector<double>(static_cast<std::size_t>(n) * n)};
        for (int i = 0; i < n; ++i)
            for (int j = i + 1; j < n; ++j) g.d[i * n + j] = g.d[j * n + i] = 1 + U(rng);
        return g;
    }
    Points p;
    const Points centers{{U(rng), U(rng)}, {U(rng), U(rng)}, {U(rng), U(rng)}};
    std::normal_distribution<double> N(0, 3);
    if (kind == 2) {
        for (int x = 0; x < 5; ++x) for (int y = 0; y < 5; ++y) p.push_back({10.0 * x, 10.0 * y});
        std::shuffle(p.begin(), p.end(), rng);
        p.resize(n);
    }
    while (static_cast<int>(p.size()) < n)
        p.push_back(kind == 0 ? std::make_pair(U(rng), U(rng))
                              : std::make_pair(centers[p.size() % 3].first + N(rng),
                                               centers[p.size() % 3].second + N(rng)));
    return euclid(p);
}

// Star around the depot (weight 1), cheap leaf path 1-3-5-..-2-4-.. (weight 2),
// every other leaf pair weight M. Needs n >= 6. See docs/correctness_proofs.md.
inline tsp::Instance adversarial_star(int n, double M) {
    tsp::Instance g{n, std::vector<double>(static_cast<std::size_t>(n) * n, M)};
    std::vector<int> path;
    for (int v = 1; v < n; v += 2) path.push_back(v);
    for (int v = 2; v < n; v += 2) path.push_back(v);
    for (int v = 0; v < n; ++v) { g.d[v * n + v] = 0; if (v) g.d[v] = g.d[v * n] = 1; }
    for (std::size_t i = 0; i + 1 < path.size(); ++i)
        g.d[path[i] * n + path[i + 1]] = g.d[path[i + 1] * n + path[i]] = 2;
    return g;
}

inline void check_tour(const tsp::Instance& g, const tsp::Tour& t) {
    CHECK(tsp::tour_error(g, t.order).empty());
    // Recomputed here, not with tsp::tour_cost, so the check is independent.
    double sum = 0;
    int from = 0;
    for (std::size_t i = 1; i < t.order.size(); ++i) { sum += g.d[from * g.n + t.order[i]]; from = t.order[i]; }
    sum += g.d[from * g.n];
    CHECK_NEAR(sum, t.cost);
}
