#pragma once

#include "price.h"
#include "quantity.h"

#include <string>

namespace bill {

// ---------------------------------------------------------------------------
// One item of the shopping list. Knows nothing about parsing or output.
// ---------------------------------------------------------------------------
class Item {
public:
    Item(std::string name, Price unitPrice, Quantity quantity);

    const std::string& name() const { return name_; }
    const Price& unitPrice() const { return unitPrice_; }
    const Quantity& quantity() const { return quantity_; }

    // The unit is not used: amount = unit price * number
    double amount() const { return unitPrice_.value() * quantity_.value(); }

private:
    std::string name_;
    Price unitPrice_;
    Quantity quantity_;
};

}  // namespace bill
