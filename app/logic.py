"""Pure helpers (no Qt), so they can be tested anywhere."""
from urllib.parse import urlparse

DEFAULT_URL = "https://mapgenie.io/"

def clean_url(text):
    text = text.strip()
    if "://" not in text:
        text = "https://" + text
    p = urlparse(text)
    host = p.hostname or ""
    ok = p.scheme == "https" and (host == "mapgenie.io" or host.endswith(".mapgenie.io"))
    return text if ok else None

def clamp(rect, screen):
    """Fit (x, y, w, h) fully inside the screen rectangle."""
    x, y, w, h = rect
    sx, sy, sw, sh = screen
    w, h = min(w, sw), min(h, sh)
    return (max(sx, min(x, sx + sw - w)), max(sy, min(y, sy + sh - h)), w, h)

import os, sys

def resource_path(rel):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(base, rel)

def is_blocked(host, domains):
    """True if host or any parent domain is in the blocklist."""
    host = host.lower()
    while host:
        if host in domains:
            return True
        host = host.partition(".")[2]
    return False
