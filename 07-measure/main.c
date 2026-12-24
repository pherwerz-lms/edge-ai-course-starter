// main.c: how long the features and the model take, over a hundred runs. Only for the Pico
#include <stdio.h>

#include "classifier.h"
#include "gesture_features.h"
#include "hardware/structs/timer.h"
#include "pico/stdlib.h"
#include "windows.h"

#define RUNS 100
#define PROBE 16                // high while the model works, for a logic analyser

extern const unsigned char model_data[];
extern const unsigned int model_size;

static void show(const char *name, const uint32_t times[RUNS])
{
    uint32_t least = times[0], most = times[0], sum = 0;

    for (int n = 0; n < RUNS; n++) {
        least = times[n] < least ? times[n] : least;
        most = times[n] > most ? times[n] : most;
        sum += times[n];
    }
    printf("# %s: least %lu us, mean %lu us, most %lu us\n", name, least, (sum + RUNS / 2) / RUNS, most);
}

int main(void)
{
    static int32_t input[WINDOW * CHANNELS];
    static uint32_t feature_us[RUNS], model_us[RUNS];
    int8_t scores[CLASSES];
    int result;

    stdio_init_all();
    gpio_init(PROBE);
    gpio_set_dir(PROBE, GPIO_OUT);
    sleep_ms(500);
    result = classifier_init(model_data);
    if (result != CLASSIFIER_OK) {
        printf("classifier_init: error %d\n", result);
        return 1;
    }

    for (int n = 0; n < RUNS; n++) {        // nothing is printed in here: printing takes longer than the model
        const int16_t (*window)[CHANNELS] = windows[n % WINDOW_COUNT];
        const uint32_t start = timer_hw->timerawl;
        uint32_t middle;

        if (classifier_inputs() == FEATURES) {
            features(window, input);
        } else {
            for (int i = 0; i < WINDOW * CHANNELS; i++) {
                input[i] = window[i / CHANNELS][i % CHANNELS];
            }
        }
        middle = timer_hw->timerawl;
        gpio_put(PROBE, 1);
        result = classifier_run(input, scores);
        gpio_put(PROBE, 0);
        model_us[n] = timer_hw->timerawl - middle;
        feature_us[n] = middle - start;
        if (result != CLASSIFIER_OK) {
            printf("classifier_run: error %d\n", result);
            return 1;
        }
    }

    printf("run,features_us,model_us\n");
    for (int n = 0; n < RUNS; n++) {
        printf("%d,%lu,%lu\n", n + 1, feature_us[n], model_us[n]);
    }
    printf("# model %u bytes, arena %u bytes used\n", model_size, (unsigned)classifier_arena_used());
    show("features", feature_us);
    show("model", model_us);
    while (1) {
        tight_loop_contents();
    }
}
