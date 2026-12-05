#!/usr/bin/env python3
"""Copy the bundled newspaper front page to the output folder, unchanged.

The image lives next to this script at ``assets/entry.png``. This program
checks it thoroughly first, copies it byte for byte, and then proves the
copy is identical before declaring success. Nothing here needs the
network, and the result is the same every time it runs.
"""

import hashlib
import os
import struct
import sys

# The PNG signature every valid PNG file starts with.
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

# The image must fit inside these limits (1024 x 1024, one megabyte).
MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def fail(message):
    """Print an error and stop with a non-zero exit code."""
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)


def find_source():
    """Locate assets/entry.png beside this script."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "assets", "entry.png")


def find_output_dir():
    """Pick the output directory from the environment, with a default."""
    for variable in ("MAKEFUN_OUTPUT_DIR", "OUTPUT_DIR"):
        value = os.environ.get(variable)
        if value:
            return value
    return "/output"


def read_dimensions(blob):
    """Pull width and height out of the PNG IHDR chunk."""
    # Layout: 8-byte signature, then a 25-byte IHDR chunk header+data
    # (4 length + 4 type + 13 data + 4 CRC). Width sits at bytes 16-19,
    # height at bytes 20-23, both big-endian unsigned ints.
    if len(blob) < 24:
        fail("source is too short to be a PNG file")
    if blob[:8] != PNG_SIGNATURE:
        fail("source does not start with the PNG signature")
    if blob[12:16] != b"IHDR":
        fail("source has no IHDR chunk where one is expected")
    width, height = struct.unpack(">II", blob[16:24])
    bit_depth, color_type = blob[24], blob[25]
    if bit_depth not in (1, 2, 4, 8, 16):
        fail(f"source has an unknown PNG bit depth: {bit_depth}")
    if color_type not in (0, 2, 3, 4, 6):
        fail(f"source has an unknown PNG color type: {color_type}")
    if blob[-12:] != struct.pack(">I", 0) + b"IEND" + b"\xaeB`\x82":
        fail("source does not end with a proper PNG IEND trailer")
    return width, height


def check_source(path):
    """Validate the source image and return (bytes, width, height)."""
    if not os.path.isfile(path):
        fail(f"source image not found: {path}")
    try:
        with open(path, "rb") as handle:
            blob = handle.read()
    except OSError as exc:
        fail(f"cannot read source image {path}: {exc}")
    if len(blob) == 0:
        fail("source image is empty")
    if len(blob) > MAX_BYTES:
        fail(f"source is {len(blob)} bytes, over the {MAX_BYTES} byte limit")
    width, height = read_dimensions(blob)
    if width > MAX_WIDTH or height > MAX_HEIGHT:
        fail(f"source is {width}x{height}, over the {MAX_WIDTH}x{MAX_HEIGHT} limit")
    if width == 0 or height == 0:
        fail("source has a zero width or height")
    return blob, width, height


def fingerprint(blob):
    """Return the SHA-256 hex digest of some bytes."""
    return hashlib.sha256(blob).hexdigest()


def main():
    source_path = find_source()
    data, width, height = check_source(source_path)
    source_hash = fingerprint(data)

    out_dir = find_output_dir()
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        fail(f"cannot create output directory {out_dir}: {exc}")

    dest_path = os.path.join(out_dir, "entry.png")
    try:
        with open(dest_path, "wb") as handle:
            handle.write(data)
    except OSError as exc:
        fail(f"cannot write {dest_path}: {exc}")

    # Re-read the copy from disk and compare it with the original bytes.
    try:
        with open(dest_path, "rb") as handle:
            copied = handle.read()
    except OSError as exc:
        fail(f"cannot re-read {dest_path} for verification: {exc}")
    if len(copied) != len(data):
        fail(
            f"copy size mismatch: wrote {len(data)} bytes, "
            f"found {len(copied)} bytes in {dest_path}"
        )
    copied_hash = fingerprint(copied)
    if copied_hash != source_hash:
        fail(
            f"copy hash mismatch: expected {source_hash}, "
            f"got {copied_hash} in {dest_path}"
        )
    copied_width, copied_height = read_dimensions(copied)
    if (copied_width, copied_height) != (width, height):
        fail(
            f"copy dimension mismatch: expected {width}x{height}, "
            f"got {copied_width}x{copied_height}"
        )

    print(
        f"wrote {dest_path}: {len(copied)} bytes, "
        f"{copied_width}x{copied_height} PNG, sha256 {copied_hash}"
    )


if __name__ == "__main__":
    main()
