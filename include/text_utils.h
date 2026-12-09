#pragma once

#include <string>
#include <vector>

namespace bill {

// Removes leading and trailing whitespace (spaces, tabs, CR, LF)
std::string trim(const std::string& s);

// Splits by the separator and trims every field
std::vector<std::string> splitAndTrim(const std::string& s, char separator);

}  // namespace bill
