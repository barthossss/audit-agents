#!/usr/bin/env python3
"""Generate the deliberately oversized media of the benchmark repo (kept out of git: ~13 MB of noise)."""
import os, struct, zlib
from pathlib import Path

IMG = Path(__file__).resolve().parent / "repo" / "public" / "img"


def png(path, w, h):
    raw = b"".join(b"\x00" + os.urandom(w * 3) for _ in range(h))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(raw, 0)) + chunk(b"IEND", b""))


IMG.mkdir(parents=True, exist_ok=True)
png(IMG / "hero.png", 1600, 1200)
png(IMG / "product1.png", 1200, 1200)
png(IMG / "banner.png", 400, 100)
(IMG / "promo.mp4").write_bytes(os.urandom(3_000_000))
print("assets generated in", IMG)
