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


def slice_police_hurt():
    """Slice the police-officer recoil row for the mini bosses.

    The new security frames are 175x313 and the source cells are not, so each
    crop is fitted onto that canvas. Only the first two frames are the real
    hit reaction; the rest of the row is guard/idle poses. The output lives
    under assets/new_enemies so the art is not caught by the root *.png rule.
    """
    path = os.path.join(SRC_DIR, 'police_officer.jpg')
    keyed = key_green(Image.open(path))
    w, h = keyed.size
    band = h // len(ANIMS)
    out_dir = os.path.join(OUT_DIR, 'security', 'hurt')
    os.makedirs(out_dir, exist_ok=True)
    for i in range(2):
        x0 = int(round(i * w / 6)) + 3
        x1 = int(round((i + 1) * w / 6)) - 3
        crop = trim(keyed, (x0, 3 * band, x1, 4 * band))
        scale = min(175 / crop.width, 309 / crop.height)
        nw, nh = int(crop.width * scale), int(crop.height * scale)
        canvas = Image.new('RGBA', (175, 313), (0, 0, 0, 0))
        canvas.alpha_composite(crop.resize((nw, nh), Image.LANCZOS), ((175 - nw) // 2, 309 - nh))
        canvas.save(os.path.join(out_dir, f'frame_{i:03d}.png'))
    print(f'police hurt: 2 frames -> {out_dir}')


def slice_police_death():
    """Slice the five-frame police death row for the mini bosses.

    All five frames share one scale so the body actually gets shorter as it
    falls; fitting each pose to the canvas would blow the lying frame up.
    """
    path = os.path.join(SRC_DIR, 'police_officer.jpg')
    keyed = key_green(Image.open(path))
    w, h = keyed.size
    band = h // len(ANIMS)
    out_dir = os.path.join(OUT_DIR, 'security', 'death')
    os.makedirs(out_dir, exist_ok=True)

    crops = []
    for i in range(5):
        x0 = int(round(i * w / 6)) + 3
        x1 = int(round((i + 1) * w / 6)) - 3
        crop = trim(keyed, (x0, 4 * band, x1, 5 * band))
        if crop is not None:
            crops.append(crop)

    scale = min(175 / max(c.width for c in crops), 309 / max(c.height for c in crops))
    for i, crop in enumerate(crops):
        nw, nh = int(crop.width * scale), int(crop.height * scale)
        canvas = Image.new('RGBA', (175, 313), (0, 0, 0, 0))
        canvas.alpha_composite(crop.resize((nw, nh), Image.LANCZOS), ((175 - nw) // 2, 309 - nh))
        canvas.save(os.path.join(out_dir, f'frame_{i:03d}.png'))
    print(f'police death: {len(crops)} frames -> {out_dir}')


def slice_mogul_death():
    """The mogul death row is two lines: five falling poses, three lying poses.

    The generic row slicer reads across both lines and interleaves the crops,
    so this rebuilds the ordered six-frame sequence: fall 0-4 then the final
    lying pose. It overwrites the folder produced by the generic pass.
    """
    path = os.path.join(SRC_DIR, 'corporate_mogul.jpg')
    keyed = key_green(Image.open(path))
    w, h = keyed.size
    band = h // len(ANIMS)
    y0 = 4 * band
    px = keyed.load()
    density = [sum(1 for x in range(w) if px[x, y][3] > 40) for y in range(y0, h)]
    mid = len(density) // 2
    gutter = min(range(mid - 30, mid + 30), key=lambda i: density[i])
    split = y0 + gutter

    frames = []
    cell = w / 5
    for j in range(5):
        x0 = int(round(j * cell)) + 3
        x1 = int(round((j + 1) * cell)) - 3
        crop = trim(keyed, (x0, y0, x1, split))
        if crop is not None:
            frames.append(crop)

    lying = []
    for a, b in row_runs(keyed, split, h):
        crop = trim(keyed, (a, split, b, h))
        if crop is not None and crop.width > 60:
            lying.append(crop)
    if lying:
        frames.append(lying[-1])

    out_dir = os.path.join(OUT_DIR, 'corporate_mogul', 'death')
    os.makedirs(out_dir, exist_ok=True)
    for old in os.listdir(out_dir):
        os.remove(os.path.join(out_dir, old))
    max_w = max(f.width for f in frames) + 12
    max_h = max(f.height for f in frames) + 12
    for i, frame in enumerate(frames):
        canvas = Image.new('RGBA', (max_w, max_h), (0, 0, 0, 0))
        canvas.alpha_composite(frame, ((max_w - frame.width) // 2, max_h - frame.height - 4))
        canvas.save(os.path.join(out_dir, f'frame_{i:02d}.png'))
    print(f'corporate_mogul death: {len(frames)} ordered frames -> {out_dir}')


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

    slice_police_hurt()
    slice_police_death()
    slice_mogul_death()


if __name__ == '__main__':
    main()
