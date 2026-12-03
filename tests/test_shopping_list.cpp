#include "shopping_list.h"
#include "test_framework.h"

#include <cstdio>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>

namespace {

// Temporary input file, deleted at end of scope
class TempFile {
public:
    explicit TempFile(const std::string& content) {
        static int counter = 0;
        path_ = (std::filesystem::temp_directory_path() /
                 ("bill_test_" + std::to_string(++counter) + ".txt")).string();
        std::ofstream(path_) << content;
    }
    ~TempFile() { std::remove(path_.c_str()); }
    const std::string& path() const { return path_; }

private:
    std::string path_;
};

// Captures std::cerr while alive
class CerrCapture {
public:
    CerrCapture() : old_(std::cerr.rdbuf(buf_.rdbuf())) {}
    ~CerrCapture() { std::cerr.rdbuf(old_); }
    std::string text() const { return buf_.str(); }

private:
    std::ostringstream buf_;
    std::streambuf* old_;
};

std::string printed(const ShoppingList& list) {
    std::ostringstream os;
    list.print(os);
    return os.str();
}

}  // namespace

TEST(list_empty) {
    ShoppingList list;
    CHECK_NEAR(list.total(), 0.0, 1e-9);
    CHECK_EQ(printed(list), std::string("Total: 0.00\n"));
}

TEST(list_load_and_total) {
    TempFile f("Milk, 2.20, 2l\nApples, 3.50, 1.5kg\nBread, 1.80, 1\n");
    ShoppingList list;
    list.load(f.path());
    CHECK_NEAR(list.total(), 11.45, 1e-9);
    CHECK_EQ(printed(list), std::string("Milk, 2.20, 2l, 4.40\n"
                                        "Apples, 3.50, 1.5kg, 5.25\n"
                                        "Bread, 1.80, 1, 1.80\n"
                                        "Total: 11.45\n"));
}

TEST(list_skips_empty_lines) {
    TempFile f("\nMilk,1,1\n   \n\nBread,2,1");  // last line without newline
    ShoppingList list;
    CerrCapture err;
    list.load(f.path());
    CHECK_NEAR(list.total(), 3.0, 1e-9);
    CHECK(err.text().empty());
}

TEST(list_windows_line_endings) {
    TempFile f("Milk,1,2\r\nBread,2,1\r\n");
    ShoppingList list;
    list.load(f.path());
    CHECK_EQ(printed(list), std::string("Milk, 1, 2, 2.00\nBread, 2, 1, 2.00\nTotal: 4.00\n"));
}

TEST(list_skips_bad_lines_and_reports_them) {
    TempFile f("Milk,1,2\nbroken line\nBread,2,1\nX,abc,1\nY,1,-1\nEgg,1,2\n");
    ShoppingList list;
    CerrCapture err;
    list.load(f.path());
    CHECK_NEAR(list.total(), 6.0, 1e-9);
    const std::string msg = err.text();
    CHECK(msg.find("Zeile 2 ") != std::string::npos);
    CHECK(msg.find("Zeile 4 ") != std::string::npos);
    CHECK(msg.find("Zeile 5 ") != std::string::npos);
    CHECK(msg.find("Zeile 1 ") == std::string::npos);
    CHECK(msg.find("Zeile 3 ") == std::string::npos);
    CHECK(msg.find("Zeile 6 ") == std::string::npos);
}

TEST(list_missing_file_throws) {
    ShoppingList list;
    CHECK_THROWS(list.load("this_file_does_not_exist_12345.txt"));
}

TEST(list_load_twice_appends) {
    TempFile f("Milk,1,1\n");
    ShoppingList list;
    list.load(f.path());
    list.load(f.path());
    CHECK_NEAR(list.total(), 2.0, 1e-9);
}
