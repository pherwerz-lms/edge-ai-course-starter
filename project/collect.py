"""Puts together what you hand in: the folder handin, with eighteen text files. Run it in the top folder of your project.

    python3 collect.py

It copies files and lists your recordings. It repairs nothing and invents nothing.
"""
import csv
import hashlib
import shutil
import sys
from pathlib import Path

# the name in handin, and where it lies in your project
FILES = {
    "PLAN.md": "PLAN.md",
    "DATA.md": "DATA.md",
    "README.md": "README.md",
    "metrics.json": "metrics.json",
    "split.csv": "data/split.csv",
    "models.json": "ml/models.json",
    "main.c": "firmware/main.c",
    "baseline.txt": "evidence/baseline.txt",
    "training-log.csv": "evidence/training-log.csv",
    "model.txt": "evidence/model.txt",
    "float-predictions.csv": "evidence/float-predictions.csv",
    "predictions.csv": "evidence/predictions.csv",
    "size.txt": "evidence/size.txt",
    "timing.csv": "evidence/timing.csv",
    "replay.csv": "evidence/replay.csv",
    "live.csv": "evidence/live.csv",
    "idle.txt": "evidence/idle.txt",
}


def main():
    missing = [source for source in FILES.values() if not Path(source).is_file()]
    recordings = sorted(Path("data/gestures").glob("*.csv"))
    if not recordings:
        missing.append("data/gestures/*.csv")
    if missing:
        sys.exit("Not there yet: " + ", ".join(missing))
    target = Path("handin")
    target.mkdir(exist_ok=True)
    for name, source in FILES.items():
        shutil.copyfile(source, target / name)

    with open(target / "recordings.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["file", "header", "rows", "sha256"])
        for path in recordings:
            content = path.read_bytes().replace(b"\r\n", b"\n")
            rows = list(csv.reader(content.decode("utf-8").splitlines()))
            good = [row for row in rows[1:] if len(row) == 7]
            writer.writerow([path.name, " ".join(rows[0]) if rows else "", len(good), hashlib.sha256(content).hexdigest()[:16]])
    print(f"handin: {len(FILES) + 1} files, {len(recordings)} recordings listed")


if __name__ == "__main__":
    main()
