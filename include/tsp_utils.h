// Input parsing, validation and independent tour checking.
#pragma once
#include <iosfwd>
#include <string>
#include "tsp_types.h"

namespace tsp {

constexpr double kRelTol = 1e-9;   // tolerance = kRelTol * max(1, largest distance)
constexpr int kMaxCities = 5000;   // the matrix alone is 200 MB at this size

Instance read_instance(std::istream& in);        // throws InvalidInput
Instance load_instance(const std::string& path); // throws InvalidInput

// Shape, finite, nonnegative, zero diagonal, positive off-diagonal, symmetric.
void validate_instance(const Instance& g);       // throws InvalidInput

struct MetricReport {
    bool is_metric = true;
    double worst_violation = 0.0;  // max of d(i,j) - d(i,k) - d(k,j), if positive
    int i = -1, k = -1, j = -1;
};
MetricReport check_metric(const Instance& g);    // O(n^3) triangle test

double tolerance(const Instance& g);
double tour_cost(const Instance& g, const std::vector<int>& order);
// Empty string if valid, otherwise the reason it is not.
std::string tour_error(const Instance& g, const std::vector<int>& order);

}  // namespace tsp
