"""Push notices to Dan's phone through ntfy (V1 R1, R3). Off unless NTFY_TOPIC is set in .env.

ntfy topics work like a shared secret: anyone who knows the name can read the notices, so the topic lives in
.env, never in config.toml or the repository. Notices say what is wrong and nothing about the family.

Each notice is sent once: `alert_sent` remembers it. A send that fails is not remembered, so the next hourly
tick tries again. Nothing here can stop a tick: every failure is logged and swallowed.
"""
from __future__ import annotations

import logging
import os
import urllib.request
from datetime import datetime

log = logging.getLogger(__name__)
DEFAULTS = {"enabled": True, "server": "https://ntfy.sh", "stale_hours": [36, 72]}


class Notifier:
    def __init__(self, server: str, topic: str, timeout: float = 10.0):
        self.url, self.timeout = f"{server.rstrip('/')}/{topic}", timeout

    def send(self, title: str, message: str, priority: str = "default") -> None:
        req = urllib.request.Request(self.url, data=message.encode("utf-8"), method="POST", headers={
            "Title": title, "Priority": priority, "Tags": "warning"})
        with urllib.request.urlopen(req, timeout=self.timeout) as r:
            r.read()


def settings(cfg: dict) -> dict:
    return {**DEFAULTS, **cfg.get("alerts", {})}


def make_notifier(cfg: dict) -> Notifier | None:
    s = settings(cfg)
    if not s["enabled"]:
        return None
    from .config import load_env
    load_env()
    topic = os.environ.get("NTFY_TOPIC", "").strip()
    if not topic:
        log.info("no NTFY_TOPIC in .env: phone alerts are off")
        return None
    return Notifier(s["server"], topic)


def send_once(conn, notifier, key: str, now: datetime, title: str, message: str, priority: str = "default") -> bool:
    """Send a notice unless this key was sent before. True when a notice went out."""
    if notifier is None or conn.execute("SELECT 1 FROM alert_sent WHERE key=?", (key,)).fetchone():
        return False
    try:
        notifier.send(title, message, priority)
    except Exception as e:                           # no network, ntfy down: try again next tick
        log.warning("alert %r not sent: %s", key, e)
        return False
    conn.execute("INSERT INTO alert_sent(key, sent_at) VALUES (?,?)", (key, now.isoformat()))
    conn.commit()
    log.warning("alert sent: %s", title)
    return True


def check_stale(conn, notifier, last_fetch: datetime | None, now: datetime, cfg: dict) -> list:
    """R1: one notice at each of the configured hours (36 and 72) without a successful fetch.

    The key holds the time of the last good fetch, so a new outage after a recovery alerts again, and one
    long outage alerts once per threshold however many ticks pass.
    """
    if notifier is None or last_fetch is None:
        return []
    hours = (now - last_fetch).total_seconds() / 3600
    sent = []
    for h in sorted(settings(cfg)["stale_hours"]):
        if hours >= h and send_once(conn, notifier, f"stale:{h}:{last_fetch.isoformat()}", now,
                                    "Travel Dreamer: prices are stale",
                                    f"No fresh fares for {int(hours)} hours (last good fetch {last_fetch:%b %-d, %-I:%M %p}). "
                                    "The frame keeps showing the last prices.",
                                    "high" if h >= 72 else "default"):
            sent.append(h)
    return sent
