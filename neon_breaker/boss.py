"""Kernwächter-Boss: rotierender Ring aus 8 Blöcken um einen Kern. Reine Logik, keine Zeichnung."""

import math

import pygame

from neon_breaker.bricks import Brick

BOSS_CENTER = (480, 230)
RING_RADIUS = 130
RING_COUNT = 8
CORE_SIZE = 60
CORE_MAX_HP = 10
SPEED_PHASE_1 = 0.6
SPEED_PHASE_2 = 1.4
FIRE_INTERVAL = 1.2
PROJECTILE_SPEED = 260.0
PROJECTILE_W = 8
PROJECTILE_H = 14


class Projectile:
    def __init__(self, x: float, y: float) -> None:
        self.x: float = x
        self.y: float = y
        self.vy: float = PROJECTILE_SPEED

    def update(self, dt: float) -> None:
        self.y += self.vy * dt

    def rect(self) -> pygame.Rect:
        return pygame.Rect(
            round(self.x - PROJECTILE_W / 2),
            round(self.y - PROJECTILE_H / 2),
            PROJECTILE_W,
            PROJECTILE_H,
        )


class Boss:
    def __init__(self) -> None:
        self.cx, self.cy = BOSS_CENTER
        self.angle: float = 0.0
        self.core_hp: int = CORE_MAX_HP
        self.ring: list[Brick] = [Brick(0, 0, "ring") for _ in range(RING_COUNT)]
        self.phase: int = 1
        self._fire_timer: float = 0.0
        self._place_ring()

    @property
    def core_exposed(self) -> bool:
        return self.phase == 3

    @property
    def defeated(self) -> bool:
        return self.core_hp <= 0

    def ring_destroyed(self) -> bool:
        return not any(b.alive for b in self.ring)

    def core_rect(self) -> pygame.Rect:
        rect = pygame.Rect(0, 0, CORE_SIZE, CORE_SIZE)
        rect.center = (self.cx, self.cy)
        return rect

    def _place_ring(self) -> None:
        for i, brick in enumerate(self.ring):
            a = self.angle + i * 2 * math.pi / RING_COUNT
            brick.rect.center = (
                round(self.cx + RING_RADIUS * math.cos(a)),
                round(self.cy + RING_RADIUS * math.sin(a)),
            )

    def _compute_phase(self) -> int:
        alive = sum(1 for b in self.ring if b.alive)
        if alive == 0:
            return 3
        return 1 if alive > RING_COUNT // 2 else 2

    def update(self, dt: float) -> list[Projectile]:
        self.phase = self._compute_phase()
        speed = SPEED_PHASE_1 if self.phase == 1 else SPEED_PHASE_2
        self.angle += speed * dt
        self._place_ring()
        shots: list[Projectile] = []
        if self.phase >= 2 and not self.defeated:
            self._fire_timer += dt
            while self._fire_timer >= FIRE_INTERVAL:
                self._fire_timer -= FIRE_INTERVAL
                core = self.core_rect()
                shots.append(Projectile(core.centerx, core.bottom))
        else:
            self._fire_timer = 0.0
        return shots

    def hit_core(self) -> bool:
        """Trifft den Kern; nur im freigelegten Zustand wirksam. True, wenn er dadurch besiegt wird."""
        if not self.core_exposed or self.defeated:
            return False
        self.core_hp -= 1
        return self.core_hp == 0
