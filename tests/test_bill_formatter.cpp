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
    list.add(Item("Milk", Price(2.2, "2.20"), Quantity(2, "l", "2l")));
    list.add(Item("Apples", Price(3.5, "3.50"), Quantity(1.5, "kg", "1.5kg")));
    list.add(Item("Bread", Price(1.8, "1.80"), Quantity(1, "", "1")));
    CHECK_EQ(formatted(list), std::string("Milk, 2.20, 2l, 4.40\n"
                                          "Apples, 3.50, 1.5kg, 5.25\n"
                                          "Bread, 1.80, 1, 1.80\n"
                                          "Total: 11.45\n"));
}

TEST(formatter_keeps_original_price_text) {
    ShoppingList list;
    list.add(Item("Egg", Price(0.3, "0.3"), Quantity(10, "", "10")));
    CHECK_EQ(formatted(list), std::string("Egg, 0.3, 10, 3.00\nTotal: 3.00\n"));
}

TEST(formatter_rounds_amount) {
    ShoppingList list;
    list.add(Item("X", Price(0.333, "0.333"), Quantity(3, "", "3")));
    CHECK_EQ(formatted(list), std::string("X, 0.333, 3, 1.00\nTotal: 1.00\n"));
}

TEST(formatter_does_not_change_stream_state) {
    std::ostringstream os;
    TextBillFormatter().write(ShoppingList(), os);
    os << 1.5;
    CHECK_EQ(os.str(), std::string("Total: 0.00\n1.5"));
}
