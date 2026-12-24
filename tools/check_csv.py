"""Checks recordings and counts them.

    uv run check_csv.py ../my-data/gestures
    uv run check_csv.py example/wave.p0.s1.1.csv
"""
import sys
from collections import Counter
from pathlib import Path

import recordings


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    files = []
    for name in sys.argv[1:]:
        files += sorted(Path(name).glob("*.csv")) if Path(name).is_dir() else [Path(name)]
    if not files:
        sys.exit("No CSV files there")

    good = Counter()
    bad = 0
    for path in files:
        found = recordings.problems(recordings.read(path))
        if recordings.name_problem(path):
            found.append(recordings.name_problem(path))
        for problem in found:
            print(f"{path.name}: {problem}")
        if found:
            bad += 1
        else:
            good[path.name.split(".")[0]] += 1

    each = (recordings.ROWS - recordings.WINDOW) // recordings.STRIDE + 1
    print(f"{len(files)} files, {bad} with a problem")
    for label in recordings.CLASSES:
        print(f"  {label:<7} {good[label]:>3} recordings, {good[label] * each:>4} windows")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
