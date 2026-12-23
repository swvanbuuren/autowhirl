add_executable(test_ab test_ab.cpp)
target_link_libraries(test_ab PRIVATE autowhirl::core)
add_test(NAME ab_model COMMAND test_ab)
