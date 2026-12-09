#include "test_framework.h"
#include "value_parsers.h"

using namespace bill;

TEST(quantity_integer_without_unit) {
    Quantity q = parseQuantity("3");
    CHECK_NEAR(q.value(), 3.0, 1e-9);
    CHECK_EQ(q.unit(), std::string(""));
}

TEST(quantity_with_unit) {
    Quantity q = parseQuantity("2l");
    CHECK_NEAR(q.value(), 2.0, 1e-9);
    CHECK_EQ(q.unit(), std::string("l"));
}

TEST(quantity_fraction_with_unit) {
    Quantity q = parseQuantity("0.5kg");
    CHECK_NEAR(q.value(), 0.5, 1e-9);
    CHECK_EQ(q.unit(), std::string("kg"));
}

TEST(quantity_space_before_unit) {
    Quantity q = parseQuantity("1.5 kg");
    CHECK_NEAR(q.value(), 1.5, 1e-9);
    CHECK_EQ(q.unit(), std::string("kg"));
}

TEST(quantity_zero_is_allowed) {
    CHECK_NEAR(parseQuantity("0").value(), 0.0, 1e-9);
}

TEST(quantity_invalid) {
    CHECK_THROWS(parseQuantity(""));
    CHECK_THROWS(parseQuantity("abc"));
    CHECK_THROWS(parseQuantity("kg2"));
}

TEST(quantity_negative) {
    CHECK_THROWS(parseQuantity("-1"));
    CHECK_THROWS(parseQuantity("-0.5kg"));
}

TEST(price_valid) {
    CHECK_NEAR(parsePrice("2.20"), 2.2, 1e-9);
    CHECK_NEAR(parsePrice("0"), 0.0, 1e-9);
}

TEST(price_invalid) {
    CHECK_THROWS(parsePrice("abc"));
    CHECK_THROWS(parsePrice("2.20abc"));
    CHECK_THROWS(parsePrice(""));
    CHECK_THROWS(parsePrice("-1"));
}
