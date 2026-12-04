#!/usr/bin/env python3
"""Entry program for make.fun's "Sum up 4 December's world news in one image".

The repository holds the finished image as entry.png (drawn from scratch by
generate_image.py from that day's reported news). This program copies
it to /output/entry.png — or to $MAKEFUN_OUTPUT_DIR/entry.png when that
environment variable is set, for local runs — using only the Python 3.13
standard library, with no network access, so two runs write identical bytes.

After copying, it re-reads the picture and prints a warning to stderr for
each gate limit it is past (over 1 MiB, over 1024x1024, or not a PNG/JPEG),
so a local run shows any problem before submission.
"""
import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PICTURE = HERE / "entry.png"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def picture_size(data: bytes):
    """(width, height) from a PNG IHDR or a JPEG frame header, else None."""
    if len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR":
        return struct.unpack(">II", data[16:24])
    if len(data) >= 3 and data[:3] == b"\xff\xd8\xff":
        at = 2
        while at + 9 <= len(data) and data[at] == 0xFF:
            marker = data[at + 1]
            if marker == 0xFF:
                at += 1
            elif marker == 0x01 or 0xD0 <= marker <= 0xD8:
                at += 2
            elif 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                height, width = struct.unpack(">HH", data[at + 5 : at + 9])
                return width, height
            elif marker in (0xD9, 0xDA):
                return None
            else:
                at += 2 + struct.unpack(">H", data[at + 2 : at + 4])[0]
    return None


def main() -> int:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    shutil.copyfile(PICTURE, target)

    data = PICTURE.read_bytes()
    size = picture_size(data)
    problems = []
    if len(data) > MAX_BYTES:
        problems.append(f"picture cap: entry.png is {len(data):,} bytes (max {MAX_BYTES:,})")
    if size is None:
        problems.append("picture: entry.png is neither a PNG nor a JPEG whose size can be read")
    elif size[0] > MAX_SIDE or size[1] > MAX_SIDE or size[0] < 1 or size[1] < 1:
        problems.append(f"picture cap: entry.png is {size[0]}x{size[1]} pixels (max {MAX_SIDE}x{MAX_SIDE})")
    for problem in problems:
        print(problem, file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
