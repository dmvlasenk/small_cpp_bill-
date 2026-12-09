#include "shopping_list_report.h"

#include <iomanip>
#include <ostream>
#include <sstream>
#include <string>

namespace bill {

namespace {

std::string money(double value) {
    std::ostringstream os;
    os << std::fixed << std::setprecision(2) << value;
    return os.str();
}

// Number without trailing zeros followed by the unit: "2l", "1.5kg", "3"
std::string quantityText(const Product& product) {
    std::ostringstream os;
    os << product.quantity() << product.unit();
    return os.str();
}

}  // namespace

void ShoppingListReport::write(const ShoppingList& list, std::ostream& out) const {
    for (const auto& product : list.products()) {
        out << product.name() << ", " << money(product.unitPrice()) << ", "
            << quantityText(product) << ", " << money(product.totalPrice()) << '\n';
    }
    out << "Total: " << money(list.total()) << '\n';
}

}  // namespace bill
