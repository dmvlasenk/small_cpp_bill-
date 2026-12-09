#pragma once

#include "error_reporter.h"
#include "product.h"
#include "shopping_list.h"

#include <iosfwd>
#include <string>
#include <utility>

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
    // Throws std::invalid_argument if the line is not a valid product
    static Product parseProduct(const std::string& line);

    // "2.20" -> 2.2. Throws std::invalid_argument on invalid or negative input.
    static double parsePrice(const std::string& text);

    // "2l", "0.5kg", "1.5 kg", "3" -> {2, "l"}, {0.5, "kg"}, {1.5, "kg"}, {3, ""}.
    // Throws std::invalid_argument on invalid or negative input.
    static std::pair<double, std::string> parseQuantity(const std::string& text);

    ErrorReporter& errors_;
};

}  // namespace bill
