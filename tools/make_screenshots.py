"""Erzeugt die Screenshots für die README unter docs/screenshots/.

Läuft headless (SDL-Dummy-Treiber) und rendert echte Spielszenen:
    .venv\\Scripts\\python.exe tools\\make_screenshots.py
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pygame  # noqa: E402

from neon_breaker.game_state import GameState  # noqa: E402
from neon_breaker.graphics import draw_grid  # noqa: E402
from neon_breaker.powerups import PowerUp  # noqa: E402
from neon_breaker.screens.game_screen import GameScreen  # noqa: E402
from neon_breaker.screens.help_screen import HelpScreen  # noqa: E402
from neon_breaker.screens.menu_screen import MenuScreen  # noqa: E402
from neon_breaker.settings import LOGICAL_H, LOGICAL_W  # noqa: E402

OUT = ROOT / "docs" / "screenshots"
DT = 1 / 60


def _follow(screen: GameScreen, frames: int) -> None:
    """Lässt das Spiel laufen; der Schläger folgt automatisch dem tiefsten Ball."""
    for _ in range(frames):
        balls = [b for b in screen.state.balls if not b.attached]
        if balls:
            screen.state.paddle.move_to(max(balls, key=lambda b: b.y).x)
        screen.update(DT)


def menu(surf: pygame.Surface) -> None:
    draw_grid(surf, 1.0)
    MenuScreen().draw(surf)


def gameplay(surf: pygame.Surface) -> None:
    screen = GameScreen(state=GameState.new(level=3, seed=7))
    screen.state.launch()
    _follow(screen, 240)
    # Bis zum nächsten Steintreffer weiterlaufen, damit Funken zu sehen sind.
    for _ in range(600):
        _follow(screen, 1)
        if len(screen.particles) >= 12 and screen.state.balls[0].y > 300:
            break
    screen.draw(surf)


def powerups(surf: pygame.Surface) -> None:
    screen = GameScreen(state=GameState.new(level=4, seed=3))
    state = screen.state
    state.launch()
    _follow(screen, 240)
    state.apply_powerup("wide")
    state.apply_powerup("laser")
    state.apply_powerup("multiball")
    _follow(screen, 50)
    state.fire_lasers()
    _follow(screen, 8)
    state.laser_cooldown = 0
    state.fire_lasers()
    _follow(screen, 3)
    state.powerups.append(PowerUp("life", 300, 430))
    state.powerups.append(PowerUp("slow", 640, 360))
    screen.draw(surf)


def boss(surf: pygame.Surface) -> None:
    screen = GameScreen(state=GameState.new(level=10, seed=5))
    screen.state.launch()
    _follow(screen, 75)
    screen.draw(surf)


def help_page(surf: pygame.Surface) -> None:
    draw_grid(surf, 1.0)
    help_screen = HelpScreen()
    help_screen.page = 2
    help_screen.draw(surf)


SHOTS = {
    "menu.png": menu,
    "gameplay.png": gameplay,
    "powerups.png": powerups,
    "boss.png": boss,
    "help.png": help_page,
}


def main() -> None:
    pygame.init()
    pygame.display.set_mode((LOGICAL_W, LOGICAL_H))
    OUT.mkdir(parents=True, exist_ok=True)
    for name, render in SHOTS.items():
        surf = pygame.Surface((LOGICAL_W, LOGICAL_H))
        render(surf)
        pygame.image.save(surf, str(OUT / name))
        print("geschrieben:", OUT / name)
    pygame.quit()


if __name__ == "__main__":
    main()
