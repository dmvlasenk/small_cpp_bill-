#pragma once

#include <string>

namespace bill {

// ---------------------------------------------------------------------------
// Quantity with an optional unit, e.g. 2 "l", 0.5 "kg", 3 ""
// ---------------------------------------------------------------------------
class Quantity {
public:
    // Throws std::invalid_argument if the value is negative
    Quantity(double value, std::string unit);

    double value() const { return value_; }
    const std::string& unit() const { return unit_; }

private:
    double value_;
    std::string unit_;
};

}  // namespace bill
