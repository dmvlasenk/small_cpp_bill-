# small_cpp_bill

A C++17 console program that calculates a bill from a shopping list: the cost of each product and the grand total.

## Input file format

One product per line:

```
Product, Unit price, Quantity[Unit]
```

Example `input.txt`:

```
Milk, 2.20, 2l
Apples, 3.50, 1.5kg
Bread, 1.80, 1
```

- The quantity may have a unit (`2l`, `0.5kg`) or none (`1`). The unit is not used in the calculation: totalPrice = unit price × number.
- Empty lines are skipped.
- Invalid lines (not exactly 3 fields, an invalid or negative price/quantity) are skipped, and a message with the line number is printed to `stderr`.

## Output

Each product is printed with its fields separated by `, ` and the product's total price appended. Unit price and amount have two decimals, the quantity is printed as number and unit (`1.5 kg` → `1.5kg`). The last line is the total:

```
Milk, 2.20, 2l, 4.40
Apples, 3.50, 1.5kg, 5.25
Bread, 1.80, 1, 1.80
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
D:\sync\Dmitry_Soft\small_cpp_bill\temp\List.txt
```

The result is always printed to the console. If `output_file` is given, it is also written there.

Example: run the Debug build on `temp\List.txt` from the project root (Windows, Visual Studio generator; `temp/` is git-ignored scratch space):

```powershell
cmake --build build --config Debug
.\build\bin\Debug\bill.exe temp\List.txt                     # bill on the console
.\build\bin\Debug\bill.exe temp\List.txt temp\List_bill.txt  # also write it to a file
```

## Tests

Tests are built together with the program (to disable: `-DBILL_BUILD_TESTS=OFF`) and need no external libraries.

```sh
cmake --build build --config Debug
ctest --test-dir build -C Debug --output-on-failure
```

Run one group with `ctest -L <label>`:

- `unit` — `bill_tests`, unit tests for every class (a mini framework in `tests/test_framework.h`).
- `integration` — run the real `bill` program:
  - `report_matches_reference_<case>` — one test per `tests/data/cases/success/<case>.in`.
    `bill` must exit with 0, print `<case>.out` and write it to the output file.
    Skipped lines are reported on stderr: it must match `<case>.err` if that file exists, otherwise be empty.
    To add a case, drop `<case>.in`, `<case>.out` (and `<case>.err` if needed) into the folder and rerun `cmake`.
  - `error_no_args`, `error_missing_file` — `bill` must exit with a non-zero code.

```sh
ctest --test-dir build -C Debug -L integration --output-on-failure
```

## Design (SOLID)

- **SRP** — the domain (`Product`, `ShoppingList`) only holds data and computes amounts; parsing, reading, error reporting and output are separate classes.
- **OCP** — a new output format is a new `BillFormatter`, without touching existing code.
- **LSP / ISP** — each interface has a single small method; any implementation can stand in (tests use a recording `ErrorReporter`).
- **DIP** — `ShoppingListParser` depends on `ErrorReporter` and `std::istream`, not on files or `std::cerr`; `main.cpp` picks the concrete classes.

## Project structure

```
CMakeLists.txt               build
cmake/CompilerWarnings.cmake strict compiler warnings (/W4 or -Wall -Wextra -Wpedantic)
include/, src/               all classes in namespace bill
  product.*                  a single product: name, unit price, quantity, unit, total price; Product::create
  shopping_list.*            the products and their total (no I/O)
  utils.*                    trim
  error_reporter.*           ErrorReporter interface, StreamErrorReporter ("line N skipped: …")
  shopping_list_parser.*     reads a list from any std::istream: parses "Product, Price, Quantity" lines, skips and reports bad ones
  shopping_list_report.*     BillFormatter interface, ShoppingListReport (the bill output)
  main.cpp                   composition root: command line, files, wiring
tests/                       unit tests, integration cases (tests/data/cases/), tests/cmake/run_case.cmake
ppt/                         slide decks (one folder per deck) and the scripts that build and preview them
docs/                        documentation
```

Program messages are in English.

## Slides

Every deck lives in its own folder `ppt/projects/<deck>/`, so several decks can be worked on in parallel:

```
ppt/scripts/deck_style.py              shared style: palette, fonts, sizes, layout grid, drawing helpers
ppt/scripts/deck_cli.py                shared command line: --slide, --insert, --delete, --all, --preview, backups
ppt/scripts/render_slides.ps1          slide previews for one deck
ppt/scripts/publish.py                 copies the decks into another folder
ppt/projects/<deck>/build.py           the slides of this deck
ppt/projects/<deck>/<deck>.pptx        the generated deck
ppt/projects/<deck>/backup/            copies made before every write (not in git)
ppt/projects/<deck>/preview/NN.png     rendered slides (not in git)
```

Decks: `modularization` (the bill program lecture) and `ThirdParties` (trial lecture
"Managing Third-Party Dependencies in Long-Lived Software", 15 min).
To start a new deck, copy the `build.py` of an existing deck into a new folder; the `.pptx`
is named after the folder.

Requires Python 3 and `python-pptx`. Install once:

```powershell
python -m pip install --user python-pptx
```

### Building a deck

```powershell
$project = "modularization"   # or "ThirdParties"
python ppt/projects/$project/build.py --slide 3     # rebuild only slide 3, keep the others as they are
python ppt/projects/$project/build.py --insert 3    # add new slide 3, keep the others as they are
python ppt/projects/$project/build.py --delete 13 14  # remove slides 13 and 14 (drop them from SLIDES too)
python ppt/projects/$project/build.py --all         # rebuild the whole deck
python ppt/projects/$project/build.py --preview $env:TEMP\deck.pptx   # build into another file, deck untouched

#Open the deck in PowerPoint:
start ppt\projects\$project\$project.pptx 

#Slide previews
powershell -ExecutionPolicy Bypass -File ppt/scripts/render_slides.ps1 -Deck $project
```

Before every write the current deck is copied to `ppt/projects/<deck>/backup/`.
Without `--slide`, `--insert`, `--delete` or `--all` the script refuses to overwrite an existing deck.

Slides edited by hand in PowerPoint are overwritten when they are rebuilt.
Copy such edits into the script before running `--all` or `--slide` for that slide.


PowerPoint locks the file it has open, so a rebuild would fail while the deck
is open. Open a temporary copy instead and reopen it after each rebuild:

```powershell
$v = "$env:TEMP\$($project)_$(Get-Date -f HHmmss).pptx"; Copy-Item ppt\projects\$project\$project.pptx $v; start $v
```

### Slide previews

`ppt/scripts/render_slides.ps1 -Deck <deck>` renders every slide to `ppt/projects/<deck>/preview/NN.png` (1600 × 900)
through PowerPoint (requires Microsoft PowerPoint; works while the deck is open):

```powershell
powershell -ExecutionPolicy Bypass -File ppt/scripts/render_slides.ps1 -Deck $project
```

### Publishing the decks

`ppt/scripts/publish.py <folder>` copies `ppt/projects/<deck>/<deck>.pptx` into `<folder>`
(the folder must exist). Copies keep the deck's file name and overwrite older ones.
Without `--deck` every deck is copied:

```powershell
$dest = "c:\Users\Dmitry\Google Drive\cv_bewerbung\current\2ß26_06_muenchen\probe_vorlesung"
python ppt/scripts/publish.py $dest                         # all decks
python ppt/scripts/publish.py $dest --deck $project         # one deck
python ppt/scripts/publish.py $dest --deck modularization ThirdParties
```

A copy that is open in PowerPoint is locked: close it and run the script again.
