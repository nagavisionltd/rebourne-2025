#!/usr/bin/env python3
"""Build the Genesis Lab tileset for ReBourne Level 1 (Lab Escape).

64 px tiles on a 16 x 4 grid (1024 x 256), transparent background where a
tile is an overlay (pipes, cables, brackets, lamps). All art is drawn here
procedurally at pixel level so it stays crisp and reproducible.

Run:  python3 build_tileset.py
Out:  lab_tileset.png, lab_tiles.json, preview_lab.png
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
TILE = 64
COLS, ROWS = 16, 4

# --- palette ---------------------------------------------------------------
INK = (5, 10, 16, 255)
WALL_DARK = (8, 19, 30, 255)
WALL_MID = (15, 33, 48, 255)
WALL_LIGHT = (21, 46, 65, 255)
WALL_RIM = (33, 74, 99, 255)
WALL_HI = (56, 116, 145, 255)
STEEL_DK = (10, 21, 32, 255)
STEEL = (24, 52, 72, 255)
STEEL_MID = (34, 74, 100, 255)
STEEL_HI = (58, 118, 148, 255)
STEEL_RIM = (96, 176, 205, 255)
SLAB_BODY = (9, 20, 31, 255)
SLAB_MID = (15, 34, 51, 255)
SLAB_EDGE = (23, 55, 80, 255)
SLAB_TOP = (38, 83, 110, 255)
SLAB_RIM = (107, 216, 232, 255)
CYAN = (77, 225, 255, 255)
CYAN_DEEP = (26, 112, 140, 255)
TEAL = (88, 240, 208, 255)
PINK = (255, 77, 157, 255)
PINK_DIM = (150, 38, 96, 255)
VIOLET = (157, 123, 255, 255)
VIOLET_DIM = (84, 64, 156, 255)
AMBER = (255, 179, 71, 255)
AMBER_HI = (255, 211, 77, 255)
AMBER_DK = (150, 86, 24, 255)
ORANGE = (255, 122, 42, 255)
WHITE = (234, 246, 255, 255)
PAD_DK = (15, 13, 34, 255)
PAD_MID = (25, 22, 54, 255)
PAD_HI = (42, 37, 88, 255)


def new_tile():
    im = Image.new("RGBA", (TILE, TILE), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def r(x, y, w, h, c):
    """Alias helper kept short for readability in the tile painters."""
    return (x, y, x + w - 1, y + h - 1, c)


def rivet(d, x, y, c=STEEL_MID, hi=STEEL_HI, dk=INK):
    d.point((x, y), fill=dk)
    d.point((x + 1, y), fill=dk)
    d.point((x, y + 1), fill=dk)
    d.point((x + 1, y + 1), fill=dk)
    d.point((x, y), fill=hi)
    d.point((x + 1, y), fill=c)
    d.point((x, y + 1), fill=c)
    d.point((x + 1, y + 1), fill=dk)


def speckle(d, rng, x0, y0, x1, y1, n, colors):
    for _ in range(n):
        px = rng.randint(x0, x1)
        py = rng.randint(y0, y1)
        d.point((px, py), fill=rng.choice(colors))


# ---------------------------------------------------------------------------
# wall tiles
# ---------------------------------------------------------------------------
def wall_base(d, rng, top=WALL_LIGHT, shadow=WALL_DARK):
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (64) - 1), fill=WALL_MID)
    # soft vertical shading bands
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (3) - 1), fill=top)
    d.rectangle((0, 3, (0) + (64) - 1, (3) + (2) - 1), fill=(18, 40, 57, 255))
    d.rectangle((0, 58, (0) + (64) - 1, (58) + (6) - 1), fill=shadow)


def tile_wall_a():
    im, d = new_tile()
    rng = random.Random(101)
    wall_base(d, rng)
    # vertical seams + left highlight
    d.rectangle((0, 0, (0) + (1) - 1, (0) + (64) - 1), fill=(6, 14, 23, 255))
    d.rectangle((63, 0, (63) + (1) - 1, (0) + (64) - 1), fill=(6, 14, 23, 255))
    # inset panel
    d.rectangle((9, 10, (9) + (46) - 1, (10) + (44) - 1), fill=WALL_LIGHT)
    d.rectangle((9, 10, (9) + (46) - 1, (10) + (2) - 1), fill=(32, 72, 96, 255))
    d.rectangle((9, 10, (9) + (2) - 1, (10) + (44) - 1), fill=(28, 62, 84, 255))
    d.rectangle((9, 52, (9) + (46) - 1, (52) + (2) - 1), fill=(9, 22, 34, 255))
    d.rectangle((53, 10, (53) + (2) - 1, (10) + (44) - 1), fill=(9, 22, 34, 255))
    d.rectangle((11, 12, (11) + (42) - 1, (12) + (38) - 1), fill=(17, 37, 53, 255))
    # inner bevel line
    d.line([(12, 49), (52, 49)], fill=(24, 52, 73, 255))
    # rivets
    for (x, y) in [(13, 14), (49, 14), (13, 46), (49, 46)]:
        rivet(d, x, y)
    # small maintenance tag plate
    d.rectangle((21, 24, (21) + (20) - 1, (24) + (10) - 1), fill=(11, 25, 38, 255))
    d.rectangle((22, 25, (22) + (18) - 1, (25) + (8) - 1), fill=(22, 49, 68, 255))
    d.rectangle((25, 28, (25) + (9) - 1, (28) + (1) - 1), fill=STEEL_MID)
    d.rectangle((25, 31, (25) + (5) - 1, (31) + (1) - 1), fill=STEEL_MID)
    d.point((38, 28), fill=AMBER)
    # wear
    speckle(d, rng, 12, 15, 52, 48, 14, [(13, 29, 43, 255), (22, 48, 67, 255), (12, 27, 40, 255)])
    d.line([(18, 40), (23, 42)], fill=(11, 25, 38, 255))
    d.line([(36, 18), (41, 20)], fill=(24, 52, 74, 255))
    return im


def tile_wall_b():
    im, d = new_tile()
    rng = random.Random(202)
    wall_base(d, rng, top=(18, 41, 59, 255))
    d.rectangle((0, 0, (0) + (1) - 1, (0) + (64) - 1), fill=(6, 14, 23, 255))
    d.rectangle((63, 0, (63) + (1) - 1, (0) + (64) - 1), fill=(6, 14, 23, 255))
    # horizontal seam
    d.rectangle((0, 30, (0) + (64) - 1, (30) + (2) - 1), fill=(7, 16, 26, 255))
    d.rectangle((0, 32, (0) + (64) - 1, (32) + (1) - 1), fill=(24, 53, 75, 255))
    # vent slats block
    d.rectangle((12, 40, (12) + (40) - 1, (40) + (16) - 1), fill=(8, 19, 30, 255))
    d.rectangle((12, 40, (12) + (40) - 1, (40) + (1) - 1), fill=(30, 66, 90, 255))
    for i in range(4):
        y = 43 + i * 3
        d.rectangle((14, y, (14) + (36) - 1, (y) + (1) - 1), fill=(4, 9, 15, 255))
        d.rectangle((14, y + 1, (14) + (36) - 1, (y + 1) + (1) - 1), fill=(23, 51, 72, 255))
    # seam rivets
    for x in (8, 30, 52):
        rivet(d, x, 12)
    speckle(d, rng, 6, 14, 56, 28, 10, [(12, 28, 42, 255), (22, 48, 67, 255)])
    d.rectangle((44, 8, (44) + (10) - 1, (8) + (7) - 1), fill=(12, 27, 41, 255))
    d.point((46, 10), fill=TEAL)
    d.point((49, 10), fill=PINK_DIM)
    return im


def tile_wall_rib():
    im, d = new_tile()
    rng = random.Random(303)
    # side shadows
    for i, c in enumerate([(5, 11, 19, 255), (7, 16, 26, 255), (9, 21, 33, 255), (12, 28, 43, 255)]):
        d.rectangle((i, 0, (i) + (1) - 1, (0) + (64) - 1), fill=c)
        d.rectangle((63 - i, 0, (63 - i) + (1) - 1, (0) + (64) - 1), fill=c)
    d.rectangle((4, 0, (4) + (56) - 1, (0) + (64) - 1), fill=(18, 41, 59, 255))
    d.rectangle((8, 0, (8) + (48) - 1, (0) + (64) - 1), fill=(23, 52, 74, 255))
    # bright vertical strip
    d.rectangle((14, 0, (14) + (5) - 1, (0) + (64) - 1), fill=(34, 77, 102, 255))
    d.rectangle((16, 0, (16) + (2) - 1, (0) + (64) - 1), fill=(62, 124, 152, 255))
    d.rectangle((42, 0, (42) + (4) - 1, (0) + (64) - 1), fill=(15, 35, 52, 255))
    d.rectangle((46, 0, (46) + (3) - 1, (0) + (64) - 1), fill=(12, 29, 44, 255))
    # cross joint bars + bolts
    for y in (6, 56):
        d.rectangle((4, y, (4) + (56) - 1, (y) + (3) - 1), fill=(9, 21, 33, 255))
        d.rectangle((4, y, (4) + (56) - 1, (y) + (1) - 1), fill=(40, 86, 112, 255))
    for y in (18, 38):
        for x in (24, 34):
            rivet(d, x, y, STEEL_MID, STEEL_RIM)
    # stencil ticks
    for y in (24, 26, 28, 30):
        d.point((52, y), fill=AMBER)
    speckle(d, rng, 20, 4, 56, 60, 16, [(14, 33, 49, 255), (27, 61, 84, 255)])
    return im


def tile_wall_pad():
    im, d = new_tile()
    rng = random.Random(404)
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (64) - 1), fill=PAD_MID)
    # quilted diagonal lattice
    for k in range(-64, 128, 32):
        d.line([(k, 0), (k + 64, 64)], fill=(11, 9, 26, 255), width=2)
        d.line([(k, 0), (k + 64, 64)], fill=None)
    for k in range(-64, 128, 32):
        d.line([(k, 0), (k - 64, 64)], fill=(11, 9, 26, 255), width=2)
    # highlight lattice offset (pick thin lines one px to the right)
    for k in range(-64, 128, 32):
        d.line([(k + 2, 2), (k + 66, 66)], fill=(40, 35, 84, 255), width=1)
    # tuft buttons at intersections
    for (x, y) in [(0, 32), (32, 0), (32, 64), (64, 32), (32, 32), (0, 0), (64, 0), (0, 64), (64, 64)]:
        d.rectangle((x - 2, y - 2, x + 1, y + 1), fill=(11, 9, 26, 255))
        d.point((x - 1, y - 1), fill=(74, 64, 142, 255))
        d.point((x, y), fill=PAD_HI)
    # frame
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (1) - 1), fill=(8, 7, 20, 255))
    d.rectangle((0, 63, (0) + (64) - 1, (63) + (1) - 1), fill=(8, 7, 20, 255))
    d.rectangle((0, 0, (0) + (1) - 1, (0) + (64) - 1), fill=(8, 7, 20, 255))
    d.rectangle((63, 0, (63) + (1) - 1, (0) + (64) - 1), fill=(8, 7, 20, 255))
    speckle(d, rng, 4, 4, 60, 60, 10, [(20, 18, 44, 255), (31, 27, 66, 255)])
    return im


def tile_wall_vent():
    im, d = new_tile()
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (64) - 1), fill=(15, 33, 49, 255))
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (2) - 1), fill=(26, 57, 80, 255))
    # frame
    d.rectangle((5, 6, (5) + (54) - 1, (6) + (52) - 1), fill=(8, 19, 30, 255))
    d.rectangle((5, 6, (5) + (54) - 1, (6) + (2) - 1), fill=(36, 80, 106, 255))
    d.rectangle((5, 56, (5) + (54) - 1, (56) + (2) - 1), fill=(6, 14, 23, 255))
    d.rectangle((5, 6, (5) + (2) - 1, (6) + (52) - 1), fill=(30, 68, 92, 255))
    d.rectangle((57, 6, (57) + (2) - 1, (6) + (52) - 1), fill=(6, 14, 23, 255))
    # slats
    for i in range(7):
        y = 10 + i * 7
        d.rectangle((9, y, (9) + (46) - 1, (y) + (3) - 1), fill=(3, 8, 14, 255))
        d.rectangle((9, y + 3, (9) + (46) - 1, (y + 3) + (2) - 1), fill=(25, 55, 78, 255))
        d.rectangle((9, y + 3, (9) + (46) - 1, (y + 3) + (1) - 1), fill=(42, 88, 116, 255))
    # centre mullion
    d.rectangle((31, 8, (31) + (3) - 1, (8) + (48) - 1), fill=(20, 46, 66, 255))
    d.rectangle((31, 8, (31) + (1) - 1, (8) + (48) - 1), fill=(48, 98, 126, 255))
    for (x, y) in [(8, 9), (55, 9), (8, 53), (55, 53)]:
        rivet(d, x, y)
    return im


def tile_wall_hatch():
    im, d = new_tile()
    rng = random.Random(505)
    wall_base(d, rng, top=(16, 37, 54, 255))
    d.rectangle((0, 0, (0) + (1) - 1, (0) + (64) - 1), fill=(6, 14, 23, 255))
    d.rectangle((63, 0, (63) + (1) - 1, (0) + (64) - 1), fill=(6, 14, 23, 255))
    # hatch body
    d.rectangle((11, 8, (11) + (42) - 1, (8) + (48) - 1), fill=(10, 25, 38, 255))
    d.rectangle((13, 10, (13) + (38) - 1, (10) + (44) - 1), fill=(22, 50, 71, 255))
    d.rectangle((13, 10, (13) + (38) - 1, (10) + (2) - 1), fill=(46, 98, 126, 255))
    d.rectangle((13, 10, (13) + (2) - 1, (10) + (44) - 1), fill=(38, 82, 108, 255))
    d.rectangle((13, 52, (13) + (38) - 1, (52) + (2) - 1), fill=(10, 24, 37, 255))
    d.rectangle((49, 10, (49) + (2) - 1, (10) + (44) - 1), fill=(9, 21, 33, 255))
    d.rectangle((16, 13, (16) + (32) - 1, (13) + (38) - 1), fill=(18, 41, 59, 255))
    # handle wheel
    d.ellipse((25, 25, 39, 39), outline=(8, 19, 30, 255), width=2)
    d.ellipse((26, 26, 38, 38), outline=(70, 138, 168, 255), width=2)
    d.ellipse((29, 29, 35, 35), fill=(14, 33, 49, 255))
    d.line([(32, 26), (32, 38)], fill=(46, 98, 126, 255))
    d.line([(26, 32), (38, 32)], fill=(46, 98, 126, 255))
    # hinges
    for y in (14, 44):
        d.rectangle((11, y, (11) + (4) - 1, (y) + (8) - 1), fill=(8, 18, 29, 255))
        d.rectangle((12, y + 1, (12) + (2) - 1, (y + 1) + (6) - 1), fill=STEEL_MID)
    # warning triangle
    d.polygon([(42, 39), (47, 48), (37, 48)], fill=(10, 12, 12, 255))
    d.polygon([(42, 41), (45, 47), (39, 47)], fill=AMBER)
    d.point((42, 43), fill=INK)
    d.point((42, 45), fill=INK)
    return im


def tile_wall_tile():
    im, d = new_tile()
    rng = random.Random(606)
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (64) - 1), fill=(11, 31, 43, 255))
    for gy in range(0, 64, 16):
        for gx in range(0, 64, 16):
            base = rng.choice([(19, 52, 66, 255), (21, 57, 72, 255), (17, 48, 62, 255), (23, 61, 76, 255)])
            d.rectangle((gx + 1, gy + 1, (gx + 1) + (15) - 1, (gy + 1) + (15) - 1), fill=base)
            d.rectangle((gx + 1, gy + 1, (gx + 1) + (15) - 1, (gy + 1) + (1) - 1), fill=(44, 96, 114, 255))
            d.rectangle((gx + 1, gy + 1, (gx + 1) + (1) - 1, (gy + 1) + (15) - 1), fill=(34, 78, 96, 255))
            d.rectangle((gx + 13, gy + 3, (gx + 13) + (2) - 1, (gy + 3) + (2) - 1), fill=(60, 122, 140, 255))
            if rng.random() < 0.22:
                d.line([(gx + 5, gy + 9), (gx + 8, gy + 11)], fill=(14, 39, 52, 255))
    return im


def tile_wall_plate():
    im, d = new_tile()
    rng = random.Random(707)
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (64) - 1), fill=(14, 32, 47, 255))
    d.rectangle((52, 0, (52) + (12) - 1, (0) + (64) - 1), fill=(9, 22, 35, 255))
    d.rectangle((54, 0, (54) + (2) - 1, (0) + (64) - 1), fill=(20, 44, 63, 255))
    d.rectangle((0, 8, (0) + (64) - 1, (8) + (1) - 1), fill=(6, 15, 24, 255))
    d.rectangle((0, 9, (0) + (64) - 1, (9) + (1) - 1), fill=(24, 52, 74, 255))
    for y in range(16, 60, 10):
        for x in (6, 20, 34, 46):
            d.point((x, y), fill=STEEL_HI)
            d.point((x + 1, y + 1), fill=INK)
    speckle(d, rng, 4, 14, 48, 58, 12, [(10, 25, 38, 255), (22, 48, 67, 255)])
    # amber stroke marks
    d.line([(38, 30), (48, 34)], fill=(96, 62, 24, 255), width=2)
    return im


def tile_glass(cracked=False):
    im, d = new_tile()
    rng = random.Random(808 if not cracked else 809)
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (64) - 1), fill=(8, 24, 38, 255))
    # interior gradient rows
    for y in range(64):
        t = 1 - y / 63
        c = (int(8 + 10 * t), int(24 + 20 * t), int(38 + 24 * t), 255)
        d.line([(0, y), (63, y)], fill=c)
    # diagonal reflections
    for (x0, w, a) in [(10, 10, 255), (26, 4, 255), (44, 14, 255)]:
        col = (30, 78, 102, 170) if a == 255 else (24, 62, 84, 150)
        d.polygon([(x0, 0), (x0 + w, 0), (x0 + w - 26, 64), (x0 - 26, 64)], fill=col)
    # faint condensation dots
    speckle(d, rng, 4, 4, 60, 60, 16, [(18, 48, 66, 255), (12, 34, 50, 255)])
    if cracked:
        d.line([(18, 6), (28, 22), (24, 34), (36, 47), (32, 58)], fill=(160, 226, 240, 255))
        d.line([(28, 22), (44, 26)], fill=(108, 178, 200, 255))
        d.line([(24, 34), (12, 40)], fill=(108, 178, 200, 255))
    # border
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (2) - 1), fill=(5, 13, 21, 255))
    d.rectangle((0, 62, (0) + (64) - 1, (62) + (2) - 1), fill=(5, 13, 21, 255))
    d.rectangle((0, 0, (0) + (2) - 1, (0) + (64) - 1), fill=(5, 13, 21, 255))
    d.rectangle((62, 0, (62) + (2) - 1, (0) + (64) - 1), fill=(5, 13, 21, 255))
    d.rectangle((2, 2, (2) + (60) - 1, (2) + (1) - 1), fill=(40, 92, 116, 255))
    return im


def tile_mesh():
    im, d = new_tile()
    for k in range(-64, 128, 8):
        d.line([(k, 0), (k + 64, 64)], fill=(10, 24, 36, 255), width=2)
        d.line([(k, 0), (k + 64, 64)], fill=(30, 68, 90, 255), width=1)
        d.line([(k, 0), (k - 64, 64)], fill=(10, 24, 36, 255), width=2)
        d.line([(k, 0), (k - 64, 64)], fill=(30, 68, 90, 255), width=1)
    # erase outside frame with transparent
    mask = Image.new("L", (64, 64), 0)
    ImageDraw.Draw(mask).rectangle((0, 0, 63, 63), fill=255)
    border = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    bd = ImageDraw.Draw(border)
    bd.rectangle((0, 0, 63, 3), fill=STEEL_MID)
    bd.rectangle((0, 60, 63, 63), fill=STEEL_DK)
    bd.rectangle((0, 0, 3, 63), fill=STEEL)
    bd.rectangle((60, 0, 63, 63), fill=STEEL_DK)
    im = Image.alpha_composite(im, border)
    return im


# ---------------------------------------------------------------------------
# overlay tiles: pipes, cables, hazard, lamps
# ---------------------------------------------------------------------------
def tile_pipe_h(thick=True):
    im, d = new_tile()
    if thick:
        y0, y1 = 17, 47
        d.rectangle((0, y0, (0) + (64) - 1, (y0) + (1) - 1), fill=(3, 8, 13, 255))
        d.rectangle((0, y0 + 1, (0) + (64) - 1, (y0 + 1) + (3) - 1), fill=(44, 88, 112, 255))
        d.rectangle((0, y0 + 4, (0) + (64) - 1, (y0 + 4) + (3) - 1), fill=(32, 68, 90, 255))
        d.rectangle((0, y0 + 7, (0) + (64) - 1, (y0 + 7) + (8) - 1), fill=(24, 52, 72, 255))
        d.rectangle((0, y0 + 15, (0) + (64) - 1, (y0 + 15) + (6) - 1), fill=(17, 38, 55, 255))
        d.rectangle((0, y0 + 21, (0) + (64) - 1, (y0 + 21) + (5) - 1), fill=(12, 27, 42, 255))
        d.rectangle((0, y1 - 3, (0) + (64) - 1, (y1 - 3) + (3) - 1), fill=(8, 18, 29, 255))
        d.rectangle((0, y1 - 1, (0) + (64) - 1, (y1 - 1) + (1) - 1), fill=(3, 8, 13, 255))
        # specular dashes
        for x in range(4, 64, 16):
            d.rectangle((x, y0 + 5, (x) + (9) - 1, (y0 + 5) + (1) - 1), fill=(92, 158, 184, 255))
        # clamp ring
        d.rectangle((25, y0 - 4, (25) + (14) - 1, (y0 - 4) + (38) - 1), fill=(8, 18, 29, 255))
        d.rectangle((27, y0 - 2, (27) + (10) - 1, (y0 - 2) + (34) - 1), fill=(34, 74, 100, 255))
        d.rectangle((27, y0 - 2, (27) + (10) - 1, (y0 - 2) + (2) - 1), fill=(86, 152, 180, 255))
        d.rectangle((27, y0 + 6, (27) + (2) - 1, (y0 + 6) + (18) - 1), fill=(58, 118, 148, 255))
        rivet(d, 31, y0 + 2)
        rivet(d, 31, y0 + 24)
        d.rectangle((10, y0 + 15, (10) + (4) - 1, (y0 + 15) + (2) - 1), fill=(8, 18, 29, 255))
    else:
        d.rectangle((0, 27, (0) + (64) - 1, (27) + (1) - 1), fill=(3, 8, 13, 255))
        d.rectangle((0, 28, (0) + (64) - 1, (28) + (2) - 1), fill=(58, 112, 140, 255))
        d.rectangle((0, 30, (0) + (64) - 1, (30) + (4) - 1), fill=(30, 66, 88, 255))
        d.rectangle((0, 34, (0) + (64) - 1, (34) + (3) - 1), fill=(16, 37, 53, 255))
        d.rectangle((0, 37, (0) + (64) - 1, (37) + (1) - 1), fill=(3, 8, 13, 255))
        for x in (12, 44):
            d.rectangle((x, 25, (x) + (5) - 1, (25) + (16) - 1), fill=(8, 18, 29, 255))
            d.rectangle((x + 1, 26, (x + 1) + (3) - 1, (26) + (14) - 1), fill=(40, 86, 112, 255))
            d.rectangle((x + 1, 26, (x + 1) + (3) - 1, (26) + (1) - 1), fill=(92, 158, 184, 255))
    return im


def tile_pipe_v():
    im, d = new_tile()
    x0, x1 = 19, 45
    d.rectangle((x0, 0, (x0) + (1) - 1, (0) + (64) - 1), fill=(3, 8, 13, 255))
    d.rectangle((x0 + 1, 0, (x0 + 1) + (3) - 1, (0) + (64) - 1), fill=(44, 88, 112, 255))
    d.rectangle((x0 + 4, 0, (x0 + 4) + (3) - 1, (0) + (64) - 1), fill=(32, 68, 90, 255))
    d.rectangle((x0 + 7, 0, (x0 + 7) + (8) - 1, (0) + (64) - 1), fill=(24, 52, 72, 255))
    d.rectangle((x0 + 15, 0, (x0 + 15) + (6) - 1, (0) + (64) - 1), fill=(17, 38, 55, 255))
    d.rectangle((x0 + 21, 0, (x0 + 21) + (4) - 1, (0) + (64) - 1), fill=(12, 27, 42, 255))
    d.rectangle((x1 - 2, 0, (x1 - 2) + (2) - 1, (0) + (64) - 1), fill=(8, 18, 29, 255))
    for y in range(6, 64, 16):
        d.rectangle((x0 + 5, y, (x0 + 5) + (1) - 1, (y) + (9) - 1), fill=(92, 158, 184, 255))
    # clamp
    d.rectangle((x0 - 4, 25, (x0 - 4) + (34) - 1, (25) + (13) - 1), fill=(8, 18, 29, 255))
    d.rectangle((x0 - 2, 27, (x0 - 2) + (30) - 1, (27) + (9) - 1), fill=(34, 74, 100, 255))
    d.rectangle((x0 - 2, 27, (x0 - 2) + (2) - 1, (27) + (9) - 1), fill=(86, 152, 180, 255))
    rivet(d, x0 + 4, 31)
    rivet(d, x0 + 22, 31)
    return im


def tile_cable_h():
    im, d = new_tile()
    cables = [
        (8, (8, 17, 28, 255), (26, 48, 66, 255), 4),
        (22, (35, 24, 58, 255), (132, 104, 200, 255), 3),
        (36, (10, 19, 30, 255), (38, 70, 94, 255), 3),
        (50, (58, 38, 14, 255), (214, 140, 58, 255), 2),
    ]
    for (y, base, hi, h) in cables:
        for x in range(64):
            wob = int(round(math.sin((x + y) / 64 * math.pi * 2) * 1.5))
            d.rectangle((0, 0, (0) + (1) - 1, (0) + (1) - 1), fill=(0, 0, 0, 0))
            d.rectangle((x, y + wob, x, y + wob + h - 1), fill=base)
            d.point((x, y + wob), fill=hi)
    # clips
    for x in (8, 52):
        d.rectangle((x, 4, (x) + (4) - 1, (4) + (54) - 1), fill=(10, 21, 32, 255))
        d.rectangle((x, 4, (x) + (1) - 1, (4) + (54) - 1), fill=(52, 108, 136, 255))
        d.rectangle((x + 1, 6, (x + 1) + (2) - 1, (6) + (2) - 1), fill=STEEL_RIM)
        d.rectangle((x + 1, 30, (x + 1) + (2) - 1, (30) + (2) - 1), fill=STEEL_RIM)
    return im


def draw_hazard_strip(d, x, y, w, h, stripe=8, flip=False):
    """Diagonal yellow/black hazard stripes inside a w x h rect."""
    d.rectangle((x, y, x + w - 1, y + h - 1), fill=(14, 12, 8, 255))
    tmp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    for k in range(-h - w, w + h, stripe * 2):
        pts = [(k, h), (k + stripe, h), (k + stripe + h, 0), (k + h, 0)]
        if flip:
            pts = [(w - px, py) for px, py in pts]
        td.polygon(pts, fill=AMBER)
        pts2 = [(k, h), (k + 2, h), (k + 2 + h, 0), (k + h, 0)]
        if flip:
            pts2 = [(w - px, py) for px, py in pts2]
        td.polygon(pts2, fill=AMBER_HI)
    d._image.paste(tmp, (x, y), tmp)


def tile_hazard():
    im, d = new_tile()
    # draw stripes directly on the tile
    d.rectangle((0, 0, 63, 63), fill=(13, 12, 10, 255))
    for k in range(-64, 128, 16):
        pts = [(k, 64), (k + 8, 64), (k + 8 + 64, 0), (k + 64, 0)]
        d.polygon(pts, fill=AMBER)
        d.line([(k + 1, 64), (k + 65, 0)], fill=AMBER_HI)
    d.rectangle((0, 0, 63, 2), fill=(6, 6, 6, 255))
    d.rectangle((0, 61, 63, 63), fill=(6, 6, 6, 255))
    d.rectangle((0, 3, 63, 3), fill=(255, 226, 150, 255))
    return im


def tile_hazard_top():
    im, d = new_tile()
    tmp = Image.new("RGBA", (64, 16), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    td.rectangle((0, 0, 63, 15), fill=(13, 12, 10, 255))
    for k in range(-16, 80, 16):
        td.polygon([(k, 16), (k + 8, 16), (k + 8 + 14, 1), (k + 14, 1)], fill=AMBER)
        td.line([(k + 1, 15), (k + 15, 1)], fill=AMBER_HI)
    td.rectangle((0, 0, 63, 1), fill=(6, 6, 6, 255))
    td.rectangle((0, 13, 63, 15), fill=(6, 6, 6, 255))
    im.paste(tmp, (0, 48), tmp)
    return im


def tile_lamp(color, color_hi, housing=STEEL):
    im, d = new_tile()
    # wall bracket
    d.rectangle((6, 28, (6) + (52) - 1, (28) + (12) - 1), fill=(8, 18, 29, 255))
    d.rectangle((8, 29, (8) + (48) - 1, (29) + (10) - 1), fill=housing)
    d.rectangle((8, 29, (8) + (48) - 1, (29) + (2) - 1), fill=(78, 144, 172, 255))
    # lamp body
    d.rectangle((14, 22, (14) + (36) - 1, (22) + (20) - 1), fill=(6, 14, 22, 255))
    d.rectangle((16, 24, (16) + (32) - 1, (24) + (16) - 1), fill=color)
    d.rectangle((18, 26, (18) + (28) - 1, (26) + (4) - 1), fill=color_hi)
    d.rectangle((18, 40, (18) + (28) - 1, (40) + (2) - 1), fill=(10, 22, 34, 255))
    # guard bars
    for x in (20, 31, 42):
        d.rectangle((x, 23, (x) + (2) - 1, (23) + (18) - 1), fill=(8, 18, 29, 255))
    for (x, y) in [(10, 31), (52, 31)]:
        rivet(d, x, y)
    return im


# ---------------------------------------------------------------------------
# ceiling tiles
# ---------------------------------------------------------------------------
def tile_ceil_a():
    im, d = new_tile()
    rng = random.Random(901)
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (64) - 1), fill=(9, 19, 30, 255))
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (4) - 1), fill=(5, 11, 19, 255))
    # recessed panels
    for gx in (4, 36):
        d.rectangle((gx, 10, (gx) + (24) - 1, (10) + (44) - 1), fill=(12, 26, 40, 255))
        d.rectangle((gx, 10, (gx) + (24) - 1, (10) + (2) - 1), fill=(6, 14, 23, 255))
        d.rectangle((gx, 52, (gx) + (24) - 1, (52) + (2) - 1), fill=(22, 46, 64, 255))
        d.rectangle((gx, 12, (gx) + (1) - 1, (12) + (40) - 1), fill=(20, 42, 60, 255))
        d.rectangle((gx + 23, 12, (gx + 23) + (1) - 1, (12) + (40) - 1), fill=(6, 14, 23, 255))
    d.rectangle((0, 60, (0) + (64) - 1, (60) + (4) - 1), fill=(16, 36, 52, 255))
    d.rectangle((0, 63, (0) + (64) - 1, (63) + (1) - 1), fill=(34, 74, 98, 255))
    for (x, y) in [(2, 8), (60, 8), (2, 56), (60, 56)]:
        rivet(d, x, y)
    speckle(d, rng, 4, 8, 60, 56, 8, [(14, 30, 46, 255), (7, 16, 27, 255)])
    return im


def tile_ceil_b():
    im, d = new_tile()
    rng = random.Random(902)
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (64) - 1), fill=(11, 23, 36, 255))
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (4) - 1), fill=(5, 11, 19, 255))
    # big horizontal beam
    d.rectangle((0, 8, (0) + (64) - 1, (8) + (9) - 1), fill=(6, 14, 23, 255))
    d.rectangle((0, 8, (0) + (64) - 1, (8) + (2) - 1), fill=(30, 64, 86, 255))
    d.rectangle((0, 15, (0) + (64) - 1, (15) + (2) - 1), fill=(4, 9, 15, 255))
    for x in range(6, 64, 14):
        rivet(d, x, 11)
    # conduit run
    d.rectangle((0, 30, (0) + (64) - 1, (30) + (4) - 1), fill=(7, 16, 26, 255))
    d.rectangle((0, 30, (0) + (64) - 1, (30) + (1) - 1), fill=(40, 82, 106, 255))
    d.rectangle((0, 44, (0) + (64) - 1, (44) + (2) - 1), fill=(4, 9, 15, 255))
    d.rectangle((0, 60, (0) + (64) - 1, (60) + (4) - 1), fill=(16, 36, 52, 255))
    d.rectangle((0, 63, (0) + (64) - 1, (63) + (1) - 1), fill=(34, 74, 98, 255))
    speckle(d, rng, 2, 20, 62, 58, 10, [(15, 32, 47, 255), (7, 16, 26, 255)])
    return im


def tile_ceil_light():
    im, d = new_tile()
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (64) - 1), fill=(8, 17, 27, 255))
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (4) - 1), fill=(5, 11, 19, 255))
    # housing
    d.rectangle((2, 20, (2) + (60) - 1, (20) + (26) - 1), fill=(5, 12, 20, 255))
    d.rectangle((4, 22, (4) + (56) - 1, (22) + (22) - 1), fill=(16, 36, 52, 255))
    d.rectangle((4, 22, (4) + (56) - 1, (22) + (2) - 1), fill=(58, 112, 138, 255))
    # diffuser: rows fading out
    d.rectangle((6, 25, (6) + (52) - 1, (25) + (16) - 1), fill=(44, 88, 112, 255))
    d.rectangle((8, 27, (8) + (48) - 1, (27) + (12) - 1), fill=(96, 190, 214, 255))
    d.rectangle((10, 29, (10) + (44) - 1, (29) + (8) - 1), fill=(176, 236, 246, 255))
    d.rectangle((14, 31, (14) + (36) - 1, (31) + (4) - 1), fill=(234, 252, 255, 255))
    # end caps
    d.rectangle((4, 22, (4) + (4) - 1, (22) + (22) - 1), fill=(28, 62, 84, 255))
    d.rectangle((56, 22, (56) + (4) - 1, (22) + (22) - 1), fill=(10, 24, 38, 255))
    # floor-end trim of ceiling tile
    d.rectangle((0, 60, (0) + (64) - 1, (60) + (4) - 1), fill=(16, 36, 52, 255))
    d.rectangle((0, 63, (0) + (64) - 1, (63) + (1) - 1), fill=(40, 86, 112, 255))
    # faint glow spill inside the tile
    for (y, c) in [(18, (44, 88, 112, 70)), (19, (44, 88, 112, 40)), (48, (44, 88, 112, 50)), (50, (44, 88, 112, 25))]:
        d.rectangle((0, y, (0) + (64) - 1, (y) + (1) - 1), fill=(8, 17, 27, 255))
    return im


def tile_ceil_vent():
    im, d = new_tile()
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (64) - 1), fill=(9, 19, 30, 255))
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (4) - 1), fill=(5, 11, 19, 255))
    d.rectangle((6, 12, (6) + (52) - 1, (12) + (44) - 1), fill=(5, 12, 20, 255))
    d.rectangle((8, 14, (8) + (48) - 1, (14) + (40) - 1), fill=(15, 34, 50, 255))
    for i in range(6):
        y = 17 + i * 6
        d.rectangle((10, y, (10) + (44) - 1, (y) + (3) - 1), fill=(3, 8, 14, 255))
        d.rectangle((10, y + 3, (10) + (44) - 1, (y + 3) + (2) - 1), fill=(31, 68, 92, 255))
    d.rectangle((30, 14, (30) + (4) - 1, (14) + (40) - 1), fill=(13, 29, 44, 255))
    d.rectangle((30, 14, (30) + (1) - 1, (14) + (40) - 1), fill=(48, 96, 124, 255))
    d.rectangle((0, 60, (0) + (64) - 1, (60) + (4) - 1), fill=(16, 36, 52, 255))
    d.rectangle((0, 63, (0) + (64) - 1, (63) + (1) - 1), fill=(34, 74, 98, 255))
    return im


def tile_ceil_pipe():
    base = tile_ceil_a()
    pipe = tile_pipe_h(False)
    # shift the thin pipe down a little
    out = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    out.alpha_composite(base)
    out.alpha_composite(pipe, (0, 14))
    return out


def tile_ceil_damaged():
    im, d = new_tile()
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (64) - 1), fill=(8, 17, 27, 255))
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (4) - 1), fill=(5, 11, 19, 255))
    # jagged hole
    pts = [(6, 14), (20, 10), (40, 12), (56, 16), (58, 34), (46, 46), (30, 40), (16, 50), (8, 38)]
    d.polygon(pts, fill=(3, 6, 11, 255))
    d.line(pts + [pts[0]], fill=(30, 64, 86, 255))
    # inner broken edges
    d.line([(6, 14), (20, 10), (14, 16)], fill=(66, 128, 154, 255))
    d.line([(56, 16), (58, 34)], fill=(48, 98, 124, 255))
    # dangling cables
    for (x, y0, y1, c) in [(22, 22, 52, (36, 80, 104, 255)), (30, 18, 58, (150, 38, 96, 255)), (38, 22, 50, (52, 108, 134, 255)), (45, 26, 44, (214, 140, 58, 255))]:
        for y in range(y0, y1):
            wob = int(round(math.sin((y - y0) * 0.35) * 2))
            d.point((x + wob, y), fill=c)
            d.point((x + wob + 1, y), fill=(8, 17, 27, 255))
        d.rectangle((x + int(round(math.sin((y1 - y0) * 0.35) * 2)) - 1, y1, x + int(round(math.sin((y1 - y0) * 0.35) * 2)) + 2, y1 + 2), fill=AMBER_HI)
    d.rectangle((0, 60, (0) + (64) - 1, (60) + (4) - 1), fill=(16, 36, 52, 255))
    d.rectangle((0, 63, (0) + (64) - 1, (63) + (1) - 1), fill=(34, 74, 98, 255))
    return im


def tile_trim_floor():
    im, d = new_tile()
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (2) - 1), fill=(72, 136, 162, 255))
    d.rectangle((0, 2, (0) + (64) - 1, (2) + (2) - 1), fill=(40, 84, 108, 255))
    d.rectangle((0, 4, (0) + (64) - 1, (4) + (12) - 1), fill=(20, 44, 62, 255))
    d.rectangle((0, 16, (0) + (64) - 1, (16) + (2) - 1), fill=(7, 16, 26, 255))
    for x in (6, 30, 54):
        rivet(d, x, 8)
    return im


def tile_trim_top():
    im, d = new_tile()
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (14) - 1), fill=(13, 29, 44, 255))
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (2) - 1), fill=(40, 86, 112, 255))
    d.rectangle((0, 2, (0) + (64) - 1, (2) + (2) - 1), fill=(24, 52, 72, 255))
    d.rectangle((0, 12, (0) + (64) - 1, (12) + (2) - 1), fill=(6, 14, 23, 255))
    d.rectangle((0, 14, (0) + (64) - 1, (14) + (1) - 1), fill=(24, 52, 72, 255))
    return im


def tile_grate():
    im, d = new_tile()
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (64) - 1), fill=(11, 25, 38, 255))
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (2) - 1), fill=(52, 104, 130, 255))
    d.rectangle((3, 4, (3) + (58) - 1, (4) + (56) - 1), fill=(5, 11, 18, 255))
    for x in range(7, 60, 8):
        d.rectangle((x, 6, (x) + (4) - 1, (6) + (52) - 1), fill=(2, 5, 9, 255))
        d.rectangle((x - 1, 6, (x - 1) + (1) - 1, (6) + (52) - 1), fill=(38, 82, 106, 255))
    d.rectangle((3, 58, (3) + (58) - 1, (58) + (2) - 1), fill=(24, 52, 72, 255))
    return im


def tile_sign_plate():
    im, d = new_tile()
    d.rectangle((2, 8, (2) + (60) - 1, (8) + (48) - 1), fill=(6, 14, 23, 255))
    d.rectangle((4, 10, (4) + (56) - 1, (10) + (44) - 1), fill=(12, 28, 42, 255))
    d.rectangle((4, 10, (4) + (56) - 1, (10) + (2) - 1), fill=(58, 116, 142, 255))
    d.rectangle((4, 10, (4) + (2) - 1, (10) + (44) - 1), fill=(36, 78, 102, 255))
    d.rectangle((4, 52, (4) + (56) - 1, (52) + (2) - 1), fill=(6, 14, 23, 255))
    d.rectangle((58, 10, (58) + (2) - 1, (10) + (44) - 1), fill=(6, 14, 23, 255))
    for (x, y) in [(7, 13), (54, 13), (7, 48), (54, 48)]:
        rivet(d, x, y)
    return im


# ---------------------------------------------------------------------------
# slabs (floor) and underfloor
# ---------------------------------------------------------------------------
def slab_body(d, x0, x1, hazard=False, grate=False, light=False):
    # top walking surface
    d.rectangle((x0, 0, x1, 3), fill=(150, 232, 244, 255) if not hazard else AMBER_HI)
    d.rectangle((x0, 0, x1, 1), fill=(214, 248, 255, 255) if not hazard else (255, 240, 190, 255))
    if hazard:
        tmp = Image.new("RGBA", (x1 - x0 + 1, 10), (0, 0, 0, 0))
        td = ImageDraw.Draw(tmp)
        td.rectangle((0, 0, x1 - x0, 9), fill=(13, 12, 10, 255))
        for k in range(-14, 90, 16):
            td.polygon([(k, 10), (k + 8, 10), (k + 16, 0), (k + 8, 0)], fill=AMBER)
            td.line([(k + 6, 0), (k + 14, 8)], fill=AMBER_HI)
        d._image.paste(tmp, (x0, 4), tmp)
        d.rectangle((x0, 4, x1, 4), fill=(140, 90, 30, 255))
        d.rectangle((x0, 14, x1, 15), fill=(5, 10, 16, 255))
    else:
        # deck strip under the rim
        d.rectangle((x0, 4, x1, 9), fill=(30, 68, 94, 255))
        d.rectangle((x0, 4, x1, 4), fill=(58, 116, 144, 255))
        for x in range(x0 + 4, x1 - 2, 10):
            d.rectangle((x, 6, x + 5, 7), fill=(22, 52, 74, 255))
            d.point((x, 6), fill=(74, 138, 164, 255))
        d.rectangle((x0, 9, x1, 11), fill=(5, 10, 16, 255))
    # body
    d.rectangle((x0, 12, x1, 55), fill=SLAB_BODY)
    d.rectangle((x0, 12, x1, 13), fill=(18, 40, 58, 255))
    # panel seams every 32
    for x in range(x0, x1 + 1, 32):
        d.rectangle((x, 14, x + 1, 55), fill=(4, 9, 15, 255))
        if x + 2 <= x1:
            d.rectangle((x + 2, 14, x + 2, 55), fill=(20, 44, 62, 255))
    # inner recessed panels
    for x in range(x0 + 6, x1 - 12, 32):
        d.rectangle((x, 18, x + 18, 44), fill=(12, 27, 42, 255))
        d.rectangle((x, 18, x + 18, 19), fill=(22, 48, 68, 255))
        d.rectangle((x, 43, x + 18, 44), fill=(5, 11, 18, 255))
        rivet(d, x + 2, 22)
        rivet(d, x + 15, 22)
        rivet(d, x + 2, 39)
        rivet(d, x + 15, 39)
        if grate:
            d.rectangle((x + 4, 25, x + 14, 37), fill=(3, 6, 10, 255))
            for yy in range(27, 37, 3):
                d.rectangle((x + 5, yy, x + 13, yy), fill=(26, 104, 122, 255))
                d.point((x + 7, yy), fill=(120, 226, 240, 255))
                d.point((x + 11, yy), fill=(90, 200, 222, 255))
        elif light:
            d.rectangle((x + 3, 26, x + 15, 34), fill=(8, 18, 28, 255))
            d.rectangle((x + 5, 28, x + 13, 32), fill=(77, 225, 255, 255))
            d.rectangle((x + 6, 29, x + 12, 30), fill=(220, 250, 255, 255))
        else:
            # louvre slots
            for yy in (26, 30, 34, 38):
                d.rectangle((x + 4, yy, x + 14, yy), fill=(5, 11, 18, 255))
                d.rectangle((x + 4, yy + 1, x + 14, yy + 1), fill=(19, 42, 60, 255))
    # lower shadow / bevel
    d.rectangle((x0, 56, x1, 59), fill=(6, 14, 23, 255))
    d.rectangle((x0, 60, x1, 63), fill=(3, 7, 12, 255))
    for x in range(x0 + 8, x1 - 4, 24):
        d.point((x, 58), fill=(40, 78, 100, 255))


def tile_slab(kind):
    im, d = new_tile()
    if kind == "left":
        slab_body(d, 6, 63)
        # end cap
        d.rectangle((0, 0, (0) + (6) - 1, (0) + (64) - 1), fill=(5, 11, 18, 255))
        d.rectangle((2, 2, (2) + (3) - 1, (2) + (60) - 1), fill=(30, 68, 92, 255))
        d.rectangle((3, 4, (3) + (1) - 1, (4) + (56) - 1), fill=(70, 136, 164, 255))
        d.rectangle((0, 0, (0) + (6) - 1, (0) + (2) - 1), fill=(150, 232, 244, 255))
    elif kind == "right":
        slab_body(d, 0, 57)
        d.rectangle((58, 0, (58) + (6) - 1, (0) + (64) - 1), fill=(5, 11, 18, 255))
        d.rectangle((59, 2, (59) + (3) - 1, (2) + (60) - 1), fill=(30, 68, 92, 255))
        d.rectangle((59, 4, (59) + (1) - 1, (4) + (56) - 1), fill=(70, 136, 164, 255))
        d.rectangle((58, 0, (58) + (6) - 1, (0) + (2) - 1), fill=(150, 232, 244, 255))
    elif kind == "single":
        slab_body(d, 0, 63)
    else:
        slab_body(d, 0, 63, hazard=(kind == "hazard"), grate=(kind == "grate"), light=(kind == "light"))
    return im


def tile_under(kind):
    im, d = new_tile()
    rng = random.Random(hash(kind) & 0xffff)
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (64) - 1), fill=(5, 11, 18, 255))
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (6) - 1), fill=(2, 5, 9, 255))
    # concrete/navy blocks
    for gy in (6, 38):
        for gx in (0, 32):
            c = rng.choice([(8, 18, 29, 255), (9, 21, 33, 255), (7, 16, 26, 255)])
            d.rectangle((gx + 1, gy + 1, gx + 30, gy + 30), fill=c)
            d.rectangle((gx + 1, gy + 1, gx + 30, gy + 1), fill=(12, 27, 42, 255))
    if kind in ("b", "pipe"):
        d.rectangle((0, 20, (0) + (64) - 1, (20) + (9) - 1), fill=(6, 14, 23, 255))
        d.rectangle((0, 21, (0) + (64) - 1, (21) + (2) - 1), fill=(36, 76, 100, 255))
        d.rectangle((0, 23, (0) + (64) - 1, (23) + (3) - 1), fill=(18, 40, 58, 255))
        for x in (10, 42):
            d.rectangle((x, 18, (x) + (5) - 1, (18) + (13) - 1), fill=(8, 18, 29, 255))
            d.rectangle((x + 1, 19, (x + 1) + (3) - 1, (19) + (11) - 1), fill=(42, 88, 114, 255))
    if kind == "pipe":
        # glowing coolant line
        d.rectangle((0, 48, (0) + (64) - 1, (48) + (5) - 1), fill=(5, 12, 20, 255))
        d.rectangle((0, 49, (0) + (64) - 1, (49) + (3) - 1), fill=(26, 112, 140, 255))
        d.rectangle((0, 50, (0) + (64) - 1, (50) + (1) - 1), fill=(120, 230, 246, 255))
    if kind == "grate":
        for x in range(4, 64, 12):
            d.rectangle((x, 14, (x) + (5) - 1, (14) + (40) - 1), fill=(2, 5, 9, 255))
            d.rectangle((x + 1, 16, (x + 1) + (3) - 1, (16) + (36) - 1), fill=(20, 86, 104, 255))
            d.rectangle((x + 2, 18, (x + 2) + (1) - 1, (18) + (32) - 1), fill=(76, 190, 212, 255))
    if kind == "vent":
        d.rectangle((8, 16, (8) + (48) - 1, (16) + (32) - 1), fill=(4, 10, 17, 255))
        d.rectangle((8, 16, (8) + (48) - 1, (16) + (2) - 1), fill=(32, 68, 92, 255))
        for i in range(5):
            y = 21 + i * 5
            d.rectangle((12, y, (12) + (40) - 1, (y) + (2) - 1), fill=(2, 5, 9, 255))
            d.rectangle((12, y + 2, (12) + (40) - 1, (y + 2) + (1) - 1), fill=(24, 52, 72, 255))
    speckle(d, rng, 2, 6, 62, 60, 14, [(10, 22, 34, 255), (3, 8, 14, 255), (13, 29, 44, 255)])
    return im


def tile_bracket():
    im, d = new_tile()
    # steel T-bracket hanging under a slab
    d.rectangle((24, 0, (24) + (16) - 1, (0) + (46) - 1), fill=(6, 14, 23, 255))
    d.rectangle((26, 0, (26) + (12) - 1, (0) + (44) - 1), fill=(34, 74, 100, 255))
    d.rectangle((27, 0, (27) + (3) - 1, (0) + (44) - 1), fill=(86, 152, 180, 255))
    d.rectangle((35, 0, (35) + (3) - 1, (0) + (44) - 1), fill=(16, 38, 55, 255))
    d.rectangle((24, 40, (24) + (16) - 1, (40) + (6) - 1), fill=(8, 18, 29, 255))
    d.rectangle((25, 41, (25) + (14) - 1, (41) + (3) - 1), fill=(58, 118, 148, 255))
    # gusset feet
    d.polygon([(24, 24), (14, 40), (24, 40)], fill=(10, 24, 38, 255))
    d.polygon([(40, 24), (50, 40), (40, 40)], fill=(10, 24, 38, 255))
    d.line([(24, 25), (15, 39)], fill=(52, 108, 136, 255))
    d.line([(40, 25), (49, 39)], fill=(52, 108, 136, 255))
    d.rectangle((28, 46, (28) + (8) - 1, (46) + (6) - 1), fill=(8, 18, 29, 255))
    d.rectangle((29, 47, (29) + (6) - 1, (47) + (2) - 1), fill=(44, 90, 116, 255))
    return im


# ---------------------------------------------------------------------------
# row 3 utility tiles
# ---------------------------------------------------------------------------
def tile_fan():
    im, d = new_tile()
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (64) - 1), fill=(7, 16, 26, 255))
    d.ellipse((3, 3, 60, 60), fill=(4, 9, 15, 255), outline=(72, 136, 162, 255), width=2)
    d.ellipse((7, 7, 56, 56), fill=(11, 27, 41, 255))
    # blades
    cx, cy = 32, 32
    for a in range(0, 360, 60):
        rad = math.radians(a)
        pts = [(cx, cy)]
        for rr, da in [(22, -8), (23, 20), (10, 28)]:
            pts.append((cx + rr * math.cos(rad + math.radians(da)), cy + rr * math.sin(rad + math.radians(da))))
        d.polygon(pts, fill=(28, 62, 84, 255))
        d.line(pts[:2], fill=(70, 136, 162, 255))
    d.ellipse((cr := 26, cr, cr + 12, cr + 12), fill=(8, 18, 29, 255), outline=(96, 176, 205, 255), width=2)
    d.rectangle((30, 30, (30) + (4) - 1, (30) + (4) - 1), fill=(150, 220, 238, 255))
    return im


def tile_ladder():
    im, d = new_tile()
    for x in (14, 46):
        d.rectangle((x, 0, (x) + (4) - 1, (0) + (64) - 1), fill=(8, 18, 29, 255))
        d.rectangle((x + 1, 0, (x + 1) + (2) - 1, (0) + (64) - 1), fill=(52, 104, 130, 255))
        d.rectangle((x + 1, 0, (x + 1) + (1) - 1, (0) + (64) - 1), fill=(110, 184, 208, 255))
    for y in range(6, 64, 12):
        d.rectangle((14, y, (14) + (36) - 1, (y) + (5) - 1), fill=(8, 18, 29, 255))
        d.rectangle((15, y + 1, (15) + (34) - 1, (y + 1) + (3) - 1), fill=(58, 116, 142, 255))
        d.rectangle((16, y + 1, (16) + (32) - 1, (y + 1) + (1) - 1), fill=(120, 190, 214, 255))
    return im


def tile_hazard_vert():
    im, d = new_tile()
    tmp = Image.new("RGBA", (14, 64), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    td.rectangle((0, 0, 13, 63), fill=(13, 12, 10, 255))
    for k in range(-70, 70, 16):
        td.polygon([(0, k), (13, k + 13), (13, k + 21), (0, k + 8)], fill=AMBER)
        td.line([(1, k + 1), (12, k + 12)], fill=AMBER_HI)
    im.paste(tmp, (0, 0), tmp)
    return im


def tile_cable_floor():
    im, d = new_tile()
    for (y, base, hi, w) in [(46, (8, 17, 28, 255), (34, 66, 90, 255), 4), (53, (46, 30, 14, 255), (190, 126, 52, 255), 2)]:
        for x in range(0, 64):
            wy = y + int(round(math.sin(x / 64 * math.pi * 2) * 1.2))
            d.rectangle((x, wy, x, wy + w - 1), fill=base)
            d.point((x, wy), fill=hi)
    d.rectangle((20, 42, (20) + (6) - 1, (42) + (18) - 1), fill=(10, 22, 34, 255))
    d.rectangle((21, 43, (21) + (4) - 1, (43) + (2) - 1), fill=(86, 152, 180, 255))
    return im


def tile_plate_rivets():
    im, d = new_tile()
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (64) - 1), fill=(17, 39, 56, 255))
    d.rectangle((0, 0, (0) + (64) - 1, (0) + (2) - 1), fill=(34, 74, 100, 255))
    d.rectangle((0, 62, (0) + (64) - 1, (62) + (2) - 1), fill=(7, 16, 26, 255))
    for y in (8, 56):
        for x in range(6, 60, 8):
            rivet(d, x, y)
    d.rectangle((8, 18, (8) + (48) - 1, (18) + (28) - 1), fill=(13, 31, 47, 255))
    d.rectangle((8, 18, (8) + (48) - 1, (18) + (1) - 1), fill=(30, 66, 90, 255))
    d.rectangle((8, 45, (8) + (48) - 1, (45) + (1) - 1), fill=(7, 16, 26, 255))
    return im


def tile_glass_dirty():
    im = tile_glass(False)
    d = ImageDraw.Draw(im)
    rng = random.Random(810)
    speckle(d, rng, 6, 6, 58, 58, 40, [(22, 52, 68, 255), (16, 40, 56, 255), (30, 66, 84, 255)])
    for (x0, y) in [(10, 48), (30, 54), (46, 40)]:
        d.line([(x0, y), (x0 + 8, y - 3), (x0 + 13, y + 1)], fill=(46, 104, 124, 255))
    return im


def tile_floor_drain():
    im, d = new_tile()
    slab_body(d, 0, 63)
    # central drain cover
    d.rectangle((14, 18, (14) + (36) - 1, (18) + (26) - 1), fill=(5, 11, 18, 255))
    d.rectangle((16, 20, (16) + (32) - 1, (20) + (22) - 1), fill=(16, 36, 52, 255))
    for i in range(5):
        y = 23 + i * 4
        d.rectangle((18, y, (18) + (28) - 1, (y) + (2) - 1), fill=(2, 5, 9, 255))
        d.rectangle((18, y + 2, (18) + (28) - 1, (y + 2) + (1) - 1), fill=(40, 82, 106, 255))
    for (x, y) in [(18, 22), (45, 22), (18, 39), (45, 39)]:
        rivet(d, x, y)
    return im


# ---------------------------------------------------------------------------
# assemble sheet
# ---------------------------------------------------------------------------
TILES = [
    # row 0 — walls & wall overlays
    ("wall_a", 0, 0, tile_wall_a, "wall", "seamless dark teal steel panel with maintenance tag"),
    ("wall_b", 1, 0, tile_wall_b, "wall", "alternate panel with slat vent and horizontal seam"),
    ("wall_rib", 2, 0, tile_wall_rib, "wall", "structural rib column with bright strip"),
    ("wall_pad", 3, 0, tile_wall_pad, "wall", "quilted violet acoustic padding"),
    ("wall_vent", 4, 0, tile_wall_vent, "wall", "large slatted wall grille"),
    ("wall_hatch", 5, 0, tile_wall_hatch, "wall", "service hatch with wheel handle and hazard triangle"),
    ("wall_tile", 6, 0, tile_wall_tile, "wall", "clean ceramic tiles for decon corridors"),
    ("wall_plate", 7, 0, tile_wall_plate, "wall", "riveted steel plate with side column"),
    ("pipe_h", 8, 0, lambda: tile_pipe_h(True), "overlay", "thick horizontal steel pipe with clamp"),
    ("pipe_v", 9, 0, tile_pipe_v, "overlay", "thick vertical steel pipe with clamp"),
    ("cable_h", 10, 0, tile_cable_h, "overlay", "four horizontal cable runs with wall clips"),
    ("hazard", 11, 0, tile_hazard, "trim", "full diagonal amber hazard stripes"),
    ("hazard_top", 12, 0, tile_hazard_top, "overlay", "thin hazard strip along the tile bottom"),
    ("glass_a", 13, 0, lambda: tile_glass(False), "glass", "dark observation glass with diagonal reflections"),
    ("glass_b", 14, 0, lambda: tile_glass(True), "glass", "cracked observation glass"),
    ("mesh", 15, 0, tile_mesh, "overlay", "wire mesh fence panel"),
    # row 1 — ceiling, trims, fixtures
    ("ceil_a", 0, 1, tile_ceil_a, "ceiling", "dark recessed ceiling panel"),
    ("ceil_b", 1, 1, tile_ceil_b, "ceiling", "ceiling with beam and conduit"),
    ("ceil_light", 2, 1, tile_ceil_light, "ceiling", "ceiling light fixture (lit)"),
    ("ceil_vent", 3, 1, tile_ceil_vent, "ceiling", "ceiling vent grille"),
    ("ceil_pipe", 4, 1, tile_ceil_pipe, "ceiling", "ceiling panel with thin pipe"),
    ("ceil_damaged", 5, 1, tile_ceil_damaged, "ceiling", "broken ceiling panel with dangling cables"),
    ("trim_floor", 6, 1, tile_trim_floor, "trim", "metallic skirt/baseboard trim"),
    ("trim_top", 7, 1, tile_trim_top, "trim", "crown trim"),
    ("grate", 8, 1, tile_grate, "floor", "floor vent grate"),
    ("sign_plate", 9, 1, tile_sign_plate, "sign", "framed sign plate"),
    ("lamp_cyan", 10, 1, lambda: tile_lamp(CYAN, WHITE), "fixture", "cyan wall light fixture"),
    ("lamp_pink", 11, 1, lambda: tile_lamp(PINK, (255, 190, 220, 255)), "fixture", "pink emergency light fixture"),
    ("lamp_violet", 12, 1, lambda: tile_lamp(VIOLET, (224, 212, 255, 255)), "fixture", "violet wall light fixture"),
    ("lamp_amber", 13, 1, lambda: tile_lamp(AMBER, AMBER_HI), "fixture", "amber wall light fixture"),
    ("hazard_vert", 14, 1, tile_hazard_vert, "overlay", "vertical hazard strip (14px)"),
    ("plate_rivets", 15, 1, tile_plate_rivets, "wall", "riveted plate with inset panel"),
    # row 2 — slabs & underfloor
    ("slab_left", 0, 2, lambda: tile_slab("left"), "slab", "floor slab left cap"),
    ("slab_mid_a", 1, 2, lambda: tile_slab("mid"), "slab", "floor slab mid (louvres)"),
    ("slab_mid_b", 2, 2, lambda: tile_slab("mid_b"), "slab", "floor slab mid alternate"),
    ("slab_right", 3, 2, lambda: tile_slab("right"), "slab", "floor slab right cap"),
    ("slab_grate", 4, 2, lambda: tile_slab("grate"), "slab", "floor slab with glowing grate"),
    ("slab_light", 5, 2, lambda: tile_slab("light"), "slab", "floor slab with cyan light bar"),
    ("slab_hazard", 6, 2, lambda: tile_slab("hazard"), "slab", "floor slab with hazard top band"),
    ("slab_single", 7, 2, lambda: tile_slab("single"), "slab", "single-tile floor slab"),
    ("under_a", 8, 2, lambda: tile_under("a"), "under", "dark underfloor foundation"),
    ("under_b", 9, 2, lambda: tile_under("b"), "under", "underfloor with pipe"),
    ("under_pipe", 10, 2, lambda: tile_under("pipe"), "under", "underfloor with glowing coolant pipe"),
    ("under_grate", 11, 2, lambda: tile_under("grate"), "under", "underfloor with glowing light slits"),
    ("under_vent", 12, 2, lambda: tile_under("vent"), "under", "underfloor with vent grille"),
    ("bracket", 13, 2, tile_bracket, "overlay", "steel hanging bracket"),
    ("floor_drain", 14, 2, tile_floor_drain, "slab", "floor slab with drain cover"),
    ("slab_mid_b2", 15, 2, lambda: tile_slab("mid_b"), "slab", "floor slab mid alternate repeat"),
    # row 3 — utility
    ("fan", 0, 3, tile_fan, "fixture", "extraction fan"),
    ("ladder", 1, 3, tile_ladder, "overlay", "vertical maintenance ladder"),
    ("cable_floor", 2, 3, tile_cable_floor, "overlay", "loose cables lying along the floor"),
    ("glass_dirty", 3, 3, tile_glass_dirty, "glass", "condensation-misted observation glass"),
]


def main():
    sheet = Image.new("RGBA", (COLS * TILE, ROWS * TILE), (0, 0, 0, 0))
    meta = {}
    for index, (name, col, row, fn, tag, note) in enumerate(TILES):
        im = fn()
        assert im.size == (TILE, TILE), name
        sheet.paste(im, (col * TILE, row * TILE))
        meta[name] = {
            "index": index, "col": col, "row": row, "x": col * TILE, "y": row * TILE,
            "w": TILE, "h": TILE, "tag": tag, "note": note,
        }
    sheet.save(HERE / "lab_tileset.png")
    doc = {
        "name": "genesis_lab_tileset",
        "game": "ReBourne - Level 1 Lab Escape (Genesis Lab)",
        "source": "Procedural pixel art generated by build_tileset.py (PIL)",
        "image": "lab_tileset.png",
        "tile_size": TILE, "columns": COLS, "rows": ROWS,
        "sheet_width": COLS * TILE, "sheet_height": ROWS * TILE,
        "palette": {
            "ink": "#050a10", "wall_dark": "#08131e", "wall_mid": "#0f2130", "wall_light": "#152e41",
            "steel": "#183448", "cyan": "#4de1ff", "teal": "#58f0d0", "pink": "#ff4d9d",
            "violet": "#9d7bff", "amber": "#ffb347", "orange": "#ff7a2a", "white": "#eaf6ff",
        },
        "tiles": meta,
    }
    (HERE / "lab_tiles.json").write_text(json.dumps(doc, indent=2))

    # quick preview: one bay of wall + floor for a feel check
    prev = Image.new("RGBA", (1280, 480), (5, 10, 16, 255))
    def stamp(name, x, y):
        t = meta[name]
        prev.alpha_composite(sheet.crop((t["x"], t["y"], t["x"] + 64, t["y"] + 64)), (x, y))
    # wall field
    for row in range(5):
        for col in range(20):
            y = 40 + row * 64
            if row == 4:
                nm = "slab_left" if col == 0 else ("slab_right" if col == 19 else ("slab_grate" if col % 7 == 3 else ("slab_mid_b" if col % 2 else "slab_mid_a")))
            elif row == 0:
                nm = "ceil_light" if col in (4, 12) else ("ceil_b" if col % 3 == 1 else "ceil_a")
            else:
                nm = "wall_a" if col % 4 != 2 else "wall_rib"
            stamp(nm, col * 64, y)
    # overlays
    for col in range(20):
        if col not in (4, 12):
            stamp("ceil_pipe" if col % 2 == 0 else "ceil_b", col * 64, 40)
    for col in range(20):
        stamp("cable_h" if col % 2 == 0 else "pipe_h", col * 64, 40 + 3 * 64)
    for col in range(1, 19):
        stamp("under_a" if col % 5 else "under_pipe", col * 64, 40 + 5 * 64)
    prev.convert("RGB").save(HERE / "preview_lab.png")
    print("tiles:", len(TILES), "sheet:", sheet.size)


if __name__ == "__main__":
    main()
