#include "shopping_list_reader.h"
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
    return ShoppingListReader(errors).read(in);
}

}  // namespace

TEST(reader_reads_all_items) {
    RecordingErrorReporter errors;
    const auto list = readText("Milk, 2.20, 2l\nApples, 3.50, 1.5kg\nBread, 1.80, 1\n", errors);
    CHECK_EQ(list.items().size(), std::size_t(3));
    CHECK_NEAR(list.total(), 11.45, 1e-9);
    CHECK(errors.skipped.empty());
}

TEST(reader_ignores_empty_lines) {
    RecordingErrorReporter errors;
    const auto list = readText("\nMilk,1,1\n   \n\nBread,2,1", errors);  // last line without newline
    CHECK_NEAR(list.total(), 3.0, 1e-9);
    CHECK(errors.skipped.empty());
}

TEST(reader_windows_line_endings) {
    RecordingErrorReporter errors;
    const auto list = readText("Milk,1,2\r\nBread,2,1\r\n", errors);
    CHECK_NEAR(list.total(), 4.0, 1e-9);
    CHECK(errors.skipped.empty());
}

TEST(reader_skips_and_reports_bad_lines) {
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

TEST(reader_reads_item_fields) {
    RecordingErrorReporter errors;
    const auto list = readText("Milk, 2.20, 2l\n", errors);
    CHECK_EQ(list.items().size(), std::size_t(1));
    const Item& item = list.items()[0];
    CHECK_EQ(item.name(), std::string("Milk"));
    CHECK_NEAR(item.unitPrice(), 2.20, 1e-9);
    CHECK_NEAR(item.quantity().value(), 2.0, 1e-9);
    CHECK_EQ(item.quantity().unit(), std::string("l"));
    CHECK_NEAR(item.totalPrice(), 4.40, 1e-9);
}

TEST(reader_trims_fields) {
    RecordingErrorReporter errors;
    const auto list = readText("  Bread , 1.80 , 1 \r\n", errors);
    CHECK_EQ(list.items().size(), std::size_t(1));
    const Item& item = list.items()[0];
    CHECK_EQ(item.name(), std::string("Bread"));
    CHECK_NEAR(item.unitPrice(), 1.80, 1e-9);
    CHECK_NEAR(item.quantity().value(), 1.0, 1e-9);
    CHECK_EQ(item.quantity().unit(), std::string(""));
}

TEST(reader_wrong_field_count) {
    RecordingErrorReporter errors;
    const auto list = readText("Milk,2.20\nMilk\nMilk,2.20,2l,extra\n", errors);
    CHECK(list.items().empty());
    CHECK_EQ(errors.skipped.size(), std::size_t(3));
    CHECK_EQ(errors.skipped[0].second, std::string("expected 3 fields, found 2"));
    CHECK_EQ(errors.skipped[1].second, std::string("expected 3 fields, found 1"));
    CHECK_EQ(errors.skipped[2].second, std::string("expected 3 fields, found 4"));
}

TEST(reader_invalid_price_and_quantity) {
    RecordingErrorReporter errors;
    const auto list =
        readText("Milk,abc,2\nMilk,,2\nMilk,-1,2\nMilk,2.20,abc\nMilk,2.20,-2\n", errors);
    CHECK(list.items().empty());
    CHECK_EQ(errors.skipped.size(), std::size_t(5));
    CHECK_EQ(errors.skipped[1].second, std::string("invalid price: ''"));
    CHECK_EQ(errors.skipped[2].second, std::string("invalid price: '-1'"));
    CHECK_EQ(errors.skipped[3].second, std::string("invalid quantity: 'abc'"));
    CHECK_EQ(errors.skipped[4].second, std::string("negative quantity: '-2'"));
}

TEST(stream_error_reporter_format) {
    std::ostringstream out;
    StreamErrorReporter reporter(out);
    reporter.lineSkipped(4, "invalid price: 'abc'");
    CHECK_EQ(out.str(), std::string("line 4 skipped: invalid price: 'abc'\n"));
}
