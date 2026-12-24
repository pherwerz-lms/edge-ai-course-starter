"""What every script shares: the classes, the recordings, the windows and the features.

Everything here is whole numbers, on purpose. The firmware does the same sums in C
(firmware/common/gesture_features.c), and both must give the same numbers for the same window.
"""
import csv
import math
from pathlib import Path

import numpy as np

CLASSES = ["idle", "wave", "lift", "circle"]
CHANNELS = ["ax", "ay", "az", "gx", "gy", "gz"]
ROWS = 500              # readings in one recording: 10 seconds at 50 a second
WINDOW = 50             # readings in one window: 1 second
STRIDE = 25             # readings from the start of one window to the next
UNIT = 1000             # the model is given thousandths divided by this: g, and hundreds of degrees a second


def load_recording(path):
    """The readings of one file as an array with 500 rows and 6 columns."""
    with open(path, newline="", encoding="utf-8") as file:
        rows = list(csv.reader(file))
    if rows[0] != ["timestamp", *CHANNELS]:
        raise ValueError(f"{path}: the first line is not timestamp,{','.join(CHANNELS)}")
    readings = np.array([[int(value) for value in row[1:]] for row in rows[1:]], dtype=np.int32)
    if readings.shape != (ROWS, len(CHANNELS)):
        raise ValueError(f"{path}: {len(rows) - 1} rows, and it should have {ROWS}")
    return readings


def cut(readings):
    """The windows of one recording: an array with the shape (19, 50, 6)."""
    starts = range(0, len(readings) - WINDOW + 1, STRIDE)
    return np.array([readings[start:start + WINDOW] for start in starts])


def features(window):
    """18 whole numbers: the mean, the root mean square and the peak-to-peak of each channel."""
    result = []
    for channel in range(window.shape[1]):
        values = [int(value) for value in window[:, channel]]
        total = sum(values)
        mean = (abs(total) + WINDOW // 2) // WINDOW * (1 if total >= 0 else -1)
        rms = math.isqrt(sum(value * value for value in values) // WINDOW)
        result += [mean, rms, max(values) - min(values)]
    return result


def read_split(folder):
    """Which part each session belongs to: {"p1.s1": "train", ...}"""
    with open(Path(folder) / "split.csv", newline="", encoding="utf-8") as file:
        return {row["session"]: row["part"] for row in csv.DictReader(file)}


def load_part(folder, part):
    """All windows of the sessions in one part, always in the same order.

    Returns the windows, their labels as numbers, and a name for each window.
    A file is named label.person.session.number.csv
    """
    split = read_split(folder)
    windows, labels, names = [], [], []
    for path in sorted((Path(folder) / "gestures").glob("*.csv")):
        label, person, session, _ = path.stem.split(".")
        if split.get(f"{person}.{session}") != part:
            continue
        for number, window in enumerate(cut(load_recording(path))):
            windows.append(window)
            labels.append(CLASSES.index(label))
            names.append(f"{path.stem}#{number}")
    return np.array(windows), np.array(labels), names


def model_input(windows, kind):
    """What the model is given: the features, or the raw window as one long row. As floats, in units near 1."""
    if kind == "features":
        numbers = np.array([features(window) for window in windows])
    else:
        numbers = windows.reshape(len(windows), -1)
    return (numbers / UNIT).astype(np.float32)


def confusion(labels, answers):
    """Rows are the true classes, columns the answers."""
    table = np.zeros((len(CLASSES), len(CLASSES)), dtype=int)
    for label, answer in zip(labels, answers):
        table[label, answer] += 1
    return table


def show(table):
    print(" " * 8 + "".join(f"{name:>8}" for name in CLASSES) + "  recall")
    for name, row in zip(CLASSES, table):
        print(f"{name:<8}" + "".join(f"{count:>8}" for count in row) + f"  {row[CLASSES.index(name)] / row.sum():6.1%}")
    print(f"accuracy {np.trace(table)} of {table.sum()} = {np.trace(table) / table.sum():.1%}")
