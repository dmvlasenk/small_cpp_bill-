#pragma once

// Minimal test framework without external dependencies.
//   TEST(name) { CHECK(...); CHECK_EQ(a, b); CHECK_NEAR(a, b, eps); CHECK_THROWS(expr); }

#include <cmath>
#include <functional>
#include <utility>
#include <iostream>
#include <string>
#include <vector>

namespace testfw {

struct TestCase {
    const char* name;
    std::function<void()> fn;
};

inline std::vector<TestCase>& registry() {
    static std::vector<TestCase> tests;
    return tests;
}

inline int& failures() {
    static int count = 0;
    return count;
}

struct Registrar {
    Registrar(const char* name, std::function<void()> fn) {
        registry().push_back({name, std::move(fn)});
    }
};

inline void fail(const char* file, int line, const std::string& msg) {
    ++failures();
    std::cerr << file << ':' << line << ": FAILED: " << msg << '\n';
}

}  // namespace testfw

#define TEST(name)                                              \
    static void name();                                         \
    static ::testfw::Registrar name##_registrar(#name, &name);  \
    static void name()

#define CHECK(cond)                                             \
    do {                                                        \
        if (!(cond)) ::testfw::fail(__FILE__, __LINE__, #cond); \
    } while (0)

#define CHECK_EQ(a, b)                                                              \
    do {                                                                            \
        const auto& va_ = (a);                                                      \
        const auto& vb_ = (b);                                                      \
        if (!(va_ == vb_))                                                          \
            ::testfw::fail(__FILE__, __LINE__, std::string(#a " == " #b));          \
    } while (0)

#define CHECK_NEAR(a, b, eps)                                                       \
    do {                                                                            \
        if (std::fabs((a) - (b)) > (eps))                                           \
            ::testfw::fail(__FILE__, __LINE__,                                      \
                           std::string(#a " ~= " #b " (") + std::to_string(a) +     \
                               " vs " + std::to_string(b) + ")");                   \
    } while (0)

#define CHECK_THROWS(expr)                                                          \
    do {                                                                            \
        bool thrown_ = false;                                                       \
        try {                                                                       \
            (void)(expr);                                                           \
        } catch (...) {                                                             \
            thrown_ = true;                                                         \
        }                                                                           \
        if (!thrown_)                                                               \
            ::testfw::fail(__FILE__, __LINE__, "expected exception: " #expr);       \
    } while (0)
