#!/usr/bin/env python3
"""Entrypoint for the make.fun news-image-20261203 entry.

Reads the base64-encoded PNG stored next to this file, decodes it,
checks that the decoded bytes start with the PNG magic bytes, and
writes entry.png into the directory named by MAKEFUN_OUTPUT_DIR.

It never changes permissions on the output directory or on any file.
"""
import base64
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        print("MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1
    with open(os.path.join(HERE, "entry.png.b64"), "rb") as handle:
        raw = base64.b64decode(handle.read())
    if not raw.startswith(PNG_MAGIC):
        print("decoded bytes are not a PNG", file=sys.stderr)
        return 1
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as handle:
        handle.write(raw)
    print(f"wrote {out_path} ({len(raw)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
