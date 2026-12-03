#pragma once

#include "item.h"

#include <iosfwd>
#include <string>
#include <vector>

// ---------------------------------------------------------------------------
// The whole shopping list
// ---------------------------------------------------------------------------
class ShoppingList {
public:
    void load(const std::string& filename);

    double total() const;

    void print(std::ostream& out) const;

private:
    std::vector<Item> items_;
};
