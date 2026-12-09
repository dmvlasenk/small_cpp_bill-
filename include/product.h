#pragma once

#include <string>

namespace bill {

// ---------------------------------------------------------------------------
// One product of the shopping list. Knows nothing about parsing or output.
// ---------------------------------------------------------------------------
class Product {
public:
    // quantity: number of units, e.g. 1.5 with unit "kg"; the unit may be empty.
    // Throws std::invalid_argument if the unit price or the quantity is negative.
    static Product create(std::string name, double unitPrice, double quantity,
                          std::string unit);

    const std::string& name() const { return name_; }
    double unitPrice() const { return unitPrice_; }
    double quantity() const { return quantity_; }
    const std::string& unit() const { return unit_; }
    double totalPrice() const { return totalPrice_; }

private:
    Product(std::string name, double unitPrice, double quantity, std::string unit);

    std::string name_;
    double unitPrice_;
    double quantity_;
    std::string unit_;
    double totalPrice_;  // unitPrice * quantity; the unit is not used
};

}  // namespace bill
