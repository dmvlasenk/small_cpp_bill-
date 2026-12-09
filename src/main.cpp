// Shopping list bill: calculates the amount of each item and the grand total.
// Input format, one item per line:  Product, Unit price, Quantity[Unit]
//   e.g.  Milk, 2.20, 2l
// Usage:  bill <input_file> [output_file]
//
// main is the composition root: it picks the concrete parser, error reporter
// and formatter and connects them to the files and console streams.

#include "bill_formatter.h"
#include "error_reporter.h"
#include "item_parser.h"
#include "shopping_list_reader.h"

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

        const bill::CommaSeparatedItemParser parser;
        bill::StreamErrorReporter errors(std::cerr);
        const bill::ShoppingList list = bill::ShoppingListReader(parser, errors).read(in);

        const bill::TextBillFormatter formatter;
        formatter.write(list, std::cout);

        if (argc >= 3) {
            std::ofstream out(argv[2]);
            if (!out)
                throw std::runtime_error(std::string("cannot write output file: ") + argv[2]);
            formatter.write(list, out);
        }
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << '\n';
        return 1;
    }
    return 0;
}
