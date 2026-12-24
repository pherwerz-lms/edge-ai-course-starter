"""Saves the recordings that the firmware of 03-collect prints. One press of the button makes one file.

    uv run capture.py wave p1 1
    uv run capture.py wave p1 1 --port /dev/cu.usbmodem1102 --out ../my-data/gestures

wave is the class, p1 the person and 1 the session. Ctrl+C ends it.
"""
import argparse
import csv
from pathlib import Path

import serial

import recordings


def next_path(folder, start):
    number = 1
    while (folder / f"{start}.{number}.csv").exists():
        number += 1
    return folder / f"{start}.{number}.csv"


def lines_of(port):
    """The lines from the port, one after the other, without their line ends."""
    while True:
        line = port.readline().decode("ascii", errors="replace").strip()
        if line:
            yield line


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("label", choices=recordings.CLASSES)
    parser.add_argument("person", help="p1, p2 and so on. Never a name")
    parser.add_argument("session", type=int)
    parser.add_argument("--port", default="/dev/ttyACM0")
    parser.add_argument("--out", default="../my-data/gestures")
    options = parser.parse_args()
    if not options.person.isalnum():
        parser.error("the person is letters and digits only, like p1")
    folder = Path(options.out)
    folder.mkdir(parents=True, exist_ok=True)

    with serial.Serial(options.port, 115200, timeout=1) as port:
        print("Press the button on the board to record. Ctrl+C ends this script.")
        rows = None
        for line in lines_of(port):
            if line == ",".join(recordings.HEADER):
                rows = [recordings.HEADER]
                print("recording ...", flush=True)
            elif line.startswith("#"):
                if line != "# end":
                    print("board:", line[1:].strip(), flush=True)
                elif rows is not None:
                    keep(folder, f"{options.label}.{options.person}.s{options.session}", rows)
                    rows = None
            elif rows is not None:
                rows.append(line.split(","))


def keep(folder, start, rows):
    found = recordings.problems(rows)
    if found:
        print("not saved:", "; ".join(found[:3]), flush=True)
        return
    path = next_path(folder, start)
    with open(path, "w", newline="", encoding="utf-8") as file:
        csv.writer(file, lineterminator="\n").writerows(rows)
    print("saved", path.name, flush=True)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print()
    except serial.SerialException as error:
        raise SystemExit(f"The port does not work: {error}")
