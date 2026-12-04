#!/usr/bin/env python3
"""Entry point for the make.fun news-image-20261203 entry.

Decodes the base64-encoded broadsheet (entry.png.b64) that ships in
this repository, checks the decoded bytes really are a PNG, and writes
them unchanged to entry.png inside the output directory the kit sets
with MAKEFUN_OUTPUT_DIR.

Standard library only. No network access, no writes outside the output
directory, and it never changes permissions on any file or directory.
Running it twice writes the same bytes both times.
"""
import base64
import os
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    encoded_path = os.path.join(here, "entry.png.b64")
    with open(encoded_path, "rb") as handle:
        encoded = handle.read()
    try:
        image_bytes = base64.b64decode(encoded, validate=True)
    except Exception as exc:  # noqa: BLE001 - any bad input is fatal
        print("entry.png.b64 is not valid base64:", exc, file=sys.stderr)
        return 1
    if not image_bytes.startswith(PNG_MAGIC):
        print("decoded bytes are not a PNG", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        print("MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as handle:
        handle.write(image_bytes)
    print("wrote", out_path, len(image_bytes), "bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
