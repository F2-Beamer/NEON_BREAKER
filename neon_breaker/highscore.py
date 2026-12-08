"""Lokale Top-10-Highscore-Liste (JSON-Datei mit Sitzungs-Fallback)."""

from __future__ import annotations

import contextlib
import json
import os
import pathlib
import re

from neon_breaker import settings

MAX_ENTRIES = 10
_NAME_RE = re.compile(r"[A-Z0-9]{3}")

# Letzter Stand je Pfad. Pfade, deren letztes Schreiben fehlschlug, stehen in _unsaved:
# für sie gilt der Sitzungsstand, bis wieder erfolgreich gespeichert wurde.
_session: dict[str, list[dict]] = {}
_unsaved: set[str] = set()


def is_valid_name(name: str) -> bool:
    """Genau 3 Zeichen, jeweils A–Z oder 0–9."""
    return isinstance(name, str) and _NAME_RE.fullmatch(name) is not None


def _clean(raw: list) -> list[dict]:
    entries: list[dict] = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        name, score = item.get("name"), item.get("score")
        if isinstance(name, str) and isinstance(score, int) and not isinstance(score, bool):
            entries.append({"name": name, "score": score})
    return entries


def _top(entries: list[dict]) -> list[dict]:
    # sorted(reverse=True) erhält bei Gleichstand die Reihenfolge: frühere Einträge gewinnen.
    return [dict(e) for e in sorted(entries, key=lambda e: e["score"], reverse=True)[:MAX_ENTRIES]]


def load() -> list[dict]:
    """Liefert bis zu 10 Einträge, absteigend sortiert."""
    path = settings.HIGHSCORE_PATH
    key = str(path)
    if key in _unsaved:
        return _top(_session.get(key, []))
    try:
        data = path.read_bytes()
    except OSError:
        return _top(_session.get(key, []))
    try:
        raw = json.loads(data.decode("utf-8"))
    except (ValueError, RecursionError):  # ungültiges UTF-8, JSON-Fehler, zu tiefe Verschachtelung
        return []
    if not isinstance(raw, list):
        return []
    return _top(_clean(raw))


def _qualifies_in(entries: list[dict], score: int) -> bool:
    if score <= 0:
        return False
    if len(entries) < MAX_ENTRIES:
        return True
    return score > entries[-1]["score"]


def qualifies(score: int) -> bool:
    """True, wenn der Score in die Top 10 gehört (Gleichstand mit dem Letzten zählt nicht)."""
    return _qualifies_in(load(), score)


def _write(path: pathlib.Path, entries: list[dict]) -> None:
    tmp = path.with_name(path.name + ".tmp")
    try:
        tmp.write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, path)
    except OSError:
        with contextlib.suppress(OSError):
            tmp.unlink()
        raise


def add(name: str, score: int) -> int:
    """Trägt einen Eintrag ein. Gibt den Platz 1–10 zurück, sonst 0."""
    if not is_valid_name(name):
        raise ValueError(f"Ungültiger Name: {name!r} (genau 3 Zeichen, A–Z oder 0–9)")
    path = settings.HIGHSCORE_PATH
    entries = load()
    if not _qualifies_in(entries, score):
        return 0
    # Neuer Eintrag steht hinter allen gleichen Scores.
    index = len(entries)
    for i, entry in enumerate(entries):
        if score > entry["score"]:
            index = i
            break
    entries.insert(index, {"name": name, "score": score})
    entries = entries[:MAX_ENTRIES]
    key = str(path)
    try:
        _write(path, entries)
        _unsaved.discard(key)
    except OSError:
        _unsaved.add(key)
    _session[key] = [dict(e) for e in entries]
    return index + 1
