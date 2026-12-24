// main.c: a press of the button records 500 samples, 50 a second, and prints each as a line of CSV
#include <stdio.h>

#include "hardware/structs/nvic.h"
#include "hardware/structs/timer.h"
#include "hardware/sync.h"
#include "pico/stdlib.h"
#include "sensor.h"

#define BUTTON 14               // to GND, with the pull-up of the pin
#define LED 15
#define SAMPLES 500
#define PERIOD_MS 20

static volatile uint32_t due;   // samples that are owed. More than 1 means that the loop was too slow

void isr_timer_0(void)
{
    timer_hw->intr = 1u << 0;
    timer_hw->alarm[0] += PERIOD_MS * 1000;
    due++;
}

static void start_timer(void)
{
    due = 0;
    timer_hw->inte = 1u << 0;
    nvic_hw->iser = 1u << 0;
    timer_hw->alarm[0] = timer_hw->timerawl + PERIOD_MS * 1000;
}

static void stop_timer(void)
{
    timer_hw->inte = 0;
    timer_hw->armed = 1u << 0;
}

// Sleeps until the next sample is due. Returns how many are owed
static uint32_t wait_until_due(void)
{
    uint32_t saved = save_and_disable_interrupts();
    uint32_t owed;

    while (due == 0) {
        __wfi();
        restore_interrupts(saved);
        saved = save_and_disable_interrupts();
    }
    owed = due;
    due = 0;
    restore_interrupts(saved);
    return owed;
}

static void wait_for_press(void)
{
    while (gpio_get(BUTTON)) {
        tight_loop_contents();
    }
    sleep_ms(300);              // the hand comes back from the button, and the contacts come to rest
}

static void record(void)
{
    printf("timestamp,ax,ay,az,gx,gy,gz\n");
    start_timer();
    for (int n = 0; n < SAMPLES; n++) {
        struct sensor_values v;
        int result;

        if (wait_until_due() > 1) {
            printf("# too slow at sample %d\n", n);
            break;
        }
        result = sensor_read(&v);
        if (result != 0) {
            printf("# sensor error %d at sample %d\n", result, n);
            break;
        }
        printf("%d,%d,%d,%d,%d,%d,%d\n", n * PERIOD_MS, v.accel[0], v.accel[1], v.accel[2], v.gyro[0], v.gyro[1], v.gyro[2]);
    }
    stop_timer();
    printf("# end\n");
}

int main(void)
{
    int result;

    stdio_init_all();
    gpio_init(BUTTON);
    gpio_pull_up(BUTTON);
    gpio_init(LED);
    gpio_set_dir(LED, GPIO_OUT);
    sleep_ms(100);              // the sensor needs up to 100 ms after power-on

    result = sensor_start();
    if (result != 0) {
        printf("# sensor_start: error %d\n", result);
    }
    printf("# ready\n");
    while (1) {
        wait_for_press();
        gpio_put(LED, 1);
        record();
        gpio_put(LED, 0);
    }
}
