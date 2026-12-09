#pragma once

#include "product.h"

#include <vector>

namespace bill {

// ---------------------------------------------------------------------------
// The whole shopping list: a collection of products and their total.
// Knows nothing about files, parsing or output.
// ---------------------------------------------------------------------------
class ShoppingList {
public:
    void add(Product product);

    const std::vector<Product>& products() const { return products_; }

    double total() const;

private:
    std::vector<Product> products_;
};

}  // namespace bill
