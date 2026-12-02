"""True-size 800x480 mock of the Travel Dreamer screen, built from saved fixtures.
Run: .venv/bin/python prototypes/render_mock.py [--seed N] [--slot 1|2|3]
Output: mocks/screen_slotN.png (6-colour palette) and mocks/screen_slotN_x3.png (3x zoom for viewing).
Fonts are macOS system fonts for the mock only; the production font is still open (S4.3).
"""
import argparse, math, random, sys, urllib.parse
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import shapefile, qrcode
from PIL import Image, ImageDraw, ImageFont
import spread_rule as sr

ROOT = Path(__file__).resolve().parent.parent
W, H, MAPW = 800, 480, 480
PAL = {"black": (0, 0, 0), "white": (255, 255, 255), "red": (200, 30, 30),
       "yellow": (240, 220, 40), "green": (40, 140, 70), "blue": (40, 70, 170)}
WINDOW = ("Spring", date(2027, 3, 14), date(2027, 3, 21))
ASOF = "Nov 30, 6:12 AM"
FONT = "/System/Library/Fonts/HelveticaNeue.ttc"
def font(sz, bold=False):
    return ImageFont.truetype(FONT, sz, index=1 if bold else 0)

# ---- picking (strict rule, Europe last) ----
def pick(seed, max_price=1800):
    ns = type("A", (), dict(min_km=3500, bmax=60, bmin=0, km_start=2000, km_per_deg=60, fixed60=False))
    ok = sr.make_ok(ns)
    pool = [d for d in sr.load() if d["price"] <= max_price and d["dist"] > 1500]
    rnd = random.Random(seed)
    nonEU = [d for d in pool if d["region"] != "europe"]
    eu = [d for d in pool if d["region"] == "europe"]
    for _ in range(5000):
        a, b = rnd.sample(nonEU, 2)
        if not ok(a, b): continue
        c = [e for e in eu if ok(a, e) and ok(b, e)]
        if c: return [rnd.choice(c), a, b]  # slot 1 = Europe
    raise SystemExit("no trio")

# ---- map ----
LAT0, LAT1 = 78, -56
def proj(lat, lon, w, h):
    return (lon + 180) / 360 * w, (LAT0 - lat) / (LAT0 - LAT1) * h

def draw_map(d, trio, active, w, h):
    sf = shapefile.Reader(str(ROOT / "assets/naturalearth/naturalearth_lowres"))
    for s in sf.shapes():
        parts = list(s.parts) + [len(s.points)]
        for i in range(len(s.parts)):
            pts = [proj(la, lo, w, h) for lo, la in s.points[parts[i]:parts[i + 1]]]
            if len(pts) > 2: d.polygon(pts, fill=PAL["white"], outline=PAL["black"])
    clt = proj(*sr.CLT, w, h)
    cols = [PAL["red"], PAL["blue"], PAL["green"]]
    for i, t in enumerate(trio):
        p = proj(*t["pos"], w, h)
        mx, my = (clt[0] + p[0]) / 2, min(clt[1], p[1]) - abs(p[0] - clt[0]) * 0.25
        pts = [((1-u)**2*clt[0] + 2*(1-u)*u*mx + u*u*p[0], (1-u)**2*clt[1] + 2*(1-u)*u*my + u*u*p[1]) for u in [k/40 for k in range(41)]]
        d.line(pts, fill=cols[i], width=3 if i == active else 2)
        r = 9 if i == active else 7
        d.ellipse([p[0]-r, p[1]-r, p[0]+r, p[1]+r], fill=cols[i], outline=PAL["black"], width=2)
        d.text((p[0], p[1]), str(i+1), font=font(12, True), fill=PAL["white"], anchor="mm")
    d.rectangle([clt[0]-5, clt[1]-5, clt[0]+5, clt[1]+5], fill=PAL["black"], outline=PAL["white"])

def _d(im):
    d = ImageDraw.Draw(im); d.fontmode = "1"; return d

def fmt_dur(m): return f"{m//60}h {m%60:02d}m"
def short(s, f, maxw):
    while f.getlength(s) > maxw and len(s) > 3: s = s[:-2].rstrip() + "…"
    return s

def qr_img(t):
    url = ("https://www.google.com/travel/flights?q=" + urllib.parse.quote(
        f"Flights from CLT to {t['code']} on {WINDOW[1]:%Y-%m-%d} through {WINDOW[2]:%Y-%m-%d}"))
    q = qrcode.QRCode(border=2, box_size=1, error_correction=qrcode.constants.ERROR_CORRECT_L)
    q.add_data(url); q.make(fit=True)
    n = q.modules_count + 4
    box = max(2, 104 // n)
    im = q.make_image(fill_color="black", back_color="white").convert("RGB")
    return im.resize((n * box, n * box), Image.NEAREST), url

def draw_poster(img, d, t, i, x0):
    pw = W - x0
    cols = [PAL["red"], PAL["blue"], PAL["green"]]
    d.rectangle([x0, 0, W, 175], fill=cols[i])
    lab = f"Priced for {WINDOW[0]}, {WINDOW[1]:%b} {WINDOW[1].day}–{WINDOW[2].day}"
    d.text((W - 10, 10), lab, font=font(16), fill=PAL["white"], anchor="ra")
    d.text((x0 + 12, 110), short(t["name"], font(44, True), pw - 24), font=font(44, True), fill=PAL["white"], anchor="ls")
    d.text((x0 + 12, 150), t["country"], font=font(24), fill=PAL["yellow"], anchor="ls")
    d.text((x0 + 12, 250), f"${t['price']:,}", font=font(80, True), fill=PAL["black"], anchor="ls")
    d.text((x0 + 14, 276), "per person, round trip", font=font(18), fill=PAL["black"])
    stops = "Nonstop" if t["stops"] == 0 else f"{t['stops']} stop{'s' if t['stops']>1 else ''}"
    lines = [f"{fmt_dur(t['mins'])} · {stops}", short(t["airline"], font(16), 190), f"CLT to {t['code']}"]
    for k, l in enumerate(lines): d.text((x0 + 14, 330 + k * 24), l, font=font(16), fill=PAL["black"])
    q, url = qr_img(t)
    img.paste(q, (W - q.width - 8, 448 - q.height))
    d.text((W - 8 - q.width // 2, 452 - q.height - 0), "", font=font(12))
    # bottom strip
    d.rectangle([x0, 452, W, H], fill=PAL["white"])
    d.line([x0, 452, W, 452], fill=PAL["black"])
    d.ellipse([x0 + 10, 460, x0 + 18, 468], fill=PAL["red"])
    d.text((x0 + 26, 464), f"Updated {ASOF}", font=font(16), fill=PAL["black"], anchor="lm")
    return url

def draw_list(d, trio, active, y0):
    cols = [PAL["red"], PAL["blue"], PAL["green"]]
    rh = (H - y0) // 3
    for i, t in enumerate(trio):
        y = y0 + i * rh
        fg = PAL["white"] if i == active else PAL["black"]
        if i == active: d.rectangle([0, y, MAPW - 1, y + rh - 1], fill=PAL["black"])
        d.line([0, y, MAPW, y], fill=PAL["black"])
        d.ellipse([12, y + rh // 2 - 12, 36, y + rh // 2 + 12], fill=cols[i], outline=PAL["white"] if i == active else PAL["black"], width=2)
        d.text((24, y + rh // 2), str(i + 1), font=font(16, True), fill=PAL["white"], anchor="mm")
        d.text((50, y + rh // 2 - 14), short(t["name"], font(30, True), 270), font=font(30, True), fill=fg, anchor="lm")
        d.text((50, y + rh // 2 + 18), f"{t['country']} · {fmt_dur(t['mins'])}", font=font(16), fill=fg, anchor="lm")
        d.text((MAPW - 12, y + rh // 2), f"${t['price']:,}", font=font(40, True), fill=fg, anchor="rm")

def quantize(img):
    pal = list(PAL.values())
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            c = px[x, y]
            px[x, y] = min(pal, key=lambda p: sum((a - b) ** 2 for a, b in zip(c, p)))
    return img

def enrich(trio):
    import json
    raw = {}
    for fn in sr.FILES.values():
        for x in json.load(open(sr.FIX / fn))["destinations"]:
            c = (x.get("destination_airport") or {}).get("code")
            if c: raw.setdefault(c, x)
    for t in trio:
        x = raw[t["code"]]
        t["mins"] = x.get("flight_duration", 0); t["stops"] = x.get("number_of_stops", 0)
        t["airline"] = x.get("airline", "")
    return trio

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--slot", type=int, default=1); a = ap.parse_args()
    trio = enrich(pick(a.seed)); act = a.slot - 1
    img = Image.new("RGB", (W, H), PAL["white"]); d = ImageDraw.Draw(img); d.fontmode = "1"
    MAPH = 250
    mp = Image.new("RGB", (MAPW, MAPH), PAL["white"]); draw_map(_d(mp), trio, act, MAPW, MAPH)
    img.paste(mp, (0, 0))
    draw_list(d, trio, act, MAPH)
    d.line([MAPW, 0, MAPW, H], fill=PAL["black"], width=2)
    url = draw_poster(img, d, trio[act], act, MAPW + 2)
    quantize(img)
    out = ROOT / "mocks"; out.mkdir(exist_ok=True)
    p = out / f"screen_slot{a.slot}.png"; img.save(p)
    img.resize((W * 2, H * 2), Image.NEAREST).save(out / f"screen_slot{a.slot}_x2.png")
    for t in trio: print(t["name"], t["country"], t["code"], f"${t['price']}", fmt_dur(t["mins"]), t["stops"], "stops", t["airline"])
    print(url); print("wrote", p)
main()
