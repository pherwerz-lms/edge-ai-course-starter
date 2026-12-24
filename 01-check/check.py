"""Shows what is in the practice machine and counts the course dataset.

    python 01-check/check.py
"""
import os
import platform
import subprocess
import sys
from pathlib import Path

COURSE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(COURSE / "ml"))


def main():
    print("Python               ", platform.python_version())
    import ai_edge_litert
    import tensorflow

    import gestures
    print("TensorFlow           ", tensorflow.__version__)
    print("LiteRT               ", ai_edge_litert.__version__)
    commit = Path(os.environ["TFLM_PATH"], "commit").read_text(encoding="utf-8").strip()
    print("LiteRT for Micro     ", commit[:10])
    gcc = subprocess.run(["arm-none-eabi-gcc", "-dumpfullversion"], capture_output=True, text=True, check=True).stdout.strip()
    print("ARM compiler         ", gcc)

    counts = {part: len(gestures.load_part(COURSE / "data", part)[0]) for part in ("train", "validation", "test")}
    recordings = len(list((COURSE / "data/gestures").glob("*.csv")))
    print("recordings           ", recordings)
    print("windows              ", sum(counts.values()), counts)


if __name__ == "__main__":
    main()
