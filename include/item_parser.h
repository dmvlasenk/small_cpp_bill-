#pragma once

#include "item.h"

#include <string>

namespace bill {

// ---------------------------------------------------------------------------
// Turns one input line into an Item. New input formats are new subclasses.
// ---------------------------------------------------------------------------
class ItemParser {
public:
    virtual ~ItemParser() = default;

    // Throws std::invalid_argument if the line is not a valid item
    virtual Item parse(const std::string& line) const = 0;
};

// "Product, Unit price, Quantity" (spaces around the commas are optional)
class CommaSeparatedItemParser final : public ItemParser {
public:
    Item parse(const std::string& line) const override;
};

}  // namespace bill
