#pragma once

#include "error_reporter.h"
#include "item_parser.h"
#include "shopping_list.h"

#include <iosfwd>

namespace bill {

// ---------------------------------------------------------------------------
// Reads a shopping list line by line from any input stream.
// Empty lines are ignored; invalid lines are skipped and reported.
// ---------------------------------------------------------------------------
class ShoppingListReader {
public:
    ShoppingListReader(const ItemParser& parser, ErrorReporter& errors);

    ShoppingList read(std::istream& in) const;

private:
    const ItemParser& parser_;
    ErrorReporter& errors_;
};

}  // namespace bill
