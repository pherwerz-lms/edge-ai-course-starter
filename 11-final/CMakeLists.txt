cmake_minimum_required(VERSION 3.13...4.2)

# The model, from the course folder. -DMODEL=... on the command line goes before this line
set(MODEL 11-final/models/large.tflite CACHE FILEPATH "The model file")
include(${CMAKE_CURRENT_LIST_DIR}/../firmware/common/tflm.cmake)
if(NOT PC)
  set(PICO_BOARD pico CACHE STRING "The board")
  include($ENV{PICO_SDK_PATH}/external/pico_sdk_import.cmake)
endif()

project(final C CXX ASM)
set(CMAKE_C_STANDARD 17)
set(CMAKE_CXX_STANDARD 17)
add_executable(final main.c windows.c)
use_model(final)

if(NOT PC)
  pico_sdk_init()
  target_link_libraries(final pico_stdlib)
  pico_enable_stdio_uart(final 1)
  pico_enable_stdio_usb(final 0)
  pico_add_extra_outputs(final)
endif()
