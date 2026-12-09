#include "shopping_list.h"
#include "test_framework.h"

using namespace bill;

TEST(price_keeps_value_and_text) {
    Price p(0.3, "0.3");
    CHECK_NEAR(p.value(), 0.3, 1e-9);
    CHECK_EQ(p.text(), std::string("0.3"));
}

TEST(price_negative_throws) {
    CHECK_THROWS(Price(-1.0, "-1"));
}

TEST(quantity_negative_throws) {
    CHECK_THROWS(Quantity(-0.5, "kg", "-0.5kg"));
}

TEST(item_amount_ignores_unit) {
    Item item("Apples", Price(3.5, "3.50"), Quantity(1.5, "kg", "1.5kg"));
    CHECK_NEAR(item.amount(), 5.25, 1e-9);
    CHECK_EQ(item.name(), std::string("Apples"));
}

TEST(list_empty_total_is_zero) {
    ShoppingList list;
    CHECK(list.items().empty());
    CHECK_NEAR(list.total(), 0.0, 1e-9);
}

TEST(list_total_sums_amounts) {
    ShoppingList list;
    list.add(Item("Milk", Price(2.2, "2.20"), Quantity(2, "l", "2l")));
    list.add(Item("Bread", Price(1.8, "1.80"), Quantity(1, "", "1")));
    CHECK_EQ(list.items().size(), std::size_t(2));
    CHECK_NEAR(list.total(), 6.2, 1e-9);
}
