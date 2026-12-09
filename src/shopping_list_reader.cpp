#include "shopping_list_reader.h"

#include "text_utils.h"
#include "value_parsers.h"

#include <istream>
#include <sstream>
#include <stdexcept>
#include <vector>

namespace bill {

ShoppingListReader::ShoppingListReader(ErrorReporter& errors) : errors_(errors) {}

ShoppingList ShoppingListReader::read(std::istream& in) const {
    ShoppingList list;
    std::string line;
    int lineNo = 0;
    while (std::getline(in, line)) {
        ++lineNo;
        if (trim(line).empty()) continue;
        try {
            list.add(parseItem(line));
        } catch (const std::invalid_argument& e) {
            errors_.lineSkipped(lineNo, e.what());
        }
    }
    return list;
}

Item ShoppingListReader::parseItem(const std::string& line) {
    std::vector<std::string> fields;
    std::stringstream ss(line);
    std::string field;
    while (std::getline(ss, field, ','))
        fields.push_back(trim(field));

    if (fields.size() != 3)
        throw std::invalid_argument("expected 3 fields, found " +
                                    std::to_string(fields.size()));

    return Item(fields[0], parsePrice(fields[1]), parseQuantity(fields[2]));
}

}  // namespace bill
