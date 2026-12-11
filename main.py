#!/usr/bin/env python3
"""Write the fridge-at-3-a.m. entry image to /output/entry.png.

The artwork ships with this repo as fridge.png (1024x1024, under 1 MiB).
This script copies it byte for byte to the output path, so the result is
deterministic and needs no network, no API keys and no third-party packages.
If /output is not available or not writable, it falls back to ./entry.png.
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSET = os.path.join(HERE, "fridge.png")
MAX_BYTES = 1024 * 1024
MAX_DIMENSION = 1024


def check_png(path):
    """Verify the asset really is a PNG within the bounty limits."""
    with open(path, "rb") as handle:
        header = handle.read(24)
    if len(header) < 24 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("fridge.png is not a PNG file")
    width, height = struct.unpack(">II", header[16:24])
    size = os.path.getsize(path)
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise ValueError(f"image is {width}x{height}, over the 1024x1024 limit")
    if size > MAX_BYTES:
        raise ValueError(f"image is {size} bytes, over the 1 MiB limit")
    return width, height, size


def main():
    width, height, size = check_png(ASSET)

    candidates = ["/output/entry.png", os.path.join(os.getcwd(), "entry.png")]
    last_error = None
    for destination in candidates:
        try:
            os.makedirs(os.path.dirname(destination), exist_ok=True)
            shutil.copyfile(ASSET, destination)
        except OSError as error:
            last_error = error
            continue
        print(f"Wrote {destination} ({width}x{height}, {size} bytes)")
        return 0

    print(f"Could not write entry.png: {last_error}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
