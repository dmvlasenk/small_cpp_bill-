#include "item_parser.h"

#include "text_utils.h"
#include "value_parsers.h"

#include <stdexcept>

namespace bill {

Item CommaSeparatedItemParser::parse(const std::string& line) const {
    const auto fields = splitAndTrim(line, ',');
    if (fields.size() != 3)
        throw std::invalid_argument("expected 3 fields, found " +
                                    std::to_string(fields.size()));

    return Item(fields[0], parsePrice(fields[1]), parseQuantity(fields[2]));
}

}  // namespace bill
