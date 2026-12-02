"""QR code (R4): opens a Google Flights search for the origin and destination on the window dates."""
from __future__ import annotations

import urllib.parse

import qrcode
from PIL import Image


def flights_url(origin: str, dest: str, start, end) -> str:
    q = f"Flights from {origin} to {dest} on {start:%Y-%m-%d} through {end:%Y-%m-%d}"
    return "https://www.google.com/travel/flights?q=" + urllib.parse.quote(q)


def qr_image(url: str, target: int = 100) -> Image.Image:
    """Largest whole-pixel-per-module QR that fits `target` px; 2-module quiet zone; low error correction."""
    q = qrcode.QRCode(border=2, box_size=1, error_correction=qrcode.constants.ERROR_CORRECT_L)
    q.add_data(url)
    q.make(fit=True)
    n = q.modules_count + 4
    box = max(2, target // n)
    im = q.make_image(fill_color="black", back_color="white").convert("RGB")
    return im.resize((n * box, n * box), Image.NEAREST)
