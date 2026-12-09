#include "item.h"

#include <stdexcept>
#include <utility>

namespace bill {

Item::Item(std::string name, double unitPrice, Quantity quantity)
    : name_(std::move(name)),
      unitPrice_(unitPrice),
      totalPrice_(unitPrice * quantity.value()),
      quantity_(std::move(quantity)) {
    if (unitPrice_ < 0)
        throw std::invalid_argument("negative unit price");
}

}  // namespace bill
