add_executable(bill_tests
    test_main.cpp
    test_quantity.cpp
    test_item.cpp
    test_shopping_list.cpp
)
target_link_libraries(bill_tests PRIVATE bill_core)
set_project_warnings(bill_tests)

add_test(NAME unit_tests COMMAND bill_tests)

# --- Tests of the bill program itself ----------------------------------------
set(DATA "${CMAKE_CURRENT_SOURCE_DIR}/data")

add_test(NAME cli_no_args COMMAND bill)
set_tests_properties(cli_no_args PROPERTIES WILL_FAIL TRUE)

add_test(NAME cli_missing_file COMMAND bill "${DATA}/does_not_exist.txt")
set_tests_properties(cli_missing_file PROPERTIES WILL_FAIL TRUE)

add_test(NAME cli_sample COMMAND bill "${DATA}/sample.txt")
set_tests_properties(cli_sample PROPERTIES
    PASS_REGULAR_EXPRESSION "Milk, 2\\.20, 2l, 4\\.40.*Apples, 3\\.50, 1\\.5kg, 5\\.25.*Bread, 1\\.80, 1, 1\\.80.*Total: 11\\.45")

add_test(NAME cli_bad_lines COMMAND bill "${DATA}/with_errors.txt")
set_tests_properties(cli_bad_lines PROPERTIES
    PASS_REGULAR_EXPRESSION "Zeile 2 .*Zeile 4 .*Total: 6\\.00")

# Writes the output file, then a second test compares it to the expected result
add_test(NAME cli_output_file
    COMMAND bill "${DATA}/sample.txt" "${CMAKE_CURRENT_BINARY_DIR}/sample_out.txt")
add_test(NAME cli_output_file_content
    COMMAND ${CMAKE_COMMAND} -E compare_files --ignore-eol
            "${CMAKE_CURRENT_BINARY_DIR}/sample_out.txt" "${DATA}/sample_expected.txt")
set_tests_properties(cli_output_file_content PROPERTIES DEPENDS cli_output_file)
