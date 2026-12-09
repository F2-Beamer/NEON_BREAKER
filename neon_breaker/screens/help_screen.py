"""Anleitung: mehrere Seiten zu Spielziel, Steinen, Boni und Steuerung."""

from __future__ import annotations

import pygame

from neon_breaker.graphics import draw_glow_rect
from neon_breaker.powerups import POWERUP_H, POWERUP_W
from neon_breaker.screens.render import (
    BRICK_COLORS,
    POWERUP_COLORS,
    POWERUP_LABELS,
    draw_text,
)
from neon_breaker.screens.ui import draw_title
from neon_breaker.settings import LOGICAL_W, NEON_CYAN, NEON_PINK, NEON_YELLOW, WHITE

TEXT_X = 80
ICON_X = 130
NAME_X = 210
DESC_X = 420
ROW_Y0 = 185
TEXT_SIZE = 30
NAME_SIZE = 32
DESC_SIZE = 27

# Jede Seite: (Titel, Art, Zeilen). Art "text": Fliesstext; "bricks"/"powerups": (Art, Name, Text);
# "keys": (Taste, Funktion).
PAGES: list[tuple[str, str, list]] = [
    ("DAS SPIEL", "text", [
        "Zerstöre mit dem Ball alle Steine eines Levels.",
        "Fällt der Ball unten aus dem Bild, kostet das ein Leben.",
        "Du startest mit 3 Leben. Es gibt 10 Level.",
        "Ab Level 6 wird der Ball mit jedem Level schneller.",
        "",
        "Level 10: der KERNWÄCHTER. Zerschlage seinen Ring,",
        "dann triff den Kern 10-mal. Weiche seinen Geschossen",
        "aus - ein Treffer kostet ein Leben.",
        "",
        "Punkte: Steine 10-50, Kerntreffer 100, Boss-Sieg 1000.",
        "Die besten 10 Ergebnisse kommen in die Highscore-Liste.",
    ]),
    ("DIE STEINE", "bricks", [
        ("normal", "NORMAL", "1 Treffer, 10 Punkte"),
        ("tough", "HART", "2 Treffer, 20 Punkte"),
        ("gold", "GOLD", "1 Treffer, 50 Punkte"),
        ("explosive", "EXPLOSIV", "Reißt Nachbarn mit, 30 Punkte"),
        ("ring", "RING", "Schild des Bosses, 2 Treffer"),
    ]),
    ("BONUSSTEINE", "powerups", [
        ("wide", "BREIT", "Schläger 1,5x breiter (10 s)"),
        ("multiball", "MULTIBALL", "Zwei zusätzliche Bälle"),
        ("slow", "LANGSAM", "Ball halb so schnell (10 s)"),
        ("life", "LEBEN", "Ein Extraleben"),
        ("laser", "LASER", "Schläger schießt (10 s)"),
    ]),
    ("STEUERUNG", "keys", [
        ("MAUS / PFEILE / A D", "Schläger bewegen"),
        ("LINKSKLICK / LEERTASTE", "Ball starten"),
        ("KLICK / LEERTASTE HALTEN", "Laser feuern (mit X-Bonus)"),
        ("ESC", "Pause / zurück"),
        ("F", "Vollbild an/aus"),
        ("PFEILE HOCH/RUNTER", "Im Menü wählen"),
        ("ENTER / LEERTASTE", "Bestätigen"),
        ("PFEILE LINKS/RECHTS", "Lautstärke (Optionen)"),
    ]),
]

FOOTNOTES = {
    "bricks": "Jeder zerstörte Stein lässt mit 20 % Chance einen Bonus fallen.",
    "powerups": "Fange den fallenden Bonus mit dem Schläger auf.",
}


class HelpScreen:
    def __init__(self) -> None:
        self.next_screen: str | None = None
        self.page = 0

    def _turn(self, step: int) -> None:
        target = self.page + step
        if target >= len(PAGES):
            self.next_screen = "menu"
        else:
            self.page = max(0, target)

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.next_screen = "menu"
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                self._turn(-1)
            elif event.key in (pygame.K_RIGHT, pygame.K_d, pygame.K_RETURN,
                               pygame.K_KP_ENTER, pygame.K_SPACE):
                self._turn(1)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                self._turn(1)
            elif event.button == 3:
                self._turn(-1)

    def update(self, dt: float) -> None:
        pass

    # --- Zeichnen ---------------------------------------------------------

    def text_items(self, page: int) -> list[tuple[str, int, int]]:
        """(Text, Schriftgroesse, linke x-Position) aller Texte einer Seite (fuer Layout-Tests)."""
        _, kind, rows = PAGES[page]
        if kind == "text":
            return [(line, TEXT_SIZE, TEXT_X) for line in rows]
        if kind == "keys":
            return [item for key, desc in rows
                    for item in ((key, DESC_SIZE, TEXT_X), (desc, DESC_SIZE, 560))]
        return [item for _, name, desc in rows
                for item in ((name, NAME_SIZE, NAME_X), (desc, DESC_SIZE, DESC_X))]

    def draw(self, surface: pygame.Surface) -> None:
        title, kind, rows = PAGES[self.page]
        draw_title(surface, title, 95, 80, NEON_CYAN)
        if kind == "text":
            for i, line in enumerate(rows):
                draw_text(surface, line, TEXT_SIZE, WHITE, (TEXT_X, 170 + i * 38))
        elif kind == "keys":
            for i, (key, desc) in enumerate(rows):
                y = 175 + i * 52
                draw_text(surface, key, DESC_SIZE, NEON_YELLOW, (TEXT_X, y))
                draw_text(surface, desc, DESC_SIZE, WHITE, (560, y))
        else:
            for i, (item, name, desc) in enumerate(rows):
                cy = ROW_Y0 + 12 + i * 70
                if kind == "bricks":
                    color = BRICK_COLORS[item]
                    rect = pygame.Rect(0, 0, 72, 24)
                else:
                    color = POWERUP_COLORS[item]
                    rect = pygame.Rect(0, 0, POWERUP_W, POWERUP_H)
                rect.center = (ICON_X, cy)
                draw_glow_rect(surface, rect, color)
                if kind == "powerups":
                    draw_text(surface, POWERUP_LABELS[item], 20, color, rect.center, center=True)
                draw_text(surface, name, NAME_SIZE, color, (NAME_X, cy - 11))
                draw_text(surface, desc, DESC_SIZE, WHITE, (DESC_X, cy - 9))
            note = FOOTNOTES[kind]
            draw_text(surface, note, 26, NEON_PINK, (LOGICAL_W // 2, 560), center=True)
        footer = (f"SEITE {self.page + 1}/{len(PAGES)}   "
                  "PFEILE LINKS/RECHTS: BLÄTTERN   ESC: ZURÜCK")
        draw_text(surface, footer, 24, NEON_YELLOW, (LOGICAL_W // 2, 670), center=True)
