"""Zentrale Konstanten für NEON BREAKER."""

import pathlib
import sys

TITLE = "NEON BREAKER"

LOGICAL_W = 960
LOGICAL_H = 720
FPS = 60

# Level-Dateien: im Build relativ zu PyInstaller's _MEIPASS, sonst im Projektwurzelverzeichnis.
if getattr(sys, "frozen", False):
    LEVEL_DIR: pathlib.Path = pathlib.Path(sys._MEIPASS) / "levels"  # type: ignore[attr-defined]
else:
    LEVEL_DIR = pathlib.Path(__file__).resolve().parent.parent / "levels"

# Highscore-Datei: neben der EXE im Build, sonst im Projektwurzelverzeichnis.
if getattr(sys, "frozen", False):
    HIGHSCORE_PATH: pathlib.Path = pathlib.Path(sys.executable).parent / "highscore.json"
else:
    HIGHSCORE_PATH = pathlib.Path(__file__).resolve().parent.parent / "highscore.json"

# Gespeicherte Optionen liegen neben der Highscore-Datei.
OPTIONS_PATH: pathlib.Path = HIGHSCORE_PATH.with_name("options.json")

BG: tuple[int, int, int] = (6, 4, 18)
NEON_CYAN: tuple[int, int, int] = (0, 240, 255)
NEON_PINK: tuple[int, int, int] = (255, 30, 180)
NEON_YELLOW: tuple[int, int, int] = (255, 230, 0)
WHITE: tuple[int, int, int] = (255, 255, 255)
