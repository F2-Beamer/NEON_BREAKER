import pygame

from neon_breaker.audio import Audio
from neon_breaker.display import Display
from neon_breaker.screens.game_screen import GameScreen
from neon_breaker.screens.render import draw_text
from neon_breaker.settings import FPS, LOGICAL_H, LOGICAL_W, NEON_PINK, WHITE


def main(max_frames: int | None = None) -> None:
    """Startpunkt des Spiels. Öffnet das Fenster und läuft bis zum Schließen.

    max_frames: optional; beendet die Schleife nach so vielen Frames
    (für headless Smoke-Tests).
    """
    pygame.init()
    audio = Audio()
    try:
        display = Display()
        audio.init()
        audio.start_music()
        canvas = pygame.Surface((LOGICAL_W, LOGICAL_H))
        clock = pygame.time.Clock()
        screen = GameScreen(audio)
        paused = False
        end_text: str | None = None

        frames = 0
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_f:
                    display.toggle_fullscreen()
                elif event.type == pygame.VIDEORESIZE:
                    display.on_resize(event.size)
                elif end_text is not None:
                    if event.type == pygame.KEYDOWN:
                        running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    paused = not paused
                    if not paused:
                        screen.reset_input()
                    screen.next_screen = None
                elif not paused:
                    screen.handle_event(event)

            if screen.next_screen == "pause":
                paused = True
                screen.next_screen = None
            elif screen.next_screen in ("game_over", "victory"):
                end_text = "GAME OVER" if screen.next_screen == "game_over" else "SIEG!"
                screen.next_screen = None

            dt = min(clock.tick(FPS) / 1000.0, 0.05)
            if not paused and end_text is None:
                screen.update(dt)
            screen.draw(canvas)
            if paused:
                draw_text(canvas, "PAUSE - ESC: WEITER", 56, WHITE, (LOGICAL_W // 2, 340), center=True)
            if end_text is not None:
                draw_text(canvas, end_text, 96, NEON_PINK, (LOGICAL_W // 2, 320), center=True)
                draw_text(canvas, "TASTE DRÜCKEN", 36, WHITE, (LOGICAL_W // 2, 400), center=True)
            display.present(canvas)

            frames += 1
            if max_frames is not None and frames >= max_frames:
                running = False
    finally:
        audio.stop_music()
        pygame.quit()


if __name__ == "__main__":
    main()
