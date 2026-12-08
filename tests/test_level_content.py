from neon_breaker import settings
from neon_breaker.game_state import GameState
from neon_breaker.levels import load_level

COLUMNS = 12
ROWS = 8


def _layout(n: int) -> list[str]:
    text = (settings.LEVEL_DIR / f"level{n:02d}.txt").read_text(encoding="utf-8")
    return text.splitlines()


def _kinds(n: int) -> list[str]:
    return [b.kind for b in load_level(n)]


def test_each_level_has_between_20_and_80_bricks_except_boss():
    for n in range(1, 10):
        count = len(load_level(n))
        assert 20 <= count <= 80, f"Level {n}: {count}"


def test_levels_get_harder_in_brick_hp():
    tough_counts = [_kinds(n).count("tough") for n in range(1, 10)]
    assert tough_counts[-1] > tough_counts[0]


def test_every_level_file_is_exactly_8_lines_of_12_chars():
    for n in range(1, 11):
        lines = _layout(n)
        assert len(lines) == ROWS, f"Level {n}: {len(lines)} Zeilen"
        for row, line in enumerate(lines, start=1):
            assert len(line) == COLUMNS, f"Level {n}, Zeile {row}: {len(line)} Zeichen"


def test_levels_one_to_nine_contain_gold():
    for n in range(1, 10):
        assert "gold" in _kinds(n), f"Level {n} enthält kein Gold"


def test_explosives_only_appear_from_level_six():
    for n in range(1, 6):
        assert "explosive" not in _kinds(n), f"Level {n} enthält Explosive"
    assert any("explosive" in _kinds(n) for n in range(6, 10))


def test_boss_level_is_a_border_with_bricks():
    assert len(load_level(10)) > 0


def test_headless_playthrough_scores_on_every_level():
    # Paddle folgt dem Ball, Ball wird nach Verlust wieder gestartet.
    # Simuliert maximal 120 s bei dt = 1/60 pro Level.
    dt = 1 / 60
    max_steps = int(120 / dt)
    for n in range(1, 10):
        g = GameState.new(level=n, seed=n)
        g.launch()
        for _ in range(max_steps):
            if g.status != "playing":
                break
            if any(b.attached for b in g.balls):
                g.launch()
            if g.balls:
                g.paddle.move_to(g.balls[0].x)
            g.step(dt)
        assert g.score > 0, f"Level {n}: kein Punkt erzielt"
