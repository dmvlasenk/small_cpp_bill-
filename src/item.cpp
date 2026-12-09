#include "item.h"

#include <utility>

namespace bill {

Item::Item(std::string name, Price unitPrice, Quantity quantity)
    : name_(std::move(name)), unitPrice_(std::move(unitPrice)), quantity_(std::move(quantity)) {}

}  // namespace bill
