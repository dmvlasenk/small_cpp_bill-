#include "shopping_list_report.h"
#include "test_framework.h"

#include <sstream>

using namespace bill;

namespace {

std::string formatted(const ShoppingList& list) {
    std::ostringstream os;
    ShoppingListReport().write(list, os);
    return os.str();
}

}  // namespace

TEST(report_empty_list) {
    CHECK_EQ(formatted(ShoppingList()), std::string("Total: 0.00\n"));
}

TEST(report_products_and_total) {
    ShoppingList list;
    list.add(Product::create("Milk", 2.2, 2, "l"));
    list.add(Product::create("Apples", 3.5, 1.5, "kg"));
    list.add(Product::create("Bread", 1.8, 1, ""));
    CHECK_EQ(formatted(list), std::string("Milk, 2.20, 2l, 4.40\n"
                                          "Apples, 3.50, 1.5kg, 5.25\n"
                                          "Bread, 1.80, 1, 1.80\n"
                                          "Total: 11.45\n"));
}

TEST(report_price_with_two_decimals) {
    ShoppingList list;
    list.add(Product::create("Egg", 0.3, 10, ""));
    list.add(Product::create("Pen", 0, 3, "pcs"));
    CHECK_EQ(formatted(list), std::string("Egg, 0.30, 10, 3.00\n"
                                          "Pen, 0.00, 3pcs, 0.00\n"
                                          "Total: 3.00\n"));
}

TEST(report_rounds_total_price) {
    ShoppingList list;
    list.add(Product::create("X", 0.333, 3, ""));
    CHECK_EQ(formatted(list), std::string("X, 0.33, 3, 1.00\nTotal: 1.00\n"));
}

TEST(report_does_not_change_stream_state) {
    std::ostringstream os;
    ShoppingListReport().write(ShoppingList(), os);
    os << 1.5;
    CHECK_EQ(os.str(), std::string("Total: 0.00\n1.5"));
}
