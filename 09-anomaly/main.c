// main.c: an anomaly score in whole numbers, for twelve windows of a motor's vibration
#include <stdio.h>
#include <stdlib.h>

#include "pico/stdlib.h"
#include "vibration.h"

#define THRESHOLD 30            // in tenths of a spread: 3.0 spreads

static int32_t square_root(uint32_t value)
{
    uint32_t root = 0;

    for (uint32_t bit = 1u << 15; bit != 0; bit >>= 1) {
        if ((root + bit) * (root + bit) <= value) {
            root += bit;
        }
    }
    return (int32_t)root;
}

// Mean, root mean square and peak-to-peak, as in the module on features
static void describe(const int16_t window[SAMPLES], int32_t result[FEATURES])
{
    int32_t sum = 0;
    uint32_t squares = 0;
    int32_t least = window[0];
    int32_t most = window[0];

    for (int n = 0; n < SAMPLES; n++) {
        sum += window[n];
        squares += (uint32_t)(window[n] * window[n]);
        least = window[n] < least ? window[n] : least;
        most = window[n] > most ? window[n] : most;
    }
    result[0] = (sum >= 0 ? sum + SAMPLES / 2 : sum - SAMPLES / 2) / SAMPLES;
    result[1] = square_root(squares / SAMPLES);
    result[2] = most - least;
}

// How strange a window is, in tenths of a spread. The feature that is furthest away decides
static int32_t score(const int32_t features[FEATURES])
{
    int32_t largest = 0;

    // Your part: for each feature the distance from means[i], times 10, divided by spreads[i].
    // abs() is in stdlib.h
    (void)features;             // take this line out when you use them
    return largest;
}

int main(void)
{
    stdio_init_all();
    sleep_ms(500);
    for (int n = 0; n < WINDOWS; n++) {
        int32_t features[FEATURES];
        int32_t result;

        describe(windows[n], features);
        result = score(features);
        printf("%2d: score %3d%s\n", n + 1, (int)result, result > THRESHOLD ? "  strange" : "");
    }
    while (1) {
        tight_loop_contents();
    }
}
