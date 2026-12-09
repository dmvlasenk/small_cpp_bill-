#include "shopping_list.h"
#include "test_framework.h"

using namespace bill;

TEST(product_fields) {
    const Product product = Product::create("Apples", 3.5, 1.5, "kg");
    CHECK_EQ(product.name(), std::string("Apples"));
    CHECK_NEAR(product.unitPrice(), 3.5, 1e-9);
    CHECK_NEAR(product.quantity(), 1.5, 1e-9);
    CHECK_EQ(product.unit(), std::string("kg"));
    CHECK_NEAR(product.totalPrice(), 5.25, 1e-9);
}

TEST(product_total_price_ignores_unit) {
    CHECK_NEAR(Product::create("Apples", 3.5, 1.5, "kg").totalPrice(), 5.25, 1e-9);
    CHECK_NEAR(Product::create("Pen", 0.0, 3, "").totalPrice(), 0.0, 1e-9);
}

TEST(product_negative_quantity_throws) {
    CHECK_THROWS(Product::create("Apples", 3.5, -0.5, "kg"));
}

TEST(product_negative_price_throws) {
    CHECK_THROWS(Product::create("Milk", -1.0, 1, ""));
}

TEST(list_empty_total_is_zero) {
    ShoppingList list;
    CHECK(list.products().empty());
    CHECK_NEAR(list.total(), 0.0, 1e-9);
}

TEST(list_total_sums_total_prices) {
    ShoppingList list;
    list.add(Product::create("Milk", 2.2, 2, "l"));
    list.add(Product::create("Bread", 1.8, 1, ""));
    CHECK_EQ(list.products().size(), std::size_t(2));
    CHECK_NEAR(list.total(), 6.2, 1e-9);
}
