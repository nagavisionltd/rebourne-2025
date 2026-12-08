#!/usr/bin/env python3
"""Slice ReBourne green-screen sprite sheets into clean animation frames.

Usage: PYTHONPATH=.tools/pillow python3 tools/slice_enemy_sheets.py
"""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(ROOT, 'assets_source')
OUT_DIR = os.path.join(ROOT, 'assets', 'new_enemies')

SHEETS = {
    # name: (source, frames per row: idle/walk/attack/hurt/death)
    'debt_collector': ('debt_collector.jpg', [6, 6, 5, 5, 5]),
    'government_agent': ('government_agent.jpg', [6, 8, 8, 4, 5]),
    'street_thug': ('street_thug.jpg', [5, 6, 6, 4, 5]),
    'corporate_mogul': ('corporate_mogul.jpg', [6, 6, 5, 5, 8]),
}

ANIMS = ['idle', 'walk', 'attack', 'hurt', 'death']


def key_green(im):
    """Return RGBA with the flat green backdrop removed and green spill suppressed."""
    im = im.convert('RGB')
    px = im.load()
    w, h = im.size
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    op = out.load()
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            dominance = g - max(r, b)
            if dominance > 55 and g > 120:
                continue  # background
            if dominance > 20:
                # Edge pixel: keep it but pull the green fringe down.
                g = max(r, b) + 8
            op[x, y] = (r, g, b, 255)
    return out


def row_runs(rgba, y0, y1):
    """Find horizontal runs of sprite content inside one row band."""
    w, h = rgba.size
    px = rgba.load()
    content = []
    for x in range(w):
        count = 0
        for y in range(y0, y1):
            if px[x, y][3] > 40:
                count += 1
        content.append(count >= 3)

    runs = []
    x = 0
    while x < w:
        if not content[x]:
            x += 1
            continue
        start = x
        gap = 0
        end = x
        while x < w:
            if content[x]:
                end = x
                gap = 0
            else:
                gap += 1
                if gap >= 4:
                    break
            x += 1
        if end - start >= 18:
            runs.append((start, end + 1))
        x += 1
    return runs


def trim(rgba, box):
    crop = rgba.crop(box)
    bbox = crop.getbbox()
    if not bbox:
        return None
    return crop.crop(bbox)


def main():
    for name, (filename, counts) in SHEETS.items():
        path = os.path.join(SRC_DIR, filename)
        if not os.path.exists(path):
            print('missing', path)
            continue
        src = Image.open(path)
        keyed = key_green(src)
        w, h = keyed.size
        band = h // len(ANIMS)
        frames_by_anim = {a: [] for a in ANIMS}

        for i, anim in enumerate(ANIMS):
            y0 = i * band
            y1 = (i + 1) * band
            n = counts[i]
            cell = w / n
            for j in range(n):
                x0 = int(round(j * cell)) + 3
                x1 = int(round((j + 1) * cell)) - 3
                crop = trim(keyed, (x0, y0, x1, y1))
                if crop is not None and crop.height >= 50 and crop.width >= 18:
                    frames_by_anim[anim].append(crop)
            print(f'{name:18s} {anim:6s} {len(frames_by_anim[anim])} frames')

        all_frames = [f for fs in frames_by_anim.values() for f in fs]
        if not all_frames:
            continue
        max_w = max(f.width for f in all_frames) + 12
        max_h = max(f.height for f in all_frames) + 12
        out_base = os.path.join(OUT_DIR, name)
        for anim, frames in frames_by_anim.items():
            if not frames:
                continue
            anim_dir = os.path.join(out_base, anim)
            os.makedirs(anim_dir, exist_ok=True)
            for idx, frame in enumerate(frames):
                canvas = Image.new('RGBA', (max_w, max_h), (0, 0, 0, 0))
                canvas.alpha_composite(frame, ((max_w - frame.width) // 2, max_h - frame.height - 4))
                canvas.save(os.path.join(anim_dir, f'frame_{idx:02d}.png'))
        print(f'{name}: anchor {max_w}x{max_h}, out {out_base}')


if __name__ == '__main__':
    main()
