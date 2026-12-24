# A saved Edge Impulse export

| Name | What it is |
| --- | --- |
| `make_upload.py` | Puts the course dataset into two folders for the upload: `upload/training` and `upload/testing` |
| `export/model-parameters/` | Two files of a real export: the C++ library for the tutorial "Continuous motion recognition", as Edge Impulse ships it in its own firmware for the RP2040 |
| `performance.txt` | What the studio shows about a public project of the same tutorial |

The export comes from [edgeimpulse/firmware-pi-rp2xxx](https://github.com/edgeimpulse/firmware-pi-rp2xxx), commit
`5b13e438e5ea64b8c7e4bd162b8a9c38716963e0` of 18 December 2026, folder `ei-model`. The files are unchanged.
Copyright (c) 2025 EdgeImpulse Inc., The Clear BSD License: see `export/LICENSE.3-clause-bsd-clear`.

The whole library has over a thousand files, so only these two are here. They are for reading. They cannot be built
on their own.

The export is of project 43 and the page of project 14299. Both are the same tutorial, trained at different times.
So a few numbers differ, for example the number of features.
