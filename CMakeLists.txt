cmake_minimum_required(VERSION 3.16)
project(RouteOpt LANGUAGES CXX)

if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release CACHE STRING "Build type" FORCE)
endif()
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_CXX_FLAGS_RELEASE "-O2")
add_compile_options(-Wall -Wextra -Wpedantic)
if(MINGW)
  add_link_options(-static)   # run without the compiler's DLLs on PATH
endif()

add_library(tsp STATIC
  src/tsp_utils.cpp src/brute_force.cpp src/held_karp.cpp
  src/mst_double_tree.cpp src/nearest_neighbor.cpp)
target_include_directories(tsp PUBLIC include)

add_executable(routeopt src/main.cpp)
target_link_libraries(routeopt PRIVATE tsp)
if(WIN32)
  target_link_libraries(routeopt PRIVATE psapi)
endif()
target_compile_definitions(routeopt PRIVATE
  ROUTEOPT_COMPILER="${CMAKE_CXX_COMPILER_ID} ${CMAKE_CXX_COMPILER_VERSION}"
  ROUTEOPT_FLAGS="-std=c++17 ${CMAKE_CXX_FLAGS_RELEASE}"
  ROUTEOPT_BUILD="${CMAKE_BUILD_TYPE}")

enable_testing()
add_executable(routeopt_tests
  tests/test_main.cpp tests/test_validation.cpp tests/test_brute_force.cpp
  tests/test_held_karp.cpp tests/test_mst_double_tree.cpp
  tests/test_nearest_neighbor.cpp)
target_link_libraries(routeopt_tests PRIVATE tsp)
foreach(suite validation brute_force held_karp mst_double_tree nearest_neighbor)
  add_test(NAME ${suite} COMMAND routeopt_tests ${suite})
endforeach()
