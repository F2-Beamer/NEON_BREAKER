import pygame

from neon_breaker import __version__

WINDOW_WIDTH = 960
WINDOW_HEIGHT = 720
WINDOW_TITLE = "NEON BREAKER"
FPS = 60


def main(max_frames: int | None = None) -> None:
    """Startpunkt des Spiels. Öffnet das Fenster und läuft bis zum Schließen.

    max_frames: optional; beendet die Schleife nach so vielen Frames
    (für headless Smoke-Tests).
    """
    pygame.init()
    try:
        screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption(f"{WINDOW_TITLE} {__version__}")
        clock = pygame.time.Clock()

        frames = 0
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

            screen.fill((0, 0, 0))
            pygame.display.flip()
            clock.tick(FPS)

            frames += 1
            if max_frames is not None and frames >= max_frames:
                running = False
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
