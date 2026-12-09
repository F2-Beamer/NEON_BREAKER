import contextlib
import os
import sys
from pathlib import Path

from neon_breaker.app import App


def selftest(out_path: Path, frames: int = 60) -> bool:
    """Lädt alle 10 Level, lässt die App kurz laufen und schreibt das Ergebnis in out_path."""
    try:
        from neon_breaker.levels import load_level

        for n in range(1, 11):
            if not load_level(n):
                raise RuntimeError(f"Level {n} leer")
        App().run(frames)
        with contextlib.suppress(OSError):
            out_path.write_text("SELFTEST OK", encoding="utf-8")
        return True
    except Exception as exc:  # noqa: BLE001
        with contextlib.suppress(OSError):
            out_path.write_text(f"SELFTEST FAIL: {exc!r}", encoding="utf-8")
        return False


def _selftest_path() -> Path:
    base = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).parent
    return base / "selftest_result.txt"


def main(max_frames: int | None = None) -> None:
    """Startpunkt des Spiels. Öffnet das Fenster und läuft bis zum Schließen.

    max_frames: optional; beendet die Schleife nach so vielen Frames
    (für headless Smoke-Tests). Mit NEON_BREAKER_SELFTEST=1 läuft stattdessen
    ein kurzer Selbsttest (Exit-Code 0 bei Erfolg, Ergebnisdatei neben der exe).
    """
    if os.environ.get("NEON_BREAKER_SELFTEST") == "1":
        sys.exit(0 if selftest(_selftest_path()) else 1)
    App().run(max_frames)


if __name__ == "__main__":
    main()
