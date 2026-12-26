#!/usr/bin/env python3
"""Composite frames into one contact sheet so a whole animation can be judged at once.

    python3 tools/sheet.py out.jpg <cols> frame1.jpg frame2.jpg ...

Run with PYTHONPATH=.tools/pillow (the local Pillow install); see.mjs does this.
"""
import sys
from PIL import Image

if len(sys.argv) < 4:
    sys.exit("usage: sheet.py <out.jpg> <cols> <image...>")

out = sys.argv[1]
cols = max(1, int(sys.argv[2]))
paths = sys.argv[3:]

frames = [Image.open(p).convert("RGB") for p in paths]
w = max(f.width for f in frames)
h = max(f.height for f in frames)
rows = (len(frames) + cols - 1) // cols

sheet = Image.new("RGB", (w * cols, h * rows), (12, 12, 16))
for i, frame in enumerate(frames):
    sheet.paste(frame, ((i % cols) * w, (i // cols) * h))

sheet.save(out, quality=82)
print(f"{out} {sheet.width}x{sheet.height} ({len(frames)} frames)")
