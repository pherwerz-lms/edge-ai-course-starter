# Edge AI: Machine learning on microcontrollers, the files

Everything you need for the practices of the course. The lesson "Setting up: the practice image, the board and the capture script" shows how to fetch it into the folder `edge-course`.

You work in two places:

| Place | How you get there | For |
| --- | --- | --- |
| Practice machine | `docker build -t edge-machine machine` once, then `./start.sh` | `python ml/...`, `cmake`, `arm-none-eabi-size` |
| Your own computer | an ordinary shell in this folder | `openocd`, `minicom`, and `uv run ...` in `tools` |

| Name | What it is |
| --- | --- |
| `machine` | The Dockerfile. All versions are fixed there |
| `data` | The course dataset: 144 recordings, and `split.csv`, which says who belongs to which part |
| `ml` | The scripts: train, convert, inspect, evaluate, compare, plot |
| `reference` | The course's own models with their logs and answers. Marked answers use these |
| `firmware/common` | What the firmwares share: the features in C, and the wrapper round the interpreter |
| `01-...` to `11-...` | One folder for each practice. The number is the module |
| `tools` | The scripts for the serial port: record, check, replay |
| `project` | Small helpers for the final project |
| `solutions` | Finished files, and the output of the emulated board. Try it on your own first |
| `colab.ipynb` | Training in a browser, if your computer cannot run Docker. Not tried in Colab itself |

Your own recordings go to `my-data`, your models to `out`, and your project to `gesture-project`. Git ignores them all here.

Some programs have gaps for you to fill, and the one in `11-final` is broken on purpose. The driver for the MPU-6050 is missing on purpose too: it is yours, from Embedded 1.

## The data is calculated

**No person and no sensor took part in the recordings in `data`.** A program calculated the movements and what a sensor would have measured. The vibration in `09-anomaly` and the recording in `tools/example` are calculated as well. An accuracy on this data says nothing about real hands.

## Other people's work in here

| Files | From | Licence |
| --- | --- | --- |
| `09-speech/clips` | Speech Commands 0.02 by Pete Warden and Google, and the example `micro_speech`. The list is in the folder | Creative Commons BY 4.0, Apache 2.0 |
| `08-edge-impulse/export` | `firmware-pi-rp2xxx` by EdgeImpulse Inc. | The Clear BSD License, in the folder |
| `08-edge-impulse/performance.txt` | figures of a public project by EdgeImpulse Inc. | BSD 3-Clause Clear |

The practice machine downloads TensorFlow, LiteRT for Microcontrollers and CMSIS-NN (Apache 2.0), and the Pico SDK and picotool (BSD 3-Clause).
