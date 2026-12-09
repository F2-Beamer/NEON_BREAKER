"""Hauptmenue."""

from __future__ import annotations

import pygame

from neon_breaker.screens.ui import MenuList, draw_title
from neon_breaker.settings import NEON_CYAN
from neon_breaker.screens.render import draw_text
from neon_breaker.settings import LOGICAL_W

_TARGETS = ["game", "highscore", "options", "help", "quit"]


class MenuScreen:
    def __init__(self) -> None:
        self.next_screen: str | None = None
        self.menu = MenuList(["SPIELEN", "HIGHSCORE", "OPTIONEN", "ANLEITUNG", "BEENDEN"], 320)

    def handle_event(self, event: pygame.event.Event) -> None:
        choice = self.menu.handle_event(event)
        if choice is not None:
            self.next_screen = _TARGETS[choice]

    def update(self, dt: float) -> None:
        pass

    def draw(self, surface: pygame.Surface) -> None:
        draw_title(surface, "NEON BREAKER", 170)
        draw_text(surface, "F: VOLLBILD", 24, NEON_CYAN, (LOGICAL_W // 2, 680), center=True)
        self.menu.draw(surface)
