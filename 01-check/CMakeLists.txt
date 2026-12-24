cmake_minimum_required(VERSION 3.13...4.2)

set(PICO_BOARD pico CACHE STRING "The board")
include($ENV{PICO_SDK_PATH}/external/pico_sdk_import.cmake)

project(check C CXX ASM)
set(CMAKE_C_STANDARD 17)
pico_sdk_init()

add_executable(check main.c)
target_compile_options(check PRIVATE -Wall -Wextra)
target_link_libraries(check pico_stdlib)
pico_enable_stdio_uart(check 1)
pico_enable_stdio_usb(check 0)
pico_add_extra_outputs(check)
