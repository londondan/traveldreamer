"""Letter-size sheet with true-size (160 x 96 mm) screens for the legibility test.
Run: .venv/bin/python prototypes/print_sheet.py   -> mocks/print_sheet.pdf
1 screen pixel = 0.2 mm. Page rendered at 254 dpi (2 px per 0.2 mm), so scaling is exact.
Print at 100% / Actual size, no fit-to-page.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
DPI = 254; S = 2                       # 254 px/in = 10 px/mm, so 2 page px per screen px (0.2 mm)
MM = DPI / 25.4
PW, PH = int(8.5 * DPI), int(11 * DPI)
FONT = "/System/Library/Fonts/HelveticaNeue.ttc"
def f(mm, bold=False): return ImageFont.truetype(FONT, int(mm * MM), index=1 if bold else 0)
page = Image.new("RGB", (PW, PH), "white"); d = ImageDraw.Draw(page); d.fontmode = "1"
left = int((8.5 * 25.4 - 160) / 2 * MM)          # centre 160 mm wide screens
y = int(14 * MM)
d.text((left, y), "Travel Dreamer: true-size legibility test", font=f(6, True), fill="black"); y += int(9 * MM)
for line in ["Print at 100% / Actual size (not Fit to page). Check: the bar below must measure exactly 100 mm.",
             "Each screen below is exactly 160 x 96 mm, the real panel size. Hold it (or tape it up) and read it from 2 m.",
             "Note: paper shows brighter, richer colours than the 6-colour e-ink panel. Judge size and readability, not colour."]:
    d.text((left, y), line, font=f(3.4), fill="black"); y += int(5.2 * MM)
y += int(3 * MM)
x0 = left; d.rectangle([x0, y, x0 + int(100 * MM), y + int(2 * MM)], fill="black")
for k in range(0, 101, 10):
    d.line([x0 + int(k * MM), y + int(2 * MM), x0 + int(k * MM), y + int(5 * MM)], fill="black", width=3)
d.text((x0 + int(104 * MM), y - int(0.5 * MM)), "100 mm", font=f(3.4), fill="black")
y += int(11 * MM)
for slot, label in [(1, "Slot 1 (Europe day: morning screen)"), (3, "Slot 3 (evening screen)")]:
    img = Image.open(ROOT / f"mocks/screen_slot{slot}.png").convert("RGB")
    big = img.resize((img.width * S, img.height * S), Image.NEAREST)
    d.text((left, y), label, font=f(3.4, True), fill="black"); y += int(5 * MM)
    page.paste(big, (left, y))
    d.rectangle([left - 3, y - 3, left + big.width + 2, y + big.height + 2], outline="black", width=3)
    y += big.height + int(12 * MM)
out = ROOT / "mocks/print_sheet.pdf"
page.quantize(colors=16, dither=Image.Dither.NONE).save(out, resolution=DPI)
page.resize((PW // 2, PH // 2), Image.LANCZOS).save(ROOT / "mocks/print_sheet_preview.png")
print("wrote", out, "ends at", round(y / MM), "mm of 279")
