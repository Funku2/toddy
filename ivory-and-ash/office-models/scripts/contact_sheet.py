"""Flatten the raw renders onto a plain background and build preview/contact_sheet.png.

    python3 scripts/contact_sheet.py        (needs Pillow)
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS, PREVIEW = os.environ.get("MODELS_DIR") or os.path.join(ROOT, "models"), os.path.join(ROOT, "preview")
BG, INK, SUB = (236, 231, 221), (61, 58, 55), (138, 106, 60)
ORDER = ["house_a", "house_b", "house_c", "scaffold", "office", "van", "person", "tree_a",
         "tree_b", "mailbox", "lamp", "envelope", "coin", "cloud"]


def font(size):
    for p in ("/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            pass
    return ImageFont.load_default()


for f in sorted(os.listdir(PREVIEW)):
    if f.startswith("_raw_") and f.endswith(".png"):
        raw = Image.open(os.path.join(PREVIEW, f)).convert("RGBA")
        flat = Image.new("RGBA", raw.size, BG + (255,))
        flat.alpha_composite(raw)
        flat.convert("RGB").save(os.path.join(PREVIEW, f[5:]))

cols, cell, pad, label = 5, 440, 16, 46
rows = -(-len(ORDER) // cols)
sheet = Image.new("RGB", (cols * cell + pad * 2, rows * (cell + label) + pad * 2), BG)
d = ImageDraw.Draw(sheet)
for i, name in enumerate(ORDER):
    p = os.path.join(PREVIEW, name + ".png")
    if not os.path.exists(p):
        continue
    x, y = pad + (i % cols) * cell, pad + (i // cols) * (cell + label)
    sheet.paste(Image.open(p).resize((cell, cell), Image.LANCZOS), (x, y))
    kb = os.path.getsize(os.path.join(MODELS, name + ".glb")) / 1024
    d.text((x + 14, y + cell + 6), name + ".glb", fill=INK, font=font(22))
    d.text((x + cell - 14, y + cell + 9), f"{kb:.0f} KB", fill=SUB, font=font(18), anchor="ra")
sheet.save(os.path.join(PREVIEW, "contact_sheet.png"))
print("wrote", os.path.join(PREVIEW, "contact_sheet.png"), sheet.size)
