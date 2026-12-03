#pragma once

#include "quantity.h"

#include <string>

// ---------------------------------------------------------------------------
// One item of the shopping list
// ---------------------------------------------------------------------------
class Item {
public:
    Item(std::string name, std::string priceText, double unitPrice, std::string quantityText);

    // Parses a line "Product, Unit price, Quantity" (spaces are optional)
    static Item fromLine(const std::string& line);

    double amount() const { return unitPrice_ * quantity_.value(); }

    // Line "Product, Unit price, Quantity, Amount": fields separated by ", "
    std::string toLine() const;

private:
    std::string name_;
    std::string priceText_;
    double unitPrice_;
    std::string quantityText_;
    Quantity quantity_;
};
