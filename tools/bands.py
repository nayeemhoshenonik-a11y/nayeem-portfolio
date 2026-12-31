#!/usr/bin/env python3
"""Makes the picture sheet of the first screen (assets/bands/sheet.webp and sheet-s.webp): 8 across, one small still per project,
in the order of data/portfolio.json. Run it after adding, moving or removing a project, or changing its still. Needs Pillow."""
import math
from pathlib import Path
from PIL import Image
import build

ROOT, COLS, W, H = Path(__file__).resolve().parent.parent, 8, 480, 270
rows = math.ceil(len(build.PROJECTS) / COLS)
sheet = Image.new("RGB", (W * COLS, H * rows), "#DDE3EA")
for i, p in enumerate(build.PROJECTS):
    im = Image.open(ROOT / p["img"]).convert("RGB")
    im = im.resize((round(im.width * H / im.height), H), Image.LANCZOS)  # its own shape, in the middle of a 16:9 cell
    x = max(0, im.width - W) // 2
    sheet.paste(im.crop((x, 0, x + min(W, im.width), H)), (i % COLS * W + max(0, W - im.width) // 2, i // COLS * H))
sheet.save(ROOT / "assets/bands/sheet.webp", quality=74, method=6)
sheet.resize((W * COLS // 2, H * rows // 2), Image.LANCZOS).save(ROOT / "assets/bands/sheet-s.webp", quality=74, method=6)
