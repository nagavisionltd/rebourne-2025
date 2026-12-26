#!/usr/bin/env python3
"""Build the Neon Highway tileset for ReBourne Level 3 (bike chase).

64 px tiles on a 16 x 6 grid (1024 x 384 px). Every tile is drawn here from
pixel primitives so the sheet stays crisp, reproducible and easy to edit.
`index.html` tiles the same sheet in drawNeonHighwayBackground().

Run:  python3 build_tileset.py
Out:  neon_highway_tileset.png, neon_highway_tiles.json, preview_highway.png
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
TILE = 64
COLS, ROWS = 16, 6
SHEET_W, SHEET_H = COLS * TILE, ROWS * TILE

# ---------------------------------------------------------------------------
# palette
# ---------------------------------------------------------------------------
INK = (5, 6, 14, 255)

FAR_DARK = (12, 15, 44, 255)
FAR_BODY = (22, 27, 68, 255)
FAR_MID = (29, 35, 82, 255)
FAR_TOP = (42, 50, 110, 255)
FAR_EDGE = (60, 72, 144, 255)
FAR_DIM = (34, 44, 98, 255)
FAR_DIM2 = (24, 32, 78, 255)
FAR_OFF = (14, 18, 48, 255)
FAR_CYAN = (58, 118, 174, 255)
FAR_CYAN_HI = (82, 154, 202, 255)
FAR_PINK = (128, 60, 134, 255)
FAR_WARM = (132, 96, 72, 255)

MID_DARK = (9, 9, 23, 255)
MID_BODY = (15, 15, 38, 255)
MID_MID = (22, 22, 54, 255)
MID_LIGHT = (34, 34, 76, 255)
MID_EDGE = (54, 54, 112, 255)
MID_GLASS_DK = (9, 15, 35, 255)
MID_GLASS = (17, 30, 62, 255)
MID_GLASS_HI = (36, 64, 112, 255)

STEEL_INK = (4, 5, 12, 255)
STEEL_DK = (14, 15, 30, 255)
STEEL = (27, 29, 52, 255)
STEEL_MID = (43, 47, 80, 255)
STEEL_HI = (78, 86, 132, 255)
STEEL_RIM = (122, 136, 190, 255)

CONCRETE_DK = (20, 21, 38, 255)
CONCRETE = (33, 35, 58, 255)
CONCRETE_HI = (55, 60, 92, 255)
CONCRETE_RIM = (86, 94, 134, 255)

CYAN = (77, 225, 255, 255)
CYAN_HI = (180, 246, 255, 255)
CYAN_MID = (38, 150, 188, 255)
CYAN_DIM = (22, 86, 120, 255)
CYAN_DEEP = (12, 46, 70, 255)

PINK = (255, 77, 157, 255)
PINK_HI = (255, 176, 214, 255)
PINK_MID = (176, 52, 112, 255)
PINK_DIM = (112, 34, 76, 255)
PINK_DEEP = (58, 18, 46, 255)

MAGENTA = (255, 70, 214, 255)
MAG_MID = (170, 46, 146, 255)
MAG_DEEP = (70, 20, 66, 255)

VIOLET = (157, 123, 255, 255)
VIOLET_HI = (206, 190, 255, 255)
VIOLET_MID = (96, 76, 178, 255)
VIOLET_DIM = (56, 44, 112, 255)
VIOLET_DEEP = (30, 24, 64, 255)

TEAL = (88, 240, 208, 255)
TEAL_HI = (176, 255, 236, 255)
TEAL_MID = (44, 150, 134, 255)
TEAL_DIM = (24, 84, 78, 255)

ORANGE = (255, 122, 42, 255)
ORANGE_HI = (255, 164, 86, 255)
ORANGE_MID = (184, 82, 30, 255)
ORANGE_DIM = (100, 46, 18, 255)

AMBER = (255, 179, 71, 255)
AMBER_HI = (255, 224, 130, 255)
AMBER_MID = (190, 124, 48, 255)
AMBER_DIM = (104, 68, 30, 255)

YELLOW = (255, 236, 120, 255)
WHITE = (234, 246, 255, 255)
WARM_WIN = (255, 214, 150, 255)
WARM_DIM = (176, 124, 74, 255)
WARM_DEEP = (84, 52, 30, 255)

LAUNDRY = (110, 190, 255, 255)
LAUNDRY_HI = (190, 230, 255, 255)
LAUNDRY_MID = (56, 116, 172, 255)
LAUNDRY_DIM = (28, 62, 104, 255)

ROAD = (16, 16, 26, 255)
ROAD_DK = (10, 10, 18, 255)
ROAD_MID = (21, 22, 36, 255)
ROAD_HI = (33, 35, 56, 255)
ROAD_GRAIN = (24, 25, 42, 255)

# ---------------------------------------------------------------------------
# 3 x 5 pixel font
# ---------------------------------------------------------------------------
FONT = {
    "A": ["010", "101", "111", "101", "101"],
    "B": ["110", "101", "110", "101", "110"],
    "C": ["011", "100", "100", "100", "011"],
    "D": ["110", "101", "101", "101", "110"],
    "E": ["111", "100", "110", "100", "111"],
    "F": ["111", "100", "110", "100", "100"],
    "G": ["011", "100", "101", "101", "011"],
    "H": ["101", "101", "111", "101", "101"],
    "I": ["111", "010", "010", "010", "111"],
    "J": ["001", "001", "001", "101", "010"],
    "K": ["101", "101", "110", "101", "101"],
    "L": ["100", "100", "100", "100", "111"],
    "M": ["101", "111", "111", "101", "101"],
    "N": ["101", "111", "111", "101", "101"],
    "O": ["010", "101", "101", "101", "010"],
    "P": ["110", "101", "110", "100", "100"],
    "Q": ["010", "101", "101", "111", "011"],
    "R": ["110", "101", "110", "101", "101"],
    "S": ["011", "100", "010", "001", "110"],
    "T": ["111", "010", "010", "010", "010"],
    "U": ["101", "101", "101", "101", "111"],
    "V": ["101", "101", "101", "101", "010"],
    "W": ["101", "101", "111", "111", "101"],
    "X": ["101", "101", "010", "101", "101"],
    "Y": ["101", "101", "010", "010", "010"],
    "Z": ["111", "001", "010", "100", "111"],
    "0": ["111", "101", "101", "101", "111"],
    "1": ["010", "110", "010", "010", "111"],
    "2": ["110", "001", "010", "100", "111"],
    "3": ["110", "001", "010", "001", "110"],
    "4": ["101", "101", "111", "001", "001"],
    "5": ["111", "100", "110", "001", "110"],
    "6": ["011", "100", "111", "101", "111"],
    "7": ["111", "001", "010", "010", "010"],
    "8": ["111", "101", "111", "101", "111"],
    "9": ["111", "101", "111", "001", "110"],
    " ": ["000", "000", "000", "000", "000"],
    "-": ["000", "000", "111", "000", "000"],
    ".": ["000", "000", "000", "000", "010"],
}

# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def new_tile():
    im = Image.new("RGBA", (TILE, TILE), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def solid_rect(d, x, y, w, h, c):
    if w <= 0 or h <= 0:
        return
    d.rectangle((x, y, x + w - 1, y + h - 1), fill=c)


def bl(im, x, y, w, h, color, alpha):
    """Alpha-blend a flat rectangle onto the tile (clipped to the tile)."""
    x0, y0 = max(0, int(x)), max(0, int(y))
    x1, y1 = min(TILE, int(x + w)), min(TILE, int(y + h))
    if x1 <= x0 or y1 <= y0 or alpha <= 0:
        return
    ov = Image.new("RGBA", (x1 - x0, y1 - y0), (color[0], color[1], color[2], int(round(255 * alpha))))
    im.alpha_composite(ov, (x0, y0))


def glow(im, x, y, w, h, color, strength=0.22, spread=3):
    for i in range(spread, 0, -1):
        bl(im, x - i, y - i, w + 2 * i, h + 2 * i, color, strength / (i + 0.5))


def round_rect(d, x, y, w, h, fill, r=4):
    solid_rect(d, x + r, y, w - 2 * r, h, fill)
    solid_rect(d, x, y + r, w, h - 2 * r, fill)
    solid_rect(d, x + 2, y + 2, w - 4, h - 4, fill)
    solid_rect(d, x + 1, y + 1, 2, 2, fill)
    solid_rect(d, x + w - 3, y + 1, 2, 2, fill)
    solid_rect(d, x + 1, y + h - 3, 2, 2, fill)
    solid_rect(d, x + w - 3, y + h - 3, 2, 2, fill)


def text_width(text, scale=2, spacing=1):
    return len(text) * (3 * scale + spacing) - spacing


def draw_text(d, x, y, text, color, scale=2, spacing=1, shadow=None):
    if shadow is not None:
        off = 1 if scale == 1 else 2
        draw_text(d, x + off, y + off, text, shadow, scale, spacing, None)
    cx = x
    for ch in text.upper():
        glyph = FONT.get(ch, FONT[" "])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    d.rectangle(
                        (cx + gx * scale, y + gy * scale,
                         cx + gx * scale + scale - 1, y + gy * scale + scale - 1),
                        fill=color,
                    )
        cx += 3 * scale + spacing


def draw_vtext(d, cx, y, text, color, scale=2, spacing=2, shadow=INK):
    """Stack letters top-to-bottom, centred on cx."""
    w = 3 * scale
    x0 = cx - w // 2
    ty = y
    for ch in text.upper():
        glyph = FONT.get(ch, FONT[" "])
        if shadow is not None:
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "1":
                        d.rectangle(
                            (x0 + gx * scale + 1, ty + gy * scale + 1,
                             x0 + gx * scale + scale, ty + gy * scale + scale),
                            fill=shadow,
                        )
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    d.rectangle(
                        (x0 + gx * scale, ty + gy * scale,
                         x0 + gx * scale + scale - 1, ty + gy * scale + scale - 1),
                        fill=color,
                    )
        ty += 5 * scale + spacing
    return ty - spacing - y


# ---------------------------------------------------------------------------
# row 0 - far skyline (dim, low contrast, stacks seamlessly)
# ---------------------------------------------------------------------------
def far_wall_shell(d):
    solid_rect(d, 0, 0, 64, 64, FAR_BODY)
    solid_rect(d, 0, 0, 2, 64, FAR_DARK)
    solid_rect(d, 62, 0, 2, 64, FAR_DARK)
    solid_rect(d, 2, 0, 2, 64, FAR_MID)
    solid_rect(d, 60, 0, 2, 64, FAR_MID)


def far_win(rng, lit_bias=0.34, palette=None):
    palette = palette or [FAR_CYAN, FAR_PINK, FAR_WARM]
    if rng.random() < lit_bias:
        weights = list(range(len(palette), 0, -1))
        return rng.choices(palette, weights)[0]
    if rng.random() < 0.45:
        return FAR_DIM if rng.random() < 0.5 else FAR_DIM2
    return FAR_OFF


def far_wall(idx):
    im, d = new_tile()
    rng = random.Random(700 + idx * 31)
    far_wall_shell(d)
    if idx == 0:
        for j in range(8):
            for i in range(7):
                x = 5 + i * 8
                y = j * 8 + 2
                solid_rect(d, x, y, 4, 4, far_win(rng, 0.34))
                if rng.random() < 0.22:
                    solid_rect(d, x, y + 4, 4, 1, (24, 32, 74, 255))
    elif idx == 1:
        for j in range(4):
            for i in range(6):
                x = 5 + i * 9
                y = j * 16 + 4
                pal = [FAR_CYAN, FAR_WARM, (60, 92, 160, 255)]
                solid_rect(d, x, y - 1, 8, 7, FAR_DARK)
                c = rng.choices([FAR_CYAN, FAR_WARM, FAR_CYAN_HI, FAR_DIM2], [3, 2, 1, 4])[0]
                solid_rect(d, x, y, 8, 5, c if rng.random() < 0.5 else FAR_DIM2)
                if rng.random() < 0.35:
                    solid_rect(d, x, y, 8, 1, FAR_CYAN_HI)
    elif idx == 2:
        for i in range(4):
            x = 10 + i * 14
            for j in range(8):
                y = j * 8 + 2
                solid_rect(d, x, y, 4, 4, far_win(rng, 0.26, [FAR_WARM, FAR_WARM, FAR_CYAN]))
        for px in (6, 20, 34, 48):
            solid_rect(d, px, 0, 1, 64, (12, 16, 42, 255))
    elif idx == 3:
        pal = [FAR_PINK, FAR_PINK, FAR_CYAN, FAR_WARM]
        for j in range(8):
            for i in range(6):
                x = 5 + i * 8
                y = j * 8 + 2
                solid_rect(d, x, y, 4, 4, far_win(rng, 0.38, pal))
        for y in range(0, 64, 10):
            solid_rect(d, 56, y + 1, 4, 6, FAR_PINK if (y // 10) % 3 != 1 else (70, 34, 82, 255))
    elif idx == 4:
        pal = [FAR_CYAN, FAR_CYAN, FAR_CYAN_HI, FAR_PINK]
        for j in range(8):
            for i in range(6):
                x = 12 + i * 8
                y = j * 8 + 2
                solid_rect(d, x, y, 4, 4, far_win(rng, 0.38, pal))
        for y in range(0, 64, 10):
            solid_rect(d, 5, y + 1, 4, 6, FAR_CYAN if (y // 10) % 3 != 2 else (22, 52, 86, 255))
    elif idx == 5:
        solid_rect(d, 0, 0, 64, 64, FAR_MID)
        solid_rect(d, 0, 0, 2, 64, FAR_DARK)
        solid_rect(d, 62, 0, 2, 64, FAR_DARK)
        for j in range(10):
            for i in range(11):
                x = 5 + i * 5
                y = 2 + j * 6
                c = rng.choices([FAR_CYAN, FAR_DIM, FAR_DIM2, FAR_OFF], [2, 4, 3, 4])[0]
                solid_rect(d, x, y, 2, 3, c)
    elif idx == 6:
        solid_rect(d, 0, 0, 64, 64, FAR_MID)
        solid_rect(d, 0, 0, 2, 64, FAR_DARK)
        solid_rect(d, 62, 0, 2, 64, FAR_DARK)
        for mx in range(4, 64, 8):
            solid_rect(d, mx, 0, 1, 64, (12, 16, 42, 255))
        for j in range(4):
            y0 = j * 16 + 2
            if rng.random() < 0.62:
                col = rng.choice([(36, 84, 140, 255), (86, 52, 122, 255), (30, 70, 120, 255)])
                solid_rect(d, 5, y0 + 2, 54, 8, col)
                for mx in range(5, 60, 8):
                    solid_rect(d, mx + 7, y0 + 2, 1, 8, FAR_DARK)
                solid_rect(d, 5, y0 + 2, 54, 1, FAR_CYAN_HI if rng.random() < 0.5 else FAR_EDGE)
            else:
                solid_rect(d, 5, y0 + 4, 54, 2, (26, 34, 78, 255))
        for k in range(5):
            solid_rect(d, 12 + k * 2, 10 + k * 12, 1, 10, FAR_EDGE)
            solid_rect(d, 40 + k * 2, 34 - k * 6, 1, 8, (40, 50, 106, 255))
    else:
        for j in range(4):
            y = j * 16
            for i in range(4):
                x = 8 + i * 13
                solid_rect(d, x, y + 3, 8, 7, far_win(rng, 0.36))
            solid_rect(d, 5, y + 11, 54, 2, FAR_TOP)
            solid_rect(d, 5, y + 13, 54, 1, FAR_DARK)
            for rx in range(7, 58, 4):
                solid_rect(d, rx, y + 9, 1, 2, FAR_MID)
    return im


def far_roof(idx):
    im, d = new_tile()
    rng = random.Random(900 + idx * 17)

    def body(top, bottom=64, rim=True):
        solid_rect(d, 0, top, 64, bottom - top, FAR_BODY)
        solid_rect(d, 0, top, 2, 64 - top, FAR_DARK)
        solid_rect(d, 62, top, 2, 64 - top, FAR_DARK)
        solid_rect(d, 2, top, 2, 64 - top, FAR_MID)
        solid_rect(d, 60, top, 2, 64 - top, FAR_MID)
        solid_rect(d, 0, top, 64, 1, FAR_DARK)
        if rim:
            solid_rect(d, 2, top + 1, 60, 1, FAR_TOP)
            solid_rect(d, 2, top + 2, 60, 1, FAR_MID)

    def winrows(top):
        y = top + 6
        while y <= 55:
            for i in range(7):
                solid_rect(d, 5 + i * 8, y, 4, 4, far_win(rng, 0.34))
            y += 8

    if idx == 0:
        top = 36
        body(top)
        winrows(top)
        solid_rect(d, 30, 0, 3, top, FAR_MID)
        solid_rect(d, 30, 0, 1, top, FAR_TOP)
        solid_rect(d, 24, 9, 15, 1, FAR_EDGE)
        solid_rect(d, 28, 0, 7, 4, FAR_PINK)
        bl(im, 26, 0, 11, 7, FAR_PINK, 0.3)
        solid_rect(d, 42, top - 6, 14, 6, FAR_MID)
        solid_rect(d, 42, top - 6, 14, 1, FAR_TOP)
    elif idx == 1:
        body(44)
        winrows(44)
        solid_rect(d, 14, 26, 36, 20, FAR_BODY)
        solid_rect(d, 14, 26, 1, 20, FAR_TOP)
        solid_rect(d, 49, 26, 1, 20, FAR_DARK)
        solid_rect(d, 13, 25, 38, 2, FAR_TOP)
        winrows(26)
        solid_rect(d, 38, 4, 2, 22, FAR_MID)
        solid_rect(d, 32, 12, 14, 1, FAR_EDGE)
        solid_rect(d, 22, 14, 2, 12, FAR_MID)
        solid_rect(d, 36, 3, 6, 3, FAR_PINK)
        bl(im, 34, 2, 10, 5, FAR_PINK, 0.25)
    elif idx == 2:
        body(44)
        winrows(44)
        d.polygon([(2, 44), (60, 24), (60, 44)], fill=FAR_BODY)
        d.line([(2, 44), (60, 24)], fill=FAR_TOP, width=2)
        d.line([(58, 25), (58, 43)], fill=FAR_MID, width=2)
        solid_rect(d, 12, 20, 2, 24, FAR_MID)
        solid_rect(d, 8, 24, 10, 1, FAR_EDGE)
        solid_rect(d, 58, 18, 3, 5, FAR_PINK)
        bl(im, 56, 16, 7, 8, FAR_PINK, 0.25)
    elif idx == 3:
        top = 40
        body(top)
        winrows(top)
        for lx in (23, 39):
            solid_rect(d, lx, 32, 3, 8, FAR_DARK)
            solid_rect(d, lx, 32, 1, 8, FAR_MID)
        solid_rect(d, 17, 16, 30, 18, FAR_BODY)
        solid_rect(d, 17, 16, 7, 18, FAR_MID)
        solid_rect(d, 40, 16, 7, 18, FAR_DARK)
        solid_rect(d, 17, 22, 30, 1, FAR_DARK)
        solid_rect(d, 17, 28, 30, 1, FAR_DARK)
        solid_rect(d, 16, 15, 32, 2, FAR_TOP)
        d.polygon([(13, 16), (32, 4), (51, 16)], fill=FAR_MID)
        d.line([(13, 16), (32, 4)], fill=FAR_TOP, width=2)
        d.line([(32, 4), (51, 16)], fill=FAR_DARK, width=2)
        solid_rect(d, 48, 16, 2, 24, FAR_MID)
    elif idx == 4:
        top = 42
        body(top)
        winrows(top)
        for px in (17, 45):
            solid_rect(d, px, 24, 2, 18, FAR_MID)
        solid_rect(d, 6, 5, 52, 22, FAR_EDGE)
        solid_rect(d, 8, 7, 48, 18, (24, 18, 50, 255))
        for k in range(4):
            d.line([(10 + k * 9, 23), (16 + k * 9, 9)], fill=FAR_PINK, width=3)
        bl(im, 10, 9, 44, 14, FAR_PINK, 0.16)
        for sy in range(9, 25, 3):
            d.line([(8, sy), (55, sy)], fill=(12, 10, 32, 255), width=1)
        solid_rect(d, 40, 9, 2, 2, FAR_CYAN_HI)
    elif idx == 5:
        top = 38
        body(top)
        winrows(top)
        solid_rect(d, 14, 6, 3, 32, FAR_MID)
        solid_rect(d, 14, 6, 1, 32, FAR_TOP)
        solid_rect(d, 42, 16, 3, 22, FAR_MID)
        solid_rect(d, 6, 14, 19, 1, FAR_EDGE)
        solid_rect(d, 36, 22, 18, 1, FAR_EDGE)
        solid_rect(d, 8, 28, 14, 1, FAR_MID)
        solid_rect(d, 12, 4, 7, 3, FAR_PINK)
        bl(im, 10, 3, 11, 5, FAR_PINK, 0.25)
        d.arc((50, 28, 62, 40), 180, 360, fill=FAR_EDGE, width=2)
        solid_rect(d, 56, 28, 2, 8, FAR_MID)
    elif idx == 6:
        body(44)
        winrows(44)
        for (tx, ty, tw, th) in [(22, 32, 20, 12), (27, 22, 10, 10), (30, 12, 4, 10)]:
            solid_rect(d, tx, ty, tw, th, FAR_MID)
            solid_rect(d, tx, ty, tw, 1, FAR_TOP)
            solid_rect(d, tx + tw - 2, ty, 2, th, FAR_DARK)
        solid_rect(d, 31, 2, 2, 10, FAR_MID)
        solid_rect(d, 30, 0, 4, 3, FAR_PINK)
        bl(im, 28, 0, 8, 5, FAR_PINK, 0.28)
        solid_rect(d, 16, 36, 3, 4, FAR_OFF)
        solid_rect(d, 44, 36, 3, 4, FAR_OFF)
    else:
        top = 40
        body(top)
        winrows(top)
        solid_rect(d, 10, 22, 38, 18, FAR_MID)
        solid_rect(d, 10, 22, 38, 2, FAR_TOP)
        solid_rect(d, 10, 22, 1, 18, FAR_TOP)
        solid_rect(d, 47, 22, 1, 18, FAR_DARK)
        solid_rect(d, 16, 27, 6, 5, FAR_OFF)
        solid_rect(d, 30, 27, 6, 5, FAR_OFF)
        solid_rect(d, 16, 27, 6, 1, FAR_DIM)
        solid_rect(d, 30, 27, 6, 1, FAR_DIM)
        solid_rect(d, 50, 32, 9, 8, FAR_MID)
        solid_rect(d, 50, 32, 9, 1, FAR_TOP)
        solid_rect(d, 54, 14, 2, 18, FAR_EDGE)
        d.arc((2, 28, 14, 40), 180, 360, fill=FAR_EDGE, width=2)
        solid_rect(d, 7, 34, 2, 6, FAR_MID)
    return im


# ---------------------------------------------------------------------------
# rows 1-2 - mid skyline
# ---------------------------------------------------------------------------
CYAN_PAL = (CYAN_HI, CYAN, CYAN_MID)
PINK_PAL = (PINK_HI, PINK, PINK_MID)
VIOLET_PAL = (VIOLET_HI, VIOLET, VIOLET_MID)
TEAL_PAL = (TEAL_HI, TEAL, TEAL_MID)
WARM_PAL = (AMBER_HI, WARM_WIN, AMBER_MID)


def mid_shell(d, body=MID_BODY):
    solid_rect(d, 0, 0, 64, 64, body)
    solid_rect(d, 0, 0, 2, 64, MID_DARK)
    solid_rect(d, 62, 0, 2, 64, MID_DARK)
    solid_rect(d, 2, 0, 2, 64, MID_MID)
    solid_rect(d, 60, 0, 2, 64, MID_MID)
    solid_rect(d, 4, 0, 1, 64, (20, 20, 48, 255))
    solid_rect(d, 59, 0, 1, 64, (20, 20, 48, 255))


def mid_window(d, x, y, w, h, rng, pal, lit=0.42, frame=(8, 8, 20, 255), silhouette=True):
    solid_rect(d, x - 1, y - 1, w + 2, h + 2, frame)
    if rng.random() < lit:
        c_hi, c_mid, c_dim = pal
        solid_rect(d, x, y, w, h, c_mid)
        solid_rect(d, x, y, w, max(1, h // 3), c_hi)
        solid_rect(d, x, y + h - 1, w, 1, c_dim)
        if silhouette and h >= 8 and rng.random() < 0.4:
            bw = max(2, w // 3)
            solid_rect(d, x + rng.randrange(1, max(2, w - bw)), y + h - max(2, h // 3), bw, max(2, h // 3), (16, 10, 26, 255))
        elif w >= 9:
            solid_rect(d, x + w // 2, y, 1, h, c_dim)
    else:
        solid_rect(d, x, y, w, h, MID_GLASS)
        solid_rect(d, x, y, w, 1, MID_GLASS_HI)
        solid_rect(d, x + w - 2, y, 2, h, MID_GLASS_DK)
        if rng.random() < 0.25:
            solid_rect(d, x, y + h - 2, w, 2, (12, 20, 44, 255))
    solid_rect(d, x - 1, y + h + 1, w + 2, 1, MID_LIGHT)


def mid_wall(idx):
    im, d = new_tile()
    rng = random.Random(1300 + idx * 23)
    mid_shell(d)
    if idx == 0:  # cyan window grid
        for j in range(4):
            for i in range(4):
                mid_window(d, 8 + i * 12, 4 + j * 16, 9, 9, rng, CYAN_PAL, 0.34)
    elif idx == 1:  # pink big windows
        for j in range(4):
            for i in range(3):
                mid_window(d, 7 + i * 18, 3 + j * 16, 13, 10, rng, PINK_PAL, 0.34)
    elif idx == 2:  # warm residential + AC boxes
        for j in range(3):
            for i in range(3):
                x, y = 8 + i * 17, 4 + j * 20
                mid_window(d, x, y, 11, 11, rng, WARM_PAL if rng.random() < 0.7 else CYAN_PAL, 0.4)
                if rng.random() < 0.55:
                    solid_rect(d, x + 2, y + 14, 8, 4, (8, 8, 20, 255))
                    solid_rect(d, x + 3, y + 15, 6, 2, STEEL_MID)
                    solid_rect(d, x + 3, y + 15, 1, 2, STEEL_HI)
    elif idx == 3:  # pink vertical neon strip + small windows
        solid_rect(d, 5, 0, 12, 64, (8, 8, 22, 255))
        solid_rect(d, 5, 0, 1, 64, PINK_DIM)
        solid_rect(d, 16, 0, 1, 64, PINK_DIM)
        for y in range(0, 64, 12):
            solid_rect(d, 8, y + 1, 6, 9, PINK_MID)
            solid_rect(d, 9, y + 2, 4, 7, PINK)
            solid_rect(d, 10, y + 2, 2, 7, PINK_HI)
        glow(im, 7, 0, 8, 64, PINK, 0.10, 2)
        for j in range(4):
            for i in range(2):
                mid_window(d, 25 + i * 17, 6 + j * 14, 10, 8, rng, WARM_PAL if i == 0 else CYAN_PAL, 0.34)
    elif idx == 4:  # cyan vertical strip + office bands
        solid_rect(d, 46, 0, 13, 64, (8, 8, 22, 255))
        solid_rect(d, 46, 0, 1, 64, CYAN_DIM)
        solid_rect(d, 58, 0, 1, 64, CYAN_DIM)
        for y in range(0, 64, 12):
            solid_rect(d, 49, y + 1, 7, 9, CYAN_MID)
            solid_rect(d, 50, y + 2, 5, 7, CYAN)
            solid_rect(d, 51, y + 2, 2, 7, CYAN_HI)
        glow(im, 48, 0, 9, 64, CYAN, 0.10, 2)
        for j in range(4):
            y = 5 + j * 14
            solid_rect(d, 7, y - 1, 36, 8, (8, 8, 20, 255))
            solid_rect(d, 8, y, 34, 6, MID_GLASS)
            for k in range(4):
                if rng.random() < 0.55:
                    c = rng.choice([CYAN, CYAN_MID, CYAN_HI, (190, 220, 240, 255)])
                    solid_rect(d, 8 + k * 9, y, 7, 6, c)
                    solid_rect(d, 8 + k * 9, y, 7, 2, CYAN_HI)
                solid_rect(d, 15 + k * 9, y, 1, 6, (8, 8, 20, 255))
    elif idx == 5:  # dark glass curtain wall
        solid_rect(d, 0, 0, 64, 64, MID_GLASS_DK)
        for gx in range(4, 64, 10):
            solid_rect(d, gx, 0, 2, 64, MID_MID)
            solid_rect(d, gx, 0, 1, 64, MID_LIGHT)
        for gy in range(0, 64, 16):
            solid_rect(d, 0, gy, 64, 1, MID_MID)
            solid_rect(d, 0, gy + 1, 64, 1, (7, 11, 28, 255))
        for j in range(4):
            for i in range(4):
                x = 6 + i * 13
                y = j * 16 + 3
                if rng.random() < 0.45:
                    col = rng.choice([(20, 56, 86, 255), (40, 86, 128, 255), (26, 40, 86, 255)])
                    solid_rect(d, x, y, 9, 11, col)
                    solid_rect(d, x, y, 9, 2, (56, 112, 156, 255))
                else:
                    solid_rect(d, x, y, 9, 11, (13, 24, 50, 255))
                solid_rect(d, x, y, 1, 11, MID_MID)
        for k in range(4):
            d.line([(8 + k * 13, 64 - 10), (18 + k * 13, 64 - 22)], fill=(64, 120, 168, 255), width=1)
    elif idx == 6:  # violet / teal narrow windows
        for j in range(4):
            for i in range(5):
                pal = VIOLET_PAL if (i + j) % 2 == 0 else TEAL_PAL
                mid_window(d, 6 + i * 11, 4 + j * 16, 5, 11, rng, pal, 0.34, silhouette=False)
    else:  # balconies, railings and a drain pipe
        solid_rect(d, 0, 0, 64, 64, (13, 13, 34, 255))
        solid_rect(d, 0, 0, 2, 64, MID_DARK)
        solid_rect(d, 62, 0, 2, 64, MID_DARK)
        solid_rect(d, 2, 0, 2, 64, MID_MID)
        solid_rect(d, 60, 0, 2, 64, MID_MID)
        for j in range(4):
            y0 = j * 16
            for i in range(4):
                mid_window(d, 8 + i * 12, y0 + 3, 7, 6, rng, WARM_PAL if rng.random() < 0.6 else CYAN_PAL, 0.36, silhouette=False)
            solid_rect(d, 5, y0 + 11, 48, 2, MID_LIGHT)
            solid_rect(d, 5, y0 + 13, 48, 1, (7, 7, 18, 255))
            for rx in range(7, 52, 3):
                solid_rect(d, rx, y0 + 9, 1, 2, MID_MID)
        solid_rect(d, 54, 0, 3, 64, (8, 8, 20, 255))
        solid_rect(d, 55, 0, 1, 64, STEEL_MID)
        for by in (8, 24, 40, 56):
            solid_rect(d, 53, by, 5, 2, STEEL_DK)
    return im


def mid_roof(idx):
    im, d = new_tile()
    rng = random.Random(1500 + idx * 19)

    def shell(top=40):
        solid_rect(d, 0, top, 64, 64 - top, MID_BODY)
        solid_rect(d, 0, top, 2, 64 - top, MID_DARK)
        solid_rect(d, 62, top, 2, 64 - top, MID_DARK)
        solid_rect(d, 2, top, 2, 64 - top, MID_MID)
        solid_rect(d, 60, top, 2, 64 - top, MID_MID)
        solid_rect(d, 0, top, 64, 1, (7, 7, 18, 255))
        solid_rect(d, 2, top + 1, 60, 2, MID_LIGHT)

    if idx == 0:  # flat roof (overlay base sits on top edge at y = 40)
        shell(40)
        solid_rect(d, 2, 38, 60, 3, (7, 7, 18, 255))
        solid_rect(d, 4, 38, 56, 1, MID_EDGE)
        for i in range(7):
            if rng.random() < 0.5:
                solid_rect(d, 5 + i * 8, 50, 4, 4, rng.choice([PINK_DIM, CYAN_DIM, (30, 30, 66, 255)]))
        solid_rect(d, 44, 30, 10, 8, STEEL_DK)  # small roof vent
        solid_rect(d, 44, 30, 10, 2, STEEL_MID)
        return im
    if idx == 1:  # antenna mast + beacon
        shell()
        solid_rect(d, 30, 4, 3, 38, INK)
        solid_rect(d, 31, 4, 1, 38, STEEL_MID)
        solid_rect(d, 22, 14, 19, 2, INK)
        solid_rect(d, 23, 14, 17, 1, STEEL_MID)
        solid_rect(d, 26, 24, 11, 1, STEEL_DK)
        for by in (22, 30, 38):
            solid_rect(d, 27, by, 12, 2, INK)
            solid_rect(d, 28, by, 10, 1, STEEL_DK)
        glow(im, 28, 0, 8, 8, PINK, 0.28, 3)
        solid_rect(d, 29, 1, 5, 4, PINK)
        solid_rect(d, 30, 2, 3, 2, PINK_HI)
        solid_rect(d, 8, 30, 8, 10, STEEL_DK)
        solid_rect(d, 8, 30, 8, 2, STEEL_MID)
        for i in range(7):
            solid_rect(d, 5 + i * 8, 48, 4, 4, rng.choice([CYAN_DIM, (26, 26, 58, 255)]))
    elif idx == 2:  # billboard (pink)
        shell(44)
        shell_post = 40
        solid_rect(d, 16, 28, 4, 14, INK)
        solid_rect(d, 44, 28, 4, 14, INK)
        solid_rect(d, 17, 28, 2, 14, STEEL)
        solid_rect(d, 45, 28, 2, 14, STEEL)
        solid_rect(d, 5, 6, 54, 24, INK)
        solid_rect(d, 7, 8, 50, 20, (22, 12, 40, 255))
        glow(im, 9, 10, 46, 16, PINK, 0.22, 3)
        solid_rect(d, 7, 8, 50, 2, PINK_MID)
        solid_rect(d, 7, 26, 50, 2, PINK_MID)
        solid_rect(d, 7, 8, 2, 20, PINK_MID)
        solid_rect(d, 55, 8, 2, 20, PINK_MID)
        draw_text(d, 20, 13, "NEON", PINK_HI, 2, 1, shadow=INK)
        solid_rect(d, 26, 28, 12, 2, INK)
        solid_rect(d, 26, 28, 12, 1, STEEL_MID)
        for i in range(7):
            solid_rect(d, 5 + i * 8, 50, 4, 4, rng.choice([PINK_DIM, (26, 26, 58, 255)]))
    elif idx == 3:  # billboard (cyan)
        shell(44)
        for px in (18, 42):
            solid_rect(d, px, 30, 4, 12, INK)
            solid_rect(d, px + 1, 30, 2, 12, STEEL)
        solid_rect(d, 4, 6, 56, 26, INK)
        solid_rect(d, 6, 8, 52, 22, (8, 24, 42, 255))
        glow(im, 8, 10, 48, 18, CYAN, 0.22, 3)
        solid_rect(d, 6, 8, 52, 2, CYAN_MID)
        solid_rect(d, 6, 28, 52, 2, CYAN_MID)
        solid_rect(d, 6, 8, 2, 22, CYAN_MID)
        solid_rect(d, 56, 8, 2, 22, CYAN_MID)
        draw_text(d, 11, 14, "DRIVE", CYAN_HI, 2, 0, shadow=INK)
        solid_rect(d, 8, 31, 48, 2, INK)
        solid_rect(d, 8, 31, 48, 1, STEEL_MID)
        for i in range(7):
            solid_rect(d, 5 + i * 8, 52, 4, 4, rng.choice([CYAN_DIM, (26, 26, 58, 255)]))
    elif idx == 4:  # stepped penthouse + AC units
        shell(44)
        solid_rect(d, 10, 24, 40, 20, INK)
        solid_rect(d, 12, 26, 36, 18, MID_MID)
        solid_rect(d, 12, 26, 36, 2, MID_LIGHT)
        solid_rect(d, 12, 26, 2, 18, MID_LIGHT)
        solid_rect(d, 46, 26, 2, 18, MID_DARK)
        for wx in (18, 34):
            solid_rect(d, wx, 32, 9, 7, (8, 8, 20, 255))
            solid_rect(d, wx + 1, 33, 7, 5, rng.choice([PINK_MID, CYAN_MID, (30, 34, 70, 255)]))
        solid_rect(d, 22, 14, 16, 10, INK)
        solid_rect(d, 23, 15, 14, 8, STEEL)
        solid_rect(d, 23, 15, 14, 2, STEEL_MID)
        solid_rect(d, 26, 18, 8, 1, STEEL_DK)
        solid_rect(d, 26, 20, 8, 1, STEEL_DK)
        solid_rect(d, 50, 34, 10, 10, INK)
        solid_rect(d, 51, 35, 8, 8, STEEL_DK)
        solid_rect(d, 51, 35, 8, 1, STEEL_MID)
        solid_rect(d, 30, 8, 2, 6, STEEL_DK)
        solid_rect(d, 28, 8, 6, 2, PINK)
    elif idx == 5:  # neon "ARCADE" roof sign
        shell(44)
        for px in (12, 50):
            solid_rect(d, px, 22, 2, 22, INK)
            solid_rect(d, px, 22, 1, 22, STEEL_MID)
        solid_rect(d, 20, 26, 2, 18, STEEL_DK)
        solid_rect(d, 42, 26, 2, 18, STEEL_DK)
        glow(im, 5, 8, 54, 16, PINK, 0.24, 4)
        draw_text(d, 11, 10, "ARCADE", PINK_HI, 2, 1, shadow=INK)
        solid_rect(d, 8, 22, 48, 3, INK)
        solid_rect(d, 8, 23, 48, 1, PINK)
        solid_rect(d, 10, 12, 2, 2, CYAN_HI)
        solid_rect(d, 52, 12, 2, 2, CYAN_HI)
        for i in range(7):
            solid_rect(d, 5 + i * 8, 48, 4, 4, rng.choice([PINK_DIM, (26, 26, 58, 255)]))
    elif idx == 6:  # satellite dishes + spires
        shell()
        solid_rect(d, 14, 18, 3, 22, INK)
        solid_rect(d, 15, 18, 1, 22, STEEL_MID)
        solid_rect(d, 9, 14, 13, 6, INK)
        d.ellipse((9, 10, 22, 22), fill=INK)
        d.ellipse((11, 12, 20, 20), fill=STEEL_MID)
        d.arc((12, 13, 19, 19), 200, 340, fill=STEEL_RIM, width=1)
        solid_rect(d, 16, 20, 1, 4, STEEL_DK)
        solid_rect(d, 42, 26, 3, 14, INK)
        solid_rect(d, 43, 26, 1, 14, STEEL_MID)
        solid_rect(d, 36, 24, 10, 6, INK)
        d.ellipse((35, 20, 48, 31), fill=INK)
        d.ellipse((37, 22, 46, 29), fill=STEEL)
        d.arc((38, 23, 45, 28), 200, 340, fill=STEEL_RIM, width=1)
        solid_rect(d, 30, 10, 2, 30, STEEL_MID)
        solid_rect(d, 24, 12, 14, 1, STEEL_HI)
        glow(im, 28, 6, 6, 6, PINK, 0.25, 2)
        solid_rect(d, 29, 8, 4, 3, PINK)
    else:  # slanted glass roof with cyan rim light
        shell(44)
        d.polygon([(2, 40), (42, 16), (62, 16), (62, 40)], fill=MID_BODY)
        d.polygon([(2, 40), (42, 16), (62, 16), (58, 24), (44, 24), (10, 42)], fill=(20, 34, 68, 255))
        d.line([(2, 40), (42, 16)], fill=CYAN, width=2)
        d.line([(42, 16), (62, 16)], fill=CYAN_MID, width=2)
        for k in range(4):
            d.line([(18 + k * 10, 40), (36 + k * 10, 22)], fill=MID_GLASS_HI, width=1)
        solid_rect(d, 3, 40, 58, 2, MID_LIGHT)
        solid_rect(d, 20, 26, 10, 12, (10, 20, 44, 255))
        solid_rect(d, 40, 26, 10, 12, (10, 20, 44, 255))
        glow(im, 46, 26, 12, 10, TEAL, 0.16, 2)
    return im


def mid_neon(idx):
    """Feature facade tiles: one-shot signs, screens and neon pieces."""
    im, d = new_tile()
    rng = random.Random(1700 + idx * 29)
    mid_shell(d)
    if idx == 0:  # vertical HOTEL sign (pink)
        for j in range(4):
            mid_window(d, 32 + (j % 2) * 14, 4 + j * 15, 9, 8, rng, WARM_PAL if j % 2 else CYAN_PAL, 0.35)
        solid_rect(d, 5, 3, 20, 58, INK)
        solid_rect(d, 7, 5, 16, 54, (20, 10, 38, 255))
        solid_rect(d, 7, 5, 16, 2, PINK_MID)
        solid_rect(d, 7, 57, 16, 2, PINK_MID)
        glow(im, 8, 7, 14, 50, PINK, 0.20, 3)
        draw_vtext(d, 15, 8, "HOTEL", PINK_HI, 2, 2, shadow=INK)
        solid_rect(d, 9, 5, 2, 2, CYAN_HI)
        solid_rect(d, 19, 5, 2, 2, CYAN_HI)
    elif idx == 1:  # vertical CLUB sign (cyan)
        for j in range(4):
            mid_window(d, 7, 5 + j * 15, 9, 8, rng, PINK_PAL if j % 2 else WARM_PAL, 0.36)
        solid_rect(d, 38, 6, 21, 52, INK)
        solid_rect(d, 40, 8, 17, 48, (8, 22, 40, 255))
        solid_rect(d, 40, 8, 17, 2, CYAN_MID)
        solid_rect(d, 40, 54, 17, 2, CYAN_MID)
        glow(im, 41, 10, 15, 44, CYAN, 0.20, 3)
        draw_vtext(d, 48, 13, "CLUB", CYAN_HI, 2, 3, shadow=INK)
        solid_rect(d, 42, 8, 2, 2, PINK_HI)
        solid_rect(d, 53, 8, 2, 2, PINK_HI)
    elif idx == 2:  # big video screen (magenta eye)
        solid_rect(d, 5, 7, 54, 44, INK)
        solid_rect(d, 7, 9, 50, 40, (9, 10, 26, 255))
        glow(im, 9, 11, 46, 36, MAGENTA, 0.16, 3)
        solid_rect(d, 7, 9, 50, 2, STEEL_MID)
        solid_rect(d, 7, 47, 50, 2, STEEL_MID)
        cxm, cym = 32, 29
        solid_rect(d, 10, 14, 44, 30, (14, 10, 34, 255))
        d.ellipse((cxm - 17, cym - 13, cxm + 16, cym + 12), outline=PINK, width=2)
        d.ellipse((cxm - 11, cym - 8, cxm + 10, cym + 7), outline=MAG_MID, width=2)
        d.ellipse((cxm - 6, cym - 6, cxm + 5, cym + 5), fill=CYAN_MID)
        d.ellipse((cxm - 3, cym - 3, cxm + 2, cym + 2), fill=CYAN_HI)
        solid_rect(d, cxm - 1, cym - 2, 3, 5, INK)
        solid_rect(d, cxm - 13, cym - 7, 4, 2, WHITE)
        for sy in range(15, 43, 3):
            d.line([(10, sy), (53, sy)], fill=(6, 6, 16, 255), width=1)
        for bx in (8, 24, 40, 54):
            solid_rect(d, bx, 52, 2, 2, rng.choice([CYAN, PINK, AMBER_HI]))
        solid_rect(d, 4, 54, 56, 6, INK)
        solid_rect(d, 5, 55, 54, 3, MID_MID)
        solid_rect(d, 5, 55, 54, 1, MID_LIGHT)
    elif idx == 3:  # diagonal neon strips on glass
        solid_rect(d, 0, 0, 64, 64, MID_GLASS_DK)
        solid_rect(d, 0, 0, 2, 64, MID_DARK)
        solid_rect(d, 62, 0, 2, 64, MID_DARK)
        for gx in range(8, 60, 10):
            solid_rect(d, gx, 0, 2, 64, MID_MID)
        for gy in range(0, 64, 16):
            solid_rect(d, 0, gy, 64, 1, MID_MID)
            solid_rect(d, 8, gy + 4, 9, 9, (24, 46, 84, 255))
            solid_rect(d, 40, gy + 4, 9, 9, (30, 40, 84, 255))
        for (x0, col) in [(10, CYAN), (26, PINK), (42, VIOLET), (54, CYAN_MID)]:
            glow(im, x0, 2, 4, 60, col, 0.16, 3)
            d.line([(x0, 64), (x0 + 26, 0)], fill=col, width=3)
            d.line([(x0 + 1, 64), (x0 + 27, 0)], fill=WHITE, width=1)
        solid_rect(d, 4, 56, 56, 5, INK)
        solid_rect(d, 5, 57, 54, 3, MID_MID)
    elif idx == 4:  # vertical 24H sign (cyan) + warm lobby windows
        for j in range(3):
            mid_window(d, 36, 6 + j * 18, 16, 12, rng, WARM_PAL, 0.62)
        solid_rect(d, 5, 5, 21, 54, INK)
        solid_rect(d, 7, 7, 17, 50, (8, 22, 38, 255))
        solid_rect(d, 7, 7, 17, 2, CYAN_MID)
        solid_rect(d, 7, 55, 17, 2, CYAN_MID)
        glow(im, 8, 9, 15, 46, CYAN, 0.20, 3)
        draw_vtext(d, 15, 12, "24H", CYAN_HI, 2, 6, shadow=INK)
    elif idx == 5:  # neon ring planet
        solid_rect(d, 0, 44, 64, 20, MID_BODY)
        solid_rect(d, 0, 44, 2, 20, MID_DARK)
        solid_rect(d, 62, 44, 2, 20, MID_DARK)
        for i in range(4):
            solid_rect(d, 7 + i * 14, 50, 8, 6, rng.choice([PINK_DIM, (26, 26, 58, 255), CYAN_DIM]))
        solid_rect(d, 0, 43, 64, 2, INK)
        solid_rect(d, 0, 43, 64, 1, MID_LIGHT)
        d.ellipse((14, 8, 49, 43), outline=PINK, width=3)
        d.ellipse((20, 14, 43, 37), outline=MAG_MID, width=1)
        glow(im, 14, 8, 36, 36, PINK, 0.10, 3)
        d.ellipse((2, 27, 61, 39), outline=CYAN, width=2)
        solid_rect(d, 30, 12, 4, 4, CYAN_HI)
        for (sx, sy) in [(10, 14), (54, 10), (56, 38), (8, 40)]:
            solid_rect(d, sx, sy, 2, 2, rng.choice([WHITE, CYAN_HI, PINK_HI]))
    elif idx == 6:  # LED chevron arrows (amber)
        solid_rect(d, 0, 0, 64, 64, (18, 12, 26, 255))
        solid_rect(d, 0, 0, 2, 64, MID_DARK)
        solid_rect(d, 62, 0, 2, 64, MID_DARK)
        solid_rect(d, 4, 4, 56, 56, (10, 8, 20, 255))
        for k in range(4):
            y = 9 + k * 12
            glow(im, 12, y, 38, 8, AMBER, 0.14, 2)
            solid_rect(d, 12, y, 18, 2, AMBER_HI)
            solid_rect(d, 12, y + 6, 18, 2, AMBER_HI)
            solid_rect(d, 28, y + 1, 3, 2, AMBER_HI)
            solid_rect(d, 31, y + 2, 3, 2, AMBER_HI)
            solid_rect(d, 34, y + 3, 3, 2, AMBER_HI)
            solid_rect(d, 40, y, 10, 2, AMBER)
            solid_rect(d, 40, y + 6, 10, 2, AMBER)
            solid_rect(d, 50, y + 2, 2, 2, ORANGE)
            solid_rect(d, 52, y + 4, 2, 2, ORANGE_MID)
        solid_rect(d, 6, 56, 52, 4, INK)
        solid_rect(d, 7, 57, 50, 2, MID_MID)
    else:  # digital mask screen (cyan)
        solid_rect(d, 0, 0, 64, 64, MID_BODY)
        solid_rect(d, 0, 0, 2, 64, MID_DARK)
        solid_rect(d, 62, 0,2, 64, MID_DARK)
        for j in range(3):
            for i in range(5):
                if rng.random() < 0.4:
                    solid_rect(d, 6 + i * 11, 46 + j * 6, 6, 3, rng.choice([CYAN_DIM, PINK_DIM, (28, 28, 62, 255)]))
        solid_rect(d, 6, 6, 52, 38, INK)
        solid_rect(d, 8, 8, 48, 34, (6, 20, 34, 255))
        glow(im, 10, 10, 44, 30, CYAN, 0.14, 3)
        solid_rect(d, 8, 8, 48, 2, CYAN_MID)
        solid_rect(d, 8, 40, 48, 2, CYAN_MID)
        # mask
        solid_rect(d, 18, 14, 6, 3, CYAN_HI)
        solid_rect(d, 40, 14, 6, 3, CYAN_HI)
        solid_rect(d, 20, 17, 2, 3, CYAN)
        solid_rect(d, 42, 17, 2, 3, CYAN)
        solid_rect(d, 14, 14, 2, 10, CYAN_MID)
        solid_rect(d, 48, 14, 2, 10, CYAN_MID)
        solid_rect(d, 28, 24, 8, 2, CYAN)
        for k in range(4):
            solid_rect(d, 21 + k * 6, 29, 3, 7, CYAN_HI if k % 2 == 0 else CYAN)
        solid_rect(d, 24, 33, 16, 2, CYAN_MID)
        for sy in range(10, 41, 3):
            d.line([(8, sy), (55, sy)], fill=(4, 10, 22, 255), width=1)
        for bx in (10, 26, 42, 52):
            solid_rect(d, bx, 45, 2, 2, rng.choice([CYAN, PINK, AMBER_HI]))
    return im


def mid_base(idx):
    im, d = new_tile()
    rng = random.Random(1900 + idx * 37)
    mid_shell(d)
    # pavement strip at the bottom of every base tile
    solid_rect(d, 0, 58, 64, 6, (9, 9, 20, 255))
    solid_rect(d, 0, 58, 64, 1, MID_MID)
    if idx == 0:  # shuttered shop
        solid_rect(d, 6, 10, 36, 44, INK)
        solid_rect(d, 8, 12, 32, 40, (22, 24, 46, 255))
        for sy in range(14, 52, 4):
            solid_rect(d, 9, sy, 30, 1, (10, 11, 24, 255))
            solid_rect(d, 9, sy + 1, 30, 2, (28, 31, 58, 255))
        solid_rect(d, 46, 16, 12, 34, INK)
        solid_rect(d, 48, 18, 8, 30, (12, 18, 38, 255))
        solid_rect(d, 49, 20, 6, 12, WARM_DIM)
        solid_rect(d, 50, 21, 4, 4, WARM_WIN)
        glow(im, 48, 20, 9, 14, AMBER, 0.14, 2)
        solid_rect(d, 6, 8, 36, 3, (8, 8, 20, 255))
        solid_rect(d, 8, 8, 32, 1, PINK_DIM)
    elif idx == 1:  # parking garage
        solid_rect(d, 5, 8, 42, 50, INK)
        solid_rect(d, 7, 10, 38, 46, (6, 6, 14, 255))
        for i in range(4):
            solid_rect(d, 9 + i * 3, 12 + i * 2, 34 - i * 6, 2, (20, 22, 44, 255))
        solid_rect(d, 9, 40, 34, 2, (30, 32, 62, 255))
        solid_rect(d, 18, 44, 16, 8, (20, 20, 40, 255))
        solid_rect(d, 20, 46, 5, 3, (40, 60, 86, 255))
        solid_rect(d, 28, 46, 4, 3, PINK_DIM)
        for k in range(7):
            x = 8 + k * 5
            col = AMBER_HI if k % 2 == 0 else INK
            d.polygon([(x, 8), (x + 5, 8), (x + 2, 13), (x - 3, 13)], fill=col)
        solid_rect(d, 8, 15, 36, 2, INK)
        solid_rect(d, 50, 14, 8, 36, INK)
        solid_rect(d, 51, 15, 6, 34, (16, 18, 38, 255))
        solid_rect(d, 53, 20, 2, 10, STEEL_MID)
        glow(im, 6, 14, 6, 6, AMBER, 0.2, 2)
        solid_rect(d, 8, 16, 3, 2, AMBER_HI)
    elif idx == 2:  # glowing lobby
        solid_rect(d, 5, 6, 54, 52, INK)
        solid_rect(d, 7, 8, 50, 48, (12, 14, 32, 255))
        solid_rect(d, 9, 11, 26, 42, (22, 50, 82, 255))
        solid_rect(d, 11, 13, 10, 36, (44, 96, 128, 255))
        solid_rect(d, 23, 13, 10, 36, (32, 74, 108, 255))
        solid_rect(d, 13, 16, 6, 2, CYAN_HI)
        solid_rect(d, 25, 16, 6, 2, CYAN)
        solid_rect(d, 38, 11, 17, 42, (10, 10, 24, 255))
        solid_rect(d, 40, 14, 13, 34, VIOLET_DIM)
        solid_rect(d, 42, 17, 9, 2, VIOLET_HI)
        solid_rect(d, 42, 22, 3, 18, VIOLET_MID)
        solid_rect(d, 46, 28, 2, 4, VIOLET_HI)
        solid_rect(d, 4, 5, 56, 4, INK)
        solid_rect(d, 5, 6, 54, 2, STEEL_MID)
        solid_rect(d, 8, 9, 48, 2, INK)
        solid_rect(d, 12, 9, 40, 1, CYAN_MID)
        glow(im, 10, 12, 24, 40, CYAN, 0.12, 3)
        glow(im, 40, 14, 14, 34, VIOLET, 0.12, 2)
        bl(im, 8, 54, 48, 6, CYAN, 0.12)
    elif idx == 3:  # loading bay + crates
        solid_rect(d, 4, 10, 34, 48, INK)
        solid_rect(d, 6, 12, 30, 44, (18, 20, 42, 255))
        for sy in range(14, 52, 4):
            solid_rect(d, 7, sy, 28, 1, (8, 9, 20, 255))
            solid_rect(d, 7, sy + 1, 28, 2, (24, 27, 52, 255))
        solid_rect(d, 4, 10, 34, 4, STEEL_DK)
        solid_rect(d, 4, 10, 34, 1, STEEL_MID)
        glow(im, 16, 5, 8, 6, AMBER, 0.22, 2)
        solid_rect(d, 18, 6, 5, 3, AMBER_HI)
        for (bx, by, bw, bh, col) in [(40, 42, 10, 14, (58, 44, 34, 255)), (51, 46, 10, 10, (40, 44, 70, 255)), (42, 30, 9, 12, (48, 38, 62, 255))]:
            solid_rect(d, bx, by, bw, bh, INK)
            solid_rect(d, bx + 1, by + 1, bw - 2, bh - 2, col)
            solid_rect(d, bx + 1, by + 1, bw - 2, 1, CONCRETE_HI)
            solid_rect(d, bx + 1, by + bh // 2, bw - 2, 1, (18, 16, 30, 255))
        bl(im, 6, 54, 30, 4, WARM_WIN, 0.10)
    elif idx == 4:  # subway entrance
        solid_rect(d, 7, 8, 36, 50, INK)
        solid_rect(d, 9, 10, 32, 48, (6, 8, 18, 255))
        for k in range(7):
            solid_rect(d, 10, 16 + k * 6, 28 - k, 2, (26, 40, 62, 255))
            solid_rect(d, 10, 18 + k * 6, 28 - k, 1, (8, 12, 26, 255))
        d.line([(10, 22), (38, 52)], fill=STEEL_MID, width=2)
        d.line([(38, 22), (10, 52)], fill=STEEL_DK, width=1)
        solid_rect(d, 6, 6, 38, 4, INK)
        solid_rect(d, 8, 7, 34, 2, STEEL_MID)
        glow(im, 20, 9, 14, 6, TEAL, 0.2, 2)
        draw_text(d, 22, 10, "M", TEAL_HI, 1, 1, shadow=None)
        solid_rect(d, 48, 14, 10, 38, INK)
        solid_rect(d, 49, 15, 8, 36, (18, 24, 44, 255))
        for ty in (18, 28, 38):
            solid_rect(d, 49, ty, 8, 1, (10, 12, 26, 255))
        solid_rect(d, 52, 20, 2, 4, TEAL_MID)
        bl(im, 10, 52, 32, 6, TEAL, 0.10)
    elif idx == 5:  # dark arcade entrance with pink light
        solid_rect(d, 6, 8, 42, 50, INK)
        solid_rect(d, 8, 10, 38, 48, (10, 6, 20, 255))
        solid_rect(d, 12, 38, 8, 18, (26, 12, 42, 255))
        solid_rect(d, 14, 40, 4, 5, PINK)
        solid_rect(d, 24, 34, 8, 22, (22, 10, 38, 255))
        solid_rect(d, 26, 37, 4, 5, CYAN)
        solid_rect(d, 36, 40, 7, 16, (26, 12, 42, 255))
        solid_rect(d, 38, 42, 3, 4, AMBER_HI)
        glow(im, 10, 14, 34, 40, PINK, 0.10, 3)
        solid_rect(d, 6, 6, 42, 4, INK)
        solid_rect(d, 8, 7, 38, 1, PINK_MID)
        glow(im, 8, 6, 38, 4, PINK, 0.25, 3)
        solid_rect(d, 51, 20, 8, 34, INK)
        solid_rect(d, 52, 21, 6, 32, (14, 16, 36, 255))
        solid_rect(d, 54, 26, 2, 8, STEEL_MID)
    elif idx == 6:  # utility wall
        for py in (14, 26, 38, 50):
            solid_rect(d, 0, py, 64, 1, (10, 10, 24, 255))
        solid_rect(d, 8, 10, 16, 22, INK)
        solid_rect(d, 10, 12, 12, 18, (24, 28, 52, 255))
        solid_rect(d, 10, 12, 12, 2, STEEL_MID)
        solid_rect(d, 12, 17, 2, 2, CYAN)
        solid_rect(d, 16, 17, 2, 2, AMBER)
        solid_rect(d, 12, 21, 8, 1, STEEL_DK)
        solid_rect(d, 12, 24, 8, 1, STEEL_DK)
        solid_rect(d, 34, 12, 20, 18, INK)
        solid_rect(d, 36, 14, 16, 14, (14, 14, 30, 255))
        for sy in range(16, 28, 3):
            solid_rect(d, 37, sy, 14, 1, STEEL_DK)
            solid_rect(d, 37, sy + 1, 14, 1, STEEL_MID)
        solid_rect(d, 46, 34, 4, 24, INK)
        solid_rect(d, 47, 34, 2, 24, STEEL_MID)
        solid_rect(d, 47, 34, 1, 24, STEEL_HI)
        solid_rect(d, 28, 0, 4, 58, INK)
        solid_rect(d, 29, 0, 2, 58, STEEL)
        solid_rect(d, 29, 0, 1, 58, STEEL_HI)
        for by in (8, 28, 48):
            solid_rect(d, 27, by, 6, 2, STEEL_DK)
        glow(im, 10, 15, 4, 4, CYAN, 0.3, 1)
    else:  # small shopfronts behind the front row
        solid_rect(d, 5, 12, 26, 46, INK)
        solid_rect(d, 7, 14, 22, 42, (40, 24, 14, 255))
        solid_rect(d, 9, 16, 18, 3, AMBER_MID)
        solid_rect(d, 9, 28, 18, 2, (120, 76, 36, 255))
        solid_rect(d, 10, 20, 16, 6, WARM_DIM)
        for k in range(6):
            solid_rect(d, 12 + k * 3, 34, 2, 10, (28, 16, 12, 255))
        glow(im, 8, 16, 20, 30, AMBER, 0.12, 2)
        solid_rect(d, 35, 16, 24, 42, INK)
        solid_rect(d, 37, 18, 20, 38, (8, 24, 36, 255))
        solid_rect(d, 39, 22, 16, 14, CYAN_DIM)
        solid_rect(d, 40, 23, 6, 5, CYAN_MID)
        solid_rect(d, 48, 23, 6, 5, CYAN_MID)
        solid_rect(d, 37, 18, 20, 3, STEEL_MID)
        solid_rect(d, 53, 42, 2, 3, CYAN_HI)
        solid_rect(d, 39, 42, 14, 10, (12, 22, 38, 255))
        bl(im, 8, 54, 48, 5, CYAN, 0.08)
        bl(im, 6, 54, 22, 5, AMBER, 0.10)
    return im


# ---------------------------------------------------------------------------
# row 3 - storefront row (8 shops, each 128 px tall: base tile + top tile)
# ---------------------------------------------------------------------------
SHOPS = [
    dict(name="ARCADE", acc=PINK, hi=PINK_HI, mid=PINK_MID, dim=PINK_DIM, deep=(26, 10, 44, 255), wall=(17, 14, 36, 255)),
    dict(name="NET CAFE", acc=CYAN, hi=CYAN_HI, mid=CYAN_MID, dim=CYAN_DIM, deep=(8, 28, 44, 255), wall=(13, 17, 36, 255)),
    dict(name="RAMEN", acc=AMBER, hi=AMBER_HI, mid=AMBER_MID, dim=(140, 76, 32, 255), deep=(52, 26, 14, 255), wall=(20, 15, 32, 255)),
    dict(name="HOTEL", acc=VIOLET, hi=VIOLET_HI, mid=VIOLET_MID, dim=VIOLET_DIM, deep=(24, 16, 54, 255), wall=(16, 14, 38, 255)),
    dict(name="CLUB", acc=MAGENTA, hi=(255, 190, 240, 255), mid=MAG_MID, dim=MAG_DEEP, deep=(22, 10, 34, 255), wall=(18, 12, 34, 255)),
    dict(name="MARKET", acc=TEAL, hi=TEAL_HI, mid=TEAL_MID, dim=TEAL_DIM, deep=(12, 38, 34, 255), wall=(12, 18, 34, 255)),
    dict(name="GARAGE", acc=ORANGE, hi=AMBER_HI, mid=ORANGE_MID, dim=ORANGE_DIM, deep=(12, 11, 22, 255), wall=(17, 15, 32, 255)),
    dict(name="LAUNDRY", acc=LAUNDRY, hi=LAUNDRY_HI, mid=LAUNDRY_MID, dim=LAUNDRY_DIM, deep=(12, 32, 52, 255), wall=(13, 16, 36, 255)),
]


def shop_top(i):
    im, d = new_tile()
    th = SHOPS[i]
    acc, hi, mid, dim, deep, wall = th["acc"], th["hi"], th["mid"], th["dim"], th["deep"], th["wall"]
    rng = random.Random(2300 + i * 41)
    roof_y = 8
    # body
    solid_rect(d, 2, roof_y, 60, 64 - roof_y, wall)
    solid_rect(d, 2, roof_y, 60, 2, INK)
    solid_rect(d, 2, roof_y, 3, 64 - roof_y, INK)
    solid_rect(d, 59, roof_y, 3, 64 - roof_y, INK)
    # parapet
    solid_rect(d, 5, roof_y, 54, 6, CONCRETE)
    solid_rect(d, 5, roof_y, 54, 2, CONCRETE_HI)
    solid_rect(d, 5, roof_y + 6, 54, 2, INK)
    # rooftop bits (transparent above roof_y)
    if i % 3 == 0:
        solid_rect(d, 10, 1, 2, 7, STEEL_MID)
        solid_rect(d, 7, 3, 8, 2, STEEL_DK)
        glow(im, 9, 0, 4, 4, PINK, 0.3, 2)
        solid_rect(d, 10, 0, 2, 2, PINK)
    elif i % 3 == 1:
        solid_rect(d, 42, 2, 14, 6, INK)
        solid_rect(d, 43, 3, 12, 5, STEEL)
        solid_rect(d, 43, 3, 12, 2, STEEL_MID)
        solid_rect(d, 46, 5, 2, 2, STEEL_DK)
        solid_rect(d, 51, 5, 2, 2, STEEL_DK)
    else:
        solid_rect(d, 8, 2, 12, 6, INK)
        solid_rect(d, 9, 3, 10, 5, STEEL)
        solid_rect(d, 9, 3, 10, 2, STEEL_MID)
        solid_rect(d, 13, 0, 3, 3, STEEL_DK)
    # wall seams
    for sx in (20, 44):
        solid_rect(d, sx, roof_y + 10, 1, 44, (10, 9, 24, 255))
    # transom windows (second floor)
    solid_rect(d, 7, 47, 50, 14, INK)
    solid_rect(d, 9, 49, 46, 10, deep)
    solid_rect(d, 9, 49, 46, 2, dim)
    for gx in range(9, 55, 8):
        solid_rect(d, gx + 6, 49, 2, 10, INK)
        if rng.random() < 0.55:
            solid_rect(d, gx + 1, 53, 4, 4, dim)
    # sign board
    bx, by, bw, bh = 4, 17, 56, 21
    solid_rect(d, bx - 2, by - 2, bw + 4, bh + 4, INK)
    solid_rect(d, bx, by, bw, bh, (8, 8, 20, 255))
    glow(im, bx + 2, by + 2, bw - 4, bh - 4, acc, 0.20, 3)
    solid_rect(d, bx, by, bw, 2, mid)
    solid_rect(d, bx, by + bh - 2, bw, 2, dim)
    solid_rect(d, bx, by, 2, bh, mid)
    solid_rect(d, bx + bw - 2, by, 2, bh, mid)
    for cxp in (bx + 1, bx + bw - 3):
        for cyp in (by + 1, by + bh - 3):
            solid_rect(d, cxp, cyp, 2, 2, hi)
    text = th["name"]
    spacing = 0 if len(text) >= 7 else 1
    tw = text_width(text, 2, spacing)
    tx = (64 - tw) // 2
    ty = by + (bh - 10) // 2
    draw_text(d, tx, ty, text, hi, 2, spacing, shadow=INK)
    return im


def paint_shop_interior(im, d, i, ox=8, oy=22):
    """Interior of the 33 x 31 shop window starting at (ox, oy)."""
    x0, y0, x1, y1 = ox, oy, ox + 33, oy + 31
    if i == 0:  # ARCADE
        solid_rect(d, x0, y0, 33, 31, (24, 10, 42, 255))
        for k, (c, ch) in enumerate([(PINK, PINK_HI), (CYAN, CYAN_HI), (AMBER, AMBER_HI)]):
            cx, cy = x0 + 2 + k * 10, y0 + 11
            solid_rect(d, cx, cy, 8, 19, (10, 8, 22, 255))
            solid_rect(d, cx + 1, cy + 1, 6, 15, (34, 22, 58, 255))
            solid_rect(d, cx + 2, cy + 2, 4, 4, c)
            solid_rect(d, cx + 2, cy + 2, 4, 1, ch)
            solid_rect(d, cx + 2, cy + 8, 4, 2, (14, 10, 28, 255))
            solid_rect(d, cx + 2, cy + 8, 1, 1, ch)
        bl(im, x0, y0 + 26, 33, 5, PINK, 0.16)
    elif i == 1:  # NET CAFE
        solid_rect(d, x0, y0, 33, 31, (8, 28, 42, 255))
        for r in range(2):
            for c in range(4):
                mx, my = x0 + 2 + c * 8, y0 + 4 + r * 10
                solid_rect(d, mx, my, 6, 5, (4, 8, 18, 255))
                if (r + c) % 3 != 1:
                    solid_rect(d, mx + 1, my + 1, 4, 2, CYAN)
                    solid_rect(d, mx + 1, my + 1, 4, 1, CYAN_HI)
                else:
                    solid_rect(d, mx + 1, my + 1, 4, 2, TEAL_MID)
        solid_rect(d, x0, y0 + 22, 33, 3, (12, 22, 38, 255))
        solid_rect(d, x0, y0 + 22, 33, 1, CYAN_MID)
        solid_rect(d, x0 + 12, y0 + 24, 6, 5, (6, 10, 20, 255))
        solid_rect(d, x0 + 13, y0 + 20, 4, 5, (6, 10, 20, 255))
        bl(im, x0, y0 + 26, 33, 5, CYAN, 0.14)
    elif i == 2:  # RAMEN
        solid_rect(d, x0, y0, 33, 31, (52, 26, 14, 255))
        for k in range(4):
            solid_rect(d, x0 + 1 + k * 8, y0, 6, 8, (150, 62, 26, 255))
            solid_rect(d, x0 + 1 + k * 8, y0, 6, 1, AMBER)
        for lx in (x0 + 5, x0 + 25):
            glow(im, lx - 1, y0 + 8, 7, 8, AMBER, 0.24, 2)
            solid_rect(d, lx, y0 + 9, 4, 5, AMBER)
            solid_rect(d, lx, y0 + 9, 4, 1, AMBER_HI)
            solid_rect(d, lx + 1, y0 + 8, 2, 1, INK)
        solid_rect(d, x0, y0 + 20, 33, 3, (116, 66, 32, 255))
        solid_rect(d, x0, y0 + 20, 33, 1, AMBER)
        for sx in (x0 + 5, x0 + 15, x0 + 25):
            solid_rect(d, sx, y0 + 25, 4, 2, INK)
            solid_rect(d, sx + 1, y0 + 27, 2, 3, (40, 26, 18, 255))
        for sxp in (x0 + 8, x0 + 18, x0 + 28):
            solid_rect(d, sxp, y0 + 14, 1, 3, (230, 210, 190, 255))
            solid_rect(d, sxp + 1, y0 + 16, 1, 2, (200, 170, 140, 255))
        bl(im, x0, y0 + 26, 33, 5, ORANGE, 0.16)
    elif i == 3:  # HOTEL
        solid_rect(d, x0, y0, 33, 31, (26, 18, 58, 255))
        solid_rect(d, x0 + 8, y0, 2, 31, (10, 8, 24, 255))
        solid_rect(d, x0 + 22, y0, 2, 31, (10, 8, 24, 255))
        solid_rect(d, x0 + 2, y0 + 2, 5, 22, VIOLET_MID)
        solid_rect(d, x0 + 2, y0 + 2, 5, 2, VIOLET_HI)
        solid_rect(d, x0 + 12, y0 + 2, 9, 22, (70, 56, 140, 255))
        solid_rect(d, x0 + 12, y0 + 2, 9, 2, VIOLET)
        solid_rect(d, x0 + 25, y0 + 2, 6, 22, VIOLET_MID)
        solid_rect(d, x0 + 25, y0 + 2, 6, 2, VIOLET_HI)
        solid_rect(d, x0 + 16, y0 + 4, 1, 4, AMBER_HI)
        for k in range(3):
            solid_rect(d, x0 + 14 + k * 2, y0 + 8, 1, 2, AMBER)
        solid_rect(d, x0, y0 + 27, 33, 4, PINK_DIM)
        solid_rect(d, x0, y0 + 27, 33, 1, PINK_MID)
        bl(im, x0, y0 + 24, 33, 7, VIOLET, 0.15)
    elif i == 4:  # CLUB
        solid_rect(d, x0, y0, 33, 31, (22, 10, 34, 255))
        d.ellipse((x0 + 12, y0 + 1, x0 + 28, y0 + 17), fill=(8, 6, 18, 255))
        glow(im, x0 + 14, y0 + 3, 13, 13, MAGENTA, 0.22, 2)
        d.ellipse((x0 + 14, y0 + 3, x0 + 26, y0 + 15), outline=PINK, width=2)
        d.ellipse((x0 + 18, y0 + 7, x0 + 23, y0 + 12), fill=CYAN_MID)
        solid_rect(d, x0 + 20, y0 + 8, 2, 2, CYAN_HI)
        for sx in (x0 + 2, x0 + 25):
            solid_rect(d, sx, y0 + 14, 8, 17, INK)
            solid_rect(d, sx + 1, y0 + 15, 6, 15, (26, 20, 44, 255))
            d.ellipse((sx + 2, y0 + 17, sx + 5, y0 + 20), fill=CYAN_MID)
            d.ellipse((sx + 2, y0 + 23, sx + 5, y0 + 26), fill=PINK_MID)
        for k, c in enumerate([CYAN, PINK, VIOLET, AMBER_HI]):
            solid_rect(d, x0 + 11 + k * 3, y0 + 28, 2, 2, c)
    elif i == 5:  # MARKET
        solid_rect(d, x0, y0, 33, 31, (14, 42, 38, 255))
        crates = [ORANGE, PINK, AMBER_HI, TEAL, WHITE, (255, 96, 96, 255)]
        for r in range(3):
            sy = y0 + 6 + r * 8
            solid_rect(d, x0 + 2, sy + 4, 29, 2, (8, 22, 22, 255))
            solid_rect(d, x0 + 2, sy + 4, 29, 1, TEAL_MID)
            for c in range(7):
                cxp = x0 + 3 + c * 4
                col = crates[(c + r * 2) % len(crates)]
                solid_rect(d, cxp, sy + 1, 3, 3, col)
                solid_rect(d, cxp, sy + 1, 3, 1, WHITE if col != WHITE else TEAL_HI)
        solid_rect(d, x0, y0, 33, 3, (10, 30, 28, 255))
        bl(im, x0, y0 + 26, 33, 5, TEAL, 0.12)
    elif i == 6:  # GARAGE
        solid_rect(d, x0, y0, 33, 31, (10, 10, 18, 255))
        for sy in range(y0, y0 + 11, 3):
            solid_rect(d, x0, sy, 33, 1, STEEL_MID)
            solid_rect(d, x0, sy + 1, 33, 2, (16, 16, 30, 255))
        solid_rect(d, x0, y0 + 11, 33, 1, INK)
        glow(im, x0 + 11, y0 + 10, 12, 9, AMBER, 0.2, 2)
        solid_rect(d, x0 + 16, y0 + 11, 3, 2, AMBER_HI)
        solid_rect(d, x0 + 4, y0 + 21, 25, 7, (94, 26, 44, 255))
        solid_rect(d, x0 + 8, y0 + 17, 16, 5, (94, 26, 44, 255))
        solid_rect(d, x0 + 10, y0 + 18, 5, 3, (40, 70, 100, 255))
        solid_rect(d, x0 + 17, y0 + 18, 5, 3, (40, 70, 100, 255))
        solid_rect(d, x0 + 4, y0 + 21, 25, 1, PINK)
        d.ellipse((x0 + 7, y0 + 25, x0 + 13, y0 + 31), fill=(6, 6, 12, 255))
        d.ellipse((x0 + 9, y0 + 27, x0 + 11, y0 + 29), fill=STEEL_MID)
        d.ellipse((x0 + 21, y0 + 25, x0 + 27, y0 + 31), fill=(6, 6, 12, 255))
        d.ellipse((x0 + 23, y0 + 27, x0 + 25, y0 + 29), fill=STEEL_MID)
        solid_rect(d, x0, y0 + 30, 33, 1, ORANGE_DIM)
    else:  # LAUNDRY
        solid_rect(d, x0, y0, 33, 31, (14, 32, 52, 255))
        for k in range(3):
            mx, my = x0 + 2 + k * 10, y0 + 12
            solid_rect(d, mx, my, 8, 16, INK)
            solid_rect(d, mx + 1, my + 1, 6, 14, (150, 172, 196, 255))
            solid_rect(d, mx + 1, my + 1, 6, 2, (208, 226, 242, 255))
            d.ellipse((mx + 2, my + 6, mx + 5, my + 11), fill=LAUNDRY_MID)
            d.ellipse((mx + 3, my + 7, mx + 4, my + 10), fill=LAUNDRY_HI)
            solid_rect(d, mx + 2, my + 3, 4, 1, STEEL_MID)
        for (bx, by) in [(6, 4), (10, 2), (16, 5), (22, 3), (27, 5)]:
            solid_rect(d, x0 + bx, y0 + by, 2, 2, (190, 225, 245, 255))
        solid_rect(d, x0, y0 + 28, 33, 2, (8, 16, 28, 255))
        bl(im, x0, y0 + 26, 33, 5, LAUNDRY, 0.12)


def shop_base(i):
    im, d = new_tile()
    th = SHOPS[i]
    acc, hi, mid, dim, deep, wall = th["acc"], th["hi"], th["mid"], th["dim"], th["deep"], th["wall"]
    # wall
    solid_rect(d, 0, 0, 64, 64, wall)
    solid_rect(d, 0, 0, 3, 64, INK)
    solid_rect(d, 61, 0, 3, 64, INK)
    solid_rect(d, 3, 0, 2, 64, (24, 24, 52, 255))
    solid_rect(d, 59, 0, 2, 64, (24, 24, 52, 255))
    # top seam + awning (y 2..15)
    solid_rect(d, 0, 0, 64, 2, INK)
    for k, sx in enumerate(range(2, 62, 7)):
        col = dim if k % 2 == 0 else (14, 14, 30, 255)
        solid_rect(d, sx, 2, 7, 10, col)
        solid_rect(d, sx, 2, 7, 1, mid)
        solid_rect(d, sx, 12, 7, 2, INK)
        solid_rect(d, sx + 1, 13, 5, 1, dim)
    solid_rect(d, 2, 14, 60, 2, INK)
    solid_rect(d, 3, 16, 58, 2, (8, 8, 18, 255))
    # window frame
    solid_rect(d, 4, 18, 40, 41, INK)
    solid_rect(d, 6, 20, 36, 37, (8, 8, 20, 255))
    solid_rect(d, 8, 22, 33, 31, deep)
    paint_shop_interior(im, d, i, 8, 22)
    # glass reflection streak + top light
    for k in range(7):
        bl(im, 34 - k, 22 + k * 2, 2, 9, WHITE, 0.07)
    solid_rect(d, 8, 22, 33, 1, dim)
    # door
    solid_rect(d, 44, 19, 17, 42, INK)
    solid_rect(d, 46, 21, 13, 38, deep)
    solid_rect(d, 48, 23, 9, 22, mid)
    solid_rect(d, 48, 23, 9, 2, hi)
    solid_rect(d, 48, 23, 2, 22, hi)
    solid_rect(d, 48, 47, 9, 3, (10, 8, 20, 255))
    solid_rect(d, 56, 42, 2, 3, hi)
    glow(im, 48, 24, 9, 20, acc, 0.14, 2)
    solid_rect(d, 43, 56, 19, 4, CONCRETE_DK)
    solid_rect(d, 43, 56, 19, 1, CONCRETE_HI)
    # pavement strip + neon spill
    solid_rect(d, 0, 59, 64, 5, (8, 8, 16, 255))
    solid_rect(d, 0, 59, 64, 1, (18, 18, 36, 255))
    bl(im, 6, 55, 38, 6, acc, 0.20)
    bl(im, 45, 54, 16, 7, acc, 0.16)
    for k in range(3):
        solid_rect(d, 10 + k * 11, 61, 7, 1, acc)
    return im


# ---------------------------------------------------------------------------
# row 4 - road + highway kit
# ---------------------------------------------------------------------------
def road_grain(d, rng, n=64):
    for _ in range(n):
        x = rng.randrange(0, 64)
        y = rng.randrange(0, 64)
        r = rng.random()
        if r < 0.5:
            col = ROAD_HI if rng.random() < 0.3 else ROAD_GRAIN
        else:
            col = ROAD_DK
        d.point((x, y), fill=col)
        if rng.random() < 0.25:
            d.point(((x + 1) % 64, y), fill=col)


def road_plain(seed):
    im, d = new_tile()
    solid_rect(d, 0, 0, 64, 64, ROAD)
    solid_rect(d, 0, 0, 64, 16, (17, 17, 28, 255))
    solid_rect(d, 0, 48, 64, 16, (15, 15, 25, 255))
    road_grain(d, random.Random(seed), 72)
    return im, d


def road_a():
    im, d = road_plain(4101)
    bl(im, 8, 19, 46, 2, (120, 140, 190), 0.05)
    bl(im, 20, 49, 34, 2, (120, 140, 190), 0.04)
    return im


def road_b():
    im, d = road_plain(4102)
    solid_rect(d, 34, 12, 22, 18, (14, 14, 24, 255))
    solid_rect(d, 34, 12, 22, 1, (10, 10, 18, 255))
    solid_rect(d, 34, 29, 22, 1, (21, 22, 36, 255))
    pts = [(10, 6), (15, 14), (12, 22), (22, 32), (18, 42), (28, 52), (26, 60)]
    d.line(pts, fill=(8, 8, 14, 255), width=1)
    d.line([(x + 1, y) for (x, y) in pts], fill=(24, 25, 42, 255), width=1)
    for gx in range(30, 58, 2):
        solid_rect(d, gx, 30, 2, 1, (20, 20, 34, 255))
    return im


def wet_reflection(im, color, seed):
    rng = random.Random(seed)
    for (x, y, w, h, a) in [(22, 2, 14, 60, 0.04), (24, 2, 9, 60, 0.05), (26, 2, 5, 60, 0.06)]:
        bl(im, x, y, w, h, color, a)
    for (x, y, h, a) in [(27, 8, 13, 0.17), (28, 24, 15, 0.13), (26, 46, 11, 0.16)]:
        bl(im, x, y, 2, h, color, a)
        bl(im, x + 2, y + 2, 2, h - 4, color, a * 0.55)
    for _ in range(5):
        y = rng.randrange(6, 58)
        w = rng.randrange(8, 20)
        x = rng.randrange(16, 34)
        bl(im, x, y, w, 1, color, 0.09)


def road_c():
    im, d = road_plain(4103)
    wet_reflection(im, PINK, 11)
    return im


def road_d():
    im, d = road_plain(4104)
    wet_reflection(im, CYAN, 12)
    return im


def road_top():
    im, d = new_tile()
    solid_rect(d, 0, 0, 64, 64, ROAD)
    # kerb / curb
    solid_rect(d, 0, 0, 64, 2, INK)
    solid_rect(d, 0, 2, 64, 2, CONCRETE_RIM)
    solid_rect(d, 0, 4, 64, 2, CONCRETE_HI)
    solid_rect(d, 0, 6, 64, 7, CONCRETE)
    for bx in range(6, 64, 16):
        solid_rect(d, bx, 8, 2, 2, CONCRETE_DK)
        solid_rect(d, bx, 8, 1, 1, CONCRETE_RIM)
    solid_rect(d, 0, 13, 64, 2, (12, 13, 24, 255))
    # orange reflector line
    solid_rect(d, 0, 15, 64, 3, ORANGE_MID)
    bl(im, 0, 11, 64, 12, ORANGE, 0.22)
    solid_rect(d, 0, 16, 64, 1, ORANGE_HI)
    # light spill onto the tarmac
    for i, col in enumerate([(28, 24, 36, 255), (23, 21, 33, 255), (20, 19, 31, 255), (17, 17, 28, 255)]):
        solid_rect(d, 0, 20 + i, 64, 1, col)
    solid_rect(d, 0, 24, 64, 40, ROAD)
    road_grain(d, random.Random(4242), 46)
    bl(im, 10, 27, 18, 2, PINK, 0.10)
    bl(im, 38, 33, 14, 2, CYAN, 0.09)
    bl(im, 24, 44, 22, 2, (130, 150, 190), 0.04)
    return im


def road_kerb():
    im, d = new_tile()
    solid_rect(d, 0, 0, 64, 34, (9, 9, 16, 255))
    solid_rect(d, 0, 0, 64, 3, INK)
    solid_rect(d, 0, 3, 64, 2, STEEL_HI)
    solid_rect(d, 0, 5, 64, 9, STEEL)
    solid_rect(d, 0, 5, 64, 2, STEEL_MID)
    for bx in range(6, 64, 16):
        solid_rect(d, bx, 8, 2, 2, STEEL_RIM)
        solid_rect(d, bx, 11, 2, 1, STEEL_DK)
    solid_rect(d, 0, 14, 64, 3, INK)
    solid_rect(d, 0, 17, 64, 3, ORANGE_MID)
    bl(im, 0, 13, 64, 12, ORANGE, 0.22)
    solid_rect(d, 0, 18, 64, 1, ORANGE_HI)
    solid_rect(d, 0, 22, 64, 11, (10, 10, 20, 255))
    solid_rect(d, 0, 33, 64, 1, INK)
    return im


def jersey(style):
    im, d = new_tile()
    y0 = 31
    solid_rect(d, 3, y0, 58, 33, INK)
    solid_rect(d, 4, y0 + 2, 56, 29, CONCRETE)
    solid_rect(d, 4, y0 + 2, 56, 3, CONCRETE_HI)
    solid_rect(d, 4, y0 + 5, 56, 2, CONCRETE_DK)
    solid_rect(d, 4, y0 + 2, 4, 29, CONCRETE_HI)
    solid_rect(d, 56, y0 + 2, 4, 29, CONCRETE_DK)
    for bx in (8, 26, 42, 58):
        solid_rect(d, bx, y0 + 9, 2, 2, CONCRETE_DK)
        solid_rect(d, bx, y0 + 9, 1, 1, CONCRETE_RIM)
    if style == 0:
        solid_rect(d, 6, y0 + 15, 52, 3, ORANGE_MID)
        bl(im, 4, y0 + 11, 56, 11, ORANGE, 0.16)
        solid_rect(d, 6, y0 + 16, 52, 1, ORANGE_HI)
        for rx in (14, 32, 50):
            solid_rect(d, rx, y0 + 15, 3, 3, ORANGE_HI)
    else:
        solid_rect(d, 8, y0 + 11, 48, 15, INK)
        solid_rect(d, 10, y0 + 13, 44, 11, (16, 17, 32, 255))
        for k in range(9):
            x = 12 + k * 5
            col = AMBER_HI if k % 2 == 0 else INK
            d.polygon([(x, y0 + 13), (x + 5, y0 + 13), (x + 2, y0 + 24), (x - 3, y0 + 24)], fill=col)
        solid_rect(d, 9, y0 + 12, 46, 1, AMBER)
        glow(im, 10, y0 + 13, 44, 11, AMBER, 0.10, 2)
    return im


def lamp_pole():
    im, d = new_tile()
    solid_rect(d, 28, 0, 9, 64, INK)
    solid_rect(d, 29, 0, 7, 64, STEEL)
    solid_rect(d, 30, 0, 2, 64, STEEL_MID)
    solid_rect(d, 32, 0, 1, 64, STEEL_HI)
    solid_rect(d, 34, 0, 2, 64, STEEL_DK)
    for by in (6, 38):
        solid_rect(d, 28, by, 9, 2, STEEL_DK)
        solid_rect(d, 29, by, 7, 1, STEEL_MID)
    solid_rect(d, 31, 48, 3, 2, STEEL_RIM)
    return im


def lamp_head():
    im, d = new_tile()
    # pole stub
    solid_rect(d, 28, 14, 9, 50, INK)
    solid_rect(d, 29, 14, 7, 50, STEEL)
    solid_rect(d, 30, 14, 2, 50, STEEL_MID)
    solid_rect(d, 32, 14, 1, 50, STEEL_HI)
    solid_rect(d, 34, 14, 2, 50, STEEL_DK)
    for by in (38, 52):
        solid_rect(d, 28, by, 9, 2, STEEL_DK)
        solid_rect(d, 29, by, 7, 1, STEEL_MID)
    # arm
    solid_rect(d, 34, 9, 28, 9, INK)
    solid_rect(d, 36, 11, 20, 5, STEEL)
    solid_rect(d, 36, 11, 20, 2, STEEL_MID)
    d.line([(36, 24), (48, 18)], fill=INK, width=2)
    # housing
    solid_rect(d, 50, 8, 14, 18, INK)
    solid_rect(d, 52, 10, 10, 6, STEEL_MID)
    solid_rect(d, 52, 10, 10, 2, STEEL_HI)
    # lens + glow
    solid_rect(d, 53, 16, 8, 5, AMBER_HI)
    bl(im, 46, 15, 18, 20, AMBER, 0.20)
    glow(im, 52, 15, 10, 7, AMBER, 0.24, 4)
    solid_rect(d, 53, 16, 8, 3, (255, 230, 160, 255))
    solid_rect(d, 55, 17, 4, 2, WHITE)
    for k in range(36):
        w = 6 + k
        bl(im, 57 - w // 2, 24 + k, w, 1, AMBER_HI, max(0.012, 0.085 - k * 0.0021))
    return im


def sign_speed():
    im, d = new_tile()
    solid_rect(d, 29, 36, 7, 28, INK)
    solid_rect(d, 30, 38, 5, 26, STEEL)
    solid_rect(d, 31, 38, 2, 26, STEEL_MID)
    round_rect(d, 6, 6, 52, 42, INK, 5)
    round_rect(d, 8, 8, 48, 38, WHITE, 4)
    round_rect(d, 10, 10, 44, 34, PINK, 4)
    round_rect(d, 14, 14, 36, 26, WHITE, 3)
    draw_text(d, 25, 17, "88", INK, 2, 1)
    draw_text(d, 21, 31, "SPEED", (86, 92, 112, 255), 1, 1)
    bl(im, 8, 8, 48, 4, WHITE, 0.25)
    solid_rect(d, 11, 44, 4, 2, CONCRETE_DK)
    return im


def sign_chevron():
    im, d = new_tile()
    for px in (13, 47):
        solid_rect(d, px, 40, 5, 24, INK)
        solid_rect(d, px + 1, 42, 3, 22, STEEL)
        solid_rect(d, px + 1, 42, 1, 22, STEEL_MID)
    round_rect(d, 3, 25, 58, 27, INK, 4)
    round_rect(d, 5, 27, 54, 23, AMBER_HI, 3)
    solid_rect(d, 6, 43, 52, 5, (196, 120, 34, 255))
    for k in range(4):
        cx = 10 + k * 12
        d.line([(cx, 30), (cx + 6, 37), (cx, 44)], fill=INK, width=3, joint="curve")
    bl(im, 5, 27, 54, 4, WHITE, 0.22)
    glow(im, 7, 29, 50, 19, AMBER, 0.10, 2)
    return im


def gantry_post():
    im, d = new_tile()
    solid_rect(d, 14, 0, 36, 64, INK)
    solid_rect(d, 16, 0, 32, 64, STEEL)
    solid_rect(d, 16, 0, 4, 64, STEEL_MID)
    solid_rect(d, 18, 0, 1, 64, STEEL_HI)
    solid_rect(d, 44, 0, 4, 64, STEEL_DK)
    # lattice braces, periodic per cell so stacked posts connect
    d.line([(20, 2), (44, 60)], fill=STEEL_DK, width=2)
    d.line([(44, 2), (20, 60)], fill=STEEL_DK, width=2)
    d.line([(21, 2), (45, 60)], fill=(30, 33, 60, 255), width=1)
    d.line([(45, 2), (21, 60)], fill=(30, 33, 60, 255), width=1)
    # collar band
    solid_rect(d, 14, 0, 36, 4, INK)
    solid_rect(d, 16, 1, 32, 2, STEEL_MID)
    solid_rect(d, 16, 1, 32, 1, STEEL_HI)
    for (rx, ry) in [(24, 14), (38, 14), (24, 34), (38, 34)]:
        solid_rect(d, rx, ry, 2, 2, STEEL_RIM)
        solid_rect(d, rx + 2, ry + 2, 1, 1, INK)
    # hazard band
    solid_rect(d, 18, 49, 28, 12, INK)
    for yy in range(50, 60):
        for xx in range(19, 45):
            d.point((xx, yy), fill=AMBER_HI if ((xx + yy) // 3) % 2 == 0 else STEEL_DK)
    solid_rect(d, 18, 49, 28, 1, INK)
    solid_rect(d, 18, 60, 28, 1, INK)
    return im


def gantry_beam():
    im, d = new_tile()
    solid_rect(d, 0, 0, 64, 26, INK)
    solid_rect(d, 0, 2, 64, 3, STEEL_RIM)
    solid_rect(d, 0, 5, 64, 2, STEEL_HI)
    solid_rect(d, 0, 7, 64, 14, (20, 22, 42, 255))
    # zigzag truss
    for k in range(4):
        x = k * 16
        d.polygon([(x, 21), (x + 8, 8), (x + 16, 21)], fill=STEEL_DK)
        d.line([(x, 21), (x + 8, 8)], fill=STEEL_MID, width=1)
        solid_rect(d, x + 7, 8, 2, 13, STEEL_MID)
    solid_rect(d, 0, 21, 64, 3, STEEL_HI)
    solid_rect(d, 0, 24, 64, 2, INK)
    # indicator lights on the top chord
    for x in (6, 22, 38, 54):
        bl(im, x - 3, 0, 8, 7, CYAN, 0.22)
    for x in (6, 22, 38, 54):
        solid_rect(d, x, 2, 2, 2, CYAN_HI)
    return im


def gantry_sign_pair():
    """Build the 128 x 64 overhead sign strip, then return its two halves."""
    im = Image.new("RGBA", (128, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # clamps
    for bx in (14, 106):
        solid_rect(d, bx, 0, 8, 9, INK)
        solid_rect(d, bx + 1, 0, 6, 8, STEEL_MID)
        solid_rect(d, bx + 2, 1, 2, 6, STEEL_HI)
    glow(im, 4, 10, 120, 34, TEAL, 0.12, 3)
    solid_rect(d, 2, 8, 124, 39, INK)
    solid_rect(d, 4, 10, 120, 35, (13, 74, 62, 255))
    solid_rect(d, 4, 10, 120, 3, (22, 106, 88, 255))
    solid_rect(d, 4, 42, 120, 3, (7, 46, 40, 255))
    d.rectangle((7, 13, 120, 41), outline=(224, 244, 238, 255))
    draw_text(d, 16, 21, "NEON", WHITE, 2, 1, shadow=(5, 34, 30, 255))
    draw_text(d, 72, 21, "HWY", WHITE, 2, 1, shadow=(5, 34, 30, 255))
    solid_rect(d, 96, 24, 10, 3, AMBER_HI)
    d.polygon([(104, 19), (115, 26), (104, 33)], fill=AMBER_HI)
    left = im.crop((0, 0, 64, 64))
    right = im.crop((64, 0, 128, 64))
    return left, right


def sign_exit():
    im, d = new_tile()
    solid_rect(d, 27, 0, 10, 10, INK)
    solid_rect(d, 28, 0, 8, 9, STEEL_MID)
    solid_rect(d, 30, 1, 2, 7, STEEL_HI)
    glow(im, 8, 10, 48, 34, CYAN, 0.12, 2)
    solid_rect(d, 6, 8, 52, 37, INK)
    solid_rect(d, 8, 10, 48, 33, (12, 42, 58, 255))
    solid_rect(d, 8, 10, 48, 3, (22, 66, 86, 255))
    solid_rect(d, 8, 40, 48, 3, (7, 26, 38, 255))
    d.rectangle((10, 12, 53, 41), outline=(64, 206, 226, 255))
    draw_text(d, 19, 14, "EXIT", WHITE, 2, 1, shadow=(5, 20, 28, 255))
    draw_text(d, 20, 28, "3", AMBER_HI, 2, 1)
    solid_rect(d, 31, 31, 11, 3, AMBER_HI)
    d.polygon([(41, 27), (50, 32), (41, 38)], fill=AMBER_HI)
    return im


# ---------------------------------------------------------------------------
# row 5 - elevated rail, sky and roof overlays
# ---------------------------------------------------------------------------
def rail_beam():
    im, d = new_tile()
    solid_rect(d, 0, 0, 64, 28, INK)
    solid_rect(d, 0, 2, 64, 2, STEEL_RIM)
    solid_rect(d, 0, 4, 64, 2, STEEL_HI)
    for tx in range(2, 64, 8):
        solid_rect(d, tx, 3, 3, 4, STEEL_DK)
    solid_rect(d, 0, 6, 64, 3, STEEL)
    solid_rect(d, 0, 9, 64, 12, (22, 24, 46, 255))
    # zigzag bracing
    pts = [(0, 20), (16, 10), (32, 20), (48, 10), (64, 20)]
    d.line(pts, fill=STEEL_DK, width=2)
    d.line([(x, y + 1) for (x, y) in pts], fill=STEEL_MID, width=1)
    for x in range(0, 64, 16):
        solid_rect(d, x + 7, 9, 2, 12, STEEL_MID)
        solid_rect(d, x + 7, 9, 1, 12, STEEL_HI)
    solid_rect(d, 0, 21, 64, 3, STEEL_MID)
    solid_rect(d, 0, 21, 64, 1, STEEL_HI)
    solid_rect(d, 0, 24, 64, 4, INK)
    for x in (4, 36):
        bl(im, x - 3, 10, 12, 8, CYAN, 0.2)
        solid_rect(d, x, 13, 5, 2, CYAN_HI)
    return im


def rail_pillar():
    im, d = new_tile()
    solid_rect(d, 20, 0, 24, 64, INK)
    solid_rect(d, 22, 0, 20, 64, STEEL)
    solid_rect(d, 24, 0, 3, 64, STEEL_MID)
    solid_rect(d, 25, 0, 1, 64, STEEL_HI)
    solid_rect(d, 38, 0, 4, 64, STEEL_DK)
    # collar band at the top of every segment
    solid_rect(d, 17, 0, 30, 6, INK)
    solid_rect(d, 19, 1, 26, 4, STEEL_MID)
    solid_rect(d, 19, 1, 26, 1, STEEL_HI)
    for by in (12, 28, 44):
        solid_rect(d, 27, by, 3, 3, STEEL_DK)
        solid_rect(d, 27, by, 2, 2, STEEL_HI)
    solid_rect(d, 22, 51, 20, 9, INK)
    for yy in range(52, 59):
        for xx in range(23, 41):
            d.point((xx, yy), fill=AMBER_HI if ((xx + yy) // 3) % 2 == 0 else STEEL_DK)
    return im


def train_car(kind):
    im, d = new_tile()
    rng = random.Random(3300 + {"mid0": 1, "mid1": 2, "head": 3, "tail": 4}[kind])
    stripe = PINK if kind in ("mid0", "tail") else CYAN
    stripe_hi = PINK_HI if kind in ("mid0", "tail") else CYAN_HI
    # roof equipment
    if kind == "mid1":
        # pantograph
        d.line([(22, 24), (32, 9), (42, 24)], fill=INK, width=4)
        d.line([(22, 24), (32, 9), (42, 24)], fill=STEEL_MID, width=2)
        solid_rect(d, 20, 7, 24, 3, INK)
        solid_rect(d, 21, 8, 22, 1, STEEL_RIM)
        solid_rect(d, 10, 19, 10, 5, STEEL_DK)
    elif kind in ("mid0", "head", "tail"):
        solid_rect(d, 10, 19, 14, 6, INK)
        solid_rect(d, 11, 20, 12, 4, STEEL_MID)
        solid_rect(d, 11, 20, 12, 1, STEEL_HI)
        solid_rect(d, 40, 20, 12, 5, INK)
        solid_rect(d, 41, 21, 10, 3, STEEL_DK)
    # body silhouette
    solid_rect(d, 0, 24, 64, 33, INK)
    solid_rect(d, 0, 26, 64, 28, (38, 42, 76, 255))
    solid_rect(d, 0, 26, 64, 5, (58, 64, 108, 255))
    solid_rect(d, 0, 27, 64, 1, (84, 92, 144, 255))
    solid_rect(d, 0, 50, 64, 4, (20, 22, 44, 255))
    # window band helper
    def windows(defs, pal, lit_ratio=0.9):
        for (wx, ww) in defs:
            solid_rect(d, wx - 1, 30, ww + 2, 13, INK)
            if rng.random() < lit_ratio:
                c_hi, c_mid, c_dim = pal
                solid_rect(d, wx, 31, ww, 11, c_mid)
                solid_rect(d, wx, 31, ww, 3, c_hi)
                solid_rect(d, wx, 41, ww, 1, c_dim)
                if ww >= 12 and rng.random() < 0.6:
                    sx = wx + rng.randrange(2, ww - 5)
                    solid_rect(d, sx, 37, 4, 5, (14, 10, 24, 255))
                    solid_rect(d, sx + 1, 35, 2, 2, (14, 10, 24, 255))
                solid_rect(d, wx + ww // 2, 31, 1, 11, c_dim)
            else:
                solid_rect(d, wx, 31, ww, 11, MID_GLASS)
                solid_rect(d, wx, 31, ww, 2, MID_GLASS_HI)

    if kind == "mid0":
        windows([(5, 13), (23, 13), (41, 13)], WARM_PAL, 0.85)
        solid_rect(d, 0, 45, 64, 4, stripe)
        solid_rect(d, 0, 45, 64, 1, stripe_hi)
        for sx in range(4, 60, 12):
            solid_rect(d, sx, 46, 6, 2, INK)
    elif kind == "mid1":
        windows([(5, 13), (23, 13), (41, 13)], CYAN_PAL, 0.9)
        solid_rect(d, 0, 45, 64, 4, stripe)
        solid_rect(d, 0, 45, 64, 1, stripe_hi)
        for sx in (7, 25, 43):
            solid_rect(d, sx, 46, 8, 2, (10, 20, 34, 255))
            solid_rect(d, sx + 1, 46, 3, 2, WHITE)
    elif kind == "head":
        # rounded cab nose on the left
        solid_rect(d, 0, 24, 8, 33, (0, 0, 0, 0))
        solid_rect(d, 2, 26, 8, 4, INK)
        solid_rect(d, 1, 30, 6, 24, INK)
        solid_rect(d, 2, 28, 8, 26, (38, 42, 76, 255))
        solid_rect(d, 2, 28, 7, 4, (58, 64, 108, 255))
        solid_rect(d, 2, 50, 8, 4, (20, 22, 44, 255))
        # windshield
        solid_rect(d, 8, 30, 20, 14, INK)
        solid_rect(d, 10, 31, 16, 11, (24, 74, 104, 255))
        solid_rect(d, 10, 31, 16, 4, CYAN_MID)
        solid_rect(d, 13, 33, 3, 6, CYAN_HI)
        solid_rect(d, 22, 36, 3, 5, (14, 26, 44, 255))
        # destination strip
        solid_rect(d, 12, 26, 20, 3, INK)
        for k in range(5):
            solid_rect(d, 14 + k * 3, 27, 2, 1, AMBER_HI)
        # headlight
        glow(im, 1, 42, 8, 9, AMBER, 0.3, 3)
        solid_rect(d, 2, 44, 4, 5, AMBER_HI)
        solid_rect(d, 3, 45, 2, 3, WHITE)
        windows([(36, 14), (54, 9)], CYAN_PAL, 0.9)
        solid_rect(d, 0, 45, 64, 4, stripe)
        solid_rect(d, 7, 45, 57, 1, stripe_hi)
        solid_rect(d, 34, 46, 18, 2, (10, 20, 34, 255))
        solid_rect(d, 36, 46, 5, 2, WHITE)
    else:  # tail
        solid_rect(d, 56, 24, 8, 33, (0, 0, 0, 0))
        solid_rect(d, 54, 26, 8, 4, INK)
        solid_rect(d, 58, 30, 5, 24, INK)
        solid_rect(d, 55, 28, 9, 26, (38, 42, 76, 255))
        solid_rect(d, 56, 28, 8, 4, (58, 64, 108, 255))
        solid_rect(d, 56, 50, 7, 4, (20, 22, 44, 255))
        windows([(5, 14), (24, 14), (43, 8)], WARM_PAL, 0.85)
        solid_rect(d, 0, 45, 64, 4, stripe)
        solid_rect(d, 0, 45, 56, 1, stripe_hi)
        solid_rect(d, 4, 46, 16, 2, (10, 20, 34, 255))
        solid_rect(d, 6, 46, 4, 2, WHITE)
        # tail lights
        glow(im, 54, 42, 6, 8, PINK, 0.3, 3)
        solid_rect(d, 55, 44, 3, 5, PINK_HI)
        solid_rect(d, 59, 44, 2, 5, PINK)
    # underframe + bogies + wheels
    solid_rect(d, 0, 55, 64, 3, (8, 8, 18, 255))
    for bx in (6, 40):
        solid_rect(d, bx, 56, 18, 5, (18, 19, 38, 255))
        solid_rect(d, bx, 56, 18, 1, STEEL_MID)
    for wx in (9, 18, 43, 52):
        d.ellipse((wx, 56, wx + 7, 63), fill=INK)
        d.ellipse((wx + 1, 57, wx + 6, 62), fill=(24, 26, 48, 255))
        d.ellipse((wx + 2, 58, wx + 5, 61), fill=STEEL_MID)
        solid_rect(d, wx + 3, 59, 2, 2, STEEL_RIM)
    return im


def cloud(style):
    im = Image.new("RGBA", (TILE, TILE), (0, 0, 0, 0))
    col = (86, 66, 150)
    if style == 0:
        bl(im, 0, 36, 64, 5, col, 0.13)
        bl(im, 4, 29, 18, 7, col, 0.11)
        bl(im, 30, 25, 22, 11, col, 0.12)
        bl(im, 52, 31, 10, 5, col, 0.10)
        bl(im, 0, 42, 64, 2, (36, 26, 76), 0.12)
        bl(im, 6, 29, 12, 1, (150, 120, 220), 0.10)
        bl(im, 32, 25, 14, 1, (150, 120, 220), 0.10)
    else:
        bl(im, 0, 31, 64, 6, col, 0.11)
        bl(im, 12, 24, 22, 8, col, 0.11)
        bl(im, 42, 27, 16, 6, col, 0.10)
        bl(im, 0, 37, 64, 3, (190, 90, 170), 0.07)
        bl(im, 0, 40, 64, 1, (36, 26, 76), 0.10)
        bl(im, 14, 24, 12, 1, (156, 126, 224), 0.10)
    return im


def billboard_a():
    im, d = new_tile()
    for px in (14, 46):
        solid_rect(d, px, 36, 5, 28, INK)
        solid_rect(d, px + 1, 36, 3, 28, STEEL)
        solid_rect(d, px + 1, 36, 1, 28, STEEL_MID)
    solid_rect(d, 6, 34, 52, 5, INK)
    solid_rect(d, 7, 35, 50, 3, STEEL_MID)
    solid_rect(d, 7, 35, 50, 1, STEEL_HI)
    solid_rect(d, 3, 5, 58, 31, INK)
    solid_rect(d, 5, 7, 54, 27, (20, 10, 38, 255))
    glow(im, 6, 8, 52, 25, PINK, 0.20, 3)
    solid_rect(d, 5, 7, 54, 2, PINK_MID)
    solid_rect(d, 5, 32, 54, 2, PINK_MID)
    solid_rect(d, 5, 7, 2, 27, PINK_MID)
    solid_rect(d, 57, 7, 2, 27, PINK_MID)
    draw_text(d, 19, 15, "NEON", PINK_HI, 2, 1, shadow=INK)
    for sx in range(7, 57, 3):
        solid_rect(d, sx, 29, 2, 1, AMBER_HI)
    for bx in (6, 56):
        solid_rect(d, bx, 8, 2, 2, CYAN_HI)
    return im


def billboard_b():
    im, d = new_tile()
    for px in (16, 44):
        solid_rect(d, px, 36, 6, 28, INK)
        solid_rect(d, px + 1, 36, 4, 28, STEEL)
        solid_rect(d, px + 1, 36, 1, 28, STEEL_MID)
    solid_rect(d, 6, 34, 52, 5, INK)
    solid_rect(d, 7, 35, 50, 3, STEEL_MID)
    solid_rect(d, 7, 35, 50, 1, STEEL_HI)
    solid_rect(d, 3, 7, 58, 30, INK)
    solid_rect(d, 5, 9, 54, 26, (8, 24, 42, 255))
    glow(im, 6, 10, 52, 24, CYAN, 0.20, 3)
    solid_rect(d, 5, 9, 54, 2, CYAN_MID)
    solid_rect(d, 5, 33, 54, 2, CYAN_MID)
    solid_rect(d, 5, 9, 2, 26, CYAN_MID)
    solid_rect(d, 57, 9, 2, 26, CYAN_MID)
    draw_text(d, 15, 17, "DRIVE", CYAN_HI, 2, 0, shadow=INK)
    solid_rect(d, 8, 15, 2, 2, AMBER_HI)
    solid_rect(d, 54, 15, 2, 2, AMBER_HI)
    # small rooftop antenna
    solid_rect(d, 50, 0, 3, 3, PINK)
    glow(im, 49, 0, 5, 4, PINK, 0.3, 2)
    return im


def water_tank():
    im, d = new_tile()
    for lx in (18, 42):
        solid_rect(d, lx, 40, 5, 24, INK)
        solid_rect(d, lx + 1, 40, 3, 24, STEEL_DK)
        solid_rect(d, lx + 1, 40, 1, 24, STEEL_MID)
    d.line([(21, 46), (44, 61)], fill=STEEL_DK, width=2)
    d.line([(44, 46), (21, 61)], fill=STEEL_DK, width=2)
    solid_rect(d, 12, 20, 40, 23, INK)
    solid_rect(d, 14, 22, 36, 19, (66, 58, 92, 255))
    solid_rect(d, 14, 22, 7, 19, (98, 88, 132, 255))
    solid_rect(d, 43, 22, 7, 19, (38, 34, 62, 255))
    for ry in (28, 34):
        solid_rect(d, 14, ry, 36, 2, INK)
        solid_rect(d, 14, ry + 2, 36, 1, (84, 76, 116, 255))
    d.polygon([(6, 22), (32, 5), (58, 22)], fill=INK)
    d.polygon([(10, 20), (32, 8), (52, 20)], fill=(52, 48, 82, 255))
    d.line([(11, 19), (32, 8)], fill=STEEL_RIM, width=2)
    solid_rect(d, 31, 4, 2, 4, STEEL_MID)
    solid_rect(d, 47, 24, 1, 37, (120, 110, 150, 255))
    solid_rect(d, 51, 24, 1, 37, (120, 110, 150, 255))
    for ly in range(28, 61, 6):
        solid_rect(d, 47, ly, 5, 1, (120, 110, 150, 255))
    return im


def antenna():
    im, d = new_tile()
    d.line([(22, 63), (32, 8)], fill=INK, width=4)
    d.line([(42, 63), (32, 8)], fill=INK, width=4)
    d.line([(22, 63), (32, 8)], fill=STEEL_MID, width=2)
    d.line([(42, 63), (32, 8)], fill=STEEL, width=2)
    for yy, half in ((20, 3), (32, 5), (44, 7), (56, 9)):
        solid_rect(d, 32 - half, yy, half * 2 + 1, 2, INK)
        solid_rect(d, 32 - half, yy, half * 2 + 1, 1, STEEL_MID)
    solid_rect(d, 30, 2, 5, 8, INK)
    solid_rect(d, 31, 2, 3, 8, STEEL)
    solid_rect(d, 32, 2, 1, 8, STEEL_HI)
    glow(im, 28, 0, 9, 7, PINK, 0.3, 3)
    solid_rect(d, 30, 0, 5, 3, PINK)
    solid_rect(d, 31, 1, 3, 1, PINK_HI)
    solid_rect(d, 46, 24, 2, 40, INK)
    solid_rect(d, 46, 24, 1, 40, STEEL_MID)
    solid_rect(d, 42, 30, 8, 2, STEEL_DK)
    solid_rect(d, 48, 40, 8, 2, STEEL_DK)
    return im


def ac_unit():
    im, d = new_tile()
    solid_rect(d, 6, 46, 52, 18, INK)
    solid_rect(d, 8, 48, 48, 14, STEEL)
    solid_rect(d, 8, 48, 48, 3, STEEL_MID)
    solid_rect(d, 8, 48, 48, 1, STEEL_HI)
    d.ellipse((12, 50, 26, 62), fill=(10, 11, 24, 255))
    d.ellipse((14, 52, 24, 61), outline=STEEL_MID)
    d.line([(19, 52), (19, 61)], fill=STEEL_DK, width=2)
    d.line([(14, 56), (24, 56)], fill=STEEL_DK, width=2)
    solid_rect(d, 19, 56, 3, 3, STEEL_RIM)
    for sx in range(31, 53, 4):
        solid_rect(d, sx, 52, 2, 8, STEEL_DK)
        solid_rect(d, sx, 52, 2, 1, STEEL_MID)
    solid_rect(d, 52, 52, 2, 8, STEEL_DK)
    return im


def skybridge():
    im, d = new_tile()
    solid_rect(d, 0, 22, 64, 29, INK)
    solid_rect(d, 0, 24, 64, 25, STEEL)
    solid_rect(d, 0, 24, 64, 3, STEEL_HI)
    solid_rect(d, 0, 46, 64, 3, STEEL_MID)
    solid_rect(d, 0, 48, 64, 2, (12, 13, 28, 255))
    solid_rect(d, 0, 24, 64, 1, STEEL_RIM)
    for k in range(4):
        wx = 2 + k * 16
        lit = k % 2 == 0
        solid_rect(d, wx, 28, 12, 17, (10, 14, 30, 255))
        if lit:
            glow(im, wx + 1, 29, 10, 15, CYAN, 0.14, 2)
            solid_rect(d, wx + 1, 29, 10, 15, (24, 74, 98, 255))
            solid_rect(d, wx + 1, 29, 10, 3, CYAN_MID)
            solid_rect(d, wx + 3, 38, 2, 6, (8, 14, 24, 255))
            solid_rect(d, wx + 6, 36, 2, 8, (8, 14, 24, 255))
        else:
            solid_rect(d, wx + 1, 29, 10, 15, (16, 26, 52, 255))
            solid_rect(d, wx + 1, 29, 10, 2, (36, 56, 96, 255))
            solid_rect(d, wx + 8, 32, 3, 12, (26, 36, 70, 255))
        solid_rect(d, wx, 28, 1, 17, INK)
        solid_rect(d, wx + 11, 28, 1, 17, INK)
    solid_rect(d, 6, 51, 4, 5, INK)
    solid_rect(d, 54, 51, 4, 5, INK)
    return im


def road_grate():
    im, d = new_tile()
    solid_rect(d, 4, 2, 40, 14, INK)
    solid_rect(d, 6, 3, 36, 11, (8, 8, 16, 255))
    for gx in range(8, 42, 4):
        solid_rect(d, gx, 4, 2, 9, (28, 30, 48, 255))
        solid_rect(d, gx, 4, 1, 9, (46, 50, 78, 255))
    solid_rect(d, 5, 2, 38, 1, STEEL_MID)
    bl(im, 6, 14, 36, 4, ORANGE, 0.08)
    return im


# ---------------------------------------------------------------------------
# sheet assembly
# ---------------------------------------------------------------------------
TILES = {}


def add_tile(name, col, row, tag, note, tile):
    assert name not in TILES, name
    TILES[name] = dict(name=name, col=col, row=row, tile=tile, tag=tag, note=note)


def build_tiles():
    for i in range(8):
        add_tile(f"far_roof_{i}", i, 0, "far-skyline", "far tower roof, base at cell bottom; transparent above", far_roof(i))
    for i in range(8):
        add_tile(f"far_wall_{i}", 8 + i, 0, "far-skyline", "far tower facade, stacks vertically and horizontally", far_wall(i))
    for i in range(8):
        add_tile(f"mid_roof_{i}", i, 1, "mid-skyline", "mid tower roof cap (roof_0 is flat for overlays)", mid_roof(i))
    for i in range(8):
        add_tile(f"mid_wall_{i}", 8 + i, 1, "mid-skyline", "mid tower facade, stacks vertically", mid_wall(i))
    for i in range(8):
        add_tile(f"mid_neon_{i}", i, 2, "mid-skyline", "one-shot feature facade: neon sign or screen", mid_neon(i))
    for i in range(8):
        add_tile(f"mid_base_{i}", 8 + i, 2, "mid-skyline", "street-level base of a mid tower", mid_base(i))
    for i, th in enumerate(SHOPS):
        add_tile(f"shop_base_{SHOPS[i]['name'].lower().replace(' ', '_')}", i, 3, "shop", f"{th['name']} storefront, lower half (awning, window, door)", shop_base(i))
    for i, th in enumerate(SHOPS):
        add_tile(f"shop_top_{SHOPS[i]['name'].lower().replace(' ', '_')}", 8 + i, 3, "shop", f"{th['name']} storefront, upper half (roof and neon sign)", shop_top(i))

    add_tile("road_top", 0, 4, "road", "top road row: kerb, orange reflector line and top of the tarmac", road_top())
    add_tile("road_a", 1, 4, "road", "asphalt, plain", road_a())
    add_tile("road_b", 2, 4, "road", "asphalt with tar patch and crack", road_b())
    add_tile("road_c", 3, 4, "road", "asphalt with pink wet reflection", road_c())
    add_tile("road_d", 4, 4, "road", "asphalt with cyan wet reflection", road_d())
    add_tile("road_kerb", 5, 4, "road", "bottom kerb rail with orange glow, art in top 34 px of cell", road_kerb())
    add_tile("jersey_a", 6, 4, "roadside", "concrete barrier with orange reflector strip", jersey(0))
    add_tile("jersey_b", 7, 4, "roadside", "concrete barrier with hazard chevrons", jersey(1))
    add_tile("lamp_pole", 8, 4, "roadside", "street lamp pole, stacks vertically", lamp_pole())
    add_tile("lamp_head", 9, 4, "roadside", "street lamp arm, lens and glow cone", lamp_head())
    add_tile("sign_speed", 10, 4, "roadside", "speed limit sign, 88", sign_speed())
    add_tile("gantry_post", 11, 4, "gantry", "overhead gantry steel post, stacks vertically", gantry_post())
    add_tile("gantry_beam", 12, 4, "gantry", "gantry truss beam, tiles horizontally (art in top 26 px)", gantry_beam())
    glow_l, glow_r = gantry_sign_pair()
    add_tile("gantry_sign_l", 13, 4, "gantry", "overhead sign NEON HWY, left half", glow_l)
    add_tile("gantry_sign_r", 14, 4, "gantry", "overhead sign NEON HWY, right half with arrow", glow_r)
    add_tile("sign_chevron", 15, 4, "roadside", "arrow chevron board", sign_chevron())

    add_tile("rail_beam", 0, 5, "rail", "elevated track girder, tiles horizontally (art in top 28 px)", rail_beam())
    add_tile("rail_pillar", 1, 5, "rail", "viaduct support column, stacks vertically", rail_pillar())
    add_tile("rail_car_0", 2, 5, "rail", "metro car, warm windows, pink stripe", train_car("mid0"))
    add_tile("rail_car_1", 3, 5, "rail", "metro car with pantograph, cyan windows, ad strip", train_car("mid1"))
    add_tile("rail_car_head", 4, 5, "rail", "metro front car with cab, windshield and headlight", train_car("head"))
    add_tile("rail_car_tail", 5, 5, "rail", "metro rear car with tail lights", train_car("tail"))
    add_tile("cloud_a", 6, 5, "sky", "translucent cloud bank tile (violet)", cloud(0))
    add_tile("cloud_b", 7, 5, "sky", "translucent cloud bank tile with pink underside", cloud(1))
    add_tile("billboard_a", 8, 5, "roof-overlay", "rooftop billboard NEON (pink)", billboard_a())
    add_tile("billboard_b", 9, 5, "roof-overlay", "rooftop billboard DRIVE (cyan)", billboard_b())
    add_tile("water_tank", 10, 5, "roof-overlay", "rooftop water tank", water_tank())
    add_tile("antenna", 11, 5, "roof-overlay", "rooftop antenna mast", antenna())
    add_tile("ac_unit", 12, 5, "roof-overlay", "rooftop AC unit", ac_unit())
    add_tile("skybridge", 13, 5, "mid-skyline", "glass skybridge segment, tiles horizontally (band y 22..50)", skybridge())
    add_tile("sign_exit", 14, 5, "gantry", "hanging EXIT 3 sign with arrow", sign_exit())
    add_tile("road_grate", 15, 5, "road", "drain grate overlay, art at x 4..44, y 2..16", road_grate())


def make_sheet():
    sheet = Image.new("RGBA", (SHEET_W, SHEET_H), (0, 0, 0, 0))
    for t in TILES.values():
        sheet.alpha_composite(t["tile"], (t["col"] * TILE, t["row"] * TILE))
    return sheet


def write_json():
    tiles = {}
    for i, t in enumerate(TILES.values()):
        tiles[t["name"]] = dict(
            index=i, col=t["col"], row=t["row"], x=t["col"] * TILE, y=t["row"] * TILE,
            w=TILE, h=TILE, tag=t["tag"], note=t["note"],
        )
    data = dict(
        name="neon_highway_tileset",
        game="ReBourne - Level 3 bike chase (Neon Highway)",
        source="Procedural pixel art built by build_tileset.py",
        image="neon_highway_tileset.png",
        tile_size=TILE,
        columns=COLS,
        rows=ROWS,
        sheet_width=SHEET_W,
        sheet_height=SHEET_H,
        palette=dict(
            ink="#05060e", far="#0f1332", mid="#0f0f26", steel="#1b1d34", concrete="#21233a",
            road="#10101a", cyan="#4de1ff", pink="#ff4d9d", violet="#9d7bff",
            orange="#ff7a2a", amber="#ffb347", teal="#58f0d0", yellow="#ffec78",
        ),
        baselines=dict(
            base_aligned="far_roof, mid_roof, jersey, sign_speed, sign_chevron, rail_car, billboard, water_tank, antenna, ac_unit: art bottom at y = 63 of the cell",
            top_aligned="road_kerb (y 0..33), gantry_beam (y 0..25), rail_beam (y 0..27), road_grate (x 4..43, y 2..15), cloud tiles fill the cell",
            hanging="gantry_sign_l/r, sign_exit: clamps at y 0..8, panel below; drawn under a gantry beam",
            flat_roof="mid_roof_0 has its roof ledge at y = 40, so roof overlays are drawn 24 px above the roof cell",
            road_rows="road_top at y=430, asphalt rows at y=494/558/622, road_kerb overlay at y=686 (screen 1280x720)",
        ),
        groups=dict(
            farRoof=[f"far_roof_{i}" for i in range(8)],
            farWall=[f"far_wall_{i}" for i in range(8)],
            midRoof=[f"mid_roof_{i}" for i in range(8)],
            midWall=[f"mid_wall_{i}" for i in range(8)],
            midNeon=[f"mid_neon_{i}" for i in range(8)],
            midBase=[f"mid_base_{i}" for i in range(8)],
            shopBase=[f"shop_base_{SHOPS[i]['name'].lower().replace(' ', '_')}" for i in range(8)],
            shopTop=[f"shop_top_{SHOPS[i]['name'].lower().replace(' ', '_')}" for i in range(8)],
        ),
        tiles=tiles,
    )
    (HERE / "neon_highway_tiles.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# preview mockup (1280 x 720) - same layer rules as the game, tiles only
# ---------------------------------------------------------------------------
def hsh(n):
    s = math.sin(n * 127.1 + 311.7) * 43758.5453
    return s - math.floor(s)


PREVIEW_GROUPS = {}


def group(name, prefix, count):
    PREVIEW_GROUPS[name] = [f"{prefix}{i}" for i in range(count)]


def build_preview(sheet):
    W, H = 1280, 720
    im = Image.new("RGBA", (W, H), (5, 1, 13, 255))
    d = ImageDraw.Draw(im)
    stops = [(0.0, (5, 1, 13)), (0.55, (20, 5, 38)), (0.86, (42, 10, 61)), (1.0, (61, 16, 71))]
    for y in range(0, 430):
        t = y / 430
        for k in range(len(stops) - 1):
            a, b = stops[k], stops[k + 1]
            if a[0] <= t <= b[0]:
                u = (t - a[0]) / (b[0] - a[0])
                col = tuple(int(a[1][c] + (b[1][c] - a[1][c]) * u) for c in range(3))
                d.line([(0, y), (W, y)], fill=col + (255,))
                break

    cache = {}

    def cell(name):
        if name not in cache:
            t = TILES[name]
            cache[name] = t["tile"]
        return cache[name]

    def paste(name, x, y, idx=0):
        grp = PREVIEW_GROUPS.get(name)
        tile = cell(grp[idx % len(grp)] if grp else name)
        x, y = int(round(x)), int(round(y))
        sx0, sy0 = max(0, -x), max(0, -y)
        dx, dy = max(0, x), max(0, y)
        if dx >= W or dy >= H or x + 64 <= 0 or y + 64 <= 0:
            return
        w, h = min(64 - sx0, W - dx), min(64 - sy0, H - dy)
        if w <= 0 or h <= 0:
            return
        im.alpha_composite(tile.crop((sx0, sy0, sx0 + w, sy0 + h)), (dx, dy))

    group("farRoof", "far_roof_", 8)
    group("farWall", "far_wall_", 8)
    group("midRoof", "mid_roof_", 8)
    group("midWall", "mid_wall_", 8)
    group("midNeon", "mid_neon_", 8)
    group("midBase", "mid_base_", 8)
    PREVIEW_GROUPS["shopBase"] = [f"shop_base_{SHOPS[i]['name'].lower().replace(' ', '_')}" for i in range(8)]
    PREVIEW_GROUPS["shopTop"] = [f"shop_top_{SHOPS[i]['name'].lower().replace(' ', '_')}" for i in range(8)]
    PREVIEW_GROUPS["road"] = ["road_a", "road_b", "road_c", "road_d"]
    PREVIEW_GROUPS["jersey"] = ["jersey_a", "jersey_b"]

    horizon = 430
    far_base = mid_base = 438
    off = 640.0  # a typical mid-run scroll offset
    rail_y = 190

    # --- clouds (behind the city)
    for k in range(-1, 22):
        paste("cloud_a", k * 64 - (off * 0.025 % 64), 42)
    for k in range(-1, 22):
        paste("cloud_b", k * 64 - (off * 0.04 % 64), 86)

    # --- far skyline
    far_scroll = off * 0.06
    c0 = math.floor(far_scroll / 64) - 1
    for c in range(c0, c0 + 22):
        x = c * 64 - far_scroll
        tall = hsh(math.floor(c / 3) * 5.3 + 1.1)
        height = 2 if tall < 0.16 else 3 if tall < 0.42 else 4 if tall < 0.72 else 5 if tall < 0.92 else 6
        roof_v = math.floor(hsh(c * 2.7 + 9) * 8)
        wall_v = math.floor(hsh(c * 3.1 + 4) * 8)
        top_y = far_base - height * 64
        for yy in range(top_y + 64, far_base, 64):
            paste("farWall", x, yy, wall_v)
        paste("farRoof", x, top_y, roof_v)
    # haze
    for y in range(horizon - 190, horizon):
        t = (y - (horizon - 190)) / 190
        a = int(255 * (0.55 * max(0.0, (t - 0.55) / 0.45)))
        if a > 0:
            ov = Image.new("RGBA", (W, 1), (24, 12, 46, a))
            im.alpha_composite(ov, (0, y))

    # --- mid skyline
    mid_scroll = off * 0.15

    def mid_info(c):
        gap = hsh(c * 0.77 + 2.3) < 0.12
        hv = hsh(c * 1.93 + 5.7)
        height = 1 if gap else 3 + (0 if hv < 0.42 else 1 if hv < 0.82 else 2)
        return gap, height

    m0 = math.floor(mid_scroll / 64) - 1
    cols = list(range(m0, m0 + 23))
    bridge = {}
    for c in cols:
        x = c * 64 - mid_scroll
        gap, height = mid_info(c)
        top_y = mid_base - height * 64
        if gap:
            paste("midBase", x, mid_base - 64, math.floor(hsh(c * 1.3 + 0.5) * 8))
            continue
        use_flat = hsh(c * 4.1 + 2.2) < 0.38
        roof_v = 0 if use_flat else 1 + math.floor(hsh(c * 3.37 + 8) * 6.999)
        paste("midRoof", x, top_y, roof_v)
        wall_v = math.floor(hsh(c * 2.11 + 1) * 8)
        feat_row = 1 if (height >= 4 and hsh(c * 4.9 + 7.7) < 0.42) else -1
        for i in range(1, height - 1):
            ty = top_y + i * 64
            if i == feat_row:
                paste("midNeon", x, ty, math.floor(hsh(c * 5.3 + 2.1) * 8))
            else:
                paste("midWall", x, ty, wall_v)
        paste("midBase", x, mid_base - 64, math.floor(hsh(c * 1.3 + 0.5) * 8))
        if use_flat and c not in bridge:
            r = hsh(c * 6.3 + 4.4)
            if r < 0.26:
                paste("billboard_a", x, top_y - 24)
            elif r < 0.42:
                paste("billboard_b", x, top_y - 24)
            elif r < 0.55:
                paste("water_tank", x, top_y - 24)
            elif r < 0.66:
                paste("antenna", x, top_y - 24)
            elif r < 0.78:
                paste("ac_unit", x, top_y - 24)
    # (skybridge tiles are kept in the sheet for custom layouts; the auto
    #  layout leaves the band above the shops clear for gantry signs)

    # --- elevated rail
    rail_scroll = off * 0.42
    for p in range(math.floor(rail_scroll / 192) - 1, math.floor(rail_scroll / 192) + 9):
        px = p * 192 - rail_scroll
        for k in range(4):
            paste("rail_pillar", px, rail_y - 8 + k * 64)
    beam_off = rail_scroll % 64
    for k in range(-1, 22):
        paste("rail_beam", k * 64 - beam_off, rail_y)
    phase = (off * 0.74) % 5600
    train_x = W + 300 - phase
    if -400 < train_x < W + 100:
        for k, nm in enumerate(["rail_car_head", "rail_car_0", "rail_car_1", "rail_car_0", "rail_car_tail"]):
            paste(nm, train_x + k * 64, rail_y - 64)

    # --- shops
    shop_scroll = off * 0.28
    s0 = math.floor(shop_scroll / 64) - 1
    for c in range(s0, s0 + 22):
        x = c * 64 - shop_scroll
        if hsh(c * 5.1 + 3) < 0.10 and not (hsh((c + 1) * 5.1 + 3) < 0.10):
            continue
        idx = math.floor(hsh(c * 0.613 + 1.9) * 8)
        paste("shopTop", x, 438 - 128, idx)
        paste("shopBase", x, 438 - 64, idx)

    # --- road (tiles first, kit after? kit drawn before road so feet are hidden)
    kit_scroll = off * 0.92
    for c in range(math.floor(kit_scroll / 64) - 1, math.floor(kit_scroll / 64) + 22):
        x = c * 64 - kit_scroll
        v = 1 if hsh(c * 3.3 + 2.7) < 0.22 else 0
        paste("jersey", x, 438 - 64, v)
    for k in range(math.floor(kit_scroll / 512) - 1, math.floor(kit_scroll / 512) + 5):
        lx = k * 512 - kit_scroll
        for i in range(3):
            paste("lamp_pole", lx, 438 - 64 * (i + 1))
        paste("lamp_head", lx, 438 - 256)
    for k in range(math.floor(kit_scroll / 1024) - 1, math.floor(kit_scroll / 1024) + 3):
        paste("sign_speed", k * 1024 + 320 - kit_scroll, 438 - 64)
        paste("sign_chevron", k * 1024 + 832 - kit_scroll, 438 - 64)
    gantry_y = 246
    for g in range(math.floor((kit_scroll - 1352) / 1920), math.floor((kit_scroll + W + 80 - 760) / 1920) + 2):
        gx = g * 1920 + 760 - kit_scroll
        if gx > W + 80 or gx + 512 < -80:
            continue
        for post_x in (gx, gx + 448):
            for k in range(3):
                paste("gantry_post", post_x, gantry_y + k * 64)
        for k in range(8):
            paste("gantry_beam", gx + k * 64, gantry_y)
        paste("gantry_sign_l", gx + 96, gantry_y + 14)
        paste("gantry_sign_r", gx + 160, gantry_y + 14)
        paste("sign_exit", gx + 288, gantry_y + 14)

    road_scroll = off
    r0 = math.floor(road_scroll / 64) - 1
    for c in range(r0, r0 + 22):
        x = c * 64 - road_scroll
        paste("road_top", x, 430)
        for r, ty in ((1, 494), (2, 558), (3, 622)):
            roll = hsh(c * 7.13 + r * 3.71 + 0.5)
            v = 0 if roll < 0.70 else 1 if roll < 0.84 else 2 if roll < 0.92 else 3
            paste("road", x, ty, v)
        paste("road_kerb", x, 686)
    for k in range(math.floor(road_scroll / 448) - 1, math.floor(road_scroll / 448) + 4):
        paste("road_grate", k * 448 - road_scroll, 474)

    # lane dashes (code-drawn in the game, shown here for scale)
    for lane_y in (555, 635):
        off_d = off % 170
        x = -off_d - 170
        while x < W + 170:
            d.rectangle((int(x), lane_y, int(x) + 89, lane_y + 6), fill=(218, 212, 190, 150))
            x += 170

    # soft moon glow like the game (smooth radial falloff)
    moon_x = W - 420
    R = 190
    mask = Image.radial_gradient("L").resize((R * 2, R * 2))
    alpha = mask.point(lambda v: int(max(0.0, 1.0 - v / 255.0) ** 2.2 * 150))
    ov = Image.new("RGBA", (R * 2, R * 2), (255, 100, 205, 0))
    ov.putalpha(alpha)
    im.alpha_composite(ov, (moon_x - R, 90 - R))
    d.ellipse((moon_x - 26, 64, moon_x + 26, 116), fill=(255, 150, 224, 190))
    return im.convert("RGB")


def main():
    build_tiles()
    sheet = make_sheet()
    sheet.save(HERE / "neon_highway_tileset.png", optimize=True)
    write_json()
    preview = build_preview(sheet)
    preview.save(HERE / "preview_highway.png", optimize=True)
    print(f"tiles: {len(TILES)}  sheet: {sheet.size[0]}x{sheet.size[1]}")
    print("wrote neon_highway_tileset.png, neon_highway_tiles.json, preview_highway.png")


if __name__ == "__main__":
    main()
