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

// One line per item "Product, Unit price, Quantity, Amount", then "Total: <sum>".
// Price and quantity are printed as written, amounts with two decimals.
class TextBillFormatter final : public BillFormatter {
public:
    void write(const ShoppingList& list, std::ostream& out) const override;
};

}  // namespace bill
