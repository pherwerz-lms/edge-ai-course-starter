// main.c: the LED on GP15 blinks and a line appears each second. It shows that building, flashing and serial work
#include <stdio.h>

#include "pico/stdlib.h"

#define LED 15

int main(void)
{
    stdio_init_all();
    gpio_init(LED);
    gpio_set_dir(LED, GPIO_OUT);
    for (int n = 1; ; n++) {
        printf("edge course: ready, second %d\n", n);
        gpio_put(LED, 1);
        sleep_ms(100);
        gpio_put(LED, 0);
        sleep_ms(900);
    }
}
