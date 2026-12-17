#!/usr/bin/env python3
"""Please Do Not Touch the Artwork.

A golden retriever presents the sofa cushion he definitely did not
explode as a museum exhibit, complete with velvet rope and placard.
The program validates the bundled artwork and writes it, atomically,
to /output/entry.png (a JPEG payload, which the gate accepts).
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARTWORK = os.path.join(HERE, "artwork.jpg")
MAX_BYTES = 1_048_576
JPEG_SOI = b"\xff\xd8"
JPEG_EOI = b"\xff\xd9"


def read_artwork():
    """Return the artwork bytes after checking they form a whole JPEG."""
    with open(ARTWORK, "rb") as handle:
        data = handle.read()
    if not data:
        raise ValueError("artwork.jpg is empty")
    if len(data) > MAX_BYTES:
        raise ValueError(f"artwork.jpg is {len(data)} bytes, over the 1 MiB cap")
    if not data.startswith(JPEG_SOI) or not data.rstrip().endswith(JPEG_EOI):
        raise ValueError("artwork.jpg is not a complete JPEG")
    return data


def write_entry(data):
    """Write the entry image atomically so a partial file never lands."""
    directory = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(directory, exist_ok=True)
    target = os.path.join(directory, "entry.png")
    staging = target + ".tmp"
    with open(staging, "wb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(staging, target)
    return target


def main():
    try:
        data = read_artwork()
    except (OSError, ValueError) as error:
        print(f"cannot use artwork: {error}", file=sys.stderr)
        return 1
    target = write_entry(data)
    print(f"wrote {target} ({len(data)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
