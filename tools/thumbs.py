"""Small stills for the row along the theatre stage. Run after adding a project image: python3 tools/thumbs.py"""
from pathlib import Path
from PIL import Image
root = Path(__file__).resolve().parent.parent / 'assets/img'
(root / 'thumb').mkdir(exist_ok=True)
for f in sorted(root.glob('*.jpg')):
    im = Image.open(f).convert('RGB')
    w, h = im.size
    k = min(w / 1.6, h)  # 16:10 from the top
    im.crop((int((w - k * 1.6) / 2), 0, int((w + k * 1.6) / 2), int(k))).resize((320, 200), Image.LANCZOS).save(root / 'thumb' / (f.stem + '.webp'), quality=80, method=6)
