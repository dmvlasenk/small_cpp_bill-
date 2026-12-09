# Test groups (CTest labels), run one group with `ctest -L <label>`:
#   unit        - bill_tests, unit tests of the classes
#   integration - runs the real bill program
set(TEST_DATA_DIR "${CMAKE_CURRENT_SOURCE_DIR}/data")

# --- Unit tests ---------------------------------------------------------------
add_executable(bill_tests
    test_main.cpp
    test_text_utils.cpp
    test_domain.cpp
    test_value_parsers.cpp
    test_item_parser.cpp
    test_shopping_list_reader.cpp
    test_bill_formatter.cpp
)
target_link_libraries(bill_tests PRIVATE bill_core)
set_project_warnings(bill_tests)

add_test(NAME unit_tests COMMAND bill_tests)
set_tests_properties(unit_tests PROPERTIES LABELS unit)

# --- Integration tests --------------------------------------------------------
# Every <case>.in in data/cases/success/ is one test, report_matches_reference_<case>:
# bill must exit with 0, print <case>.out and write it to the output file;
# stderr must match <case>.err if it exists, or be empty (see cmake/run_case.cmake).
file(MAKE_DIRECTORY "${CMAKE_CURRENT_BINARY_DIR}/cases")
file(GLOB case_inputs CONFIGURE_DEPENDS "${TEST_DATA_DIR}/cases/success/*.in")
foreach(case_input IN LISTS case_inputs)
    get_filename_component(case_dir "${case_input}" DIRECTORY)
    get_filename_component(case_name "${case_input}" NAME_WLE)
    set(test_name report_matches_reference_${case_name})
    add_test(NAME ${test_name}
        COMMAND ${CMAKE_COMMAND}
            -DPROGRAM=$<TARGET_FILE:bill>
            -DINPUT=${case_input}
            -DEXPECTED=${case_dir}/${case_name}.out
            -DACTUAL=${CMAKE_CURRENT_BINARY_DIR}/cases/${case_name}.out
            -P "${CMAKE_CURRENT_SOURCE_DIR}/cmake/run_case.cmake")
    set_tests_properties(${test_name} PROPERTIES LABELS integration)
endforeach()

# Wrong command line: bill must exit with non-zero and print the error.
add_test(NAME error_no_args COMMAND bill)
set_tests_properties(error_no_args PROPERTIES
    WILL_FAIL TRUE
    LABELS integration)

add_test(NAME error_missing_file COMMAND bill "${TEST_DATA_DIR}/does_not_exist.txt")
set_tests_properties(error_missing_file PROPERTIES
    WILL_FAIL TRUE
    LABELS integration)
