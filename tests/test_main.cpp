// Usage: routeopt_tests [suite]
#include <iostream>
#include "test_framework.h"

static long checks = 0, failures = 0;
std::vector<TestCase>& registry() { static std::vector<TestCase> r; return r; }
void check(bool ok, const char* expr, const char* file, int line) {
    ++checks;
    if (!ok) { ++failures; std::cout << "    FAILED " << file << ':' << line << "  " << expr << '\n'; }
}

int main(int argc, char** argv) {
    const std::string only = argc > 1 ? argv[1] : "";
    int ran = 0, failed = 0;
    for (const auto& t : registry()) {
        if (!only.empty() && t.suite != only) continue;
        const long before = failures;
        try { t.body(); }
        catch (const std::exception& e) { ++failures; std::cout << "    EXCEPTION " << e.what() << '\n'; }
        const bool ok = failures == before;
        std::cout << (ok ? "[PASS] " : "[FAIL] ") << t.suite << '.' << t.name << '\n';
        ++ran;
        failed += !ok;
    }
    std::cout << ran << " tests, " << checks << " checks, " << failed << " failed\n";
    return failed || ran == 0;
}
