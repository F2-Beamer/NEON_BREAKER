"""Pause-Overlay ueber dem eingefrorenen Spielbild (App zeichnet das Spiel zuerst)."""

from __future__ import annotations

import pygame

from neon_breaker.screens.ui import MenuList, draw_title
from neon_breaker.settings import LOGICAL_H, LOGICAL_W, NEON_CYAN


class PauseScreen:
    def __init__(self) -> None:
        self.next_screen: str | None = None
        self.menu = MenuList(["FORTSETZEN", "ZUM MENÜ"], 340)

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.next_screen = "game"
            return
        choice = self.menu.handle_event(event)
        if choice is not None:
            self.next_screen = ["game", "menu"][choice]

    def update(self, dt: float) -> None:
        pass

    def draw(self, surface: pygame.Surface) -> None:
        dim = pygame.Surface((LOGICAL_W, LOGICAL_H), pygame.SRCALPHA)
        dim.fill((0, 0, 10, 170))
        surface.blit(dim, (0, 0))
        draw_title(surface, "PAUSE", 200, 90, NEON_CYAN)
        self.menu.draw(surface)
