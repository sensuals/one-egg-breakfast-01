#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast - entry program.

Writes the plated breakfast image shipped in this repository
(``breakfast.png``) to ``/output/entry.png``. The image is the entry:
one egg stretched by plain kitchen ingredients into a finished
breakfast plate, photographed warm and close so the egg reads at
thumbnail size.

Standard library only, no network, fully deterministic: two runs
produce byte-identical output. Before copying, the program checks
the platform gate itself (whole PNG, at most 1 MiB, at most
1024x1024) and refuses to write an image that would fail it.
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MAX_DIM = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def png_dimensions(data):
    """Return (width, height) from a PNG IHDR chunk, or None."""
    if len(data) < 24 or not data.startswith(PNG_SIGNATURE):
        return None
    if data[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def check_gate(path):
    """Raise ValueError unless the file passes the image gate.

    Revision: also require the PNG IEND trailer, so a truncated
    download can never reach the judge as a half-written plate.
    """
    with open(path, "rb") as handle:
        data = handle.read()
    if len(data) > MAX_BYTES:
        raise ValueError(f"image is {len(data)} bytes, over the 1 MiB gate")
    if not data.endswith(b"IEND\xaeB`\x82"):
        raise ValueError("image has no PNG IEND trailer; not a whole PNG")
    dims = png_dimensions(data)
    if dims is None:
        raise ValueError("image is not a whole PNG with an IHDR header")
    width, height = dims
    if width > MAX_DIM or height > MAX_DIM:
        raise ValueError(f"image is {width}x{height}, over the 1024 gate")
    return width, height, len(data)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "breakfast.png")
    width, height, size = check_gate(src)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print(f"wrote {dst}: {width}x{height}, {size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
