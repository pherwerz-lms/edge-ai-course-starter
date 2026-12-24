"""Sends every window of the test part to the board and writes down what it answers.

    uv run replay.py
    uv run replay.py --port /dev/cu.usbmodem1102 --data ../my-data --save ../out/replay.csv
    python3 replay.py --program ../10-replay/build/pc/replay        the same with the program for the PC

A window goes out as one line: W, 300 numbers as four hexadecimal digits each, and the sum of the numbers.
The answer is one line too: R, the class, and the four scores.
"""
import argparse
import csv
import subprocess
from pathlib import Path

import recordings

CLASSES = recordings.CLASSES


class Board:
    def __init__(self, name):
        import serial
        self.port = serial.Serial(name, 115200, timeout=3)
        self.port.reset_input_buffer()
        self.port.write(b"\n")                  # ends whatever half a line the board may hold
        self.write, self.read = self.port.write, self.port.readline


class Program:
    def __init__(self, command):
        self.process = subprocess.Popen(command.split(), stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0)
        self.write, self.read = self.process.stdin.write, self.process.stdout.readline


def line_for(window):
    numbers = [value & 0xFFFF for row in window for value in row]
    return "W" + "".join(f"{number:04x}" for number in [*numbers, sum(numbers) & 0xFFFF]) + "\n"


def ask(board, line):
    """The answer to one window, as a list of words. A damaged line is sent again, three times at most."""
    for _ in range(3):
        board.write(line.encode("ascii"))
        while True:
            words = board.read().decode("ascii", errors="replace").split()
            if words[:1] == ["R"] and len(words) == 6:
                return words
            if words[:1] == ["E"] or not words:
                break
    raise SystemExit("The board does not answer. Is the firmware of 10-replay on it, and no other program on the port?")


def windows_of(folder, part):
    with open(folder / "split.csv", newline="", encoding="utf-8") as file:
        split = {row["session"]: row["part"] for row in csv.DictReader(file)}
    for path in sorted((folder / "gestures").glob("*.csv")):
        label, person, session, _ = path.stem.split(".")
        if split.get(f"{person}.{session}") == part:
            rows = [[int(value) for value in row[1:]] for row in recordings.read(path)[1:]]
            for number, start in enumerate(range(0, len(rows) - recordings.WINDOW + 1, recordings.STRIDE)):
                yield f"{path.stem}#{number}", label, rows[start:start + recordings.WINDOW]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", default="/dev/ttyACM0")
    parser.add_argument("--program", help="a program for this computer, in place of the board")
    parser.add_argument("--data", default="../data")
    parser.add_argument("--part", default="test")
    parser.add_argument("--save", default="replay.csv")
    options = parser.parse_args()
    board = Program(options.program) if options.program else Board(options.port)

    table = [[0] * len(CLASSES) for _ in CLASSES]
    Path(options.save).parent.mkdir(parents=True, exist_ok=True)
    with open(options.save, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["window", "label", "answer", *CLASSES])
        for count, (name, label, window) in enumerate(windows_of(Path(options.data), options.part), 1):
            _, answer, *scores = ask(board, line_for(window))
            writer.writerow([name, label, answer, *scores])
            table[CLASSES.index(label)][CLASSES.index(answer)] += 1
            if count % 50 == 0:
                print(count, "windows", flush=True)

    print(" " * 8 + "".join(f"{name:>8}" for name in CLASSES))
    for name, row in zip(CLASSES, table):
        print(f"{name:<8}" + "".join(f"{count:>8}" for count in row))
    right = sum(table[number][number] for number in range(len(CLASSES)))
    print(f"{right} of {sum(map(sum, table))} correct, saved in {options.save}")


if __name__ == "__main__":
    main()
