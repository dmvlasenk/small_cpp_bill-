#pragma once

#include <string>

namespace bill {

// ---------------------------------------------------------------------------
// Quantity with an optional unit, e.g. 2 "l", and the text it was written as
// ---------------------------------------------------------------------------
class Quantity {
public:
    // Throws std::invalid_argument if the value is negative
    Quantity(double value, std::string unit, std::string text);

    double value() const { return value_; }
    const std::string& unit() const { return unit_; }
    const std::string& text() const { return text_; }

private:
    double value_;
    std::string unit_;
    std::string text_;
};

}  // namespace bill
