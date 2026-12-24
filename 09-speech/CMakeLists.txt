cmake_minimum_required(VERSION 3.13...4.2)

include(${CMAKE_CURRENT_LIST_DIR}/../firmware/common/tflm.cmake)
if(NOT PC)
  set(PICO_BOARD pico CACHE STRING "The board")
  include($ENV{PICO_SDK_PATH}/external/pico_sdk_import.cmake)
endif()

project(speech C CXX ASM)
set(CMAKE_C_STANDARD 17)
set(CMAKE_CXX_STANDARD 17)

# The two models and the eight clips become arrays in flash
set(SPEECH $ENV{TFLM_PATH}/speech)
file(GLOB sounds ${CMAKE_CURRENT_LIST_DIR}/clips/*.wav)
add_custom_command(OUTPUT preprocessor.c DEPENDS ${SPEECH}/audio_preprocessor_int8.tflite VERBATIM
  COMMAND python3 ${COURSE}/ml/to_c.py ${SPEECH}/audio_preprocessor_int8.tflite ${CMAKE_CURRENT_BINARY_DIR}/preprocessor.c preprocessor)
add_custom_command(OUTPUT speech_model.c DEPENDS ${SPEECH}/micro_speech_quantized.tflite VERBATIM
  COMMAND python3 ${COURSE}/ml/to_c.py ${SPEECH}/micro_speech_quantized.tflite ${CMAKE_CURRENT_BINARY_DIR}/speech_model.c speech)
add_custom_command(OUTPUT clips.c DEPENDS ${sounds} VERBATIM
  COMMAND python3 ${CMAKE_CURRENT_LIST_DIR}/make_clips.py ${CMAKE_CURRENT_LIST_DIR}/clips ${CMAKE_CURRENT_BINARY_DIR}/clips.c)

add_executable(speech main.c speech.cc ${CMAKE_CURRENT_BINARY_DIR}/preprocessor.c ${CMAKE_CURRENT_BINARY_DIR}/speech_model.c ${CMAKE_CURRENT_BINARY_DIR}/clips.c)
target_include_directories(speech PRIVATE ${CMAKE_CURRENT_LIST_DIR})
use_tflm(speech)

if(NOT PC)
  pico_sdk_init()
  target_link_libraries(speech pico_stdlib)
  pico_enable_stdio_uart(speech 1)
  pico_enable_stdio_usb(speech 0)
  pico_add_extra_outputs(speech)
endif()
