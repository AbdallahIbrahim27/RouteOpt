// Shared data types for all four TSP solvers.
#pragma once
#include <chrono>
#include <cstddef>
#include <stdexcept>
#include <string>
#include <vector>

namespace tsp {

// Dense symmetric distance matrix, stored row by row: 8*n*n bytes.
struct Instance {
    int n = 0;
    std::vector<double> d;
    double at(int i, int j) const { return d[static_cast<std::size_t>(i) * n + j]; }
    std::size_t matrix_bytes() const { return d.size() * sizeof(double); }
};

// `order` lists each city once and starts with depot 0; the return edge to 0
// is implicit in `order` and included in `cost`.
struct Tour {
    std::vector<int> order;
    double cost = 0.0;
    std::size_t aux_bytes = 0;  // calculated main working arrays, without the matrix
    double mst_weight = -1.0;   // set only by the MST solver (a lower bound on OPT)
};

struct InvalidInput : std::runtime_error { using std::runtime_error::runtime_error; };
struct Unsupported : std::runtime_error { using std::runtime_error::runtime_error; };
struct Timeout : std::runtime_error { using std::runtime_error::runtime_error; };

// Cooperative time limit, polled by the two exponential solvers.
class Deadline {
public:
    Deadline() = default;  // no limit
    explicit Deadline(double ms)
        : active_(true),
          end_(Clock::now() + std::chrono::duration_cast<Clock::duration>(
                                  std::chrono::duration<double, std::milli>(ms))) {}
    void check() const {
        if (active_ && Clock::now() >= end_) throw Timeout("time limit exceeded");
    }

private:
    using Clock = std::chrono::steady_clock;
    bool active_ = false;
    Clock::time_point end_{};
};

}  // namespace tsp
