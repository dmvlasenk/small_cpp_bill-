#pragma once

#include "item.h"

#include <vector>

namespace bill {

// ---------------------------------------------------------------------------
// The whole shopping list: a collection of items and their total.
// Knows nothing about files, parsing or output.
// ---------------------------------------------------------------------------
class ShoppingList {
public:
    void add(Item item);

    const std::vector<Item>& items() const { return items_; }

    double total() const;

private:
    std::vector<Item> items_;
};

}  // namespace bill
