#include "shopping_list.h"

#include <utility>

namespace bill {

void ShoppingList::add(Product product) { products_.push_back(std::move(product)); }

double ShoppingList::total() const {
    double sum = 0.0;
    for (const auto& product : products_) sum += product.totalPrice();
    return sum;
}

}  // namespace bill
