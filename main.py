#!/usr/bin/env python3
"""news-image-20261205: copy the embedded entry image to /output/entry.png.

Deterministic and offline: no network, no rendering at runtime, just a
byte-for-byte copy of assets/entry.png (1024x1024 PNG, < 1 MiB).
The image is a newspaper front page summing up Saturday 5 December 2026:
the F-16 down near the Strait of Hormuz as lead, plus Bolton's prison
sentence, the Papua riots toll, Lagarde's move to the World Economic
Forum, Kim's return from China, Putin skipping the Florida G20, the US
sinking an Iranian sea drone, and an "Also today" ticker.
"""
import hashlib
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "assets", "entry.png")

# The grader sets MAKEFUN_OUTPUT_DIR; older harnesses used OUTPUT_DIR.
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get(
    "OUTPUT_DIR", "/output")
DST = os.path.join(OUT_DIR, "entry.png")

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_SIZE = 1_048_576  # 1 MiB
MAX_DIM = 1024


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def png_dimensions(path):
    """Read width/height from the PNG IHDR chunk (bytes 16..24)."""
    with open(path, "rb") as f:
        header = f.read(24)
    if len(header) < 24 or header[:8] != PNG_SIGNATURE:
        return None
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def validate_source(path):
    """Fail fast if the source image is missing, not a PNG, too large,
    or past the pixel limits."""
    if not os.path.isfile(path):
        print(f"ERROR: source image missing: {path}", file=sys.stderr)
        sys.exit(1)
    size = os.path.getsize(path)
    if size > MAX_SIZE:
        print(f"ERROR: source image too large: {path} "
              f"({size} bytes > {MAX_SIZE} bytes)", file=sys.stderr)
        sys.exit(1)
    dims = png_dimensions(path)
    if dims is None:
        print(f"ERROR: source image is not a PNG (bad signature): {path}",
              file=sys.stderr)
        sys.exit(1)
    width, height = dims
    if width > MAX_DIM or height > MAX_DIM:
        print(f"ERROR: source image too large: {width}x{height} "
              f"(max {MAX_DIM}x{MAX_DIM})", file=sys.stderr)
        sys.exit(1)


def main():
    validate_source(SRC)
    os.makedirs(os.path.dirname(DST), exist_ok=True)
    shutil.copyfile(SRC, DST)
    src_size = os.path.getsize(SRC)
    dst_size = os.path.getsize(DST)
    if src_size != dst_size:
        print(f"ERROR: size mismatch: {SRC} ({src_size} bytes) != "
              f"{DST} ({dst_size} bytes)", file=sys.stderr)
        sys.exit(1)
    src_hash = sha256_of(SRC)
    dst_hash = sha256_of(DST)
    if src_hash != dst_hash:
        print(f"ERROR: sha256 mismatch: {SRC} ({src_hash}) != "
              f"{DST} ({dst_hash})", file=sys.stderr)
        sys.exit(1)
    dst_dims = png_dimensions(DST)
    if dst_dims != png_dimensions(SRC):
        print(f"ERROR: dimension mismatch after copy: {DST}",
              file=sys.stderr)
        sys.exit(1)
    print(f"wrote {DST} ({dst_size} bytes, {dst_dims[0]}x{dst_dims[1]}, "
          f"sha256 {dst_hash})")
    print("verified: copy is byte-identical to source")


if __name__ == "__main__":
    main()
