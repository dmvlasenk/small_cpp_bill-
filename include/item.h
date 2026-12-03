#pragma once

#include "quantity.h"

#include <string>

// ---------------------------------------------------------------------------
// Eine Position der Einkaufsliste
// ---------------------------------------------------------------------------
class Item {
public:
    Item(std::string name, std::string priceText, double unitPrice, std::string quantityText);

    // Liest eine Zeile im Format "Artikel,Preis,Menge"
    static Item fromLine(const std::string& line);

    double amount() const { return unitPrice_ * quantity_.value(); }

    // Originalzeile mit angehaengtem Betrag
    std::string toLine() const;

private:
    std::string name_;
    std::string priceText_;
    double unitPrice_;
    std::string quantityText_;
    Quantity quantity_;
};
