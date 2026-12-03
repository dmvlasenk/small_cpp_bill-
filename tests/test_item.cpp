#include "item.h"
#include "test_framework.h"

TEST(item_parse_and_amount) {
    Item item = Item::fromLine("Milk, 2.20, 2l");
    CHECK_NEAR(item.amount(), 4.40, 1e-9);
    CHECK_EQ(item.toLine(), std::string("Milk, 2.20, 2l, 4.40"));
}

TEST(item_fractional_quantity) {
    Item item = Item::fromLine("Apples, 3.50, 1.5kg");
    CHECK_NEAR(item.amount(), 5.25, 1e-9);
    CHECK_EQ(item.toLine(), std::string("Apples, 3.50, 1.5kg, 5.25"));
}

TEST(item_fields_are_trimmed) {
    Item item = Item::fromLine("  Bread , 1.80 , 1 \r");
    CHECK_EQ(item.toLine(), std::string("Bread, 1.80, 1, 1.80"));
}

TEST(item_keeps_original_price_text) {
    // the price is printed as written, the amount with two decimals
    CHECK_EQ(Item::fromLine("Egg,0.3,10").toLine(), std::string("Egg, 0.3, 10, 3.00"));
}

TEST(item_zero_price) {
    CHECK_NEAR(Item::fromLine("Gift,0,5").amount(), 0.0, 1e-9);
}

TEST(item_amount_is_rounded_in_output) {
    CHECK_EQ(Item::fromLine("X,0.333,3").toLine(), std::string("X, 0.333, 3, 1.00"));
}

TEST(item_wrong_field_count) {
    CHECK_THROWS(Item::fromLine("Milk,2.20"));
    CHECK_THROWS(Item::fromLine("Milk"));
    CHECK_THROWS(Item::fromLine("Milk,2.20,2l,extra"));
}

TEST(item_invalid_price) {
    CHECK_THROWS(Item::fromLine("Milk,abc,2"));
    CHECK_THROWS(Item::fromLine("Milk,2.20abc,2"));
    CHECK_THROWS(Item::fromLine("Milk,,2"));
    CHECK_THROWS(Item::fromLine("Milk,-1,2"));
}

TEST(item_invalid_quantity) {
    CHECK_THROWS(Item::fromLine("Milk,2.20,abc"));
    CHECK_THROWS(Item::fromLine("Milk,2.20,-2"));
}
