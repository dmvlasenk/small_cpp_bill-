#include "shopping_list.h"

#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>

void ShoppingList::load(const std::string& filename) {
    std::ifstream in(filename);
    if (!in)
        throw std::runtime_error("Datei kann nicht geoeffnet werden: " + filename);

    std::string line;
    int lineNo = 0;
    while (std::getline(in, line)) {
        ++lineNo;
        if (Quantity::trim(line).empty()) continue;
        try {
            items_.push_back(Item::fromLine(line));
        } catch (const std::exception& e) {
            std::cerr << "Zeile " << lineNo << " uebersprungen: " << e.what() << '\n';
        }
    }
}

double ShoppingList::total() const {
    double sum = 0.0;
    for (const auto& item : items_) sum += item.amount();
    return sum;
}

void ShoppingList::print(std::ostream& out) const {
    for (const auto& item : items_) out << item.toLine() << '\n';
    out << "Total: " << std::fixed << std::setprecision(2) << total() << '\n';
}
