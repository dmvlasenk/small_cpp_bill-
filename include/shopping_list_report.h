#pragma once

#include "shopping_list.h"

#include <iosfwd>

namespace bill {

// ---------------------------------------------------------------------------
// Writes a shopping list as a bill. New output formats are new subclasses.
// ---------------------------------------------------------------------------
class BillFormatter {
public:
    virtual ~BillFormatter() = default;

    virtual void write(const ShoppingList& list, std::ostream& out) const = 0;
};

// One line per product "Product, Unit price, Quantity, Amount", then "Total: <sum>".
// Prices and amounts with two decimals, quantity as number + unit ("1.5kg").
class ShoppingListReport final : public BillFormatter {
public:
    void write(const ShoppingList& list, std::ostream& out) const override;
};

}  // namespace bill
