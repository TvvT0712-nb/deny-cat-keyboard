#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard (v3 picture).

The tabby sprawls across the keyboard, airplane ears flat, pupils
dilated in innocence, one paw raised in denial and the other still
pressing ENTER while the monitor shows gibberish TO: BOSS, SENT!
The artwork was drawn at build time and ships base85-encoded in
entry_data.py beside this file; this program only decodes it with
the standard library, verifies its SHA-256, and writes the PNG to
/output/entry.png, byte-identical on every run.
"""
import base64
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from entry_data import DATA

EXPECTED_SHA256 = (
    "59b29ed03f67ea2ed733a084aa18686f28f61922c4d65cfb9b5d78a59b8db8f1"
)


def main():
    picture = base64.b85decode(DATA.encode("ascii"))
    digest = hashlib.sha256(picture).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit("entry picture checksum mismatch: " + digest)
    destination = "/output/entry.png"
    os.makedirs(os.path.dirname(destination), exist_ok=True)
    with open(destination, "wb") as handle:
        handle.write(picture)
    print(destination, len(picture))


if __name__ == "__main__":
    main()
