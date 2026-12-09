"""Dauerhafte Optionen (Sound, Musiklautstaerke, Vollbild) als kleine JSON-Datei."""

from __future__ import annotations

import contextlib
import json
import os

from neon_breaker import settings

VOLUME_STEPS = 10
DEFAULTS: dict = {"sound": True, "music_volume": 5, "fullscreen": False}


def load() -> dict:
    """Liefert gueltige Optionen; fehlende oder kaputte Werte fallen auf DEFAULTS zurueck."""
    prefs = dict(DEFAULTS)
    try:
        raw = json.loads(settings.OPTIONS_PATH.read_bytes().decode("utf-8"))
    except (OSError, ValueError, RecursionError):
        return prefs
    if not isinstance(raw, dict):
        return prefs
    for key in ("sound", "fullscreen"):
        if isinstance(raw.get(key), bool):
            prefs[key] = raw[key]
    vol = raw.get("music_volume")
    if isinstance(vol, int) and not isinstance(vol, bool) and 0 <= vol <= VOLUME_STEPS:
        prefs["music_volume"] = vol
    return prefs


def save(prefs: dict) -> bool:
    """Schreibt atomar. False, wenn nicht gespeichert werden konnte (Spiel laeuft weiter)."""
    path = settings.OPTIONS_PATH
    tmp = path.with_name(path.name + ".tmp")
    try:
        tmp.write_text(json.dumps(prefs, indent=2), encoding="utf-8")
        os.replace(tmp, path)
        return True
    except OSError:
        with contextlib.suppress(OSError):
            tmp.unlink()
        return False
