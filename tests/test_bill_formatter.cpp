#include "bill_formatter.h"
#include "test_framework.h"

#include <sstream>

using namespace bill;

namespace {

std::string formatted(const ShoppingList& list) {
    std::ostringstream os;
    TextBillFormatter().write(list, os);
    return os.str();
}

}  // namespace

TEST(formatter_empty_list) {
    CHECK_EQ(formatted(ShoppingList()), std::string("Total: 0.00\n"));
}

TEST(formatter_items_and_total) {
    ShoppingList list;
    list.add(Item("Milk", 2.2, Quantity(2, "l")));
    list.add(Item("Apples", 3.5, Quantity(1.5, "kg")));
    list.add(Item("Bread", 1.8, Quantity(1, "")));
    CHECK_EQ(formatted(list), std::string("Milk, 2.20, 2l, 4.40\n"
                                          "Apples, 3.50, 1.5kg, 5.25\n"
                                          "Bread, 1.80, 1, 1.80\n"
                                          "Total: 11.45\n"));
}

TEST(formatter_price_with_two_decimals) {
    ShoppingList list;
    list.add(Item("Egg", 0.3, Quantity(10, "")));
    list.add(Item("Pen", 0, Quantity(3, "pcs")));
    CHECK_EQ(formatted(list), std::string("Egg, 0.30, 10, 3.00\n"
                                          "Pen, 0.00, 3pcs, 0.00\n"
                                          "Total: 3.00\n"));
}

TEST(formatter_rounds_total_price) {
    ShoppingList list;
    list.add(Item("X", 0.333, Quantity(3, "")));
    CHECK_EQ(formatted(list), std::string("X, 0.33, 3, 1.00\nTotal: 1.00\n"));
}

TEST(formatter_does_not_change_stream_state) {
    std::ostringstream os;
    TextBillFormatter().write(ShoppingList(), os);
    os << 1.5;
    CHECK_EQ(os.str(), std::string("Total: 0.00\n1.5"));
}
