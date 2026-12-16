#include "test_framework.h"
#include "string_utils.h"

using namespace bill;

TEST(trim_removes_whitespace) {
    CHECK_EQ(trim("  abc \t\r\n"), std::string("abc"));
    CHECK_EQ(trim("a b"), std::string("a b"));
    CHECK_EQ(trim(""), std::string(""));
    CHECK_EQ(trim(" \t "), std::string(""));
}
