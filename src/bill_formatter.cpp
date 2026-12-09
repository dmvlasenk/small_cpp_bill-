#include "bill_formatter.h"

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

}  // namespace

void TextBillFormatter::write(const ShoppingList& list, std::ostream& out) const {
    for (const auto& item : list.items()) {
        out << item.name() << ", " << item.unitPrice().text() << ", "
            << item.quantity().text() << ", " << money(item.amount()) << '\n';
    }
    out << "Total: " << money(list.total()) << '\n';
}

}  // namespace bill
