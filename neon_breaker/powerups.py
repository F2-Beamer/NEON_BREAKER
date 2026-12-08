"""Power-ups: fallende Items. Reine Logik, keine Zeichnung."""

import pygame

KINDS: tuple[str, ...] = ("wide", "multiball", "slow", "life", "laser")
DROP_CHANCE = 0.2
DURATION = 10.0
POWERUP_W = 40
POWERUP_H = 16
FALL_SPEED = 120.0


class PowerUp:
    def __init__(self, kind: str, x: float, y: float) -> None:
        self.kind: str = kind
        self.x: float = x
        self.y: float = y
        self.vy: float = FALL_SPEED

    def rect(self) -> pygame.Rect:
        return pygame.Rect(
            round(self.x - POWERUP_W / 2), round(self.y - POWERUP_H / 2), POWERUP_W, POWERUP_H
        )

    def update(self, dt: float) -> None:
        self.y += self.vy * dt
