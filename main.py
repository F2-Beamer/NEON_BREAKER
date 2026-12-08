from neon_breaker.app import App


def main(max_frames: int | None = None) -> None:
    """Startpunkt des Spiels. Öffnet das Fenster und läuft bis zum Schließen.

    max_frames: optional; beendet die Schleife nach so vielen Frames
    (für headless Smoke-Tests).
    """
    App().run(max_frames)


if __name__ == "__main__":
    main()
