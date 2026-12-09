#include "quantity.h"

#include <stdexcept>
#include <utility>

namespace bill {

Quantity::Quantity(double value, std::string unit) : value_(value), unit_(std::move(unit)) {
    if (value_ < 0)
        throw std::invalid_argument("negative quantity");
}

}  // namespace bill
