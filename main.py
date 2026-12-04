#!/usr/bin/env python3
"""make.fun bounty: Sum up 4 December's world news in one image ($100)
Slug: news-image-20261204
Deadline: 2026-12-06 00:00 UTC (Sat 5 Dec 2026, 07:00 WIB)
Entrant: @dista-kids-shop

Writes one 1024x1024 PNG (<= 1 MiB) to /output/entry.png when /output
exists, otherwise to entry.png beside this script. The image is a
newspaper front page, "THE WORLD TODAY", summing up Friday 4 December
2026 in six real stories (researched 4 Dec 2026):

  1. Bitcoin crashes ~10% to ~$53,000, lowest since Aug 2024, as US
     quantum-encryption warnings wipe ~$200bn off crypto.
  2. Nvidia CEO Jensen Huang tells a US Senate hearing that Nvidia
     chips are being smuggled into China.
  3. Germany sends more IRIS-T air-defence missiles to Ukraine after
     its embassy in Kyiv is damaged in a strike.
  4. Kim Jong Un returns to North Korea by special train after a
     visit to China (KCNA).
  5. A US-led force will deploy up to 500 troops to Gaza within 60 days.
  6. The strongest El Nino on record is set to peak in Dec-Jan,
     pushing global temperatures to new heights.

Pure standard library (struct, zlib, binascii, pathlib): no network,
no third-party packages, fully deterministic — two runs produce
identical bytes.

Run: python3 main.py
"""
import binascii
import struct
import zlib
from pathlib import Path

W = H = 1024

PAPER = (247, 243, 232)
INK = (18, 24, 43)
NAVY = (18, 40, 75)
WHITE = (255, 255, 255)
GREY = (90, 90, 96)

# 5x7 bitmap font: each glyph is 7 rows of 5 bits ("1" = filled).
GLYPHS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
}

# (category, colour, headline, body, footer)
PANELS = [
    ("MARKETS", (176, 44, 44),
     "BITCOIN CRASHES 10% TO $53,000",
     "Lowest since August 2024, as US quantum-encryption warnings wipe "
     "about $200bn off crypto and liquidations top $2.6bn.",
     "BTC -10% IN A DAY"),
    ("TECH", (31, 78, 121),
     "NVIDIA CHIPS 'SMUGGLED INTO CHINA'",
     "Chief executive Jensen Huang tells a US Senate hearing he believes "
     "computers carrying Nvidia chips are being taken into China.",
     "SENATE HEARING, DEC 3"),
    ("UKRAINE", (138, 109, 0),
     "GERMANY SENDS MORE MISSILES TO KYIV",
     "Berlin promises more IRIS-T air-defence missiles 'as soon as "
     "possible' after its embassy in Kyiv is damaged in a strike.",
     "BERLIN - WINTER AID"),
    ("ASIA", (46, 125, 50),
     "KIM JONG UN RETURNS FROM CHINA",
     "North Korea's leader rides home by special train after a visit to "
     "China, state media KCNA reports.",
     "KCNA, DEC 4"),
    ("MIDDLE EAST", (106, 27, 154),
     "500 TROOPS FOR GAZA IN 60 DAYS",
     "A US-led international force will deploy up to 500 troops to "
     "support the demilitarisation of Gaza, its commander says.",
     "GAZA - NEXT 60 DAYS"),
    ("CLIMATE", (0, 105, 92),
     "STRONGEST EL NINO ON RECORD",
     "The strongest El Nino ever recorded is set to peak in December and "
     "January, pushing global temperatures to new heights.",
     "UN - RECORD HEAT"),
]


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def rect(self, x, y, w, h, color):
        for yy in range(max(0, y), min(self.h, y + h)):
            base = (yy * self.w + max(0, x)) * 3
            for xx in range(max(0, x), min(self.w, x + w)):
                i = (yy * self.w + xx) * 3
                self.px[i:i + 3] = bytes(color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s.upper():
            glyph = GLYPHS.get(ch, GLYPHS[" "])
            for r, row in enumerate(glyph):
                for c, bit in enumerate(row):
                    if bit == "1":
                        self.rect(cx + c * scale, y + r * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_width(self, s, scale):
        return len(s) * 6 * scale


def wrap(text, max_chars):
    lines, cur = [], ""
    for word in text.split():
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= max_chars:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def png_bytes(canvas):
    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw.extend(canvas.px[y * canvas.w * 3:(y + 1) * canvas.w * 3])

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + chunk(b"IEND", b"")
    )


def main():
    cv = Canvas(W, H, PAPER)

    # Masthead
    cv.rect(16, 16, 992, 118, NAVY)
    title = "THE WORLD TODAY"
    cv.text((W - cv.text_width(title, 6)) // 2, 36, title, 6, WHITE)
    sub = "FRIDAY 4 DECEMBER 2026 - SIX STORIES THAT DEFINED THE DAY"
    cv.text((W - cv.text_width(sub, 2)) // 2, 100, sub, 2, WHITE)

    # Six story panels: 2 columns x 3 rows
    col_w, row_h, gap = 488, 258, 16
    for idx, (cat, color, head, body, foot) in enumerate(PANELS):
        px = 16 + (idx % 2) * (col_w + gap)
        py = 150 + (idx // 2) * (row_h + gap)
        cv.rect(px, py, col_w, row_h, WHITE)
        cv.rect(px, py, col_w, 34, color)
        cv.text(px + 16, py + 10, cat, 2, WHITE)
        # Headline, scale 3 (25 chars/line inside the panel)
        y = py + 34 + 12
        for line in wrap(head, 25)[:3]:
            cv.text(px + 16, y, line, 3, INK)
            y += 26
        # Body, scale 2 (38 chars/line)
        y += 8
        for line in wrap(body, 38)[:5]:
            cv.text(px + 16, y, line, 2, INK)
            y += 18
        # Footer tag
        cv.text(px + 16, py + row_h - 26, foot, 2, color)
        # Mini falling chart on the Bitcoin panel
        if idx == 0:
            bars = [30, 27, 25, 22, 19, 16, 12, 9]
            bx = px + col_w - 16 - len(bars) * 14
            by = py + row_h - 46
            for i, bh in enumerate(bars):
                cv.rect(bx + i * 14, by + 30 - bh, 10, bh, color)

    # Bottom strip
    cv.rect(16, 972, 992, 36, INK)
    foot = "4 DECEMBER 2026 - THE DAY IN SIX STORIES"
    cv.text((W - cv.text_width(foot, 2)) // 2, 984, foot, 2, WHITE)

    data = png_bytes(cv)
    out = Path("/output/entry.png") if Path("/output").is_dir() \
        else Path(__file__).resolve().parent / "entry.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    print(f"Wrote {out} (1024x1024, {len(data)} bytes)")


if __name__ == "__main__":
    main()
