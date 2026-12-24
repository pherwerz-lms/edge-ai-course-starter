cmake_minimum_required(VERSION 3.13...4.2)

set(PICO_BOARD pico CACHE STRING "The board")
include($ENV{PICO_SDK_PATH}/external/pico_sdk_import.cmake)

project(collect C CXX ASM)
set(CMAKE_C_STANDARD 17)
pico_sdk_init()

# mpu6050.c, mpu6050.h, bus.c and bus.h are not here on purpose: they are your own, from Embedded 1
add_executable(collect main.c sensor.c mpu6050.c bus.c)
target_compile_options(collect PRIVATE -Wall -Wextra)
target_link_libraries(collect pico_stdlib)
pico_enable_stdio_uart(collect 1)
pico_enable_stdio_usb(collect 0)
pico_add_extra_outputs(collect)
