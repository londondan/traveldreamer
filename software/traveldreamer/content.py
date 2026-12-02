"""Cached "known for" text (A6): a reviewable text file, copied into destination_content.

No live LLM call on the Pi. Edit content/known_for.txt; the next tick picks it up.
"""
from __future__ import annotations

import json
import logging
import re
from dataclasses import replace
from functools import lru_cache
from pathlib import Path

from .config import ROOT

log = logging.getLogger(__name__)
PATH = ROOT / "content" / "known_for.txt"
_LINE = re.compile(r"^([A-Z]{3}) ([^:]+): (.+)$")
_ITEM = re.compile(r"^(.+?) \[([a-z]+)\]$")


def parse(text: str) -> dict:
    """airport code -> [(text, icon tag), ...]. A bad line is logged and skipped, never fatal."""
    out = {}
    for n, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = _LINE.match(line)
        items = [_ITEM.match(x.strip()) for x in m.group(3).split(";")] if m else []
        if not m or len(items) != 3 or not all(items):
            log.warning("known_for line %d not understood: %s", n, line)
            continue
        out[m.group(1)] = [(i.group(1), i.group(2)) for i in items]
    return out


@lru_cache(maxsize=None)
def load(path: Path = PATH) -> dict:
    return parse(path.read_text(encoding="utf-8")) if path.exists() else {}


def sync(conn, codes, path: Path = PATH) -> None:
    """Make destination_content match the file for these airports (rows must exist in destination)."""
    items = load(path)
    for code in codes:
        if code in items:
            conn.execute("INSERT OR REPLACE INTO destination_content(code, known_for) VALUES (?,?)",
                         (code, json.dumps([{"text": t, "icon": i} for t, i in items[code]])))
        else:
            conn.execute("DELETE FROM destination_content WHERE code=?", (code,))
    conn.commit()


@lru_cache(maxsize=None)
def names(path: Path = PATH) -> dict:
    """airport code -> the city name to show, replacing the provider's longer official names."""
    if not path.exists():
        return {}
    found = (_LINE.match(x.strip()) for x in path.read_text(encoding="utf-8").splitlines())
    return {m.group(1): m.group(2).strip() for m in found if m}


def rename(dests, path: Path = PATH) -> list:
    shown = names(path)
    return [replace(d, name=shown[d.code]) if d.code in shown else d for d in dests]
