# CMake generated Testfile for 
# Source directory: D:/Projects/Metrics_derived/c/cJSON
# Build directory: D:/Projects/Metrics_derived/c/secondary tools/Mutation Score/mutation_build
# 
# This file includes the relevant testing commands required for 
# testing this directory and lists subdirectories to be tested as well.
add_test(cJSON_test "D:/Projects/Metrics_derived/c/secondary tools/Mutation Score/mutation_build/cJSON_test")
set_tests_properties(cJSON_test PROPERTIES  _BACKTRACE_TRIPLES "D:/Projects/Metrics_derived/c/cJSON/CMakeLists.txt;248;add_test;D:/Projects/Metrics_derived/c/cJSON/CMakeLists.txt;0;")
subdirs("tests")
subdirs("fuzzing")
