#include "test_framework.h"

int main() {
    int failedTests = 0;
    for (const auto& t : testfw::registry()) {
        const int before = testfw::failures();
        try {
            t.fn();
        } catch (const std::exception& e) {
            testfw::fail(t.name, 0, std::string("unexpected exception: ") + e.what());
        } catch (...) {
            testfw::fail(t.name, 0, "unexpected unknown exception");
        }
        const bool ok = testfw::failures() == before;
        if (!ok) ++failedTests;
        std::cout << (ok ? "[  OK  ] " : "[ FAIL ] ") << t.name << '\n';
    }
    const int total = static_cast<int>(testfw::registry().size());
    std::cout << total - failedTests << '/' << total
              << " tests passed\n";
    return failedTests == 0 ? 0 : 1;
}
