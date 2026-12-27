#!/usr/bin/env python3
"""Validate and export the single-image entry.

Checks entry.png exists, has a PNG signature, and is exactly 1024x1024.
When MAKEFUN_OUTPUT_DIR is set, copies it there as image.png and entry.png.
Prints the entry image path.
"""
import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENTRY = HERE / "entry.png"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED = (1024, 1024)


def png_size(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if len(data) < 24 or not data.startswith(PNG_SIGNATURE) or data[12:16] != b"IHDR":
        raise ValueError(f"{path} is not a PNG file (bad signature)")
    # IHDR chunk: width and height are big-endian uint32 at bytes 16..24.
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main() -> int:
    if not ENTRY.is_file():
        print(f"error: missing {ENTRY}", file=sys.stderr)
        return 1
    try:
        size = png_size(ENTRY)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if size != EXPECTED:
        print(f"error: entry.png is {size[0]}x{size[1]}, expected 1024x1024", file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        dest = Path(out_dir)
        dest.mkdir(parents=True, exist_ok=True)
        for name in ("image.png", "entry.png"):
            shutil.copyfile(ENTRY, dest / name)

    print(ENTRY)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
