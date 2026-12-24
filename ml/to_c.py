"""Writes a model file as an array for a C program. Standard library only; the builds call it.

    python ml/to_c.py reference/small.tflite model.c

A third word names the array: model gives model_data and model_size.

const keeps the array in flash. _Alignas(16) puts it at an address that the interpreter can read in place.
"""
import sys
from pathlib import Path


def main():
    name = sys.argv[3] if len(sys.argv) > 3 else "model"
    data = Path(sys.argv[1]).read_bytes()
    lines = [", ".join(f"0x{byte:02x}" for byte in data[at:at + 12]) for at in range(0, len(data), 12)]
    Path(sys.argv[2]).write_text(
        f"// Made by ml/to_c.py from {Path(sys.argv[1]).name}. Do not edit\n"
        f"extern const unsigned char {name}_data[];\n"
        f"extern const unsigned int {name}_size;\n"
        f"_Alignas(16) const unsigned char {name}_data[] = {{\n    " + ",\n    ".join(lines) + "\n};\n"
        f"const unsigned int {name}_size = {len(data)};\n", encoding="utf-8")


if __name__ == "__main__":
    main()
