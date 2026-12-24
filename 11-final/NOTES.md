# The gesture classifier that does not work

Somebody left this project. On their PC the model got 386 of the 456 test windows right, 84.6%. On the board
it calls everything `idle`. And they write: "It cannot keep up."

## The budget

| Limit | Why |
| --- | --- |
| at most 5 ms for one inference | It must fit between two readings, which are 20 ms apart, together with the sensor and the serial port |
| at most 20 kB for the model | The flash is to hold two versions later |
| at least 94% on the validation part | Below that, people stopped using it |

## What was measured

`board.txt` is the output of this firmware, and `timing.txt` that of `07-measure` with the same model. Both come
from an emulated RP2040, which does not count the waits for the flash chip. A real board is slower, not faster.

## The models at hand

Sizes in bytes. The accuracy is that of the int8 file on the validation part. The times are from the same emulator.

| Model | Input | Layers | File | Validation | One inference |
| --- | --- | --- | --- | --- | --- |
| `11-final/models/large.tflite` | window | 512, 64, 4 | 191464 | 86.8% | 22.4 ms |
| `reference/raw.tflite` | window | 32, 4 | 11880 | 88.8% | 1.9 ms |
| `reference/medium.tflite` | features | 128, 64, 4 | 14056 | 92.5% | 1.6 ms |
| `reference/small.tflite` | features | 16, 4 | 2440 | 94.1% | 0.2 ms |
| `reference/tiny.tflite` | features | 3, 4 | 2104 | 91.0% | 0.1 ms |
