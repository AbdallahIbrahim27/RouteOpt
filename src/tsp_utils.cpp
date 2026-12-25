#include "tsp_utils.h"
#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <sstream>

namespace tsp {
namespace {

std::string cell(int i, int j) {
    return "d[" + std::to_string(i) + "][" + std::to_string(j) + "]";
}

// Next line that is neither blank nor a '#' comment.
bool next_line(std::istream& in, std::string& line) {
    while (std::getline(in, line)) {
        const auto p = line.find_first_not_of(" \t\r");
        if (p != std::string::npos && line[p] != '#') return true;
    }
    return false;
}

}  // namespace

Instance read_instance(std::istream& in) {
    std::string line, token;
    if (!next_line(in, line)) throw InvalidInput("empty input");
    std::istringstream head(line);
    long long n = 0;
    if (!(head >> n) || (head >> token))
        throw InvalidInput("first data line must contain only the number of cities");
    if (n < 1 || n > kMaxCities)
        throw InvalidInput("number of cities must be between 1 and " +
                           std::to_string(kMaxCities));
    Instance g;
    g.n = static_cast<int>(n);
    g.d.reserve(static_cast<std::size_t>(n * n));
    for (int i = 0; i < g.n; ++i) {
        if (!next_line(in, line))
            throw InvalidInput("expected " + std::to_string(n) + " matrix rows, found " +
                               std::to_string(i));
        std::istringstream row(line);
        int count = 0;
        while (row >> token) {
            char* end = nullptr;
            const double x = std::strtod(token.c_str(), &end);  // accepts nan/inf
            if (*end != '\0') throw InvalidInput("not a number: '" + token + "'");
            g.d.push_back(x);
            ++count;
        }
        if (count != g.n)
            throw InvalidInput("row " + std::to_string(i) + " has " +
                               std::to_string(count) + " values, expected " +
                               std::to_string(n));
    }
    if (next_line(in, line)) throw InvalidInput("unexpected data after the matrix");
    return g;
}

Instance load_instance(const std::string& path) {
    std::ifstream in(path);
    if (!in) throw InvalidInput("cannot open input file: " + path);
    return read_instance(in);
}

double tolerance(const Instance& g) {
    double largest = 1.0;
    for (double x : g.d) largest = std::max(largest, x);
    return kRelTol * largest;
}

void validate_instance(const Instance& g) {
    if (g.n < 1 || g.d.size() != static_cast<std::size_t>(g.n) * g.n)
        throw InvalidInput("matrix dimensions do not match the number of cities");
    for (int i = 0; i < g.n; ++i)
        for (int j = 0; j < g.n; ++j) {
            const double x = g.at(i, j);
            if (!std::isfinite(x)) throw InvalidInput(cell(i, j) + " is not finite");
            if (x < 0) throw InvalidInput(cell(i, j) + " is negative");
            if (i == j && x != 0) throw InvalidInput(cell(i, j) + " must be zero");
            if (i != j && x == 0)
                throw InvalidInput(cell(i, j) + " is zero but locations must be distinct");
        }
    const double tol = tolerance(g);
    for (int i = 0; i < g.n; ++i)
        for (int j = i + 1; j < g.n; ++j)
            if (std::fabs(g.at(i, j) - g.at(j, i)) > tol)
                throw InvalidInput("matrix is not symmetric at " + cell(i, j));
}

MetricReport check_metric(const Instance& g) {
    MetricReport r;
    for (int i = 0; i < g.n; ++i)
        for (int k = 0; k < g.n; ++k) {
            const double ik = g.at(i, k);
            for (int j = i + 1; j < g.n; ++j) {
                const double excess = g.at(i, j) - ik - g.at(k, j);
                if (excess > r.worst_violation) {
                    r.worst_violation = excess;
                    r.i = i; r.k = k; r.j = j;
                }
            }
        }
    r.is_metric = r.worst_violation <= tolerance(g);
    return r;
}

double tour_cost(const Instance& g, const std::vector<int>& order) {
    double cost = 0.0;
    for (std::size_t p = 0; p < order.size(); ++p)
        cost += g.at(order[p], order[(p + 1) % order.size()]);
    return cost;
}

std::string tour_error(const Instance& g, const std::vector<int>& order) {
    if (static_cast<int>(order.size()) != g.n) return "wrong number of cities";
    if (order[0] != 0) return "tour does not start at the depot";
    std::vector<char> seen(g.n, 0);
    for (int c : order) {
        if (c < 0 || c >= g.n) return "city out of range";
        if (seen[c]) return "city visited twice";
        seen[c] = 1;
    }
    return "";
}

}  // namespace tsp
