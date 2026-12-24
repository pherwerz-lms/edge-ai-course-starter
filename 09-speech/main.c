// main.c: gives eight saved clips to the keyword spotter and prints its answers. For the PC and for the Pico
#include <stdio.h>

#include "clips.h"
#include "speech.h"

#ifdef PICO_ON_DEVICE
#include "hardware/structs/timer.h"
#include "pico/stdlib.h"
#endif

static const char *const names[ANSWERS] = {"silence", "unknown", "yes", "no"};

// On the PC there is no timer to read, and its times would say nothing about the chip
static uint32_t now(void)
{
#ifdef PICO_ON_DEVICE
    return timer_hw->timerawl;
#else
    return 0;
#endif
}

int main(void)
{
    static int8_t features[FRAMES][BANDS];
    int8_t scores[ANSWERS];
    uint32_t start, middle, end;

#ifdef PICO_ON_DEVICE
    stdio_init_all();
    sleep_ms(500);
#endif
    for (int n = 0; n < CLIPS; n++) {
        int best = 0;
        int result;

        start = now();
        result = speech_features(clips[n], features);
        middle = now();
        if (result == 0) {
            result = speech_classify(features, scores);
        }
        end = now();
        if (result != 0) {
            printf("clip %d: error %d\n", n + 1, result);
            return 1;
        }
        for (int i = 1; i < ANSWERS; i++) {
            best = scores[i] > scores[best] ? i : best;
        }
        printf("clip %d: %-7s  %4d %4d %4d %4d", n + 1, names[best], scores[0], scores[1], scores[2], scores[3]);
#ifdef PICO_ON_DEVICE
        printf("  features %lu ms, model %lu ms", (middle - start + 500) / 1000, (end - middle + 500) / 1000);
#endif
        printf("\n");
    }
    (void)start, (void)middle, (void)end;
    printf("arena %u bytes used\n", (unsigned)speech_arena_used());
    return 0;
}
