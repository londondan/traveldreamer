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
HOOKS_PATH = ROOT / "content" / "season_hooks.txt"
_HOOK = re.compile(r"^([A-Z]{3}) (\d{2}): (.+?) \[([a-z]+)\]$")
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


# Provider wording that is never part of the name people use. Only unambiguous patterns: "City" and
# "Island" are left alone because they can be the real name (Mexico City, Rhode Island).
_NOISE = [(re.compile(r"^Federal Territory of "), ""),
          (re.compile(r" (Municipality|Metropolitan Area|Prefecture)$"), "")]


def clean_name(raw: str) -> str:
    """A provider city name without official-style wording, for destinations with no name in the content file."""
    out = raw.strip()
    for pat, sub in _NOISE:
        out = pat.sub(sub, out)
    return out or raw


def rename(dests, path: Path = PATH) -> list:
    """The name to show: the content file's name, else the provider's name with the noise removed."""
    shown = names(path)
    return [replace(d, name=shown.get(d.code) or clean_name(d.name)) for d in dests]


def parse_hooks(text: str) -> dict:
    """(airport code, month number) -> (text, icon tag). A bad or repeated line is logged and skipped."""
    out = {}
    for n, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = _HOOK.match(line)
        if not m or not 1 <= int(m.group(2)) <= 12:
            log.warning("season hook line %d not understood: %s", n, line)
            continue
        key = (m.group(1), int(m.group(2)))
        if key in out:
            log.warning("season hook line %d repeats %s %02d: %s", n, key[0], key[1], line)
            continue
        out[key] = (m.group(3), m.group(4))
    return out


@lru_cache(maxsize=None)
def load_hooks(path: Path | None = None) -> dict:
    path = Path(path or HOOKS_PATH)
    return parse_hooks(path.read_text(encoding="utf-8")) if path.exists() else {}


def with_hooks(known: dict, window, path: Path | None = None) -> dict:
    """known_for items per code, with the third item replaced by that destination's season hook for the
    month the priced window starts in. Codes with no hook, or without three items, are returned unchanged."""
    if not window:
        return known
    hooks = load_hooks(path)
    return {c: ([*items[:2], hooks[(c, window.start.month)]] if len(items) == 3 and (c, window.start.month) in hooks
                else items) for c, items in known.items()}
