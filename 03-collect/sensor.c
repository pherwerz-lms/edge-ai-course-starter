// sensor.c: the plug between sensor.h and your driver. Only this file knows the names in your mpu6050.h
#include "sensor.h"

#include "mpu6050.h"

int sensor_start(void)
{
    // Your part: call the function of your driver that wakes the sensor and sets its ranges
    return -1;
}

int sensor_read(struct sensor_values *values)
{
    // Your part: read all values with your driver, and copy them into *values
    return -1;
}
