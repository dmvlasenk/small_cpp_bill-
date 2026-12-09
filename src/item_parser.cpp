#include "item_parser.h"

#include "text_utils.h"
#include "value_parsers.h"

#include <sstream>
#include <stdexcept>
#include <vector>

namespace bill {

Item CommaSeparatedItemParser::parse(const std::string& line) const {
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
