cmake_minimum_required(VERSION 3.13...4.2)

include(${CMAKE_CURRENT_LIST_DIR}/../firmware/common/tflm.cmake)
if(NOT PC)
  set(PICO_BOARD pico CACHE STRING "The board")
  include($ENV{PICO_SDK_PATH}/external/pico_sdk_import.cmake)
endif()

project(replay C CXX ASM)
set(CMAKE_C_STANDARD 17)
set(CMAKE_CXX_STANDARD 17)
add_executable(replay main.c)
use_model(replay)
if(SWAPPED)                 # the first two axes change places: a fault on purpose
  target_compile_definitions(replay PRIVATE SWAPPED=1)
endif()

if(NOT PC)
  pico_sdk_init()
  target_link_libraries(replay pico_stdlib)
  pico_enable_stdio_uart(replay 1)
  pico_enable_stdio_usb(replay 0)
  pico_add_extra_outputs(replay)
endif()
