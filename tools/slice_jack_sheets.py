#!/usr/bin/env python3
"""Slice new Jack sheets by connected sprite regions, not rigid grid cells."""
import os
from collections import deque
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'new_enemies', 'jack')
SHEETS = {
    'melee': ('assets_source/jack_melee.jpg', (150, 185), 2),
    'gun': ('assets_source/jack_gun.jpg', (150, 185), 2),
    'bike': ('assets_source/jack_bike.jpg', (330, 210), 1),
}


def make_bike_fire():
    """Normalize the old one-handed firing frames into the new bike frame size."""
    folder = os.path.join(OUT, 'bike_fire')
    os.makedirs(folder, exist_ok=True)
    srcs = [os.path.join(ROOT, f'jack_rebourne_sprites/bike_shoot/shot3/frame_{i:03d}.png') for i in range(7, 11)]
    for i, src in enumerate(srcs):
        im = Image.open(src).convert('RGBA')
        im = im.crop(im.getbbox())
        scale = min(322 / im.width, 202 / im.height)
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
        frame = Image.new('RGBA', (330, 210), (0, 0, 0, 0))
        frame.alpha_composite(im, ((330 - im.width) // 2, 210 - im.height - 4))
        frame.save(os.path.join(folder, f'pose_{i:02d}.png'))
    print('bike_fire', len(srcs))


def key_green(im):
    im = im.convert('RGB')
    px = im.load()
    out = Image.new('RGBA', im.size, (0, 0, 0, 0))
    op = out.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b = px[x, y]
            if g - max(r, b) > 55 and g > 120:
                continue
            if g - max(r, b) > 18:
                g = max(r, b) + 8
            op[x, y] = (r, g, b, 255)
    return out


def keep_main_component(cell):
    """Mask a crop down to its largest connected sprite, dropping neighbour specks."""
    w, h = cell.size
    px = cell.load()
    seen = set()
    best = []
    for y in range(h):
        for x in range(w):
            if (x, y) in seen or px[x, y][3] < 25:
                continue
            stack = [(x, y)]
            seen.add((x, y))
            pts = []
            while stack:
                cx, cy = stack.pop()
                pts.append((cx, cy))
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in seen and px[nx, ny][3] >= 25:
                        seen.add((nx, ny))
                        stack.append((nx, ny))
            if len(pts) > len(best):
                best = pts
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    op = out.load()
    for x, y in best:
        op[x, y] = px[x, y]
    return out


def component_boxes(im, min_area=700):
    w, h = im.size
    px = im.load()
    seen = bytearray(w * h)
    boxes = []
    for y0 in range(h):
        for x0 in range(w):
            idx = y0 * w + x0
            if seen[idx] or px[x0, y0][3] < 30:
                continue
            q = deque([(x0, y0)])
            seen[idx] = 1
            minx = maxx = x0
            miny = maxy = y0
            count = 0
            while q:
                x, y = q.popleft()
                count += 1
                if x < minx: minx = x
                if x > maxx: maxx = x
                if y < miny: miny = y
                if y > maxy: maxy = y
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < w and 0 <= ny < h:
                        ni = ny * w + nx
                        if not seen[ni] and px[nx, ny][3] >= 30:
                            seen[ni] = 1
                            q.append((nx, ny))
            if count >= min_area:
                boxes.append([minx, miny, maxx + 1, maxy + 1])
    return boxes


def merge_nearby(boxes, gap=10):
    changed = True
    while changed:
        changed = False
        out = []
        while boxes:
            b = boxes.pop()
            merged = False
            for i, o in enumerate(out):
                if not (b[2] + gap < o[0] or o[2] + gap < b[0] or b[3] + gap < o[1] or o[3] + gap < b[1]):
                    out[i] = [min(b[0], o[0]), min(b[1], o[1]), max(b[2], o[2]), max(b[3], o[3])]
                    merged = True
                    changed = True
                    break
            if not merged:
                out.append(b)
        boxes = out
    return boxes


def slice_sheet(name, path, target, pad, gap):
    im = key_green(Image.open(os.path.join(ROOT, path)))
    raw = component_boxes(im)
    # New sheets are separated by clear gutters. Keep each character component
    # on its own and drop detached effect fragments (sparks, speed lines).
    boxes = [b for b in raw if (b[2] - b[0]) > 150 and (b[3] - b[1]) > 240]
    row_h = 512 if name == 'bike' else 384
    boxes.sort(key=lambda b: (round(((b[1] + b[3]) / 2) / row_h), b[0]))

    folder = os.path.join(OUT, name)
    os.makedirs(folder, exist_ok=True)
    frames = []
    for i, b in enumerate(boxes):
        item = keep_main_component(im.crop(tuple(b)))
        item = item.crop(item.getbbox())
        scale = min((target[0] - 8) / item.width, (target[1] - 8) / item.height)
        new = item.resize((max(1, round(item.width * scale)), max(1, round(item.height * scale))), Image.LANCZOS)
        frame = Image.new('RGBA', target, (0, 0, 0, 0))
        x = (target[0] - new.width) // 2
        y = target[1] - new.height - pad
        frame.alpha_composite(new, (x, y))
        fp = os.path.join(folder, f'pose_{i:02d}.png')
        frame.save(fp)
        frames.append((i, b, fp))
    print(name, 'components', len(raw), 'poses', len(frames))

    # Labelled contact sheet for choosing animation sequences.
    cols = 6
    cw, ch = target[0] + 10, target[1] + 28
    rows = (len(frames) + cols - 1) // cols
    contact = Image.new('RGB', (cols * cw, rows * ch), (28, 28, 32))
    d = ImageDraw.Draw(contact)
    for n, (i, b, fp) in enumerate(frames):
        img = Image.open(fp)
        cx = (n % cols) * cw + 5
        cy = (n // cols) * ch + 22
        contact.paste(img, (cx, cy), img)
        d.text((cx + 3, cy - 18), f'{i}: x{b[0]} y{b[1]} {b[2]-b[0]}x{b[3]-b[1]}', fill=(255, 220, 100))
    cp = f'/tmp/jack-{name}-contact.jpg'
    contact.save(cp, quality=88)
    print('contact', cp, contact.size)


def make_cyberpunk_background():
    src = os.path.expanduser('~/Downloads/Pixel_art_cyberpunk_game_level_7f87db05_2K.jpg')
    dst = os.path.join(ROOT, 'assets/new_enemies/images/cyberpunk_street_wide.jpg')
    im = Image.open(src).convert('RGB').resize((2904, 720), Image.LANCZOS)
    im.save(dst, quality=88, optimize=True)
    print('background', dst, im.size, os.path.getsize(dst))


def extract_truck():
    src = os.path.join(ROOT, 'images/level_2_truck.png')
    im = Image.open(src).convert('RGB')
    w, h = im.size
    px = im.load()

    # Largest connected orange region = the container. Ignore orange sky/road.
    orange = Image.new('L', (w, h), 0)
    opx = orange.load()
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if 450 < y < 900 and r > 120 and r > g + 35 and r > b + 35:
                opx[x, y] = 255
    left = top = w
    right = bottom = 0
    seen = set()
    for y in range(450, 900):
        for x in range(w):
            if opx[x, y] < 255 or (x, y) in seen:
                continue
            stack = [(x, y)]
            seen.add((x, y))
            pts = []
            while stack:
                cx, cy = stack.pop()
                pts.append((cx, cy))
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < w and 450 <= ny < 900 and (nx, ny) not in seen and opx[nx, ny] == 255:
                        seen.add((nx, ny))
                        stack.append((nx, ny))
            if len(pts) > 5000:
                l = min(p[0] for p in pts); r = max(p[0] for p in pts)
                t = min(p[1] for p in pts); b2 = max(p[1] for p in pts)
                if (r - l) > (right - left):
                    left, right, top, bottom = l, r, t, b2
    box = (max(0, left - 15), max(0, top - 20), min(w, right + 190), min(h, bottom + 120))

    truck = im.crop(box).convert('RGBA')
    tw, th = truck.size
    # Silhouette mask: trailer slab, cab wedge, chassis and five wheels.
    mask = Image.new('L', (tw, th), 0)
    md = ImageDraw.Draw(mask)
    md.rectangle([0, 0, int(tw * 0.84), int(th * 0.80)], fill=255)
    md.polygon([(int(tw * 0.82), int(th * 0.80)), (int(tw * 0.82), int(th * 0.22)),
                (int(tw * 0.88), int(th * 0.04)), (int(tw * 0.99), int(th * 0.10)),
                (tw, int(th * 0.86)), (int(tw * 0.82), int(th * 0.96))], fill=255)
    md.rectangle([0, int(th * 0.76), int(tw * 0.90), int(th * 0.90)], fill=255)
    for cx in (0.19, 0.33, 0.49, 0.63, 0.90):
        cy = 0.90
        rx, ry = 0.052, 0.17
        md.ellipse([int(tw * (cx - rx)), int(th * (cy - ry)), int(tw * (cx + rx)), int(th * (cy + ry))], fill=255)
    tp = truck.load()
    mp = mask.load()
    for y in range(th):
        for x in range(tw):
            r, g, b, a = tp[x, y]
            sky = b > 120 and b > r + 20 and g > r + 5
            road = r > 150 and g > 100 and b < 100
            bright = max(r, g, b) > 150
            if not mp[x, y] or sky or road or bright:
                tp[x, y] = (0, 0, 0, 0)
    truck = truck.crop(truck.getbbox())
    truck.save(os.path.join(ROOT, 'assets/new_enemies/images/truck_boss.png'))
    preview = Image.new('RGB', truck.size, (30, 34, 42))
    preview.paste(truck, (0, 0), truck)
    preview.save('/tmp/truck-boss-preview.jpg', quality=88)
    print('truck', truck.size, box)


if __name__ == '__main__':
    for name, (path, target, gap) in SHEETS.items():
        slice_sheet(name, path, target, 4, gap)
    make_bike_fire()
    make_cyberpunk_background()
    extract_truck()
