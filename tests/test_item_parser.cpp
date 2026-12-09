#include "item_parser.h"
#include "test_framework.h"

using namespace bill;

namespace {
const CommaSeparatedItemParser parser;
}

TEST(parser_reads_three_fields) {
    Item item = parser.parse("Milk, 2.20, 2l");
    CHECK_EQ(item.name(), std::string("Milk"));
    CHECK_NEAR(item.unitPrice(), 2.20, 1e-9);
    CHECK_NEAR(item.quantity().value(), 2.0, 1e-9);
    CHECK_EQ(item.quantity().unit(), std::string("l"));
    CHECK_NEAR(item.totalPrice(), 4.40, 1e-9);
}

TEST(parser_trims_fields) {
    Item item = parser.parse("  Bread , 1.80 , 1 \r");
    CHECK_EQ(item.name(), std::string("Bread"));
    CHECK_NEAR(item.unitPrice(), 1.80, 1e-9);
    CHECK_NEAR(item.quantity().value(), 1.0, 1e-9);
    CHECK_EQ(item.quantity().unit(), std::string(""));
}

TEST(parser_wrong_field_count) {
    CHECK_THROWS(parser.parse("Milk,2.20"));
    CHECK_THROWS(parser.parse("Milk"));
    CHECK_THROWS(parser.parse("Milk,2.20,2l,extra"));
}

TEST(parser_invalid_price) {
    CHECK_THROWS(parser.parse("Milk,abc,2"));
    CHECK_THROWS(parser.parse("Milk,,2"));
    CHECK_THROWS(parser.parse("Milk,-1,2"));
}

TEST(parser_invalid_quantity) {
    CHECK_THROWS(parser.parse("Milk,2.20,abc"));
    CHECK_THROWS(parser.parse("Milk,2.20,-2"));
}
