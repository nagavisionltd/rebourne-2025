#!/usr/bin/env python3
"""Slice the ReBourne bike-level vehicle, prop and parallax art boards.

Usage: PYTHONPATH=.tools/pillow python3 tools/slice_bike_sheets.py

The source boards are AI-generated art sheets with a flat light-grey
backdrop, black labels and sprites laid out in rows. This script finds each
sprite as a connected component of the backdrop mask, keys the backdrop out
(keeping interior highlights such as windows and headlights), trims to the
alpha bbox and writes `assets/new_enemies/road/<sheet>/r<row>_c<col>.png`.

It also writes a labelled contact sheet per source sheet to /tmp so the
slices can be reviewed against the original art.
"""
import os
import re
import shutil
from PIL import Image, ImageChops, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'assets_source', 'bike_upgrade')
OUT = os.path.join(ROOT, 'assets', 'new_enemies', 'road')

SHEETS = {
    'Car_and_bike_character_animations_91c81cf5_2K.jpg': 'prop_cars',
    'Character_and_vehicle_animations_d22e278f_2K.jpg': 'vehicles',
    'Character_and_vehicle_animations_ebb43c2e_2K.jpg': 'frames',
    'Character_firing_frames_sheet_8a6dc41b_2K.jpg': 'firing',
    'Creating_spriteset_tile_set_layers_4590cf02_2K.jpg': 'props',
}


def content_mask(im):
    """Mask of non-backdrop pixels: dark art or clearly tinted pixels."""
    rgb = im.convert('RGB')
    r, g, b = rgb.split()
    gray = rgb.convert('L')
    hi = ImageChops.lighter(ImageChops.lighter(r, g), b)
    lo = ImageChops.darker(ImageChops.darker(r, g), b)
    sat = ImageChops.difference(hi, lo)
    return ImageChops.lighter(gray.point(lambda v: 255 if v < 198 else 0),
                              sat.point(lambda v: 255 if v > 46 else 0))


def components(mask):
    """Connected components of the mask, in full-resolution pixel boxes."""
    w, h = mask.size
    half = mask.resize((w // 2, h // 2), Image.NEAREST)
    mw, mh = half.size
    px = half.load()
    grid = [[px[x, y] > 0 for x in range(mw)] for y in range(mh)]
    seen = [[False] * mw for _ in range(mh)]
    out = []
    for y0 in range(mh):
        row = grid[y0]
        for x0 in range(mw):
            if not row[x0] or seen[y0][x0]:
                continue
            stack = [(x0, y0)]
            seen[y0][x0] = True
            minx = maxx = x0
            miny = maxy = y0
            count = 0
            while stack:
                x, y = stack.pop()
                count += 1
                if x < minx: minx = x
                if x > maxx: maxx = x
                if y < miny: miny = y
                if y > maxy: maxy = y
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < mw and 0 <= ny < mh and grid[ny][nx] and not seen[ny][nx]:
                        seen[ny][nx] = True
                        stack.append((nx, ny))
            out.append([minx * 2, miny * 2, maxx * 2 + 2, maxy * 2 + 2, count])
    return out


def sprite_boxes(mask):
    """Component boxes large enough to be art, grouped into rows."""
    boxes = [b for b in components(mask) if b[4] >= 240 and
             (b[2] - b[0]) >= 44 and (b[3] - b[1]) >= 44 and
             (b[3] - b[1]) >= 44 and (b[2] - b[0]) / (b[3] - b[1]) < 8]
    # Drop components that sit inside a bigger one (label fragments, specks).
    def inside(a, b):
        return a[0] >= b[0] and a[1] >= b[1] and a[2] <= b[2] and a[3] <= b[3]
    kept = []
    for i, a in enumerate(boxes):
        if any(i != j and inside(a, b) and (b[4] > a[4] * 1.6) for j, b in enumerate(boxes)):
            continue
        kept.append(a)

    # Row = vertical overlap of the sprite's centre band, so sparks and
    # headlights hanging low do not create phantom rows.
    kept.sort(key=lambda b: (b[1] + b[3]) / 2)
    rows = []
    for b in kept:
        cy = (b[1] + b[3]) / 2
        if rows and abs(cy - rows[-1][0]) < 70:
            rows[-1][1].append(b)
            rows[-1][0] = sum((c[1] + c[3]) / 2 for c in rows[-1][1]) / len(rows[-1][1])
        else:
            rows.append([cy, [b]])
    return [sorted(r[1], key=lambda b: b[0]) for r in rows]


def key_cell(cell):
    """Alpha-key one crop, keeping interior light pixels (glass, lights)."""
    rgb = cell.convert('RGB')
    w, h = rgb.size
    mask = content_mask(rgb)
    px = rgb.load()
    mp = mask.load()

    outside = bytearray(w * h)
    stack = []
    for x in range(w):
        stack.append((x, 0))
        stack.append((x, h - 1))
    for y in range(h):
        stack.append((0, y))
        stack.append((w - 1, y))
    while stack:
        x, y = stack.pop()
        i = y * w + x
        if outside[i] or mp[x, y]:
            continue
        outside[i] = 1
        if x > 0: stack.append((x - 1, y))
        if x < w - 1: stack.append((x + 1, y))
        if y > 0: stack.append((x, y - 1))
        if y < h - 1: stack.append((x, y + 1))

    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    op = out.load()
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if outside[i]:
                continue
            r, g, b = px[x, y]
            if mp[x, y]:
                lum = (r * 299 + g * 587 + b * 114) // 1000
                alpha = 255 if lum < 176 else max(0, min(255, (204 - lum) * 9))
                op[x, y] = (r, g, b, alpha)
            else:
                op[x, y] = (r, g, b, 255)

    # The boards paint a soft grey contact shadow under each vehicle. It is
    # enclosed by the art, so the flood fill keeps it and it would read as a
    # grey bar on the road. Clear wide, flat, low-saturation rows at the base.
    empty = 0
    for y in range(h - 1, max(0, h - int(h * 0.3)), -1):
        flat = []
        opaque = 0
        for x in range(w):
            r, g, b, a = op[x, y]
            if a < 40:
                continue
            opaque += 1
            lum = (r * 299 + g * 587 + b * 114) // 1000
            if max(r, g, b) - min(r, g, b) < 20 and 84 < lum < 216:
                flat.append(x)
        if opaque < 12:
            empty += 1
            if empty > 10:
                break
            continue
        empty = 0
        if len(flat) < opaque * 0.45:
            break
        for x in flat:
            op[x, y] = (0, 0, 0, 0)
    return out


def contact_sheet(folder, sheets):
    tiles = []
    for path in sheets:
        tiles.append((os.path.basename(path), Image.open(path)))
    cols = 6
    cw = max(im.width for _, im in tiles) + 16
    ch = max(im.height for _, im in tiles) + 30
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cw, rows * ch), (24, 24, 30))
    d = ImageDraw.Draw(sheet)
    for i, (name, im) in enumerate(tiles):
        x = (i % cols) * cw + 8
        y = (i // cols) * ch + 24
        sheet.paste(im, (x + (cw - 16 - im.width) // 2, y), im)
        d.text((x, y - 20), name, fill=(255, 220, 120))
    out = f'/tmp/bike-{folder}-contact.png'
    sheet.save(out)
    print('contact', out, sheet.size)


# Normalized animation sets: (output folder, source files, canvas, fit height).
# Every frame in a set shares one scale and a bottom-centre anchor, so the
# wheels stay planted and the bike never jitters between frames.
SETS = [
    ('jack_bike', 'frames', ['r00_c00', 'r00_c01', 'r00_c02', 'r00_c03', 'r00_c04'], (330, 210), 196),
    ('jack_bike_fire', 'frames', ['r01_c00', 'r01_c01', 'r01_c02', 'r01_c03', 'r01_c04'], (330, 210), 196),
    ('rider_thug', 'prop_cars', ['r00_c00'], (330, 210), 200),
    ('rider_agent', 'vehicles', ['r01_c00'], (330, 210), 200),
    ('traffic_car', 'prop_cars', ['r02_c00', 'r02_c01', 'r02_c02', 'r02_c03', 'r02_c04'], (430, 150), 132),
    ('traffic_truck', 'prop_cars', ['r03_c00', 'r03_c01', 'r03_c02', 'r03_c03'], (620, 220), 204),
]

# Roadside dressing: friendly name -> sliced file in the props board.
PROPS = {
    'pole': 'r01_c00',
    'pole2': 'r01_c01',
    'scaffold': 'r01_c02',
    'barrier': 'r00_c00',
    'rail': 'r01_c04',
    'gantry': 'r01_c06',
    'sign_speed': 'r00_c02',
    'lamp': 'r05_c04',
    'sign_hotel': 'r03_c05',
    'sign_cyber': 'r03_c07',
    'sign_netcafe': 'r04_c03',
    'shop_arcade': 'r05_c03',
    'billboard': 'r07_c00',
    'skyline_0': 'r08_c02',
    'skyline_1': 'r08_c03',
    'skyline_2': 'r08_c04',
    'skyline_3': 'r08_c05',
    'sky': 'r09_c00',
}


# Line-art props and skyline tiles are black art on a light board. Their
# enclosed gaps (between cables, between towers) are backdrop, not art, so
# light low-saturation pixels are cleared outright for these names.
LIGHT_KEY = {'pole', 'pole2', 'scaffold', 'barrier', 'rail',
             'skyline_0', 'skyline_1', 'skyline_2', 'skyline_3'}


def clear_light(im):
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            lum = (r * 299 + g * 587 + b * 114) // 1000
            if lum > 196 and max(r, g, b) - min(r, g, b) < 26:
                px[x, y] = (0, 0, 0, 0)
    return im


def copy_props():
    dest = os.path.join(OUT, 'props')
    os.makedirs(dest, exist_ok=True)
    for name, src in PROPS.items():
        path = os.path.join(OUT, 'props', src + '.png')
        if not os.path.exists(path):
            print('missing prop', src)
            continue
        im = Image.open(path)
        if name in LIGHT_KEY:
            im = clear_light(im)
        im.save(os.path.join(dest, name + '.png'))
    print('props', len(PROPS))


def normalize_sets():
    for folder, src, names, canvas, fit in SETS:
        ims = [Image.open(os.path.join(OUT, src, n + '.png')) for n in names]
        scale = min(fit / max(im.height for im in ims),
                    (canvas[0] - 8) / max(im.width for im in ims))
        dest = os.path.join(OUT, folder)
        os.makedirs(dest, exist_ok=True)
        for old in os.listdir(dest):
            os.remove(os.path.join(dest, old))
        for i, im in enumerate(ims):
            new = im.resize((max(1, round(im.width * scale)),
                             max(1, round(im.height * scale))), Image.LANCZOS)
            frame = Image.new('RGBA', canvas, (0, 0, 0, 0))
            frame.alpha_composite(new, ((canvas[0] - new.width) // 2,
                                        canvas[1] - new.height - 4))
            frame.save(os.path.join(dest, f'frame_{i:02d}.png'))
        print(folder, len(ims), 'frames', canvas)


def prune():
    """Drop the raw per-sprite slices; only the named sets ship."""
    for folder in ('frames', 'prop_cars', 'vehicles', 'firing'):
        path = os.path.join(OUT, folder)
        if os.path.isdir(path):
            shutil.rmtree(path)
    props = os.path.join(OUT, 'props')
    for name in os.listdir(props):
        if re.match(r'r\d\d_c\d\d\.png$', name):
            os.remove(os.path.join(props, name))
    print('pruned raw slices')


def main():
    for name, folder in SHEETS.items():
        im = Image.open(os.path.join(SRC, name)).convert('RGB')
        rows = sprite_boxes(content_mask(im))
        dest = os.path.join(OUT, folder)
        os.makedirs(dest, exist_ok=True)
        for old in os.listdir(dest):
            os.remove(os.path.join(dest, old))
        files = []
        for ri, row in enumerate(rows):
            for ci, b in enumerate(row):
                pad = 8
                x0, y0 = max(0, b[0] - pad), max(0, b[1] - pad)
                x1, y1 = min(im.width, b[2] + pad), min(im.height, b[3] + pad)
                cell = key_cell(im.crop((x0, y0, x1, y1)))
                box = cell.getbbox()
                if box:
                    cell = cell.crop(box)
                path = os.path.join(dest, f'r{ri:02d}_c{ci:02d}.png')
                cell.save(path)
                files.append(path)
        print(f'{folder}: {len(rows)} rows, {len(files)} sprites')
        if files:
            contact_sheet(folder, files)
    normalize_sets()
    copy_props()
    prune()


if __name__ == '__main__':
    main()
