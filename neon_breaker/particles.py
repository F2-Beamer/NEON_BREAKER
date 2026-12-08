"""Partikel für Treffer-Effekte: kurzlebige, leicht fallende Quadrate."""

from __future__ import annotations

import math
import random

import pygame

GRAVITY = 400.0  # px/s², zieht nach unten (y wächst nach unten)
LIFETIME = 0.5  # s
SPEED_MIN = 80.0  # px/s
SPEED_MAX = 260.0  # px/s
SIZE = 3  # Kantenlänge des Partikels in px


class Particle:
    """Ein einzelnes Partikel mit Position, Geschwindigkeit und Restlebensdauer."""

    def __init__(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
        color: tuple[int, int, int],
        life: float = LIFETIME,
    ) -> None:
        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)
        self.color = tuple(color)
        self.life = float(life)
        self.max_life = float(life)

    @property
    def alive(self) -> bool:
        return self.life > 0.0

    def update(self, dt: float) -> None:
        self.vy += GRAVITY * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt

    def draw(self, surf: pygame.Surface) -> None:
        """Zeichnet ein kleines Quadrat, das mit der Restlebensdauer verblasst."""
        if not self.alive:
            return
        fade = max(0.0, min(1.0, self.life / self.max_life))
        color = tuple(int(c * fade) for c in self.color)
        rect = pygame.Rect(int(self.x) - SIZE // 2, int(self.y) - SIZE // 2, SIZE, SIZE)
        pygame.draw.rect(surf, color, rect)


def burst(
    x: float,
    y: float,
    color: tuple[int, int, int],
    count: int = 12,
    rng: random.Random | None = None,
) -> list[Particle]:
    """Erzeugt `count` Partikel mit zufälliger Richtung und Geschwindigkeit ab (x, y)."""
    if rng is None:
        rng = random  # type: ignore[assignment]
    particles: list[Particle] = []
    for _ in range(count):
        angle = rng.uniform(0.0, 2.0 * math.pi)
        speed = rng.uniform(SPEED_MIN, SPEED_MAX)
        particles.append(
            Particle(x, y, math.cos(angle) * speed, math.sin(angle) * speed, color)
        )
    return particles
