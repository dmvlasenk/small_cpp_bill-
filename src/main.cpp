// Shopping list bill: calculates the amount of each item and the grand total.
// Input format, one item per line:  Product, Unit price, Quantity[Unit]
//   e.g.  Milk, 2.20, 2l
// Usage:  bill <input_file> [output_file]

#include "shopping_list.h"

#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>

int main(int argc, char* argv[]) {
    if (argc < 2) {
        std::cerr << "usage: " << argv[0] << " <input_file> [output_file]\n";
        return 1;
    }

    try {
        ShoppingList list;
        list.load(argv[1]);
        list.print(std::cout);

        if (argc >= 3) {
            std::ofstream out(argv[2]);
            if (!out)
                throw std::runtime_error(std::string("cannot write output file: ") + argv[2]);
            list.print(out);
        }
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << '\n';
        return 1;
    }
    return 0;
}
