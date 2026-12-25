#include "test_framework.h"
using namespace tsp;

static Instance parse(const std::string& s) { std::istringstream in(s); return read_instance(in); }

TEST(validation, parses_comments_and_values) {
    const Instance g = parse("# note\n2\n0 1.5\n\n1.5 0\n");
    CHECK(g.n == 2);
    CHECK(g.at(0, 1) == 1.5);
    validate_instance(g);
}
TEST(validation, rejects_bad_dimensions) {
    CHECK_THROWS(parse(""), InvalidInput);
    CHECK_THROWS(parse("0\n"), InvalidInput);
    CHECK_THROWS(parse("-3\n"), InvalidInput);
    CHECK_THROWS(parse("1000000\n"), InvalidInput);
    CHECK_THROWS(parse("2\n0 1\n"), InvalidInput);
    CHECK_THROWS(parse("2\n0 1\n1 0 3\n"), InvalidInput);
    CHECK_THROWS(parse("2\n0 1\n1 0\n5\n"), InvalidInput);
    CHECK_THROWS(parse("2\n0 x\n1 0\n"), InvalidInput);
    CHECK_THROWS(validate_instance(matrix(3, {0, 1, 1, 0})), InvalidInput);
}
TEST(validation, rejects_non_finite) {
    CHECK_THROWS(validate_instance(parse("2\n0 nan\nnan 0\n")), InvalidInput);
    CHECK_THROWS(validate_instance(parse("2\n0 inf\ninf 0\n")), InvalidInput);
}
TEST(validation, rejects_negative) { CHECK_THROWS(validate_instance(matrix(2, {0, -1, -1, 0})), InvalidInput); }
TEST(validation, rejects_nonzero_diagonal) { CHECK_THROWS(validate_instance(matrix(2, {1, 1, 1, 0})), InvalidInput); }
TEST(validation, rejects_asymmetric) { CHECK_THROWS(validate_instance(matrix(2, {0, 1, 2, 0})), InvalidInput); }
TEST(validation, rejects_zero_off_diagonal) { CHECK_THROWS(validate_instance(matrix(2, {0, 0, 0, 0})), InvalidInput); }

TEST(validation, metric_families_are_metric) {
    for (int kind = 0; kind < 3; ++kind)
        for (unsigned s = 1; s <= 10; ++s) {
            const Instance g = random_instance(kind, 15, s);
            validate_instance(g);
            CHECK(check_metric(g).is_metric);
        }
}
TEST(validation, detects_triangle_violation) {
    const MetricReport r = check_metric(matrix(3, {0, 1, 10, 1, 0, 1, 10, 1, 0}));
    CHECK(!r.is_metric);
    CHECK_NEAR(r.worst_violation, 8.0);
    CHECK(r.i == 0 && r.k == 1 && r.j == 2);
    CHECK(!check_metric(adversarial_star(8, 10)).is_metric);
}
TEST(validation, tour_checker_rejects_bad_tours) {
    const Instance g = random_instance(0, 4, 1);
    CHECK(tour_error(g, {0, 2, 1, 3}).empty());
    CHECK(!tour_error(g, {0, 1, 2}).empty());
    CHECK(!tour_error(g, {1, 0, 2, 3}).empty());
    CHECK(!tour_error(g, {0, 1, 1, 3}).empty());
    CHECK(!tour_error(g, {0, 1, 2, 4}).empty());
}
