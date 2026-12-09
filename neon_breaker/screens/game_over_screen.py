"""Game-Over- bzw. Sieg-Bildschirm (ohne Highscore-Platz)."""

from __future__ import annotations

import pygame

from neon_breaker.screens.render import draw_text
from neon_breaker.screens.ui import END_INPUT_LOCK, draw_title
from neon_breaker.settings import LOGICAL_W, NEON_CYAN, WHITE


class GameOverScreen:
    def __init__(self, score: int, victory: bool = False) -> None:
        self.score = score
        self.victory = victory
        self.next_screen: str | None = None
        self.age = 0.0

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.age < END_INPUT_LOCK:
            return
        if event.type == pygame.KEYDOWN or (
            event.type == pygame.MOUSEBUTTONDOWN and event.button in (1, 3)  # nicht das Mausrad
        ):
            self.next_screen = "menu"

    def update(self, dt: float) -> None:
        self.age += dt

    def draw(self, surface: pygame.Surface) -> None:
        draw_title(surface, "SIEG!" if self.victory else "GAME OVER", 250, 110)
        draw_text(surface, f"SCORE {self.score}", 56, NEON_CYAN, (LOGICAL_W // 2, 380), center=True)
        draw_text(surface, "TASTE DRÜCKEN", 30, WHITE, (LOGICAL_W // 2, 480), center=True)
