# What the programs with a model share. The practice machine has the interpreter ready in TFLM_PATH.
#   use_model(NAME)     the interpreter, the wrapper, the features, and the model file of -DMODEL=...
# Settings:  -DPC=1  for this computer, and not for the Pico        -DMODEL=<file>  another model
#            -DARENA_SIZE=<bytes>                                   -DCMSIS_NN=1    Arm's faster kernels
set(COMMON ${CMAKE_CURRENT_LIST_DIR})
get_filename_component(COURSE ${COMMON}/../.. ABSOLUTE)
option(PC "Build for this computer" OFF)
option(CMSIS_NN "Take Arm's kernels" OFF)
set(MODEL ${COURSE}/reference/small.tflite CACHE FILEPATH "The model file")
set(ARENA_SIZE 4096 CACHE STRING "Bytes for the tensors")

function(use_tflm target)
  if(PC)
    set(variant pc)
  elseif(CMSIS_NN)
    set(variant pico-cmsis-nn)
  else()
    set(variant pico)
  endif()
  target_include_directories(${target} PRIVATE $ENV{TFLM_PATH}/include ${COMMON})
  # The library was built with this setting. Without it the structs have another size, and nothing fits
  target_compile_definitions(${target} PRIVATE TF_LITE_STATIC_MEMORY)
  target_compile_options(${target} PRIVATE -Wall -Wextra $<$<COMPILE_LANGUAGE:CXX>:-Wno-unused-parameter>)
  target_link_libraries(${target} $ENV{TFLM_PATH}/lib/${variant}/libtflm.a m)
endfunction()

function(use_model target)
  use_tflm(${target})
  get_filename_component(file ${MODEL} ABSOLUTE BASE_DIR ${COURSE})
  add_custom_command(OUTPUT model.c DEPENDS ${file} VERBATIM
    COMMAND python3 ${COURSE}/ml/to_c.py ${file} ${CMAKE_CURRENT_BINARY_DIR}/model.c)
  target_sources(${target} PRIVATE ${COMMON}/classifier.cc ${COMMON}/gesture_features.c ${CMAKE_CURRENT_BINARY_DIR}/model.c)
  set_source_files_properties(${COMMON}/classifier.cc PROPERTIES COMPILE_DEFINITIONS ARENA_SIZE=${ARENA_SIZE})
endfunction()
