import pygame

from neon_breaker.display import Display
from neon_breaker.settings import BG, FPS, LOGICAL_H, LOGICAL_W


def main(max_frames: int | None = None) -> None:
    """Startpunkt des Spiels. Öffnet das Fenster und läuft bis zum Schließen.

    max_frames: optional; beendet die Schleife nach so vielen Frames
    (für headless Smoke-Tests).
    """
    pygame.init()
    try:
        display = Display()
        canvas = pygame.Surface((LOGICAL_W, LOGICAL_H))
        clock = pygame.time.Clock()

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

            canvas.fill(BG)
            display.present(canvas)
            clock.tick(FPS)

            frames += 1
            if max_frames is not None and frames >= max_frames:
                running = False
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
