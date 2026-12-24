// main.c: the runner of the project that does not work. For the PC and for the Pico
#include <stdio.h>

#include "classifier.h"
#include "gesture_features.h"
#include "windows.h"

#ifdef PICO_ON_DEVICE
#include "pico/stdlib.h"
#endif

extern const unsigned char model_data[];
extern const unsigned int model_size;

static const char *const names[CLASSES] = {"idle", "wave", "lift", "circle"};

int main(void)
{
    static int32_t input[WINDOW * CHANNELS];
    int8_t scores[CLASSES];
    int correct = 0;
    int result;

#ifdef PICO_ON_DEVICE
    stdio_init_all();
    sleep_ms(500);
#endif
    printf("model %u bytes\n", model_size);
    result = classifier_init(model_data);
    if (result != CLASSIFIER_OK) {
        printf("classifier_init: error %d\n", result);
        return 1;
    }
    printf("arena %u bytes used\n", (unsigned)classifier_arena_used());

    for (int n = 0; n < WINDOW_COUNT; n++) {
        int best = 0;

        if (classifier_inputs() == FEATURES) {
            features(windows[n], input);
            for (int i = 0; i < FEATURES; i++) {
                input[i] /= 1000;                           // the model was trained in g, not in thousandths
            }
        } else {                                            // a model that wants the raw window
            for (int i = 0; i < WINDOW * CHANNELS; i++) {
                input[i] = windows[n][i / CHANNELS][i % CHANNELS] / 1000;       // the same
            }
        }
        result = classifier_run(input, scores);
        if (result != CLASSIFIER_OK) {
            printf("classifier_run: error %d\n", result);
            return 1;
        }
        for (int i = 1; i < CLASSES; i++) {
            best = scores[i] > scores[best] ? i : best;
        }
        correct += best == labels[n];
        printf("%2d %-6s  %4d %4d %4d %4d\n", n + 1, names[best], scores[0], scores[1], scores[2], scores[3]);
    }
    printf("%d of %d correct\n", correct, WINDOW_COUNT);
    return 0;
}
