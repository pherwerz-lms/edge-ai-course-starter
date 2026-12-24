// sensor.c: the plug between sensor.h and a driver with the names of Embedded 1's project. Yours may differ
#include "sensor.h"

#include "bus.h"
#include "mpu6050.h"

int sensor_start(void)
{
    int result;

    bus_init();
    result = mpu6050_start();
    return result == MPU6050_WRONG_CHIP ? 0 : result;       // a clone with another identity works as well
}

int sensor_read(struct sensor_values *values)
{
    struct mpu6050_data data;
    int result = mpu6050_read(&data);

    if (result == 0) {
        for (int axis = 0; axis < 3; axis++) {
            values->accel[axis] = data.accel[axis];
            values->gyro[axis] = data.gyro[axis];
        }
        values->temperature = data.temperature;
    }
    return result;
}
