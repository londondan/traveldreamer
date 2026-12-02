"""Display seam: PngDisplay on laptop/VM, InkyDisplay on the Pi.

R9: the panel is only refreshed when the final image changed (hash compare).
"""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Protocol

from PIL import Image


class Display(Protocol):
    def show(self, img: Image.Image) -> bool:
        """Show the image. Return True if the panel was refreshed, False if skipped (unchanged)."""
        ...


def image_hash(img: Image.Image) -> str:
    return hashlib.sha256(img.convert("RGB").tobytes()).hexdigest()


class PngDisplay:
    """Writes each refresh to <dir>/latest.png and a numbered history file.

    The last hash and the count live on disk, so skip-if-unchanged (R9) works across the
    separate processes the hourly timer starts.
    """

    def __init__(self, out_dir: Path | str = "out"):
        self.dir = Path(out_dir)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.state = self.dir / ".last_hash"
        self.last_hash = self.state.read_text().strip() if self.state.exists() else None
        self.count = len(list(self.dir.glob("refresh_*.png")))

    def show(self, img: Image.Image) -> bool:
        h = image_hash(img)
        if h == self.last_hash:
            return False
        self.last_hash = h
        self.count += 1
        img.save(self.dir / "latest.png")
        img.save(self.dir / f"refresh_{self.count:04d}.png")
        self.state.write_text(h)
        return True


class InkyDisplay:
    """Inky Impression 7.3" driver. Imported lazily so laptops never need the library."""

    def __init__(self, state_file: Path | str = "data/last_hash.txt"):
        from inky.auto import auto  # type: ignore  # only available on the Pi

        self.panel = auto(ask_user=False, verbose=False)
        self.state = Path(state_file)
        self.state.parent.mkdir(parents=True, exist_ok=True)
        self.last_hash = self.state.read_text().strip() if self.state.exists() else None

    def show(self, img: Image.Image) -> bool:
        h = image_hash(img)
        if h == self.last_hash:
            return False
        self.panel.set_image(img)
        self.panel.show()  # blocks about 28 s
        self.last_hash = h
        self.state.write_text(h)
        return True


def make_display(cfg: dict) -> Display:
    d = cfg["display"]
    if d["backend"] == "inky":
        return InkyDisplay()
    return PngDisplay(d["png_dir"])
