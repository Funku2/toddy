"""Put the landmark render on a plain background with a label under each model.

    python3 scripts/landmark_sheet.py        (needs Pillow)
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREVIEW = os.path.join(ROOT, "preview")
BG, INK, SUB = (236, 231, 221), (61, 58, 55), (138, 106, 60)
LABELS = [("mark_lead", "Leads"), ("mark_estimating", "Estimating"), ("mark_quoted", "Quoted"),
          ("mark_sold", "Sold"), ("mark_in_progress", "In progress"),
          ("mark_complete", "Complete"), ("mark_closed", "Finished and paid")]


def font(size):
    for p in ("/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            pass
    return ImageFont.load_default()


for suffix in ("", "_back"):
    src = os.path.join(PREVIEW, f"_raw_landmarks{suffix}.png")
    if not os.path.exists(src):
        continue
    raw = Image.open(src).convert("RGBA")
    W, H = raw.size
    out = Image.new("RGBA", (W, H + 110), BG + (255,))
    out.alpha_composite(raw)
    d = ImageDraw.Draw(out)
    import json
    where = json.load(open(src[:-4] + ".json"))
    for name, label in LABELS:
        x = where[name] * W
        d.text((x, H + 8), label, fill=INK, font=font(38), anchor="ma")
        d.text((x, H + 56), name + ".glb", fill=SUB, font=font(28), anchor="ma")
    out.convert("RGB").save(os.path.join(PREVIEW, f"landmarks{suffix}.png"))
    print("wrote", os.path.join(PREVIEW, f"landmarks{suffix}.png"), out.size)
