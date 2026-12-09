"""App: Zustandsautomat um den Spielbildschirm, Fenster, Audio und Hauptschleife."""

from __future__ import annotations

import pygame

from neon_breaker import highscore, prefs
from neon_breaker.audio import Audio
from neon_breaker.display import Display
from neon_breaker.graphics import draw_grid
from neon_breaker.screens.game_over_screen import GameOverScreen
from neon_breaker.screens.game_screen import GameScreen
from neon_breaker.screens.help_screen import HelpScreen
from neon_breaker.screens.highscore_screen import HighscoreScreen
from neon_breaker.screens.menu_screen import MenuScreen
from neon_breaker.screens.name_entry_screen import NameEntryScreen
from neon_breaker.screens.options_screen import OptionsScreen
from neon_breaker.screens.pause_screen import PauseScreen
from neon_breaker.screens.ui import END_INPUT_LOCK
from neon_breaker.settings import FPS, LOGICAL_H, LOGICAL_W


class App:
    def __init__(self) -> None:
        pygame.init()
        saved = prefs.load()
        self.audio = Audio()
        self.audio.enabled = saved["sound"]
        self.audio.music_volume = saved["music_volume"] / prefs.VOLUME_STEPS
        self.display = Display(saved["fullscreen"])
        self.audio.init()
        self.audio.start_music()
        self.canvas = pygame.Surface((LOGICAL_W, LOGICAL_H))
        self.game: GameScreen | None = None
        self.running = True
        self.time = 0.0
        self.state = "menu"
        self.screen = MenuScreen()
        pygame.mouse.set_visible(True)

    # --- Optionen speichern ----------------------------------------------

    def current_prefs(self) -> dict:
        return {
            "sound": self.audio.enabled,
            "music_volume": round(self.audio.music_volume * prefs.VOLUME_STEPS),
            "fullscreen": self.display.fullscreen,
        }

    def save_prefs(self) -> None:
        prefs.save(self.current_prefs())

    # --- Zustandswechsel --------------------------------------------------

    def _switch(self, name: str) -> None:
        prev, screen = self.state, self.screen
        if prev == "options":
            self.save_prefs()
        if name == "quit":
            self.running = False
            return
        if name == "game":
            if prev == "pause" and self.game is not None:
                self.game.reset_input()
                self.game.next_screen = None
                self.screen = self.game
            else:
                self.game = GameScreen(self.audio)
                self.screen = self.game
        elif name == "pause":
            self.game.next_screen = None
            self.screen = PauseScreen()
        elif name in ("game_over", "victory"):
            score = self.game.state.score
            victory = name == "victory"
            self.game = None
            if highscore.qualifies(score):
                name, self.screen = "name_entry", NameEntryScreen(score, victory)
            else:
                name, self.screen = "game_over", GameOverScreen(score, victory)
        elif name == "highscore":
            place = screen.place if prev == "name_entry" else 0
            self.screen = HighscoreScreen(place, END_INPUT_LOCK if prev == "name_entry" else 0.0)
        elif name == "options":
            self.screen = OptionsScreen(self.audio)
        elif name == "help":
            self.screen = HelpScreen()
        elif name == "menu":
            self.game = None
            self.screen = MenuScreen()
        self.state = name
        pygame.mouse.set_visible(name != "game")  # nur im laufenden Spiel verborgen

    # --- Ein Frame --------------------------------------------------------

    def tick(self, dt: float, events: list[pygame.event.Event]) -> None:
        for event in events:
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.VIDEORESIZE:
                self.display.on_resize(event.size)
            elif (event.type == pygame.KEYDOWN and event.key == pygame.K_f
                  and self.state != "name_entry"):
                self.display.toggle_fullscreen()
                self.save_prefs()
            else:
                self.screen.handle_event(event)
            if self.screen.next_screen:
                self._transition()
        self.time += dt
        self.screen.update(dt)
        if self.screen.next_screen:
            self._transition()
        self._draw()

    def _transition(self) -> None:
        target = self.screen.next_screen
        self.screen.next_screen = None
        self._switch(target)

    def _draw(self) -> None:
        if self.state == "pause":
            self.game.draw(self.canvas)
        elif self.state != "game":
            draw_grid(self.canvas, self.time)
        self.screen.draw(self.canvas)
        self.display.present(self.canvas)

    def run(self, max_frames: int | None = None) -> None:
        clock = pygame.time.Clock()
        frames = 0
        try:
            while self.running:
                dt = min(clock.tick(FPS) / 1000.0, 0.05)
                self.tick(dt, pygame.event.get())
                frames += 1
                if max_frames is not None and frames >= max_frames:
                    break
        finally:
            if self.state == "options":  # Fenster geschlossen, waehrend die Optionen offen waren
                self.save_prefs()
            self.audio.stop_music()
            pygame.quit()
