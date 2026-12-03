# Integration test for one case: runs the real bill program on <case>.in
# and compares the result with <case>.out.
#
# The program must exit with 0. Both the printed bill (stdout) and the written
# output file must match <case>.out. Invalid lines do not stop the program,
# they are only reported on stderr:
#   - if <case>.err exists, stderr must match it;
#   - otherwise stderr must be empty.
#
# Usage: cmake -DPROGRAM=<bill exe> -DINPUT=<case>.in -DEXPECTED=<case>.out
#              -DACTUAL=<output file> -P run_case.cmake

foreach(var PROGRAM INPUT EXPECTED ACTUAL)
    if(NOT DEFINED ${var})
        message(FATAL_ERROR "${var} is not set")
    endif()
endforeach()
if(NOT EXISTS "${EXPECTED}")
    message(FATAL_ERROR "Missing expected file ${EXPECTED}")
endif()

# Compares two texts ignoring CRLF/LF differences and surrounding whitespace.
function(expect_same_text what expected actual)
    foreach(text expected actual)
        string(REPLACE "\r\n" "\n" ${text} "${${text}}")
        string(STRIP "${${text}}" ${text})
    endforeach()
    if(NOT actual STREQUAL expected)
        message(FATAL_ERROR
            "${what} differs\n"
            "--- expected ---\n${expected}\n"
            "--- actual ---\n${actual}")
    endif()
endfunction()

file(REMOVE "${ACTUAL}")

execute_process(
    COMMAND "${PROGRAM}" "${INPUT}" "${ACTUAL}"
    RESULT_VARIABLE exit_code
    OUTPUT_VARIABLE stdout
    ERROR_VARIABLE stderr
)

if(NOT exit_code EQUAL 0)
    message(FATAL_ERROR "bill exited with ${exit_code}:\n${stderr}")
endif()

# stderr: messages about skipped lines
get_filename_component(case_dir "${EXPECTED}" DIRECTORY)
get_filename_component(case_name "${EXPECTED}" NAME_WLE)
set(expected_err_file "${case_dir}/${case_name}.err")
set(expected_err "")
if(EXISTS "${expected_err_file}")
    file(READ "${expected_err_file}" expected_err)
endif()
expect_same_text("stderr (expected ${expected_err_file})" "${expected_err}" "${stderr}")

# stdout: the printed bill
file(READ "${EXPECTED}" expected_text)
expect_same_text("stdout (expected ${EXPECTED})" "${expected_text}" "${stdout}")

# Output file: --ignore-eol, expected files may have CRLF or LF line endings.
if(NOT EXISTS "${ACTUAL}")
    message(FATAL_ERROR "bill did not write ${ACTUAL}")
endif()
execute_process(
    COMMAND "${CMAKE_COMMAND}" -E compare_files --ignore-eol "${ACTUAL}" "${EXPECTED}"
    RESULT_VARIABLE differs
)
if(NOT differs EQUAL 0)
    file(READ "${ACTUAL}" actual_text)
    message(FATAL_ERROR
        "Output file differs from ${EXPECTED}\n"
        "--- expected ---\n${expected_text}\n"
        "--- actual ---\n${actual_text}")
endif()
