#include "quantity.h"

#include <stdexcept>
#include <utility>

Quantity Quantity::parse(const std::string& text) {
    std::size_t pos = 0;
    double value = 0.0;
    try {
        value = std::stod(text, &pos);
    } catch (const std::exception&) {
        throw std::invalid_argument("invalid quantity: '" + text + "'");
    }
    if (value < 0)
        throw std::invalid_argument("negative quantity: '" + text + "'");
    return Quantity(value, trim(text.substr(pos)));
}

std::string Quantity::trim(const std::string& s) {
    const char* ws = " \t\r\n";
    std::size_t b = s.find_first_not_of(ws);
    if (b == std::string::npos) return "";
    std::size_t e = s.find_last_not_of(ws);
    return s.substr(b, e - b + 1);
}

Quantity::Quantity(double value, std::string unit) : value_(value), unit_(std::move(unit)) {}
