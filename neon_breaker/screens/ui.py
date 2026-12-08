"""Gemeinsame Menue-Bausteine: Eintragsliste mit Hervorhebung, Titel, Eingabesperre."""

from __future__ import annotations

import pygame

from neon_breaker.display import window_to_logical
from neon_breaker.graphics import draw_glow_rect
from neon_breaker.screens.render import draw_text
from neon_breaker.settings import LOGICAL_H, LOGICAL_W, NEON_CYAN, NEON_PINK, NEON_YELLOW, WHITE

END_INPUT_LOCK = 1.0  # Sekunden, in denen Endbildschirme Eingaben ignorieren
ITEM_W = 460
ITEM_H = 52


def logical_pos(pos: tuple[int, int]) -> tuple[float, float]:
    surface = pygame.display.get_surface()
    size = surface.get_size() if surface else (LOGICAL_W, LOGICAL_H)
    return window_to_logical(pos, size)


def draw_title(surf: pygame.Surface, text: str, y: int, size: int = 110, color=NEON_PINK) -> None:
    for grow, alpha_color in ((6, tuple(c // 5 for c in color)), (3, tuple(c // 3 for c in color))):
        for dx, dy in ((-grow, 0), (grow, 0), (0, -grow), (0, grow)):
            draw_text(surf, text, size, alpha_color, (LOGICAL_W // 2 + dx, y + dy), center=True)
    draw_text(surf, text, size, color, (LOGICAL_W // 2, y), center=True)


class MenuList:
    """Senkrechte Liste; Auswahl per Tasten/Maus. handle_event liefert den gewaehlten Index."""

    def __init__(self, items: list[str], y0: int, spacing: int = 66) -> None:
        self.items = items
        self.y0 = y0
        self.spacing = spacing
        self.selected = 0

    def rect(self, i: int) -> pygame.Rect:
        r = pygame.Rect(0, 0, ITEM_W, ITEM_H)
        r.center = (LOGICAL_W // 2, self.y0 + i * self.spacing)
        return r

    def _hit(self, pos) -> int | None:
        p = logical_pos(pos)
        for i in range(len(self.items)):
            if self.rect(i).collidepoint(p):
                return i
        return None

    def handle_event(self, event: pygame.event.Event) -> int | None:
        n = len(self.items)
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected = (self.selected - 1) % n
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected = (self.selected + 1) % n
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                return self.selected
        elif event.type == pygame.MOUSEMOTION:
            hit = self._hit(event.pos)
            if hit is not None:
                self.selected = hit
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            hit = self._hit(event.pos)
            if hit is not None:
                self.selected = hit
                return hit
        return None

    def draw(self, surf: pygame.Surface) -> None:
        for i, text in enumerate(self.items):
            rect = self.rect(i)
            if i == self.selected:
                draw_glow_rect(surf, rect, NEON_CYAN, 3)
                draw_text(surf, text, 44, NEON_YELLOW, rect.center, center=True)
            else:
                draw_text(surf, text, 40, WHITE, rect.center, center=True)
