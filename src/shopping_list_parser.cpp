#include "shopping_list_parser.h"

#include "string_utils.h"

#include <istream>
#include <sstream>
#include <stdexcept>
#include <utility>
#include <vector>

namespace bill {

ShoppingListParser::ShoppingListParser(ErrorReporter& errors) : errors_(errors) {}

ShoppingList ShoppingListParser::read(std::istream& in) const {
    ShoppingList list;
    std::string line;
    int lineNo = 0;
    while (std::getline(in, line)) {
        ++lineNo;
        if (trim(line).empty()) continue;
        try {
            list.add(parseProduct(line));
        } catch (const std::invalid_argument& e) {
            errors_.lineSkipped(lineNo, e.what());
        }
    }
    return list;
}

Product ShoppingListParser::parseProduct(const std::string& line) {
    std::vector<std::string> fields;
    std::stringstream ss(line);
    std::string field;
    while (std::getline(ss, field, ','))
        fields.push_back(trim(field));

    if (fields.size() != 3)
        throw std::invalid_argument("expected 3 fields, found " +
                                    std::to_string(fields.size()));

    const double unitPrice = parsePrice(fields[1]);
    auto [quantity, unit] = parseQuantity(fields[2]);
    return Product::create(fields[0], unitPrice, quantity, std::move(unit));
}

double ShoppingListParser::parsePrice(const std::string& text) {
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

std::pair<double, std::string> ShoppingListParser::parseQuantity(const std::string& text) {
    double value = 0.0;
    std::size_t pos = 0;
    try {
        value = std::stod(text, &pos);
    } catch (const std::exception&) {
        throw std::invalid_argument("invalid quantity: '" + text + "'");
    }
    if (value < 0)
        throw std::invalid_argument("negative quantity: '" + text + "'");
    return {value, trim(text.substr(pos))};
}

}  // namespace bill
