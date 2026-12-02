find_package(Threads REQUIRED)
add_executable(debug_crash EXCLUDE_FROM_ALL crash.cpp)
target_link_libraries(debug_crash PRIVATE lab_options)
add_executable(debug_race EXCLUDE_FROM_ALL race.cpp)
target_link_libraries(debug_race PRIVATE lab_options Threads::Threads)
# Deliberately faulty exercises are never auto-run by CTest or the default build.
