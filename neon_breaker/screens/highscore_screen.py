"""Top-10-Liste. highlight = neuer Platz (1-10) oder 0; lock = Eingabesperre in Sekunden."""

from __future__ import annotations

import pygame

from neon_breaker import highscore
from neon_breaker.screens.render import draw_text
from neon_breaker.screens.ui import draw_title
from neon_breaker.settings import LOGICAL_W, NEON_CYAN, NEON_PINK, NEON_YELLOW, WHITE


class HighscoreScreen:
    def __init__(self, highlight: int = 0, lock: float = 0.0) -> None:
        self.next_screen: str | None = None
        self.highlight = highlight
        self.lock = lock
        self.age = 0.0
        self.entries = highscore.load()

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.age < self.lock:
            return
        if event.type == pygame.KEYDOWN or (
            event.type == pygame.MOUSEBUTTONDOWN and event.button in (1, 3)  # nicht das Mausrad
        ):
            self.next_screen = "menu"

    def update(self, dt: float) -> None:
        self.age += dt

    def draw(self, surface: pygame.Surface) -> None:
        draw_title(surface, "HIGHSCORE", 100, 80, NEON_CYAN)
        if not self.entries:
            draw_text(surface, "NOCH KEINE EINTRÄGE", 44, WHITE, (LOGICAL_W // 2, 360), center=True)
        for i, e in enumerate(self.entries):
            color = NEON_YELLOW if i + 1 == self.highlight else WHITE
            y = 190 + i * 46
            draw_text(surface, f"{i + 1:>2}.", 38, NEON_PINK, (260, y))
            draw_text(surface, e["name"], 38, color, (350, y))
            img = f"{e['score']}"
            draw_text(surface, img, 38, color, (700, y))
        draw_text(surface, "TASTE DRÜCKEN", 26, NEON_CYAN, (LOGICAL_W // 2, 680), center=True)
