#!/usr/bin/env python3
"""One Claw Still in the Armrest.

Writes exactly one image to the output directory: an orange tabby sitting
bolt upright beside a teal sofa, wide innocent eyes on the camera, one front
paw still hooked by a claw into the shredded armrest, white stuffing spilling
out, a fur-covered dent in the seat cushion and one cushion toppled on the
floor. The denial is in the face; the evidence is everywhere else.

The picture was composed for this entry and ships in the repository as
cat-sofa.jpg (1024x1024 JPEG). This entrypoint validates it against the
bounty gate (a whole PNG or JPEG, at most 1 MiB and 1024x1024) and writes it
byte-for-byte as entry.png, deterministically: same input, same output.
"""

import os
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
ASSET = os.path.join(HERE, "cat-sofa.jpg")
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def jpeg_size(data):
    """Return (width, height) of a JPEG from its start-of-frame segment."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("asset is not a JPEG")
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            raise ValueError("corrupt JPEG segment")
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5 : i + 9])
            return width, height
        length = struct.unpack(">H", data[i + 2 : i + 4])[0]
        i += 2 + length
    raise ValueError("no JPEG frame segment found")


def main():
    with open(ASSET, "rb") as fh:
        data = fh.read()
    width, height = jpeg_size(data)
    # Gate: one whole image, at most 1 MiB and 1024x1024, nothing else.
    assert data[-2:] == b"\xff\xd9", "truncated JPEG"
    assert 0 < len(data) <= MAX_BYTES, len(data)
    assert 0 < width <= MAX_SIDE and 0 < height <= MAX_SIDE, (width, height)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(HERE, "output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
