"""Compares two files of predictions for the same windows: float and int8, or the PC and the board.

    python ml/compare.py reference/small.float.predictions.csv reference/small.predictions.csv
"""
import csv
import sys
from collections import Counter

CLASSES = ["idle", "wave", "lift", "circle"]


def read(path):
    with open(path, newline="", encoding="utf-8") as file:
        return {row["window"]: row for row in csv.DictReader(file)}


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    first, second = read(sys.argv[1]), read(sys.argv[2])
    if first.keys() != second.keys():
        sys.exit("The two files do not hold the same windows")
    for path, table in zip(sys.argv[1:], (first, second)):
        right = sum(row["answer"] == row["label"] for row in table.values())
        print(f"{path}: {right} of {len(table)} correct = {right / len(table):.1%}")

    changed = [name for name in first if first[name]["answer"] != second[name]["answer"]]
    print(f"{len(changed)} windows have another answer")
    for name in changed:
        print(f"  {name:<20} {first[name]['label']:<6}  {first[name]['answer']} -> {second[name]['answer']}")
    counts = Counter(first[name]["label"] for name in changed)
    print("by true class:", ", ".join(f"{name} {counts[name]}" for name in CLASSES))


if __name__ == "__main__":
    main()
