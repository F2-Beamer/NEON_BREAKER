"""Zeichenhilfen für den Spielbildschirm (HUD, Steine, Power-ups, Boss)."""

from __future__ import annotations

import pygame

from neon_breaker.graphics import draw_glow_circle, draw_glow_rect
from neon_breaker.settings import (
    LOGICAL_W,
    NEON_CYAN,
    NEON_PINK,
    NEON_YELLOW,
    WHITE,
)

ORANGE = (255, 130, 30)
PURPLE = (170, 80, 255)
BRICK_COLORS = {
    "normal": NEON_CYAN,
    "tough": NEON_PINK,
    "gold": NEON_YELLOW,
    "explosive": ORANGE,
    "ring": PURPLE,
}
POWERUP_LABELS = {"wide": "W", "multiball": "M", "slow": "S", "life": "L", "laser": "X"}
POWERUP_COLORS = {
    "wide": NEON_CYAN,
    "multiball": WHITE,
    "slow": (80, 160, 255),
    "life": (80, 255, 120),
    "laser": NEON_YELLOW,
}

_fonts: dict[int, pygame.font.Font] = {}


def get_font(size: int) -> pygame.font.Font:
    if not pygame.font.get_init():
        _fonts.clear()  # nach pygame.quit() sind zwischengespeicherte Fonts ungültig
        pygame.font.init()
    font = _fonts.get(size)
    if font is None:
        font = _fonts[size] = pygame.font.Font(None, size)
    return font


def text_size(text: str, size: int) -> tuple[int, int]:
    try:
        return get_font(size).size(text)
    except pygame.error:
        _fonts.clear()
        return get_font(size).size(text)


def draw_text(surf, text, size, color, pos, center=False) -> None:
    try:
        img = get_font(size).render(text, True, color)
    except pygame.error:  # Font-Modul wurde neu gestartet (pygame.quit/init): Cache verwerfen
        _fonts.clear()
        img = get_font(size).render(text, True, color)
    rect = img.get_rect()
    if center:
        rect.center = pos
    else:
        rect.topleft = pos
    surf.blit(img, rect)


def brick_color(brick) -> tuple[int, int, int]:
    color = BRICK_COLORS[brick.kind]
    if brick.kind in ("tough", "ring") and brick.hp <= 1:
        color = tuple(int(c * 0.5) for c in color)
    return color


def draw_world(surf: pygame.Surface, state) -> None:
    for brick in state.bricks:
        draw_glow_rect(surf, brick.rect, brick_color(brick))
    boss = state.boss
    if boss is not None:
        for brick in boss.ring:
            if brick.alive:
                draw_glow_rect(surf, brick.rect, brick_color(brick))
        _draw_core(surf, boss)
    draw_glow_rect(surf, state.paddle.rect(), NEON_CYAN, 3)
    for p in state.powerups:
        _draw_powerup(surf, p)
    for laser in state.lasers:
        pygame.draw.rect(surf, NEON_YELLOW, laser.rect())
    for proj in state.projectiles:
        pygame.draw.rect(surf, NEON_PINK, proj.rect())
    for ball in state.balls:
        draw_glow_circle(surf, (ball.x, ball.y), int(ball.radius), WHITE)


def _draw_core(surf, boss) -> None:
    rect = boss.core_rect()
    color = NEON_PINK if boss.core_exposed else (70, 30, 70)
    draw_glow_circle(surf, rect.center, rect.w // 2, color)
    bar = pygame.Rect(0, 0, 60, 6)
    bar.midtop = (rect.centerx, rect.bottom + 8)
    pygame.draw.rect(surf, (60, 60, 80), bar)
    from neon_breaker.boss import CORE_MAX_HP

    fill = bar.copy()
    fill.w = int(bar.w * max(0, boss.core_hp) / CORE_MAX_HP)
    pygame.draw.rect(surf, NEON_YELLOW, fill)


def _draw_powerup(surf, p) -> None:
    color = POWERUP_COLORS.get(p.kind, WHITE)
    rect = p.rect()
    draw_glow_rect(surf, rect, color)
    draw_text(surf, POWERUP_LABELS.get(p.kind, "?"), 20, color, rect.center, center=True)


def draw_hud(surf: pygame.Surface, state, hint: bool) -> None:
    draw_text(surf, f"SCORE {state.score}", 28, NEON_CYAN, (16, 8))
    draw_text(surf, f"LEVEL {state.level}", 28, NEON_YELLOW, (LOGICAL_W // 2, 22), center=True)
    for i in range(state.lives):
        icon = pygame.Rect(LOGICAL_W - 16 - (i + 1) * 36 + 6, 12, 30, 8)
        draw_glow_rect(surf, icon, NEON_PINK, 2)
    if hint:
        draw_text(surf, "KLICK / LEERTASTE: START", 30, WHITE, (LOGICAL_W // 2, 600), center=True)


def draw_banner(surf: pygame.Surface, text: str) -> None:
    draw_text(surf, text, 72, NEON_YELLOW, (LOGICAL_W // 2, 340), center=True)
