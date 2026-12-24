// sensor.h: the two functions that this course wants from a motion sensor. Behind them is your own driver
#ifndef SENSOR_H
#define SENSOR_H

#include <stdint.h>

struct sensor_values {
    int16_t accel[3];           // x, y, z in thousandths of a g
    int16_t gyro[3];            // x, y, z in tenths of a degree a second
    int16_t temperature;        // in hundredths of a degree Celsius
};

int sensor_start(void);                             // 0, or the error of your driver
int sensor_read(struct sensor_values *values);      // the same

#endif
