cmake_minimum_required(VERSION 3.20)
project(small_cpp_bill VERSION 0.1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

list(APPEND CMAKE_MODULE_PATH "${CMAKE_CURRENT_SOURCE_DIR}/cmake")
include(CompilerWarnings)

# Put all executables into a single bin/ folder
set(CMAKE_RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/bin")

add_executable(bill
    src/main.cpp
    src/item.cpp
    src/quantity.cpp
    src/shopping_list.cpp
)
target_include_directories(bill PRIVATE "${PROJECT_SOURCE_DIR}/include")
set_project_warnings(bill)
