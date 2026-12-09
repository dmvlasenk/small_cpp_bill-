#include "text_utils.h"

#include <sstream>

namespace bill {

std::string trim(const std::string& s) {
    const char* ws = " \t\r\n";
    const std::size_t b = s.find_first_not_of(ws);
    if (b == std::string::npos) return "";
    const std::size_t e = s.find_last_not_of(ws);
    return s.substr(b, e - b + 1);
}

std::vector<std::string> splitAndTrim(const std::string& s, char separator) {
    std::vector<std::string> fields;
    std::stringstream ss(s);
    std::string field;
    while (std::getline(ss, field, separator))
        fields.push_back(trim(field));
    return fields;
}

}  // namespace bill
