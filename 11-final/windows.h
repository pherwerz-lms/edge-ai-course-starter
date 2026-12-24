// windows.h: windows of the course dataset's test part, and what each one really is
#ifndef WINDOWS_H
#define WINDOWS_H

#include "gesture_features.h"

#define WINDOW_COUNT 20

extern const int16_t windows[WINDOW_COUNT][WINDOW][CHANNELS];
extern const uint8_t labels[WINDOW_COUNT];      // 0 idle, 1 wave, 2 lift, 3 circle

#endif
