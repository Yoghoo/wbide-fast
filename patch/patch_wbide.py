#!/usr/bin/env python3
"""Patch Winbond WBIDE.EXE v2.06-01 to shorten drive detection at boot.

Usage: python3 patch_wbide.py WBIDE.EXE [WBIDEFST.EXE]
"""
import hashlib
import sys

ORIG_SHA256 = "ce3e43ccbda895b6d3bbf6262f0737ec8900e12c56a233342f1d0b70a229d5b8"
PATCHED_SHA256 = "a8e29d5c2a8ca3b853bb38d0b1d444cc09ef67d5bc2a1ce8ee445cd7a7f270da"

# (file offset, original byte, new byte, description)
PATCHES = [
    (0x1D91, 0x10, 0x04, "default channel-probe timeout 16 -> 4 (~4 s -> ~1 s)"),
    (0x1F56, 0x34, 0x31, "message 'about 4 secs' -> 'about 1 secs'"),
    (0x28BD, 0x06, 0x24, "slave status 00h = no drive (skip ~8 s IDENTIFY timeout)"),
]


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    src = sys.argv[1]
    dst = sys.argv[2] if len(sys.argv) == 3 else "WBIDEFST.EXE"

    data = bytearray(open(src, "rb").read())
    digest = hashlib.sha256(data).hexdigest()
    if digest == PATCHED_SHA256:
        sys.exit(f"{src} is already patched.")
    if digest != ORIG_SHA256:
        print(f"Warning: {src} is not the known v2.06-01 file (SHA-256 {digest}).")

    for off, old, new, desc in PATCHES:
        if off >= len(data) or data[off] != old:
            found = f"{data[off]:02X}" if off < len(data) else "EOF"
            sys.exit(f"Mismatch at {off:05X}h: expected {old:02X}h, found {found}. Nothing written.")
        data[off] = new
        print(f"{off:05X}h: {old:02X} -> {new:02X}  {desc}")

    open(dst, "wb").write(data)
    ok = hashlib.sha256(data).hexdigest() == PATCHED_SHA256
    print(f"Written {dst}" + ("" if ok else " (checksum differs from reference)"))


if __name__ == "__main__":
    main()
