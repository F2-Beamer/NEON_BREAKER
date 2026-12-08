"""Laserstrahlen des Laser-Power-ups. Reine Logik, keine Zeichnung."""

import pygame

LASER_W = 4
LASER_H = 14
LASER_SPEED = 700.0


class Laser:
    def __init__(self, x: float, y: float) -> None:
        self.x: float = x
        self.y: float = y
        self.speed: float = LASER_SPEED

    def rect(self) -> pygame.Rect:
        return pygame.Rect(
            round(self.x - LASER_W / 2), round(self.y - LASER_H / 2), LASER_W, LASER_H
        )

    def update(self, dt: float) -> None:
        self.y -= self.speed * dt
