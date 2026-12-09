"""Optionen: Sound an/aus, Musik-Lautstaerke (10 Stufen). Die App speichert sie beim Verlassen."""

from __future__ import annotations

import pygame

from neon_breaker.audio import Audio
from neon_breaker.graphics import draw_glow_rect
from neon_breaker.screens.render import draw_text, text_size
from neon_breaker.screens.ui import MenuList, draw_title, logical_pos
from neon_breaker.settings import LOGICAL_W, NEON_CYAN, NEON_PINK, NEON_YELLOW, WHITE

STEPS = 10
BAR_W = 16
BAR_GAP = 6
LABEL = "MUSIK:"
LABEL_SIZE = 44
LABEL_PAD = 20


class OptionsScreen:
    def __init__(self, audio: Audio) -> None:
        self.audio = audio
        self.next_screen: str | None = None
        self.menu = MenuList(["", "", "ZURÜCK"], 330)
        self._refresh()

    def _refresh(self) -> None:
        self.menu.items[0] = f"SOUND: {'AN' if self.audio.enabled else 'AUS'}"

    def _level(self) -> int:
        return round(self.audio.music_volume * STEPS)

    def _set_level(self, n: int) -> None:
        self.audio.set_music_volume(max(0, min(STEPS, n)) / STEPS)

    def _bar_rect(self, i: int) -> pygame.Rect:
        row = self.menu.rect(1)
        total = STEPS * BAR_W + (STEPS - 1) * BAR_GAP
        r = pygame.Rect(0, 0, BAR_W, 26)
        r.midleft = (row.right - total - 16 + i * (BAR_W + BAR_GAP), row.centery)
        return r

    def label_rect(self) -> pygame.Rect:
        """Rechteck der Beschriftung \"MUSIK:\", linksbuendig in der Zeile (links der Balken)."""
        row = self.menu.rect(1)
        r = pygame.Rect((0, 0), text_size(LABEL, LABEL_SIZE))
        r.midleft = (row.left + LABEL_PAD, row.centery)
        return r

    def layout(self) -> tuple[pygame.Rect, list[pygame.Rect]]:
        """Beschriftung und Lautstaerkebalken der MUSIK-Zeile."""
        return self.label_rect(), [self._bar_rect(i) for i in range(STEPS)]

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.next_screen = "menu"
            return
        if event.type == pygame.KEYDOWN and self.menu.selected == 1:
            if event.key in (pygame.K_LEFT, pygame.K_a):
                self._set_level(self._level() - 1)
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                self._set_level(self._level() + 1)
        choice = self.menu.handle_event(event)
        if choice == 0:
            self.audio.set_enabled(not self.audio.enabled)
        elif choice == 1:
            if event.type == pygame.MOUSEBUTTONDOWN:
                x = logical_pos(event.pos)[0]
                label, bars = self.layout()
                if x < label.right:
                    pass  # Klick auf die Beschriftung aendert nichts
                elif x < bars[0].left:
                    self._set_level(0)
                else:
                    self._set_level(sum(1 for b in bars if x >= b.left))
            else:  # Enter/Leertaste: eine Stufe weiter, am Ende wieder 0
                self._set_level(self._level() + 1 if self._level() < STEPS else 0)
        elif choice == 2:
            self.next_screen = "menu"
        self._refresh()

    def update(self, dt: float) -> None:
        pass

    def draw(self, surface: pygame.Surface) -> None:
        draw_title(surface, "OPTIONEN", 170, 90, NEON_CYAN)
        self.menu.draw(surface)
        label, _ = self.layout()
        selected = self.menu.selected == 1
        draw_text(surface, LABEL, LABEL_SIZE if selected else 40, NEON_YELLOW if selected else WHITE,
                  label.topleft)
        level = self._level()
        for i in range(STEPS):
            rect = self._bar_rect(i)
            if i < level:
                draw_glow_rect(surface, rect, NEON_PINK, 2)
            else:
                pygame.draw.rect(surface, (70, 60, 100), rect, 2)
        draw_text(surface, "PFEILE LINKS/RECHTS: LAUTSTÄRKE   ESC: ZURÜCK", 24, NEON_YELLOW,
                  (LOGICAL_W // 2, 640), center=True)
