#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

Writes the entry picture to /output/entry.png: a huge orange tabby sprawled
on a laptop keyboard, one paw still planted on the glowing red ENTER key,
the other raised in a "stop, wasn't me" gesture, side-glancing at the viewer
with a "WHO, ME?" bubble while the screen behind shows the gibberish it just
typed, already SENT to EVERYONE (47).

The illustration ships beside this file as entry.png (drawn by draw.py at
build time); the program verifies its SHA-256 before copying, so a corrupted
asset fails loudly instead of emitting a broken picture. Pure stdlib, no
network, no randomness: byte-identical output on every run.
"""

import hashlib
import os
import shutil

EXPECTED_SHA256 = "3947ad2a14a43eeee0ae844ba4cbe74ca5cc0a52d2ef56f43b3e040d41a08a5f"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    with open(src, "rb") as fh:
        data = fh.read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit(f"entry.png checksum mismatch: {digest}")
    out = os.environ.get("ENTRY_OUTPUT", "/output/entry.png")
    parent = os.path.dirname(os.path.abspath(out))
    os.makedirs(parent, exist_ok=True)
    shutil.copyfile(src, out)
    if os.path.getsize(out) != len(data):
        raise SystemExit("short copy")
    print(f"wrote {out} ({len(data)} bytes)")


if __name__ == "__main__":
    main()
