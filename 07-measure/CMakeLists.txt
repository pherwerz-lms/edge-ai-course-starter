cmake_minimum_required(VERSION 3.13...4.2)

include(${CMAKE_CURRENT_LIST_DIR}/../firmware/common/tflm.cmake)
set(PICO_BOARD pico CACHE STRING "The board")
include($ENV{PICO_SDK_PATH}/external/pico_sdk_import.cmake)

project(measure C CXX ASM)
set(CMAKE_C_STANDARD 17)
set(CMAKE_CXX_STANDARD 17)
pico_sdk_init()

# The same twenty windows as in 06-runner
add_executable(measure main.c ../06-runner/windows.c)
target_include_directories(measure PRIVATE ../06-runner)
use_model(measure)
target_link_libraries(measure pico_stdlib)
pico_enable_stdio_uart(measure 1)
pico_enable_stdio_usb(measure 0)
pico_add_extra_outputs(measure)
