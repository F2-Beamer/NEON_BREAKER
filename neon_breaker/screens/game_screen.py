"""Spielbildschirm: verbindet GameState mit Eingabe, Audio, Partikeln und Zeichnung."""

from __future__ import annotations

import pygame

from neon_breaker import particles
from neon_breaker.audio import Audio
from neon_breaker.display import window_to_logical
from neon_breaker.game_state import GameState
from neon_breaker.graphics import draw_grid
from neon_breaker.screens import render
from neon_breaker.settings import NEON_CYAN, NEON_PINK, NEON_YELLOW

BANNER_TIME = 2.0
MAX_PARTICLES = 400


class GameScreen:
    def __init__(self, audio: Audio | None = None, state: GameState | None = None) -> None:
        self.audio = audio
        self.state = state if state is not None else GameState.new()
        self.next_screen: str | None = None
        self.particles: list[particles.Particle] = []
        self.banner_timer: float = 0.0
        self._time: float = 0.0
        self._mouse_down = False
        self._colors: dict[tuple[int, int], tuple[int, int, int]] = {}

    # --- Eingabe ----------------------------------------------------------

    def reset_input(self) -> None:
        """Verwirft gehaltene Eingaben (z. B. nach Pause, wenn ein MOUSEBUTTONUP verloren ging)."""
        self._mouse_down = False

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.MOUSEMOTION:
            surface = pygame.display.get_surface()
            size = surface.get_size() if surface else (960, 720)
            x, _ = window_to_logical(event.pos, size)
            self.state.paddle.move_to(x)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._mouse_down = True
            self.state.launch()
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self._mouse_down = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                self.state.launch()
            elif event.key == pygame.K_ESCAPE:
                self.next_screen = "pause"

    # --- Update -----------------------------------------------------------

    def update(self, dt: float) -> None:
        state = self.state
        self._time += dt
        keys = pygame.key.get_pressed()
        direction = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (
            keys[pygame.K_LEFT] or keys[pygame.K_a]
        )
        if direction:
            state.paddle.move_keys(int(direction), dt)

        if state.status == "level_cleared":
            self.banner_timer += dt
            if self.banner_timer >= BANNER_TIME:
                self.banner_timer = 0.0
                state.next_level()
        else:
            self._snapshot_colors()
            state.step(dt)
            if state.timers.get("laser", 0) > 0 and (self._mouse_held() or keys[pygame.K_SPACE]):
                state.fire_lasers()
            self._spawn_effects()
            if state.status in ("game_over", "victory"):
                self.next_screen = state.status

        for p in self.particles:
            p.update(dt)
        self.particles = [p for p in self.particles if p.alive]

    def _mouse_held(self) -> bool:
        # Zusätzlich gegen die echte Maustaste prüfen, damit ein verlorenes UP nichts festhält.
        if self._mouse_down and not pygame.mouse.get_pressed()[0]:
            self._mouse_down = False
        return self._mouse_down

    def _spawn_effects(self) -> None:
        for name, x, y in self.state.events:
            if self.audio is not None:
                self.audio.play(name)
            if name == "brick":
                color, count = self._brick_color_at(x, y), 12
            elif name == "boss_hit":
                color, count = NEON_PINK, 24
            elif name == "life_lost":
                color, count = NEON_PINK, 20
            elif name == "powerup":
                color, count = NEON_YELLOW, 8
            else:
                continue
            if len(self.particles) < MAX_PARTICLES:
                self.particles.extend(particles.burst(x, y, color, count))
        del self.particles[MAX_PARTICLES:]

    def _snapshot_colors(self) -> None:
        """Merkt Steinfarben vor dem Schritt, denn zerstörte Steine sind danach entfernt."""
        bricks = list(self.state.bricks)
        if self.state.boss is not None:
            bricks += self.state.boss.ring
        self._colors = {(b.rect.centerx, b.rect.centery): render.BRICK_COLORS[b.kind] for b in bricks}

    def _brick_color_at(self, x: float, y: float) -> tuple[int, int, int]:
        return self._colors.get((int(x), int(y)), NEON_CYAN)

    # --- Zeichnen ---------------------------------------------------------

    def draw(self, surface: pygame.Surface) -> None:
        draw_grid(surface, self._time)
        state = self.state
        render.draw_world(surface, state)
        for p in self.particles:
            p.draw(surface)
        hint = state.status == "playing" and any(b.attached for b in state.balls)
        render.draw_hud(surface, state, hint)
        if state.status == "level_cleared":
            render.draw_banner(surface, f"LEVEL {state.level} CLEAR")
