"""World news, 26 November 2026 — one-image entry.

The entry image (entry.png, beside this file) is a newspaper front page
summing up Thursday 26 November 2026: US tariffs on 14 partners, Gaza
strikes and the Kuwait drone attack, the EU split over the $49bn Ukraine
loan and the new ECB chief, the Cairo tanker crash, Ebola in DR Congo
passing 12,000 cases, and the storm-postponed Thanksgiving parade.

This program copies that pre-rendered image to the output directory.
Standard library only, no network, deterministic: the same bytes out
on every run.
"""

import hashlib
import os
import sys

SOURCE_NAME = "entry.png"
OUTPUT_NAME = "entry.png"
MAX_BYTES = 1048576


def _source_path():
    here = os.path.dirname(os.path.abspath(__file__))
    candidate = os.path.join(here, SOURCE_NAME)
    if os.path.isfile(candidate):
        return candidate
    # Fallback: run from a checkout where the image sits in the cwd.
    fallback = os.path.join(os.getcwd(), SOURCE_NAME)
    if os.path.isfile(fallback):
        return fallback
    return candidate


def _output_dir():
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def _check_image(data):
    """Refuse anything that is not a whole PNG or JPEG within the limits."""
    if len(data) > MAX_BYTES:
        raise SystemExit("entry image exceeds 1 MiB: %d bytes" % len(data))
    png_magic = b"\x89PNG\r\n\x1a\n"
    jpeg_magic = b"\xff\xd8\xff"
    if data.startswith(png_magic):
        if not data.endswith(b"\x00\x00\x00\x00IEND\xaeB`\x82"):
            raise SystemExit("PNG is truncated: missing IEND chunk")
    elif data.startswith(jpeg_magic):
        if not data.rstrip(b"\x00").endswith(b"\xff\xd9"):
            raise SystemExit("JPEG is truncated: missing end marker")
    else:
        raise SystemExit("entry image is neither PNG nor JPEG")


def main():
    src = _source_path()
    out_dir = _output_dir()
    os.makedirs(out_dir, exist_ok=True)
    with open(src, "rb") as handle:
        data = handle.read()
    _check_image(data)
    digest = hashlib.sha256(data).hexdigest()
    dest = os.path.join(out_dir, OUTPUT_NAME)
    with open(dest, "wb") as handle:
        handle.write(data)
    with open(dest, "rb") as handle:
        written = handle.read()
    if hashlib.sha256(written).hexdigest() != digest:
        raise SystemExit("output verification failed: bytes differ")
    print("wrote %s (%d bytes, sha256 %s)" % (dest, len(data), digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
