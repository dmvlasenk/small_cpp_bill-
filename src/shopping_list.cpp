#include "shopping_list.h"

#include <utility>

namespace bill {

void ShoppingList::add(Item item) { items_.push_back(std::move(item)); }

double ShoppingList::total() const {
    double sum = 0.0;
    for (const auto& item : items_) sum += item.totalPrice();
    return sum;
}

}  // namespace bill
