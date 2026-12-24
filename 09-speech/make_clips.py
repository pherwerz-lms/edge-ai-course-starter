"""Turns the sound files in clips/ into arrays for a C program. Standard library only; the build calls it."""
import sys
import wave
from pathlib import Path

SAMPLES = 16000


def main():
    source, target = Path(sys.argv[1]), Path(sys.argv[2])
    files = sorted(source.glob("*.wav"))
    parts = [f"// Made by make_clips.py. Do not edit\n#include <stdint.h>\n\nextern const int16_t clips[{len(files)}][{SAMPLES}];\nconst int16_t clips[{len(files)}][{SAMPLES}] = {{"]
    for path in files:
        with wave.open(str(path)) as sound:
            if (sound.getnchannels(), sound.getsampwidth(), sound.getframerate()) != (1, 2, 16000):
                sys.exit(f"{path.name}: one channel, 16 bits and 16,000 samples a second are needed")
            data = sound.readframes(SAMPLES).ljust(SAMPLES * 2, b"\0")
        numbers = [int.from_bytes(data[at:at + 2], "little", signed=True) for at in range(0, len(data), 2)]
        parts.append(f"    {{  // {path.name}\n" + ",\n".join(",".join(map(str, numbers[at:at + 20])) for at in range(0, SAMPLES, 20)) + "},")
    target.write_text("\n".join(parts) + "\n};\n", encoding="utf-8")


if __name__ == "__main__":
    main()
