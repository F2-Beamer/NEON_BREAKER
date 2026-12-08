"""Schläger (Paddle): reine Logik, keine Zeichnung."""

import pygame

from neon_breaker.settings import LOGICAL_W

PADDLE_BASE_WIDTH = 120
PADDLE_HEIGHT = 16
PADDLE_Y = 660
PADDLE_SPEED = 600  # px/s bei Tastatursteuerung


class Paddle:
    def __init__(self) -> None:
        self.width: float = float(PADDLE_BASE_WIDTH)
        self.x: float = (LOGICAL_W - self.width) / 2
        self.y: float = float(PADDLE_Y)

    def rect(self) -> pygame.Rect:
        return pygame.Rect(round(self.x), round(self.y), round(self.width), PADDLE_HEIGHT)

    def move_to(self, target_x: float) -> None:
        """Setzt den Mittelpunkt des Schlägers auf target_x."""
        self.x = target_x - self.width / 2
        self._clamp()

    def move_keys(self, direction: int, dt: float) -> None:
        """Bewegt den Schläger mit direction (-1, 0, +1) über dt Sekunden."""
        self.x += direction * PADDLE_SPEED * dt
        self._clamp()

    def widen(self, factor: float) -> None:
        """Setzt die Breite auf BASE * factor (nicht kumulativ), Mitte bleibt erhalten."""
        center = self.x + self.width / 2
        self.width = PADDLE_BASE_WIDTH * factor
        self.x = center - self.width / 2
        self._clamp()

    def reset_width(self) -> None:
        self.widen(1.0)

    def _clamp(self) -> None:
        self.x = max(0.0, min(self.x, LOGICAL_W - self.width))
