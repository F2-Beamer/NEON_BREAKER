"""Sound: alle Klaenge werden zur Laufzeit synthetisiert (keine Audiodateien).

Standalone-Modul, kennt den Spielzustand nicht. Faellt still auf Stummschaltung
zurueck, wenn kein Audiogeraet verfuegbar ist.
"""
from __future__ import annotations

import math
from array import array

import pygame

SAMPLE_RATE = 44100
_AMPLITUDE = 0.30          # Anteil der Vollaussteuerung
_FADE_MS = 10              # kurzes Ausblenden gegen Klicks
_EFFECT_VOLUME = 0.6
_MUSIC_CHANNEL = 0

# Event-Namen des Spiels als Alias auf Klangnamen.
_ALIASES = {"brick": "hit"}


def _tone_samples(freq: float, ms: int, wave: str) -> array:
    if wave not in ("square", "sine"):
        raise ValueError(f"unbekannte Wellenform: {wave!r}")
    n = int(SAMPLE_RATE * ms / 1000)
    peak = int(32767 * _AMPLITUDE)
    fade_n = min(n, int(SAMPLE_RATE * _FADE_MS / 1000))
    step = 2 * math.pi * freq / SAMPLE_RATE
    out = array("h", bytes(2 * n))
    if wave == "sine":
        for i in range(n):
            out[i] = int(peak * math.sin(step * i))
    else:
        for i in range(n):
            out[i] = peak if math.sin(step * i) >= 0 else -peak
    for k in range(fade_n):  # lineares Ausblenden, letztes Sample = 0
        idx = n - fade_n + k
        out[idx] = int(out[idx] * (fade_n - 1 - k) / fade_n) if fade_n > 1 else 0
    return out


def make_tone(freq: float, ms: int, wave: str) -> bytes:
    """16-Bit-signed-LE-Mono-Samples bei 44100 Hz."""
    samples = _tone_samples(freq, ms, wave)
    if samples.itemsize != 2:  # pragma: no cover
        raise RuntimeError("array('h') ist nicht 16 Bit")
    import sys
    if sys.byteorder == "big":  # pragma: no cover
        samples.byteswap()
    return samples.tobytes()


def _concat(parts: list[bytes]) -> bytes:
    return b"".join(parts)


def _note_hz(semitones_from_a4: int) -> float:
    return 440.0 * 2 ** (semitones_from_a4 / 12)


def _build_music() -> bytes:
    """Eigene Synthwave-Schleife: 120 BPM, 8 Takte, Moll-Progression.

    Bass (Achtel, Rechteck) auf Am - F - C - G (je 2 Takte) plus ein
    sparsames Sinus-Arpeggio (Viertel, Akkordtoene eine Oktave hoeher).
    """
    beat_ms = 500                      # 120 BPM
    eighth_ms = beat_ms // 2
    bars = 8
    total = int(SAMPLE_RATE * beat_ms * 4 * bars / 1000)
    mix = array("i", bytes(4 * total))

    # (Bass-Grundton, Akkordtoene) relativ zu A4 in Halbtoenen
    progression = [
        (-24, (-12, -9, -5)),   # Am: A1 | A2 C3 E3
        (-28, (-16, -12, -9)),  # F:  F1 | F2 A2 C3
        (-33, (-21, -17, -14)), # C:  C1 | C2 E2 G2  (eine Lage tiefer)
        (-26, (-14, -10, -7)),  # G:  G1 | G2 B2 D3
    ]
    cache: dict[tuple, array] = {}

    def note(semi: int, ms: int, wave: str) -> array:
        key = (semi, ms, wave)
        if key not in cache:
            cache[key] = _tone_samples(_note_hz(semi), ms, wave)
        return cache[key]

    def add(buf: array, start: int, gain: float) -> None:
        end = min(start + len(buf), total)
        seg = buf[: end - start]
        mix[start:end] = array(
            "i", [m + int(s * gain) for m, s in zip(mix[start:end], seg)]
        )

    eighth_n = int(SAMPLE_RATE * eighth_ms / 1000)
    for bar in range(bars):
        root, chord = progression[(bar // 2) % len(progression)]
        for e in range(8):
            start = (bar * 8 + e) * eighth_n
            # Bass: Grundton, jede vierte Achtel eine Oktave hoeher
            semi = root + (12 if e % 4 == 3 else 0)
            add(note(semi, eighth_ms, "square"), start, 0.8)
            # Arpeggio: nur auf Viertel, dazu sparsam (nicht jede zweite)
            if e % 2 == 0 and (e // 2 + bar) % 2 == 0:
                tone = chord[(e // 2) % len(chord)] + 12
                add(note(tone, eighth_ms * 2, "sine"), start, 0.9)

    out = array("h", [max(-32768, min(32767, v)) for v in mix])
    return out.tobytes()


def _build_effects() -> dict[str, bytes]:
    return {
        "hit": make_tone(1200, 45, "square"),
        "paddle": make_tone(440, 60, "square"),
        "powerup": _concat([make_tone(f, 70, "square") for f in (523, 659, 784)]),
        "life_lost": _concat([make_tone(f, 140, "square") for f in (392, 311, 247, 196)]),
        "laser": make_tone(1800, 35, "square"),
        "boss_hit": make_tone(70, 160, "sine"),
    }


class Audio:
    def __init__(self) -> None:
        self.enabled: bool = True
        self.music_volume: float = 0.5
        self._ok = False
        self._effects: dict[str, pygame.mixer.Sound] = {}
        self._music: pygame.mixer.Sound | None = None
        self._channel = None
        self._music_started = False

    def init(self) -> bool:
        try:
            if pygame.mixer.get_init():
                pygame.mixer.quit()
            pygame.mixer.init(
                frequency=SAMPLE_RATE, size=-16, channels=1, allowedchanges=0
            )
            if tuple(pygame.mixer.get_init() or ()) != (SAMPLE_RATE, -16, 1):
                raise pygame.error("Mixer-Format weicht ab")
            pygame.mixer.set_num_channels(16)
            pygame.mixer.set_reserved(1)
            self._effects = {}
            for name, buf in _build_effects().items():
                snd = pygame.mixer.Sound(buffer=buf)
                snd.set_volume(_EFFECT_VOLUME)
                self._effects[name] = snd
            self._music = pygame.mixer.Sound(buffer=_build_music())
            self._channel = pygame.mixer.Channel(_MUSIC_CHANNEL)
            self._apply_music_volume()
            self._ok = True
        except Exception:
            try:
                pygame.mixer.quit()
            except Exception:
                pass
            self._ok = False
            self._effects = {}
            self._music = None
            self._channel = None
        return self._ok

    def _apply_music_volume(self) -> None:
        if self._music is not None:
            self._music.set_volume(self.music_volume)
        if self._channel is not None:
            self._channel.set_volume(1.0)  # Lautstaerke nur einmal (am Sound) anwenden

    def play(self, name: str) -> None:
        if not (self._ok and self.enabled):
            return
        snd = self._effects.get(_ALIASES.get(name, name))
        if snd is None:
            return
        try:
            snd.play()
        except Exception:
            pass

    def start_music(self) -> None:
        self._music_started = True
        self._play_music()

    def _play_music(self) -> None:
        if not (self._ok and self.enabled and self._music and self._channel):
            return
        try:
            self._apply_music_volume()
            self._channel.play(self._music, loops=-1)
            self._apply_music_volume()  # play() kann die Kanallautstaerke zuruecksetzen
        except Exception:
            pass

    def stop_music(self) -> None:
        self._music_started = False
        self._halt()

    def _halt(self) -> None:
        if self._ok and self._channel is not None:
            try:
                self._channel.stop()
            except Exception:
                pass

    def set_enabled(self, on: bool) -> None:
        self.enabled = bool(on)
        if not self.enabled:
            self._halt()
        elif self._music_started:
            self._play_music()

    def set_music_volume(self, v: float) -> None:
        self.music_volume = max(0.0, min(1.0, float(v)))
        if self._ok:
            try:
                self._apply_music_volume()
            except Exception:
                pass
