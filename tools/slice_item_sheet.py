#!/usr/bin/env python3
"""Cut the three level pickups out of the green-screen healing item sheet."""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'assets_source', 'Pixel_art_healing_items_sprite_ad038897.jpg')
OUT = os.path.join(ROOT, 'assets', 'new_enemies', 'items')
COLS, ROWS = 10, 6

# (name, column, row) - medkit, energy can, burger, red/pink potions.
ITEMS = [
    ('medkit', 0, 0), ('energy', 0, 3), ('burger', 0, 4),
    ('health_potion', 0, 2), ('energy_potion', 2, 2)
]


def key_green(im):
    im = im.convert('RGB')
    px = im.load()
    w, h = im.size
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    op = out.load()
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if g - max(r, b) > 55 and g > 120:
                continue
            if g - max(r, b) > 20:
                g = max(r, b) + 8
            op[x, y] = (r, g, b, 255)
    return out


def keep_main_component(cell):
    """Drop fragments that leak in from the neighbouring grid rows."""
    px = cell.load()
    w, h = cell.size
    seen = set()
    components = []
    for y in range(h):
        for x in range(w):
            if (x, y) in seen or px[x, y][3] < 20:
                continue
            stack = [(x, y)]
            seen.add((x, y))
            pts = []
            while stack:
                cx, cy = stack.pop()
                pts.append((cx, cy))
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in seen and px[nx, ny][3] >= 20:
                        seen.add((nx, ny))
                        stack.append((nx, ny))
            components.append(pts)
    if not components:
        return cell
    main = max(components, key=len)
    keep = set(main)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    op = out.load()
    for (x, y) in keep:
        op[x, y] = px[x, y]
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    keyed = key_green(Image.open(SRC))
    cw, ch = keyed.width / COLS, keyed.height / ROWS
    for name, col, row in ITEMS:
        cell = keyed.crop((int(col * cw), int(row * ch), int((col + 1) * cw), int((row + 1) * ch)))
        cell = keep_main_component(cell)
        bbox = cell.getbbox()
        item = cell.crop(bbox)
        # Square 128 frame, bottom anchored so the pickup sits on the floor.
        frame = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
        item.thumbnail((104, 104), Image.LANCZOS)
        frame.alpha_composite(item, ((128 - item.width) // 2, 128 - item.height - 6))
        frame.save(os.path.join(OUT, f'{name}.png'))
        print(name, item.size, '->', os.path.join(OUT, f'{name}.png'))


if __name__ == '__main__':
    main()
