// gesture_features.c: whole numbers only. No pin, no bus and no clock in here
#include "gesture_features.h"

// The largest whole number whose square is not above value
static uint32_t square_root(uint32_t value)
{
    uint32_t root = 0;

    for (uint32_t bit = 1u << 15; bit != 0; bit >>= 1) {
        if ((root + bit) * (root + bit) <= value) {
            root += bit;
        }
    }
    return root;
}

void features(const int16_t window[WINDOW][CHANNELS], int32_t result[FEATURES])
{
    for (int channel = 0; channel < CHANNELS; channel++) {
        int32_t sum = 0;
        uint32_t squares = 0;           // at most 50 * 2500 * 2500 = 312,500,000: it fits
        int32_t least = window[0][channel];
        int32_t most = window[0][channel];

        for (int n = 0; n < WINDOW; n++) {
            const int32_t value = window[n][channel];

            sum += value;
            squares += (uint32_t)(value * value);
            least = value < least ? value : least;
            most = value > most ? value : most;
        }
        *result++ = (sum >= 0 ? sum + WINDOW / 2 : sum - WINDOW / 2) / WINDOW;
        *result++ = (int32_t)square_root(squares / WINDOW);
        *result++ = most - least;
    }
}
