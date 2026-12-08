"""Neon-Zeichenfunktionen: Glow um Rechtecke und Kreise, Raster-Hintergrund.

Alle Grafik entsteht im Code, es gibt keine Bilddateien. Glow-Oberflächen werden
pro (Größe, Farbe) zwischengespeichert, damit die Schleife bei 60 FPS billig bleibt.
"""

from __future__ import annotations

import pygame

from neon_breaker.settings import BG, NEON_CYAN

GRID_SPACING = 48  # px zwischen den Rasterlinien
GRID_SCROLL_SPEED = 30.0  # px/s vertikaler Versatz
GRID_BRIGHTNESS = 0.12  # Helligkeit der Rasterlinien relativ zur Akzentfarbe

_RECT_PAD = 12  # Platz für den Glow um ein Rechteck (größter Offset ist 6)
_CIRCLE_PAD = 10  # Platz für den Glow um einen Kreis
_RECT_LAYERS = ((2, 90), (4, 45), (6, 20))  # (Offset nach außen in px, Alpha)
_CIRCLE_LAYERS = ((8, 35), (5, 70), (2, 130))  # (Offset nach außen in px, Alpha)
_CACHE_MAX = 128

_cache: dict[tuple, pygame.Surface] = {}


def _cached(key: tuple, make) -> pygame.Surface:
    surf = _cache.get(key)
    if surf is None:
        if len(_cache) >= _CACHE_MAX:
            _cache.clear()
        surf = make()
        _cache[key] = surf
    return surf


def _make_rect_glow(w: int, h: int, color: tuple, width: int) -> pygame.Surface:
    tmp = pygame.Surface((w + 2 * _RECT_PAD, h + 2 * _RECT_PAD), pygame.SRCALPHA)
    local = pygame.Rect(_RECT_PAD, _RECT_PAD, w, h)
    for offset, alpha in _RECT_LAYERS:
        pygame.draw.rect(tmp, (*color, alpha), local.inflate(offset * 2, offset * 2), width)
    pygame.draw.rect(tmp, (*color, 255), local, width)
    return tmp


def draw_glow_rect(
    surf: pygame.Surface,
    rect: pygame.Rect | tuple,
    color: tuple[int, int, int],
    width: int = 2,
) -> None:
    """Scharfer Rahmen mit drei nach außen versetzten, transparenter werdenden Glow-Schichten."""
    r = pygame.Rect(rect)
    key = ("rect", r.w, r.h, tuple(color), width)
    glow = _cached(key, lambda: _make_rect_glow(r.w, r.h, tuple(color), width))
    surf.blit(glow, (r.x - _RECT_PAD, r.y - _RECT_PAD))


def _make_circle_glow(radius: int, color: tuple) -> pygame.Surface:
    outer = radius + _CIRCLE_PAD
    size = outer * 2
    tmp = pygame.Surface((size, size), pygame.SRCALPHA)
    for offset, alpha in _CIRCLE_LAYERS:
        pygame.draw.circle(tmp, (*color, alpha), (outer, outer), radius + offset)
    pygame.draw.circle(tmp, (*color, 255), (outer, outer), radius)
    return tmp


def draw_glow_circle(
    surf: pygame.Surface,
    center: tuple[float, float],
    radius: int,
    color: tuple[int, int, int],
) -> None:
    """Gefüllter Kreis mit Glow-Schichten nach außen (für Ball und Boss-Kern)."""
    radius = int(radius)
    key = ("circle", radius, tuple(color))
    glow = _cached(key, lambda: _make_circle_glow(radius, tuple(color)))
    outer = radius + _CIRCLE_PAD
    surf.blit(glow, (int(center[0]) - outer, int(center[1]) - outer))


def draw_grid(surf: pygame.Surface, t: float) -> None:
    """Dunkler Hintergrund mit schwach leuchtendem Raster, das vertikal scrollt."""
    surf.fill(BG)
    line_color = tuple(int(c * GRID_BRIGHTNESS) for c in NEON_CYAN)
    w, h = surf.get_size()
    offset = int((t * GRID_SCROLL_SPEED) % GRID_SPACING)
    for x in range(0, w, GRID_SPACING):
        pygame.draw.line(surf, line_color, (x, 0), (x, h - 1))
    for y in range(offset, h, GRID_SPACING):
        pygame.draw.line(surf, line_color, (0, y), (w - 1, y))
