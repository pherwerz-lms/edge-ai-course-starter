// clips.h: the sounds of the folder clips/, one second each. The build makes clips.c from them
#ifndef CLIPS_H
#define CLIPS_H

#include "speech.h"

#define CLIPS 8

extern const int16_t clips[CLIPS][CLIP_SAMPLES];

#endif
