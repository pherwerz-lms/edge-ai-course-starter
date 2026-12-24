// speech.cc: two models, one after the other, in the same arena. The first turns sound into features,
// the second turns features into an answer. After the example micro_speech of LiteRT for Microcontrollers,
// Copyright The TensorFlow Authors, Apache License 2.0
#include "speech.h"

#include <algorithm>

#include "tensorflow/lite/micro/micro_interpreter.h"
#include "tensorflow/lite/micro/micro_mutable_op_resolver.h"
#include "tensorflow/lite/micro/schema/schema_generated.h"

#ifdef PICO_ON_DEVICE
#include <cstdio>

#include "tensorflow/lite/micro/cortex_m_generic/debug_log_callback.h"

static void print_message(const char *text)
{
    std::fputs(text, stdout);
}
#endif

extern "C" {
extern const unsigned char preprocessor_data[];
extern const unsigned char speech_data[];
}

namespace {
constexpr size_t kArenaSize = 28600;        // Google's own figure for this example
constexpr int kFrame = 480;                 // samples in 30 ms
constexpr int kStep = 320;                  // samples in 20 ms

alignas(16) uint8_t arena[kArenaSize];
size_t used;

using PreprocessorOperators = tflite::MicroMutableOpResolver<18>;
using SpeechOperators = tflite::MicroMutableOpResolver<4>;

void add_operators(PreprocessorOperators &list)
{
    list.AddReshape();
    list.AddCast();
    list.AddStridedSlice();
    list.AddConcatenation();
    list.AddMul();
    list.AddAdd();
    list.AddDiv();
    list.AddMinimum();
    list.AddMaximum();
    list.AddWindow();
    list.AddFftAutoScale();
    list.AddRfft();
    list.AddEnergy();
    list.AddFilterBank();
    list.AddFilterBankSquareRoot();
    list.AddFilterBankSpectralSubtraction();
    list.AddPCAN();
    list.AddFilterBankLog();
}
}  // namespace

int speech_features(const int16_t clip[CLIP_SAMPLES], int8_t features[FRAMES][BANDS])
{
#ifdef PICO_ON_DEVICE
    RegisterDebugLogCallback(print_message);
#endif
    PreprocessorOperators operators;
    add_operators(operators);
    tflite::MicroInterpreter interpreter(tflite::GetModel(preprocessor_data), operators, arena, kArenaSize);

    if (interpreter.AllocateTensors() != kTfLiteOk) {
        return -1;
    }
    used = std::max(used, interpreter.arena_used_bytes());
    for (int frame = 0; frame < FRAMES; frame++) {
        std::copy_n(clip + frame * kStep, kFrame, interpreter.input(0)->data.i16);
        if (interpreter.Invoke() != kTfLiteOk) {
            return -2;
        }
        std::copy_n(interpreter.output(0)->data.int8, BANDS, features[frame]);
    }
    return 0;
}

int speech_classify(const int8_t features[FRAMES][BANDS], int8_t scores[ANSWERS])
{
    SpeechOperators operators;
    operators.AddReshape();
    operators.AddFullyConnected();
    operators.AddDepthwiseConv2D();
    operators.AddSoftmax();
    tflite::MicroInterpreter interpreter(tflite::GetModel(speech_data), operators, arena, kArenaSize);

    if (interpreter.AllocateTensors() != kTfLiteOk) {
        return -1;
    }
    used = std::max(used, interpreter.arena_used_bytes());
    std::copy_n(&features[0][0], FRAMES * BANDS, interpreter.input(0)->data.int8);
    if (interpreter.Invoke() != kTfLiteOk) {
        return -2;
    }
    std::copy_n(interpreter.output(0)->data.int8, ANSWERS, scores);
    return 0;
}

size_t speech_arena_used(void)
{
    return used;
}
