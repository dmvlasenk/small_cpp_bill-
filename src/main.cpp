// Shopping list bill: calculates the amount of each product and the grand total.
// Input format, one product per line:  Product, Unit price, Quantity[Unit]
//   e.g.  Milk, 2.20, 2l
// Usage:  bill <input_file> [output_file]
//
// main is the composition root: it picks the concrete error reporter
// and report and connects them to the files and console streams.

#include "error_reporter.h"
#include "shopping_list_parser.h"
#include "shopping_list_report.h"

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
        std::ifstream in(argv[1]);
        if (!in)
            throw std::runtime_error(std::string("cannot open file: ") + argv[1]);

        bill::StreamErrorReporter errors(std::cerr);
        const bill::ShoppingList list = bill::ShoppingListParser(errors).read(in);

        const bill::ShoppingListReport report;
        report.write(list, std::cout);

        if (argc >= 3) {
            std::ofstream out(argv[2]);
            if (!out)
                throw std::runtime_error(std::string("cannot write output file: ") + argv[2]);
            report.write(list, out);
        }
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << '\n';
        return 1;
    }
    return 0;
}
