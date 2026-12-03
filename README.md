# small_cpp_bill

A C++17 console program that calculates a bill from a shopping list: the cost of each item and the grand total.

## Input file format

One item per line:

```
Product,Unit price,Quantity[Unit]
```

Example `input.txt`:

```
Milk,2.20,2l
Apples,3.50,1.5kg
Bread,1.80,1
```

- The quantity may have a unit (`2l`, `0.5kg`) or none (`1`). The unit is not used in the calculation: amount = price × number.
- Empty lines are skipped.
- Invalid lines (not exactly 3 fields, an invalid or negative price/quantity) are skipped, and a message with the line number is printed to `stderr`.

## Output

Each line is printed as it was, with the item's amount appended after a comma. The last line is the total:

```
Milk,2.20,2l,4.40
Apples,3.50,1.5kg,5.25
Bread,1.80,1,1.80
Total: 11.45
```

## Building

Requires CMake 3.20+ and a compiler with C++17 support.

```sh
cmake -S . -B build
cmake --build build --config Release
```

The `bill` executable (`bill.exe` on Windows) is placed in `build/bin/` (with the Visual Studio generator, in `build/bin/Release/`).

## Usage

```sh
bill <input_file> [output_file]
```

The result is always printed to the console. If `output_file` is given, it is also written there.

## Tests

Tests are built together with the program (to disable: `-DBILL_BUILD_TESTS=OFF`) and need no external libraries.

```sh
cmake --build build --config Debug
ctest --test-dir build -C Debug --output-on-failure
```

- `bill_tests` — unit tests for `Quantity`, `Item`, `ShoppingList` (a mini framework in `tests/test_framework.h`).
- `cli_*` — run the `bill` program itself on files from `tests/data/`, checking the output, the result file and the error codes.

## Project structure

```
CMakeLists.txt               build
cmake/CompilerWarnings.cmake strict compiler warnings (/W4 or -Wall -Wextra -Wpedantic)
include/, src/
  quantity.*                 parsing of quantity and unit ("2l" → 2, "l")
  item.*                     a single item: line parsing, amount calculation
  shopping_list.*            file loading, total, output
  main.cpp                   entry point, command-line arguments
tests/                       tests and test data (tests/data/)
docs/                        documentation
```

Program messages are in German.
