#pragma once

#include <string>

// ---------------------------------------------------------------------------
// Quantity with an optional unit, e.g. "2l", "1kg", "1", "0.5kg"
// ---------------------------------------------------------------------------
class Quantity {
public:
    static Quantity parse(const std::string& text);

    double value() const { return value_; }
    const std::string& unit() const { return unit_; }

    static std::string trim(const std::string& s);

private:
    Quantity(double value, std::string unit);

    double value_;
    std::string unit_;
};
