#include "price.h"

#include <stdexcept>
#include <utility>

namespace bill {

Price::Price(double value, std::string text) : value_(value), text_(std::move(text)) {
    if (value_ < 0)
        throw std::invalid_argument("invalid price: '" + text_ + "'");
}

}  // namespace bill
