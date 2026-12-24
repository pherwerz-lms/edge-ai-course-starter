// classifier.h: a model behind two functions of C. The C++ is in classifier.cc
#ifndef CLASSIFIER_H
#define CLASSIFIER_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define CLASSES 4               // idle, wave, lift, circle

enum {
    CLASSIFIER_OK = 0,
    CLASSIFIER_BAD_MODEL = -30, // made for another version of the interpreter
    CLASSIFIER_NO_MEMORY = -31, // the arena is too small, or an operator is missing
    CLASSIFIER_NOT_INT8 = -32,  // the model wants floats
    CLASSIFIER_FAILED = -33,    // an operator reported an error
};

// Prepares the model. Call it once. The array must stay where it is
int classifier_init(const unsigned char *model);

// input: the numbers the model was trained on, in thousandths. scores: one for each class, -128 to 127
int classifier_run(const int32_t *input, int8_t scores[CLASSES]);

int classifier_inputs(void);            // how many numbers classifier_run expects
size_t classifier_arena_used(void);     // bytes of the arena that the model needs

#ifdef __cplusplus
}
#endif

#endif
