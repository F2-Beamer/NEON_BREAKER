"""Fenster, Vollbild und Skalierung der logischen 960x720-Oberfläche."""

import pygame

from neon_breaker.settings import LOGICAL_H, LOGICAL_W, TITLE


def scale_rect(win_w: int, win_h: int) -> pygame.Rect:
    """Größtmögliches 4:3-Rechteck im Fenster, zentriert (Letterbox/Pillarbox)."""
    w = min(win_w, win_h * 4 // 3)
    h = w * 3 // 4
    x = (win_w - w) // 2
    y = (win_h - h) // 2
    return pygame.Rect(x, y, w, h)


class Display:
    """Hält das Fenster und rendert die logische Oberfläche skaliert hinein."""

    def __init__(self, fullscreen: bool = False) -> None:
        self._fullscreen = False
        self._scaled: pygame.Surface | None = None  # Zielpuffer fuer smoothscale, je Zielgroesse
        self._set_windowed_mode((LOGICAL_W, LOGICAL_H))
        pygame.display.set_caption(TITLE)
        if fullscreen:
            self.toggle_fullscreen()

    @property
    def fullscreen(self) -> bool:
        return self._fullscreen

    def _set_windowed_mode(self, size: tuple[int, int]) -> None:
        self._scaled = None
        pygame.display.set_mode(size, pygame.RESIZABLE)

    def toggle_fullscreen(self) -> None:
        self._fullscreen = not self._fullscreen
        self._scaled = None
        if self._fullscreen:
            # (0, 0) nimmt die Desktop-Auflösung; die Skalierung passt sich an.
            pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self._set_windowed_mode((LOGICAL_W, LOGICAL_H))

    def on_resize(self, size: tuple[int, int]) -> None:
        """Fenstergröße nach VIDEORESIZE übernehmen (nur im Fenstermodus nötig)."""
        if not self._fullscreen and size[0] > 0 and size[1] > 0:
            self._set_windowed_mode(size)

    def present(self, logical_surface: pygame.Surface) -> None:
        """Logische Oberfläche in das aktuelle Fenster skaliert zeichnen."""
        window = pygame.display.get_surface()
        win_w, win_h = window.get_size()
        rect = scale_rect(win_w, win_h)
        window.fill((0, 0, 0))
        if rect.w > 0 and rect.h > 0:
            if self._scaled is None or self._scaled.get_size() != rect.size:
                self._scaled = pygame.Surface(rect.size, 0, logical_surface)
            pygame.transform.smoothscale(logical_surface, rect.size, self._scaled)
            window.blit(self._scaled, rect.topleft)
        pygame.display.flip()


def window_to_logical(pos: tuple[float, float], win_size: tuple[int, int]) -> tuple[float, float]:
    """Rechnet Fensterkoordinaten (z. B. Mausposition) in logische 960x720-Koordinaten um."""
    rect = scale_rect(win_size[0], win_size[1])
    if rect.w <= 0 or rect.h <= 0:
        return (0.0, 0.0)
    return (
        (pos[0] - rect.x) * LOGICAL_W / rect.w,
        (pos[1] - rect.y) * LOGICAL_H / rect.h,
    )
