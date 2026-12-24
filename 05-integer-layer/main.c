// main.c: a dense layer in integers only. The numbers are those of the exercise "An int8 dense layer, end to end"
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>

#include "pico/stdlib.h"

#define INPUTS 6
#define NEURONS 4
#define EXAMPLES 8

#define INPUT_ZERO (-100)
#define OUTPUT_ZERO (-35)
#define MULTIPLIER 1968676583
#define SHIFT 38

static const int8_t weights[NEURONS][INPUTS] = {
    {-65, -42, -78, -24, -56, 28},
    {-21, 96, -31, 121, -17, 2},
    {-8, -56, 127, -66, 53, -19},
    {4, 72, 63, 33, -41, 10},
};
static const int32_t biases[NEURONS] = {10769, -4605, -2599, -5273};
static const int8_t examples[EXAMPLES][INPUTS] = {
    {-97, -93, -98, -92, -92, -93},
    {-84, 19, -63, 19, -88, -54},
    {-85, -88, 60, -91, 1, -90},
    {-73, -34, -6, -61, -72, -81},
    {-77, -9, -67, 2, -73, -60},
    {-97, -90, -92, -97, -98, -99},
    {-73, -31, 34, -44, -65, -81},
    {-82, -89, 59, -85, 2, -93},
};

static void dense_int8(const int8_t inputs[INPUTS], int8_t outputs[NEURONS])
{
    (void)inputs;               // take this line out when you use them

    for (int neuron = 0; neuron < NEURONS; neuron++) {
        int32_t total = biases[neuron];

        // 1. For each input: add weight * (input - INPUT_ZERO) to total

        // 2. Rescale: times MULTIPLIER, plus half of what is cut off, shifted right by SHIFT.
        //    The product needs more than 32 bits
        int32_t result = 0;

        // 3. Add OUTPUT_ZERO, and clamp to -128 and 127

        outputs[neuron] = (int8_t)result;
    }
}

int main(void)
{
    int8_t outputs[NEURONS];

    stdio_init_all();
    sleep_ms(500);
    for (int n = 0; n < EXAMPLES; n++) {
        dense_int8(examples[n], outputs);
        printf("%d: %d %d %d %d\n", n + 1, outputs[0], outputs[1], outputs[2], outputs[3]);
    }
    while (1) {
        tight_loop_contents();
    }
}
