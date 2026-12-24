"""Draws recordings: one row for each file, acceleration on the left and rotation on the right.

    python ml/plot.py data/gestures/wave.p1.s1.1.csv data/gestures/lift.p1.s1.1.csv
    python ml/plot.py data/gestures/*.p3.s1.1.csv --out out/p3.png
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")                   # draws into a file: the practice machine has no screen
import matplotlib.pyplot as plt
import numpy as np

import gestures


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("files", nargs="+")
    parser.add_argument("--out", default="out/plot.png")
    options = parser.parse_args()

    seconds = np.arange(gestures.ROWS) / 50
    figure, table = plt.subplots(len(options.files), 2, figsize=(12, 2.4 * len(options.files)), squeeze=False, sharex=True)
    for (left, right), name in zip(table, options.files):
        readings = gestures.load_recording(name)
        for channel, label in enumerate(gestures.CHANNELS):
            axes, unit = (left, 1000) if channel < 3 else (right, 10)
            axes.plot(seconds, readings[:, channel] / unit, linewidth=1, label=label)
        left.set_title(Path(name).stem, loc="left", fontsize=10)
        left.set_ylim(-2.1, 2.1)
        left.set_ylabel("g")
        right.set_ylabel("degrees a second")
    table[0][0].legend(loc="upper right", ncols=3, fontsize=8)
    table[0][1].legend(loc="upper right", ncols=3, fontsize=8)
    for axes in table[-1]:
        axes.set_xlabel("seconds")
    figure.tight_layout()
    Path(options.out).parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(options.out, dpi=100)
    print("saved", options.out)


if __name__ == "__main__":
    main()
