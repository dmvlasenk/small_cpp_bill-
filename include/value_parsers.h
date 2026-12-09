#pragma once

#include "price.h"
#include "quantity.h"

#include <string>

namespace bill {

// "2.20" -> Price. Throws std::invalid_argument on invalid or negative input.
Price parsePrice(const std::string& text);

// "2l", "0.5kg", "1.5 kg", "3" -> Quantity. Throws std::invalid_argument
// on invalid or negative input.
Quantity parseQuantity(const std::string& text);

}  // namespace bill
