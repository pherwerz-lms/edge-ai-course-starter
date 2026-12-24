// classifier.cc: the only C++ in this course. It hides the interpreter behind classifier.h
#include "classifier.h"

#include <cmath>

#include "tensorflow/lite/micro/micro_interpreter.h"
#include "tensorflow/lite/micro/micro_mutable_op_resolver.h"
#include "tensorflow/lite/micro/schema/schema_generated.h"

#ifdef PICO_ON_DEVICE
#include <cstdio>

#include "tensorflow/lite/micro/cortex_m_generic/debug_log_callback.h"

// On the Pico the interpreter does not know where to print its messages. This shows it the serial port
static void print_message(const char *text)
{
    std::fputs(text, stdout);
}
#endif

#ifndef ARENA_SIZE
#define ARENA_SIZE 4096
#endif

namespace {
alignas(16) uint8_t arena[ARENA_SIZE];
tflite::MicroMutableOpResolver<2> operators;
tflite::MicroInterpreter *interpreter;
TfLiteTensor *input_tensor;
TfLiteTensor *output_tensor;
}  // namespace

int classifier_init(const unsigned char *data)
{
    const tflite::Model *model = tflite::GetModel(data);

#ifdef PICO_ON_DEVICE
    RegisterDebugLogCallback(print_message);
#endif
    if (model->version() != TFLITE_SCHEMA_VERSION) {
        return CLASSIFIER_BAD_MODEL;
    }
    operators.AddFullyConnected();
    operators.AddSoftmax();

    static tflite::MicroInterpreter only_one(model, operators, arena, ARENA_SIZE);
    interpreter = &only_one;
    if (interpreter->AllocateTensors() != kTfLiteOk) {
        return CLASSIFIER_NO_MEMORY;
    }
    input_tensor = interpreter->input(0);
    output_tensor = interpreter->output(0);
    if (input_tensor->type != kTfLiteInt8 || output_tensor->type != kTfLiteInt8) {
        return CLASSIFIER_NOT_INT8;
    }
    return CLASSIFIER_OK;
}

int classifier_run(const int32_t *input, int8_t scores[CLASSES])
{
    const float scale = input_tensor->params.scale;
    const int32_t zero_point = input_tensor->params.zero_point;

    for (int i = 0; i < classifier_inputs(); i++) {
        const float real = static_cast<float>(input[i]) / 1000.0f;
        int32_t stored = static_cast<int32_t>(std::lroundf(real / scale)) + zero_point;

        stored = stored < -128 ? -128 : stored > 127 ? 127 : stored;
        input_tensor->data.int8[i] = static_cast<int8_t>(stored);
    }
    if (interpreter->Invoke() != kTfLiteOk) {
        return CLASSIFIER_FAILED;
    }
    for (int i = 0; i < CLASSES; i++) {
        scores[i] = output_tensor->data.int8[i];
    }
    return CLASSIFIER_OK;
}

int classifier_inputs(void)
{
    return static_cast<int>(input_tensor->bytes);
}

size_t classifier_arena_used(void)
{
    return interpreter->arena_used_bytes();
}
