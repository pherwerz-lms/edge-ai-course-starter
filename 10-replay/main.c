// main.c: reads windows from the serial port, runs the model on each and answers. For the PC and for the Pico
#include <stdbool.h>
#include <stdio.h>

#include "classifier.h"
#include "gesture_features.h"

#ifdef PICO_ON_DEVICE
#include "pico/stdlib.h"
#endif

#define NUMBERS (WINDOW * CHANNELS)

extern const unsigned char model_data[];
static const char *const names[CLASSES] = {"idle", "wave", "lift", "circle"};

static int digit(int c)
{
    return c >= '0' && c <= '9' ? c - '0' : c >= 'a' && c <= 'f' ? c - 'a' + 10 : -1;
}

// Reads one line of the form W, numbers, sum. False: it was damaged. *end becomes true when the input is over
static bool read_window(int16_t window[WINDOW][CHANNELS], bool *end)
{
    uint32_t value = 0;
    uint32_t sum = 0;
    int digits = 0;
    int c;

    while ((c = getchar()) != 'W') {
        if (c == EOF) {
            *end = true;
            return false;
        }
    }
    while ((c = getchar()) != '\n') {
        const int number = digits / 4;

        if (digit(c) < 0 || number > NUMBERS) {
            return false;
        }
        value = (value << 4 | (uint32_t)digit(c)) & 0xFFFF;
        digits++;
        if (digits % 4 == 0 && number < NUMBERS) {
#ifdef SWAPPED
            const int channel = number % CHANNELS == 0 ? 1 : number % CHANNELS == 1 ? 0 : number % CHANNELS;
#else
            const int channel = number % CHANNELS;
#endif
            window[number / CHANNELS][channel] = (int16_t)value;
            sum += value;
        }
    }
    return digits == (NUMBERS + 1) * 4 && value == (sum & 0xFFFF);
}

int main(void)
{
    static int16_t window[WINDOW][CHANNELS];
    static int32_t input[NUMBERS];
    int8_t scores[CLASSES];
    bool end = false;
    int result;

#ifdef PICO_ON_DEVICE
    stdio_init_all();
#endif
    setvbuf(stdout, NULL, _IONBF, 0);
    result = classifier_init(model_data);
    if (result != CLASSIFIER_OK) {
        printf("classifier_init: error %d\n", result);
        return 1;
    }
    while (!end) {
        int best = 0;

        if (!read_window(window, &end)) {
            if (!end) {
                printf("E the line was damaged\n");
            }
            continue;
        }
        features(window, input);
        if (classifier_run(input, scores) != CLASSIFIER_OK) {
            printf("E the model failed\n");
            continue;
        }
        for (int i = 1; i < CLASSES; i++) {
            best = scores[i] > scores[best] ? i : best;
        }
        printf("R %s %d %d %d %d\n", names[best], scores[0], scores[1], scores[2], scores[3]);
    }
    return 0;
}
