"""Make site/plan.png, the drawing the walkthrough opens on, from Floorplan.png.

Run: uv run --with pillow tools/plan_image.py
Crops to the main floor and blanks the letterhead, contact details and separate mezzanine drawing.
CROP must match PLAN in site/app.js.
"""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
CROP = (140, 280, 1040, 1500)
BLANK = [(0, 0, 297, 296), (880, 0, 1236, 866), (945, 1436, 1236, 1598)]

im = Image.open(ROOT / "Floorplan.png").convert("RGB")
draw = ImageDraw.Draw(im)
for box in BLANK:
    draw.rectangle(box, fill="white")
im = im.crop(CROP).point(lambda v: 255 if v > 236 else v)      # clean paper, no scan haze
im.quantize(64).save(ROOT / "site" / "plan.png", optimize=True)
