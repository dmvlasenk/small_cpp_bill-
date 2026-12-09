#include "error_reporter.h"

#include <ostream>

namespace bill {

void StreamErrorReporter::lineSkipped(int lineNo, const std::string& reason) {
    out_ << "line " << lineNo << " skipped: " << reason << '\n';
}

}  // namespace bill
