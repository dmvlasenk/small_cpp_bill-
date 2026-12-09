#pragma once

#include <iosfwd>
#include <string>

namespace bill {

// ---------------------------------------------------------------------------
// Receives messages about input lines that were skipped
// ---------------------------------------------------------------------------
class ErrorReporter {
public:
    virtual ~ErrorReporter() = default;

    virtual void lineSkipped(int lineNo, const std::string& reason) = 0;
};

// Writes "line <N> skipped: <reason>" to a stream, e.g. std::cerr
class StreamErrorReporter final : public ErrorReporter {
public:
    explicit StreamErrorReporter(std::ostream& out) : out_(out) {}

    void lineSkipped(int lineNo, const std::string& reason) override;

private:
    std::ostream& out_;
};

}  // namespace bill
