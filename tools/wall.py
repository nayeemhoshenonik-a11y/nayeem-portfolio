#!/usr/bin/env python3
"""Makes the picture sheet of the first screen (assets/wall/wall.webp and wall-s.webp): 4 across, 7 down, in the order of WALL
in tools/build.py. Run it after a project's still (assets/img) changes. Needs Pillow."""
from pathlib import Path
from PIL import Image
import build

ROOT, W, H = Path(__file__).resolve().parent.parent, 768, 480
sheet = Image.new("RGB", (W * 4, H * 7), "#DDE3EA")
img = {p["slug"]: p["img"] for p in build.PROJECTS}
for i, slug in enumerate(build.WALL + ["strata", "crosta"]):
    im = Image.open(ROOT / img[slug]).convert("RGB")
    k = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    sheet.paste(im.crop((x, y, x + W, y + H)), (i % 4 * W, i // 4 * H))
sheet.save(ROOT / "assets/wall/wall.webp", quality=78, method=6)
sheet.resize((W * 2, H * 7 // 2), Image.LANCZOS).save(ROOT / "assets/wall/wall-s.webp", quality=80, method=6)
