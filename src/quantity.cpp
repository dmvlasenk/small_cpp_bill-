#include "quantity.h"

#include <stdexcept>
#include <utility>

namespace bill {

Quantity::Quantity(double value, std::string unit, std::string text)
    : value_(value), unit_(std::move(unit)), text_(std::move(text)) {
    if (value_ < 0)
        throw std::invalid_argument("negative quantity: '" + text_ + "'");
}

}  // namespace bill
