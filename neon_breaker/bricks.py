"""Steine: reine Logik, keine Zeichnung."""

import pygame

BRICK_W = 72
BRICK_H = 24

HP_BY_KIND: dict[str, int] = {
    "normal": 1,
    "tough": 2,
    "gold": 1,
    "explosive": 1,
    "ring": 2,
}

RING_W = 48


class Brick:
    def __init__(self, x: int, y: int, kind: str) -> None:
        if kind not in HP_BY_KIND:
            raise ValueError(f"Unbekannte Steinart: {kind!r}")
        self.kind: str = kind
        self.hp: int = HP_BY_KIND[kind]
        self.rect: pygame.Rect = pygame.Rect(x, y, RING_W if kind == "ring" else BRICK_W, BRICK_H)

    @property
    def alive(self) -> bool:
        return self.hp > 0

    def hit(self) -> bool:
        """Verarbeitet einen Treffer. True, wenn der Stein durch diesen Treffer zerstört wird."""
        if not self.alive:
            return False
        self.hp -= 1
        return self.hp == 0
