#include "item.h"

#include <iomanip>
#include <sstream>
#include <stdexcept>
#include <utility>
#include <vector>

Item::Item(std::string name, std::string priceText, double unitPrice, std::string quantityText)
    : name_(std::move(name)),
      priceText_(std::move(priceText)),
      unitPrice_(unitPrice),
      quantityText_(std::move(quantityText)),
      quantity_(Quantity::parse(quantityText_)) {}

Item Item::fromLine(const std::string& line) {
    std::vector<std::string> fields;
    std::stringstream ss(line);
    std::string field;
    while (std::getline(ss, field, ','))
        fields.push_back(Quantity::trim(field));

    if (fields.size() != 3)
        throw std::invalid_argument("Erwartet 3 Felder, gefunden " +
                                    std::to_string(fields.size()));

    double price = 0.0;
    std::size_t pos = 0;
    try {
        price = std::stod(fields[1], &pos);
    } catch (const std::exception&) {
        pos = 0;
    }
    if (pos == 0 || pos != fields[1].size() || price < 0)
        throw std::invalid_argument("Ungueltiger Preis: '" + fields[1] + "'");

    return Item(fields[0], fields[1], price, fields[2]);
}

std::string Item::toLine() const {
    std::ostringstream os;
    os << name_ << ", " << priceText_ << ", " << quantityText_ << ", "
       << std::fixed << std::setprecision(2) << amount();
    return os.str();
}
