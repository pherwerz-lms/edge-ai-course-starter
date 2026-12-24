// speech.h: Google's keyword spotter micro_speech behind three functions of C
#ifndef SPEECH_H
#define SPEECH_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define CLIP_SAMPLES 16000      // one second at 16,000 samples a second
#define FRAMES 49               // each 30 ms long, a new one every 20 ms
#define BANDS 40                // values for each frame
#define ANSWERS 4               // silence, unknown, yes, no

// All return 0, or an error below 0
int speech_features(const int16_t clip[CLIP_SAMPLES], int8_t features[FRAMES][BANDS]);
int speech_classify(const int8_t features[FRAMES][BANDS], int8_t scores[ANSWERS]);
size_t speech_arena_used(void);         // the larger of the two models

#ifdef __cplusplus
}
#endif

#endif
