#include "quantity.h"
#include "test_framework.h"

TEST(quantity_integer_without_unit) {
    Quantity q = Quantity::parse("3");
    CHECK_NEAR(q.value(), 3.0, 1e-9);
    CHECK_EQ(q.unit(), std::string(""));
}

TEST(quantity_with_unit) {
    Quantity q = Quantity::parse("2l");
    CHECK_NEAR(q.value(), 2.0, 1e-9);
    CHECK_EQ(q.unit(), std::string("l"));
}

TEST(quantity_fraction_with_unit) {
    Quantity q = Quantity::parse("0.5kg");
    CHECK_NEAR(q.value(), 0.5, 1e-9);
    CHECK_EQ(q.unit(), std::string("kg"));
}

TEST(quantity_space_before_unit) {
    Quantity q = Quantity::parse("1.5 kg");
    CHECK_NEAR(q.value(), 1.5, 1e-9);
    CHECK_EQ(q.unit(), std::string("kg"));
}

TEST(quantity_zero_is_allowed) {
    CHECK_NEAR(Quantity::parse("0").value(), 0.0, 1e-9);
}

TEST(quantity_invalid) {
    CHECK_THROWS(Quantity::parse(""));
    CHECK_THROWS(Quantity::parse("abc"));
    CHECK_THROWS(Quantity::parse("kg2"));
}

TEST(quantity_negative) {
    CHECK_THROWS(Quantity::parse("-1"));
    CHECK_THROWS(Quantity::parse("-0.5kg"));
}

TEST(trim_removes_whitespace) {
    CHECK_EQ(Quantity::trim("  abc \t\r\n"), std::string("abc"));
    CHECK_EQ(Quantity::trim("a b"), std::string("a b"));
    CHECK_EQ(Quantity::trim(""), std::string(""));
    CHECK_EQ(Quantity::trim(" \t "), std::string(""));
}
