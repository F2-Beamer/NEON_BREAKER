"""Level-Lader: liest textbasierte Level-Dateien (levelNN.txt) aus settings.LEVEL_DIR."""

from neon_breaker import settings
from neon_breaker.bricks import BRICK_H, Brick

COLUMNS = 12
GRID_TOP = 80
CHAR_TO_KIND: dict[str, str] = {
    "#": "normal",
    "=": "tough",
    "$": "gold",
    "*": "explosive",
}
EMPTY_CHAR = "."


class LevelError(Exception):
    """Level-Datei fehlt oder ist fehlerhaft."""


def load_level(number: int) -> list[Brick]:
    path = settings.LEVEL_DIR / f"level{number:02d}.txt"
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise LevelError(f"Level-Datei fehlt: {path.name} ({path})") from exc

    lines = text.splitlines()
    while lines and not lines[-1].strip():
        lines.pop()

    x_offset = (settings.LOGICAL_W - COLUMNS * 72) // 2
    bricks: list[Brick] = []
    for row, line in enumerate(lines):
        if len(line) > COLUMNS:
            raise LevelError(
                f"{path.name}, Zeile {row + 1}: {len(line)} Zeichen, maximal {COLUMNS} erlaubt"
            )
        for col, char in enumerate(line):
            if char == EMPTY_CHAR:
                continue
            if char not in CHAR_TO_KIND:
                raise LevelError(
                    f"{path.name}, Zeile {row + 1}, Spalte {col + 1}: unbekanntes Zeichen {char!r}"
                )
            bricks.append(
                Brick(x_offset + col * 72, GRID_TOP + row * BRICK_H, CHAR_TO_KIND[char])
            )

    if not bricks:
        raise LevelError(f"{path.name}: enthält keine Steine")
    return bricks
