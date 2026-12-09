#pragma once

#include "error_reporter.h"
#include "item.h"
#include "shopping_list.h"

#include <iosfwd>
#include <string>

namespace bill {

// ---------------------------------------------------------------------------
// Reads a shopping list line by line from any input stream.
// Line format: "Product, Unit price, Quantity" (spaces around commas optional).
// Empty lines are ignored; invalid lines are skipped and reported.
// ---------------------------------------------------------------------------
class ShoppingListParser {
public:
    explicit ShoppingListParser(ErrorReporter& errors);

    ShoppingList read(std::istream& in) const;

private:
    // Throws std::invalid_argument if the line is not a valid item
    static Item parseItem(const std::string& line);

    ErrorReporter& errors_;
};

}  // namespace bill
