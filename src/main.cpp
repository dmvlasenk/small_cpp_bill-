// Einkaufsliste: berechnet den Betrag jeder Position und die Gesamtsumme.
// Eingabeformat je Zeile:  Artikel,Preis pro Einheit,Menge[Einheit]
//   z.B.  Milk,2.20,2l
// Aufruf:  bill <eingabedatei> [ausgabedatei]

#include "shopping_list.h"

#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>

int main(int argc, char* argv[]) {
    if (argc < 2) {
        std::cerr << "Aufruf: " << argv[0] << " <eingabedatei> [ausgabedatei]\n";
        return 1;
    }

    try {
        ShoppingList list;
        list.load(argv[1]);
        list.print(std::cout);

        if (argc >= 3) {
            std::ofstream out(argv[2]);
            if (!out)
                throw std::runtime_error(std::string("Ausgabedatei kann nicht geschrieben werden: ") + argv[2]);
            list.print(out);
        }
    } catch (const std::exception& e) {
        std::cerr << "Fehler: " << e.what() << '\n';
        return 1;
    }
    return 0;
}
