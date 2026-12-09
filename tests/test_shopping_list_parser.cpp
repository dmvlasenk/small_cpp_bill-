#include "shopping_list_parser.h"
#include "test_framework.h"

#include <sstream>
#include <utility>
#include <vector>

using namespace bill;

namespace {

// Remembers the reported lines instead of printing them
class RecordingErrorReporter final : public ErrorReporter {
public:
    void lineSkipped(int lineNo, const std::string& reason) override {
        skipped.emplace_back(lineNo, reason);
    }
    std::vector<std::pair<int, std::string>> skipped;
};

ShoppingList readText(const std::string& text, RecordingErrorReporter& errors) {
    std::istringstream in(text);
    return ShoppingListParser(errors).read(in);
}

}  // namespace

TEST(parser_reads_all_products) {
    RecordingErrorReporter errors;
    const auto list = readText("Milk, 2.20, 2l\nApples, 3.50, 1.5kg\nBread, 1.80, 1\n", errors);
    CHECK_EQ(list.products().size(), std::size_t(3));
    CHECK_NEAR(list.total(), 11.45, 1e-9);
    CHECK(errors.skipped.empty());
}

TEST(parser_ignores_empty_lines) {
    RecordingErrorReporter errors;
    const auto list = readText("\nMilk,1,1\n   \n\nBread,2,1", errors);  // last line without newline
    CHECK_NEAR(list.total(), 3.0, 1e-9);
    CHECK(errors.skipped.empty());
}

TEST(parser_windows_line_endings) {
    RecordingErrorReporter errors;
    const auto list = readText("Milk,1,2\r\nBread,2,1\r\n", errors);
    CHECK_NEAR(list.total(), 4.0, 1e-9);
    CHECK(errors.skipped.empty());
}

TEST(parser_skips_and_reports_bad_lines) {
    RecordingErrorReporter errors;
    const auto list =
        readText("Milk,1,2\nbroken line\nBread,2,1\nX,abc,1\nY,1,-1\nEgg,1,2\n", errors);
    CHECK_NEAR(list.total(), 6.0, 1e-9);
    CHECK_EQ(errors.skipped.size(), std::size_t(3));
    CHECK_EQ(errors.skipped[0].first, 2);
    CHECK_EQ(errors.skipped[0].second, std::string("expected 3 fields, found 1"));
    CHECK_EQ(errors.skipped[1].first, 4);
    CHECK_EQ(errors.skipped[1].second, std::string("invalid price: 'abc'"));
    CHECK_EQ(errors.skipped[2].first, 5);
    CHECK_EQ(errors.skipped[2].second, std::string("negative quantity: '-1'"));
}

TEST(parser_reads_product_fields) {
    RecordingErrorReporter errors;
    const auto list = readText("Milk, 2.20, 2l\n", errors);
    CHECK_EQ(list.products().size(), std::size_t(1));
    const Product& product = list.products()[0];
    CHECK_EQ(product.name(), std::string("Milk"));
    CHECK_NEAR(product.unitPrice(), 2.20, 1e-9);
    CHECK_NEAR(product.quantity(), 2.0, 1e-9);
    CHECK_EQ(product.unit(), std::string("l"));
    CHECK_NEAR(product.totalPrice(), 4.40, 1e-9);
}

TEST(parser_trims_fields) {
    RecordingErrorReporter errors;
    const auto list = readText("  Bread , 1.80 , 1 \r\n", errors);
    CHECK_EQ(list.products().size(), std::size_t(1));
    const Product& product = list.products()[0];
    CHECK_EQ(product.name(), std::string("Bread"));
    CHECK_NEAR(product.unitPrice(), 1.80, 1e-9);
    CHECK_NEAR(product.quantity(), 1.0, 1e-9);
    CHECK_EQ(product.unit(), std::string(""));
}

TEST(parser_wrong_field_count) {
    RecordingErrorReporter errors;
    const auto list = readText("Milk,2.20\nMilk\nMilk,2.20,2l,extra\n", errors);
    CHECK(list.products().empty());
    CHECK_EQ(errors.skipped.size(), std::size_t(3));
    CHECK_EQ(errors.skipped[0].second, std::string("expected 3 fields, found 2"));
    CHECK_EQ(errors.skipped[1].second, std::string("expected 3 fields, found 1"));
    CHECK_EQ(errors.skipped[2].second, std::string("expected 3 fields, found 4"));
}

TEST(parser_invalid_price_and_quantity) {
    RecordingErrorReporter errors;
    const auto list =
        readText("Milk,abc,2\nMilk,,2\nMilk,-1,2\nMilk,2.20,abc\nMilk,2.20,-2\n", errors);
    CHECK(list.products().empty());
    CHECK_EQ(errors.skipped.size(), std::size_t(5));
    CHECK_EQ(errors.skipped[1].second, std::string("invalid price: ''"));
    CHECK_EQ(errors.skipped[2].second, std::string("invalid price: '-1'"));
    CHECK_EQ(errors.skipped[3].second, std::string("invalid quantity: 'abc'"));
    CHECK_EQ(errors.skipped[4].second, std::string("negative quantity: '-2'"));
}

namespace {

// The only product of "X, 1, <quantity>"
Product productWith(const std::string& quantity) {
    RecordingErrorReporter errors;
    const auto list = readText("X, 1, " + quantity + "\n", errors);
    CHECK(errors.skipped.empty());
    CHECK_EQ(list.products().size(), std::size_t(1));
    return list.products().at(0);
}

// Reason the only line "X, <price>, <quantity>" was skipped, "" if it was not
std::string skipReason(const std::string& price, const std::string& quantity) {
    RecordingErrorReporter errors;
    readText("X, " + price + ", " + quantity + "\n", errors);
    return errors.skipped.empty() ? std::string() : errors.skipped[0].second;
}

}  // namespace

TEST(parser_quantity_units) {
    const Product plain = productWith("3");
    CHECK_NEAR(plain.quantity(), 3.0, 1e-9);
    CHECK_EQ(plain.unit(), std::string(""));
    const Product litres = productWith("2l");
    CHECK_NEAR(litres.quantity(), 2.0, 1e-9);
    CHECK_EQ(litres.unit(), std::string("l"));
    const Product fraction = productWith("0.5kg");
    CHECK_NEAR(fraction.quantity(), 0.5, 1e-9);
    CHECK_EQ(fraction.unit(), std::string("kg"));
    const Product spaced = productWith("1.5 kg");
    CHECK_NEAR(spaced.quantity(), 1.5, 1e-9);
    CHECK_EQ(spaced.unit(), std::string("kg"));
    CHECK_NEAR(productWith("0").quantity(), 0.0, 1e-9);
}

TEST(parser_price_values) {
    RecordingErrorReporter errors;
    const auto list = readText("A, 2.20, 1\nB, 0, 1\n", errors);
    CHECK(errors.skipped.empty());
    CHECK_NEAR(list.products().at(0).unitPrice(), 2.2, 1e-9);
    CHECK_NEAR(list.products().at(1).unitPrice(), 0.0, 1e-9);
}

TEST(parser_invalid_values) {
    CHECK_EQ(skipReason("2.20abc", "1"), std::string("invalid price: '2.20abc'"));
    CHECK_EQ(skipReason("1", ""), std::string("invalid quantity: ''"));
    CHECK_EQ(skipReason("1", "kg2"), std::string("invalid quantity: 'kg2'"));
    CHECK_EQ(skipReason("1", "-0.5kg"), std::string("negative quantity: '-0.5kg'"));
}

TEST(stream_error_reporter_format) {
    std::ostringstream out;
    StreamErrorReporter reporter(out);
    reporter.lineSkipped(4, "invalid price: 'abc'");
    CHECK_EQ(out.str(), std::string("line 4 skipped: invalid price: 'abc'\n"));
}
