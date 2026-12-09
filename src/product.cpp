#include "product.h"

#include <stdexcept>
#include <utility>

namespace bill {

Product Product::create(std::string name, double unitPrice, double quantity,
                        std::string unit) {
    if (unitPrice < 0)
        throw std::invalid_argument("negative unit price");
    if (quantity < 0)
        throw std::invalid_argument("negative quantity");
    return Product(std::move(name), unitPrice, quantity, std::move(unit));
}

Product::Product(std::string name, double unitPrice, double quantity, std::string unit)
    : name_(std::move(name)),
      unitPrice_(unitPrice),
      quantity_(quantity),
      unit_(std::move(unit)),
      totalPrice_(unitPrice * quantity) {}

}  // namespace bill
