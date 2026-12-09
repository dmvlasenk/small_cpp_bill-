#include "value_parsers.h"

#include "text_utils.h"

#include <stdexcept>

namespace bill {

double parsePrice(const std::string& text) {
    double value = 0.0;
    std::size_t pos = 0;
    try {
        value = std::stod(text, &pos);
    } catch (const std::exception&) {
        pos = 0;
    }
    if (pos == 0 || pos != text.size() || value < 0)
        throw std::invalid_argument("invalid price: '" + text + "'");
    return value;
}

Quantity parseQuantity(const std::string& text) {
    double value = 0.0;
    std::size_t pos = 0;
    try {
        value = std::stod(text, &pos);
    } catch (const std::exception&) {
        throw std::invalid_argument("invalid quantity: '" + text + "'");
    }
    if (value < 0)
        throw std::invalid_argument("negative quantity: '" + text + "'");
    return Quantity(value, trim(text.substr(pos)));
}

}  // namespace bill
