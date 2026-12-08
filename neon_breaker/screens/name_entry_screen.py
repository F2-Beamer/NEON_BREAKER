"""Namenseingabe (3 Zeichen A-Z/0-9) nach einem Highscore-tauglichen Spiel."""

from __future__ import annotations

import pygame

from neon_breaker import highscore
from neon_breaker.screens.render import draw_text
from neon_breaker.screens.ui import END_INPUT_LOCK, draw_title
from neon_breaker.settings import LOGICAL_W, NEON_CYAN, NEON_PINK, NEON_YELLOW, WHITE


class NameEntryScreen:
    def __init__(self, score: int, victory: bool = False) -> None:
        self.score = score
        self.victory = victory
        self.name = ""
        self.place = 0
        self.next_screen: str | None = None
        self.age = 0.0

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.age < END_INPUT_LOCK or event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_BACKSPACE:
            self.name = self.name[:-1]
        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            if highscore.is_valid_name(self.name):
                self.place = highscore.add(self.name, self.score)
                self.next_screen = "highscore"
        else:
            ch = getattr(event, "unicode", "").upper()
            if len(ch) == 1 and ch.isascii() and ch.isalnum() and len(self.name) < 3:
                self.name += ch

    def update(self, dt: float) -> None:
        self.age += dt

    def draw(self, surface: pygame.Surface) -> None:
        draw_title(surface, "SIEG!" if self.victory else "GAME OVER", 150, 100)
        draw_text(surface, f"SCORE {self.score}", 48, NEON_CYAN, (LOGICAL_W // 2, 260), center=True)
        draw_text(surface, "NEUER HIGHSCORE! NAME EINGEBEN:", 34, WHITE, (LOGICAL_W // 2, 340), center=True)
        shown = self.name.ljust(3, "_")
        draw_text(surface, " ".join(shown), 96, NEON_YELLOW, (LOGICAL_W // 2, 450), center=True)
        draw_text(surface, "ENTER: BESTÄTIGEN   RÜCKTASTE: LÖSCHEN", 26, NEON_PINK,
                  (LOGICAL_W // 2, 560), center=True)
