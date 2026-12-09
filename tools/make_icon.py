"""Erzeugt assets/neon_breaker.ico (PNG-Eintraege 256/64/48/32/16) mit pygame, ohne Pillow."""

from __future__ import annotations

import io
import os
import pathlib
import struct

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "neon_breaker.ico"
SIZES = (256, 64, 48, 32, 16)

BG = (6, 4, 18)
CYAN = (0, 240, 255)
PINK = (255, 30, 180)
YELLOW = (255, 230, 0)
ORANGE = (255, 130, 30)


def _glow_rect(surf: pygame.Surface, rect: pygame.Rect, color, width: int) -> None:
    for grow, div in ((10, 6), (5, 3)):
        glow = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
        pygame.draw.rect(glow, (*color, 255 // div), rect.inflate(grow, grow), width + grow // 2,
                         border_radius=6)
        surf.blit(glow, (0, 0))
    pygame.draw.rect(surf, color, rect, width, border_radius=4)


def draw_master() -> pygame.Surface:
    s = pygame.Surface((256, 256), pygame.SRCALPHA)
    pygame.draw.rect(s, (*BG, 255), (0, 0, 256, 256), border_radius=44)
    pygame.draw.rect(s, PINK, (4, 4, 248, 248), 6, border_radius=42)
    colors = (CYAN, PINK, YELLOW, ORANGE)
    for row, y in enumerate((44, 78)):
        for col in range(3):
            color = colors[(row * 3 + col) % len(colors)]
            _glow_rect(s, pygame.Rect(34 + col * 66, y, 56, 24), color, 6)
    _glow_rect(s, pygame.Rect(70, 196, 116, 20), CYAN, 0)
    for r, a in ((26, 50), (18, 110)):
        glow = pygame.Surface((256, 256), pygame.SRCALPHA)
        pygame.draw.circle(glow, (255, 255, 255, a), (150, 150), r)
        s.blit(glow, (0, 0))
    pygame.draw.circle(s, (255, 255, 255), (150, 150), 13)
    return s


def _png(surf: pygame.Surface) -> bytes:
    buf = io.BytesIO()
    pygame.image.save(surf, buf, "icon.png")
    return buf.getvalue()


def main() -> None:
    pygame.init()
    master = draw_master()
    images = [_png(pygame.transform.smoothscale(master, (n, n))) for n in SIZES]
    header = struct.pack("<HHH", 0, 1, len(images))
    offset = 6 + 16 * len(images)
    entries = b""
    for n, data in zip(SIZES, images):
        entries += struct.pack("<BBBBHHII", n % 256, n % 256, 0, 0, 1, 32, len(data), offset)
        offset += len(data)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_bytes(header + entries + b"".join(images))
    pygame.image.save(master, str(OUT.with_suffix(".png")))
    print(f"Fertig: {OUT}")


if __name__ == "__main__":
    main()
