"""What the scripts in this folder share: reading a recording and finding what is wrong with it."""
import csv
from pathlib import Path

CLASSES = ["idle", "wave", "lift", "circle"]
HEADER = ["timestamp", "ax", "ay", "az", "gx", "gy", "gz"]
ROWS, PERIOD_MS = 500, 20
WINDOW, STRIDE = 50, 25


def problems(rows):
    """All that is wrong with the rows of a recording, the header first. An empty list means that it is good."""
    if not rows or rows[0] != HEADER:
        return ["line 1 is not " + ",".join(HEADER)]
    found = []
    if len(rows) - 1 != ROWS:
        found.append(f"{len(rows) - 1} rows, and it should have {ROWS}")
    before = None
    for number, row in enumerate(rows[1:], 2):
        try:
            values = [int(value) for value in row]
        except ValueError:
            values = []
        if len(values) != len(HEADER):
            found.append(f"line {number} does not hold {len(HEADER)} whole numbers")
            before = None
            continue
        if before is not None and values[0] - before != PERIOD_MS:
            found.append(f"line {number}: the time goes from {before} to {values[0]}")
        before = values[0]
    return found


def read(path):
    with open(path, newline="", encoding="utf-8") as file:
        return list(csv.reader(file))


def name_problem(path):
    """A file is named label.person.session.number.csv, like wave.p1.s1.3.csv"""
    parts = Path(path).name.split(".")
    if len(parts) != 5 or parts[4] != "csv" or not parts[2].startswith("s") or not parts[3].isdigit():
        return "the name is not label.person.session.number.csv"
    return "" if parts[0] in CLASSES else f"no class is called {parts[0]}"
