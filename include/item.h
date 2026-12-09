#pragma once

#include "quantity.h"

#include <string>

namespace bill {

// ---------------------------------------------------------------------------
// One item of the shopping list. Knows nothing about parsing or output.
// ---------------------------------------------------------------------------
class Item {
public:
    // Throws std::invalid_argument if the unit price is negative
    Item(std::string name, double unitPrice, Quantity quantity);

    const std::string& name() const { return name_; }
    double unitPrice() const { return unitPrice_; }
    double totalPrice() const { return totalPrice_; }
    const Quantity& quantity() const { return quantity_; }

private:
    std::string name_;
    double unitPrice_;
    double totalPrice_;  // unitPrice * quantity number; the unit is not used
    Quantity quantity_;
};

}  // namespace bill
