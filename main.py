#!/usr/bin/env python3
"""The Pillow's Alibi: One Funny Line.

Writes one funny line, spoken by a pillow defending itself for making
its owner late, to /output/entry.txt (falling back to ./output/entry.txt
when /output is not writable, e.g. during a local test run).
"""

import os

LINE = (
    "He punches me into shape every night and calls it fluffing; "
    "this morning, I punched back \u2014 with an extra hour of sleep."
)


def main() -> None:
    assert 1 <= len(LINE) <= 160, len(LINE)
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.txt"
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(LINE + "\n")
    except OSError:
        os.makedirs("output", exist_ok=True)
        path = os.path.join("output", "entry.txt")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(LINE + "\n")
    print(LINE)
    print(f"({len(LINE)} characters, written to {path})")


if __name__ == "__main__":
    main()
