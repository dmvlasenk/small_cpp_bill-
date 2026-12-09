#include "shopping_list_reader.h"

#include "text_utils.h"

#include <istream>
#include <stdexcept>
#include <string>

namespace bill {

ShoppingListReader::ShoppingListReader(const ItemParser& parser, ErrorReporter& errors)
    : parser_(parser), errors_(errors) {}

ShoppingList ShoppingListReader::read(std::istream& in) const {
    ShoppingList list;
    std::string line;
    int lineNo = 0;
    while (std::getline(in, line)) {
        ++lineNo;
        if (trim(line).empty()) continue;
        try {
            list.add(parser_.parse(line));
        } catch (const std::invalid_argument& e) {
            errors_.lineSkipped(lineNo, e.what());
        }
    }
    return list;
}

}  // namespace bill
