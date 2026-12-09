#include "shopping_list.h"
#include "test_framework.h"

using namespace bill;

TEST(quantity_keeps_value_and_unit) {
    Quantity q(1.5, "kg");
    CHECK_NEAR(q.value(), 1.5, 1e-9);
    CHECK_EQ(q.unit(), std::string("kg"));
}

TEST(quantity_negative_throws) {
    CHECK_THROWS(Quantity(-0.5, "kg"));
}

TEST(item_fields) {
    Item item("Apples", 3.5, Quantity(1.5, "kg"));
    CHECK_EQ(item.name(), std::string("Apples"));
    CHECK_NEAR(item.unitPrice(), 3.5, 1e-9);
    CHECK_NEAR(item.quantity().value(), 1.5, 1e-9);
    CHECK_EQ(item.quantity().unit(), std::string("kg"));
}

TEST(item_total_price_ignores_unit) {
    CHECK_NEAR(Item("Apples", 3.5, Quantity(1.5, "kg")).totalPrice(), 5.25, 1e-9);
    CHECK_NEAR(Item("Pen", 0.0, Quantity(3, "")).totalPrice(), 0.0, 1e-9);
}

TEST(item_negative_price_throws) {
    CHECK_THROWS(Item("Milk", -1.0, Quantity(1, "")));
}

TEST(list_empty_total_is_zero) {
    ShoppingList list;
    CHECK(list.items().empty());
    CHECK_NEAR(list.total(), 0.0, 1e-9);
}

TEST(list_total_sums_total_prices) {
    ShoppingList list;
    list.add(Item("Milk", 2.2, Quantity(2, "l")));
    list.add(Item("Bread", 1.8, Quantity(1, "")));
    CHECK_EQ(list.items().size(), std::size_t(2));
    CHECK_NEAR(list.total(), 6.2, 1e-9);
}
