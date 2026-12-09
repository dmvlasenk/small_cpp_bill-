cmake_minimum_required(VERSION 3.20)
project(small_cpp_bill VERSION 0.1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

list(APPEND CMAKE_MODULE_PATH "${CMAKE_CURRENT_SOURCE_DIR}/cmake")
include(CompilerWarnings)

option(BILL_BUILD_TESTS "Build unit tests" ON)

# Put all executables into a single bin/ folder
set(CMAKE_RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/bin")

# Program logic as a library, shared by the app and the tests
add_library(bill_core STATIC
    src/text_utils.cpp
    src/price.cpp
    src/quantity.cpp
    src/item.cpp
    src/shopping_list.cpp
    src/value_parsers.cpp
    src/item_parser.cpp
    src/error_reporter.cpp
    src/shopping_list_reader.cpp
    src/bill_formatter.cpp
)
target_include_directories(bill_core PUBLIC "${PROJECT_SOURCE_DIR}/include")
set_project_warnings(bill_core)

add_executable(bill src/main.cpp)
target_link_libraries(bill PRIVATE bill_core)
set_project_warnings(bill)

if(BILL_BUILD_TESTS)
    enable_testing()
    add_subdirectory(tests)
endif()
