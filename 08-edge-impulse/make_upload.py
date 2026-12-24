"""Sorts the course dataset into two folders for Edge Impulse: upload/training and upload/testing.

    python 08-edge-impulse/make_upload.py

The validation part stays out: the studio takes its own from the training files.
"""
import csv
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
FOLDERS = {"train": "training", "test": "testing"}


def main():
    with open(DATA / "split.csv", newline="", encoding="utf-8") as file:
        split = {row["session"]: row["part"] for row in csv.DictReader(file)}
    count = dict.fromkeys(FOLDERS, 0)
    for path in sorted((DATA / "gestures").glob("*.csv")):
        _, person, session, _ = path.stem.split(".")
        part = split[f"{person}.{session}"]
        if part in FOLDERS:
            folder = HERE / "upload" / FOLDERS[part]
            folder.mkdir(parents=True, exist_ok=True)
            shutil.copy(path, folder / path.name)
            count[part] += 1
    for part, folder in FOLDERS.items():
        print(f"upload/{folder}: {count[part]} files")


if __name__ == "__main__":
    main()
