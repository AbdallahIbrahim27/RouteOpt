// Command-line interface. Input format and JSON fields are documented in README.md.
#include <algorithm>
#include <chrono>
#include <cmath>
#include <functional>
#include <iomanip>
#include <iostream>
#include <map>
#include <sstream>
#include "brute_force.h"
#include "held_karp.h"
#include "mst_double_tree.h"
#include "nearest_neighbor.h"
#include "tsp_utils.h"
#ifdef _WIN32
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#include <psapi.h>
#else
#include <sys/resource.h>
#endif

using namespace tsp;

namespace {

enum Exit { kOk = 0, kInternal = 1, kUsage = 2, kInvalid = 3, kUnsupported = 4, kTimeout = 5 };

const std::vector<std::string> kAlgorithms = {"brute-force", "held-karp",
                                              "mst-double-tree", "nearest-neighbor"};

struct Options {
    std::string algorithm, input;
    bool json = false, validate_only = false, version = false;
    double timeout_ms = 60000, min_batch_ms = 0;
    int warmup = 0, max_n = 0;
};

// Peak resident memory of this whole process so far, in KiB.
long long peak_rss_kb() {
#ifdef _WIN32
    PROCESS_MEMORY_COUNTERS pmc{};
    if (!GetProcessMemoryInfo(GetCurrentProcess(), &pmc, sizeof pmc)) return -1;
    return static_cast<long long>(pmc.PeakWorkingSetSize / 1024);
#else
    rusage u{};
    return getrusage(RUSAGE_SELF, &u) == 0 ? u.ru_maxrss : -1;
#endif
}

std::string quote(const std::string& s) {
    std::ostringstream o;
    o << '"';
    for (unsigned char c : s) {
        if (c == '"' || c == '\\') o << '\\' << c;
        else if (c < 0x20) o << "\\u" << std::hex << std::setw(4) << std::setfill('0') << int(c)
                             << std::dec;
        else o << c;
    }
    o << '"';
    return o.str();
}

std::string num(double x) {
    std::ostringstream o;
    o << std::setprecision(17) << x;
    return o.str();
}

struct Record {
    std::string algorithm, status = "ok", error;
    int n = 0;
    Tour tour;
    bool has_result = false, tour_valid = false;
    double recomputed = 0, runtime_ms = 0;
    long long iterations = 0, rss_before = -1, rss_after = -1;
    MetricReport metric;
    bool metric_known = false;
};

Record solve(const Instance& g, const std::string& name, const Options& opt,
             const MetricReport& metric) {
    Record r;
    r.algorithm = name;
    r.n = g.n;
    r.metric = metric;
    r.metric_known = true;
    const Deadline deadline(opt.timeout_ms);
    std::function<Tour()> run;
    if (name == "brute-force")
        run = [&] { return brute_force(g, deadline, opt.max_n ? opt.max_n : kBruteForceMaxN); };
    else if (name == "held-karp")
        run = [&] { return held_karp(g, deadline, opt.max_n ? opt.max_n : kHeldKarpMaxN); };
    else if (name == "mst-double-tree")
        run = [&] { return mst_double_tree(g); };
    else
        run = [&] { return nearest_neighbor(g); };

    using Clock = std::chrono::steady_clock;
    r.rss_before = peak_rss_kb();
    try {
        for (int i = 0; i < opt.warmup; ++i) run();
        // Timed region: solver calls only. Very fast calls are repeated until
        // min_batch_ms has passed and the mean per call is reported.
        const auto start = Clock::now();
        double elapsed = 0;
        do {
            r.tour = run();
            ++r.iterations;
            elapsed = std::chrono::duration<double, std::milli>(Clock::now() - start).count();
        } while (elapsed < opt.min_batch_ms);
        r.runtime_ms = elapsed / static_cast<double>(r.iterations);
        r.rss_after = peak_rss_kb();
        r.has_result = true;
        const std::string why = tour_error(g, r.tour.order);
        r.tour_valid = why.empty();
        if (r.tour_valid) r.recomputed = tour_cost(g, r.tour.order);
        if (!r.tour_valid || std::fabs(r.recomputed - r.tour.cost) > tolerance(g) * g.n) {
            r.status = "internal_error";
            r.error = r.tour_valid ? "reported cost differs from recomputed cost" : why;
        }
    } catch (const Timeout& e) {
        r.status = "timeout";
        r.error = e.what();
    } catch (const Unsupported& e) {
        r.status = "unsupported";
        r.error = e.what();
    } catch (const std::bad_alloc&) {
        r.status = "unsupported";
        r.error = "not enough memory";
    }
    return r;
}

void print_json(const Record& r) {
    std::ostream& o = std::cout;
    o << "{\"algorithm\":" << quote(r.algorithm) << ",\"status\":" << quote(r.status)
      << ",\"n\":" << (r.n ? std::to_string(r.n) : "null");
    if (r.has_result) {
        o << ",\"tour\":[";
        for (int c : r.tour.order) o << c << ',';
        o << "0],\"cost\":" << num(r.tour.cost) << ",\"cost_recomputed\":" << num(r.recomputed)
          << ",\"tour_valid\":" << (r.tour_valid ? "true" : "false")
          << ",\"runtime_ms\":" << num(r.runtime_ms) << ",\"iterations\":" << r.iterations
          << ",\"aux_bytes\":" << r.tour.aux_bytes
          << ",\"mst_weight\":" << (r.tour.mst_weight < 0 ? "null" : num(r.tour.mst_weight));
    } else {
        o << ",\"tour\":null,\"cost\":null,\"cost_recomputed\":null,\"tour_valid\":null"
             ",\"runtime_ms\":null,\"iterations\":null,\"aux_bytes\":null,\"mst_weight\":null";
    }
    const auto rss = [](long long kb) { return kb < 0 ? std::string("null") : std::to_string(kb); };
    o << ",\"peak_rss_before_kb\":" << rss(r.rss_before)
      << ",\"peak_rss_kb\":" << rss(r.rss_after);
    if (r.metric_known) {
        const bool exact = r.algorithm == "brute-force" || r.algorithm == "held-karp";
        const char* guarantee = exact ? "\"optimal\""
                                : r.algorithm == "mst-double-tree" && r.metric.is_metric
                                    ? "\"cost <= 2*OPT\"" : "null";
        o << ",\"is_metric\":" << (r.metric.is_metric ? "true" : "false")
          << ",\"worst_triangle_violation\":" << num(r.metric.worst_violation)
          << ",\"guarantee_applies\":" << (std::string(guarantee) == "null" ? "false" : "true")
          << ",\"guarantee\":" << guarantee;
    } else {
        o << ",\"is_metric\":null,\"worst_triangle_violation\":null"
             ",\"guarantee_applies\":null,\"guarantee\":null";
    }
    o << ",\"error\":" << (r.error.empty() ? "null" : quote(r.error)) << "}";
}

void print_text(const Record& r) {
    std::cout << r.algorithm << ": " << r.status;
    if (!r.error.empty()) std::cout << " (" << r.error << ")";
    std::cout << '\n';
    if (!r.has_result) return;
    std::cout << "  cost    " << std::setprecision(10) << r.tour.cost << "\n  tour    ";
    for (int c : r.tour.order) std::cout << c << " -> ";
    std::cout << "0\n  runtime " << r.runtime_ms << " ms\n  metric  "
              << (r.metric.is_metric ? "yes" : "no");
    if (r.algorithm == "mst-double-tree")
        std::cout << (r.metric.is_metric ? " (cost <= 2*OPT guaranteed)"
                                         : " (2-approximation guarantee does NOT apply)");
    std::cout << '\n';
}

const char* kUsageText =
    "usage: routeopt --algorithm NAME --input FILE [options]\n"
    "  NAME: brute-force | held-karp | mst-double-tree | nearest-neighbor | all\n"
    "  --json              machine-readable output\n"
    "  --validate          only check the input matrix\n"
    "  --timeout-ms X      time limit per algorithm, warm-up included (default 60000)\n"
    "  --max-n N           override the size limit of the exact solvers\n"
    "  --warmup K          untimed solver calls before measuring (default 0)\n"
    "  --min-batch-ms X    repeat fast calls for at least X ms, report the mean\n"
    "  --version           compiler and flags\n"
    "exit codes: 0 ok, 1 internal error, 2 usage, 3 invalid input, 4 unsupported, 5 timeout\n";

Options parse(int argc, char** argv) {
    Options o;
    const auto number = [](const std::string& key, const std::string& text) {
        std::size_t used = 0;
        double x = -1;
        try { x = std::stod(text, &used); } catch (const std::exception&) {}
        if (used != text.size() || !std::isfinite(x) || x < 0 || x > 1e9)
            throw std::invalid_argument("bad value for " + key + ": " + text);
        return x;
    };
    for (int i = 1; i < argc; ++i) {
        const std::string a = argv[i];
        if (a == "--json") { o.json = true; continue; }
        if (a == "--validate") { o.validate_only = true; continue; }
        if (a == "--version") { o.version = true; continue; }
        if (i + 1 >= argc) throw std::invalid_argument("unknown option or missing value: " + a);
        const std::string v = argv[++i];
        if (a == "--algorithm") o.algorithm = v;
        else if (a == "--input") o.input = v;
        else if (a == "--timeout-ms") o.timeout_ms = number(a, v);
        else if (a == "--min-batch-ms") o.min_batch_ms = number(a, v);
        else if (a == "--warmup") o.warmup = static_cast<int>(number(a, v));
        else if (a == "--max-n") o.max_n = static_cast<int>(number(a, v));
        else throw std::invalid_argument("unknown option: " + a);
    }
    if (o.version) return o;
    if (o.input.empty()) throw std::invalid_argument("--input is required");
    if (!o.validate_only && o.algorithm != "all" &&
        std::find(kAlgorithms.begin(), kAlgorithms.end(), o.algorithm) == kAlgorithms.end())
        throw std::invalid_argument("unknown or missing --algorithm: " + o.algorithm);
    return o;
}

}  // namespace

int main(int argc, char** argv) {
    Options opt;
    try {
        opt = parse(argc, argv);
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << '\n' << kUsageText;
        return kUsage;
    }
    if (opt.version) {
        std::cout << "{\"compiler\":" << quote(ROUTEOPT_COMPILER) << ",\"flags\":"
                  << quote(ROUTEOPT_FLAGS) << ",\"build\":" << quote(ROUTEOPT_BUILD) << "}\n";
        return kOk;
    }

    Instance g;
    MetricReport metric;
    try {
        g = load_instance(opt.input);
        validate_instance(g);
        metric = check_metric(g);
    } catch (const InvalidInput& e) {
        Record r;
        r.algorithm = opt.validate_only ? "validate" : opt.algorithm;
        r.status = "invalid_input";
        r.error = e.what();
        if (opt.json) { print_json(r); std::cout << '\n'; }
        else std::cerr << "invalid input: " << e.what() << '\n';
        return kInvalid;
    }
    if (opt.validate_only) {
        std::cout << "{\"algorithm\":\"validate\",\"status\":\"ok\",\"n\":" << g.n
                  << ",\"is_metric\":" << (metric.is_metric ? "true" : "false")
                  << ",\"worst_triangle_violation\":" << num(metric.worst_violation) << "}\n";
        return kOk;
    }

    const bool all = opt.algorithm == "all";
    const std::vector<std::string> names = all ? kAlgorithms
                                               : std::vector<std::string>{opt.algorithm};
    int code = kOk;
    if (all && opt.json) std::cout << '[';
    for (std::size_t i = 0; i < names.size(); ++i) {
        const Record r = solve(g, names[i], opt, metric);
        if (opt.json) { std::cout << (i ? "," : ""); print_json(r); }
        else print_text(r);
        // With "all", limits of one algorithm are reported in its own record.
        if (r.status == "internal_error") code = kInternal;
        else if (!all && r.status == "unsupported") code = kUnsupported;
        else if (!all && r.status == "timeout") code = kTimeout;
    }
    if (opt.json) std::cout << (all ? "]\n" : "\n");
    return code;
}
