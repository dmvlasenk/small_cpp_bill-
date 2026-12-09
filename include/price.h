#pragma once

#include <string>

namespace bill {

// ---------------------------------------------------------------------------
// Unit price: a non-negative value and the text it was written as ("2.20")
// ---------------------------------------------------------------------------
class Price {
public:
    // Throws std::invalid_argument if the value is negative
    Price(double value, std::string text);

    double value() const { return value_; }
    const std::string& text() const { return text_; }

private:
    double value_;
    std::string text_;
};

}  // namespace bill
