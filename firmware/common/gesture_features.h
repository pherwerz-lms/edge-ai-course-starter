// gesture_features.h: from a window of readings to 18 numbers. The same sums as features() in ml/gestures.py
#ifndef FEATURES_H
#define FEATURES_H

#include <stdint.h>

#define WINDOW 50               // readings in one window: 1 second
#define CHANNELS 6              // ax ay az in thousandths of a g, gx gy gz in tenths of a degree a second
#define FEATURES 18             // mean, root mean square and peak-to-peak of each channel

void features(const int16_t window[WINDOW][CHANNELS], int32_t result[FEATURES]);

#endif
