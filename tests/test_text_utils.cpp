#include "test_framework.h"
#include "text_utils.h"

using namespace bill;

TEST(trim_removes_whitespace) {
    CHECK_EQ(trim("  abc \t\r\n"), std::string("abc"));
    CHECK_EQ(trim("a b"), std::string("a b"));
    CHECK_EQ(trim(""), std::string(""));
    CHECK_EQ(trim(" \t "), std::string(""));
}

TEST(split_and_trim_fields) {
    const auto fields = splitAndTrim("  Bread , 1.80 , 1 \r", ',');
    CHECK_EQ(fields.size(), std::size_t(3));
    CHECK_EQ(fields[0], std::string("Bread"));
    CHECK_EQ(fields[1], std::string("1.80"));
    CHECK_EQ(fields[2], std::string("1"));
}

TEST(split_and_trim_empty_fields) {
    CHECK_EQ(splitAndTrim("a,,b", ',').size(), std::size_t(3));
    CHECK_EQ(splitAndTrim("", ',').size(), std::size_t(0));
}
