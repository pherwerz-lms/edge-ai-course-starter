"""Says which part of the firmware takes how much flash, from the map file that the linker writes.

    python ml/flash_map.py 06-runner/build/pico/runner.elf.map

Gaps between the parts are not counted, so the sum is a little below the figure of arm-none-eabi-size.
"""
import re
import sys
from collections import Counter

KERNELS = ("fully_connected", "softmax", "conv", "depthwise", "arm_")
LINE = re.compile(r"^ (?:\.\S+|COMMON)\s+0x([0-9a-f]+)\s+0x([0-9a-f]+)\s+(\S.*)$", re.MULTILINE)


def part(source):
    member = re.search(r"([^/(]+)\(([^)]+)\)$", source)
    name = source.split("/")[-1]
    if member and member[1] == "libtflm.a":
        return "kernels" if member[2].startswith(KERNELS) else "interpreter"
    if member:
        return "C and C++ library"
    if name.startswith("model.c"):
        return "model"
    if name.startswith("windows.c"):
        return "test windows"
    return "SDK" if "pico-sdk" in source else "your code"


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as file:
        text = file.read().split("Linker script and memory map", 1)[1]
    text = re.sub(r"\n (\.\S+)\n\s+0x", r"\n \1 0x", text)      # long names have their numbers on the next line
    sizes = Counter()
    for address, size, source in LINE.findall(text):
        if 0x10000000 <= int(address, 16) < 0x11000000:
            sizes[part(source)] += int(size, 16)
    for name, size in sizes.most_common():
        print(f"{name:<18} {size:>7}")
    print(f"{'sum':<18} {sum(sizes.values()):>7}")


if __name__ == "__main__":
    main()
