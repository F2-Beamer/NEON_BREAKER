import math
import random

from neon_breaker import powerups
from neon_breaker.bricks import Brick
from neon_breaker.game_state import GameState
from neon_breaker.powerups import DURATION, PowerUp
from neon_breaker.settings import LOGICAL_H


def test_wide_widens_paddle_for_ten_seconds():
    g = GameState.new()
    g.apply_powerup("wide")
    assert g.paddle.width == 180
    g.step_timers(DURATION + 0.01)
    assert g.paddle.width == 120


def test_multiball_adds_two_balls():
    g = GameState.new()
    g.apply_powerup("multiball")
    assert len(g.balls) == 3


def test_life_adds_one_life():
    g = GameState.new()
    g.apply_powerup("life")
    assert g.lives == 4


def test_slow_halves_ball_speed_then_restores():
    g = GameState.new()
    base = g.balls[0].speed
    g.apply_powerup("slow")
    assert g.balls[0].speed == base * 0.5
    g.step_timers(DURATION + 0.01)
    assert g.balls[0].speed == base


def test_losing_one_ball_of_many_costs_no_life():
    g = GameState.new()
    g.apply_powerup("multiball")
    g.balls[0].attached = False
    g.balls[0].y = 900
    g.step(0.016)
    assert g.lives == 3


# --- zusätzliche Tests ---------------------------------------------------


def test_powerup_geometry_and_fall():
    p = PowerUp("wide", 100, 50)
    r = p.rect()
    assert (r.width, r.height) == (40, 16)
    assert r.center == (100, 50)
    p.update(0.5)
    assert p.y == 110


def test_multiball_launches_attached_and_rotates_20_degrees():
    g = GameState.new()
    g.apply_powerup("multiball")
    assert all(not b.attached for b in g.balls)
    first = g.balls[0]
    base = math.atan2(first.vy, first.vx)
    angles = sorted(round(math.degrees(math.atan2(b.vy, b.vx) - base)) for b in g.balls[1:])
    assert angles == [-20, 20]
    for b in g.balls:
        assert math.isclose(math.hypot(b.vx, b.vy), 420.0)
        assert (b.x, b.y) == (first.x, first.y)


def test_slow_rescales_velocity_and_applies_to_new_balls():
    g = GameState.new()
    g.launch()
    g.apply_powerup("slow")
    b = g.balls[0]
    assert math.isclose(math.hypot(b.vx, b.vy), 210.0)
    g.apply_powerup("multiball")
    assert all(x.speed == 210.0 for x in g.balls)
    g.step_timers(DURATION + 0.01)
    assert all(math.isclose(math.hypot(x.vx, x.vy), 420.0) for x in g.balls)


def test_laser_sets_timer_only():
    g = GameState.new()
    g.apply_powerup("laser")
    assert g.timers["laser"] == DURATION
    g.step_timers(DURATION + 0.01)
    assert "laser" not in g.timers


def test_timer_refresh_on_recollect():
    g = GameState.new()
    g.apply_powerup("wide")
    g.step_timers(6.0)
    g.apply_powerup("wide")
    assert g.timers["wide"] == DURATION
    assert g.paddle.width == 180
    g.step_timers(6.0)
    assert g.paddle.width == 180


def test_paddle_catches_powerup_applies_and_emits_event():
    g = GameState.new()
    p = g.paddle
    g.powerups.append(PowerUp("life", p.x + p.width / 2, p.y + 4))
    g.step(0.016)
    assert g.lives == 4
    assert g.powerups == []
    assert any(e[0] == "powerup" for e in g.events)


def test_powerup_falling_off_screen_is_removed():
    g = GameState.new()
    g.powerups.append(PowerUp("life", 10, LOGICAL_H + 20))
    g.step(0.016)
    assert g.powerups == []
    assert g.lives == 3


def _one_brick_state(seed=1):
    g = GameState.new(seed=seed)
    b = Brick(0, 0, "normal")
    g.bricks = [b, Brick(5, 5, "normal")]
    return g, b


def test_destroyed_brick_drops_powerup_when_chance_is_one(monkeypatch):
    monkeypatch.setattr(powerups, "DROP_CHANCE", 1.0)
    g, b = _one_brick_state()
    g._destroy(b)
    assert len(g.powerups) == 1
    assert g.powerups[0].kind in powerups.KINDS


def test_no_drop_when_chance_is_zero(monkeypatch):
    monkeypatch.setattr(powerups, "DROP_CHANCE", 0.0)
    g, b = _one_brick_state()
    g._destroy(b)
    assert g.powerups == []


def test_seeded_rng_is_deterministic():
    def run():
        g = GameState.new(seed=42)
        g.bricks = [Brick(c, 0, "normal") for c in range(10)]
        for b in list(g.bricks):
            g._destroy(b)
        return [(p.kind, p.x, p.y) for p in g.powerups]

    assert run() == run()
    assert isinstance(GameState.new().rng, random.Random)


def test_no_life_lost_on_clearing_step():
    g = GameState.new()
    g.bricks = []
    g.balls[0].attached = False
    g.balls[0].y = 900
    g.step(0.016)
    assert g.status == "level_cleared"
    assert g.lives == 3


def test_launch_ignored_unless_playing():
    g = GameState.new()
    g.status = "level_cleared"
    g.launch()
    assert g.balls[0].attached
    g.status = "game_over"
    g.launch()
    assert g.balls[0].attached


def test_life_loss_and_next_level_clear_powerups_and_effects():
    g = GameState.new()
    g.apply_powerup("wide")
    g.apply_powerup("slow")
    g.powerups.append(PowerUp("life", 10, 10))
    g.balls[0].attached = False
    g.balls[0].y = 900
    g.step(0.016)
    assert g.lives == 2
    assert g.powerups == [] and g.timers == {}
    assert g.paddle.width == 120
    assert g.balls[0].speed == 420.0

    g.apply_powerup("wide")
    g.powerups.append(PowerUp("life", 10, 10))
    g.next_level()
    assert g.powerups == [] and g.timers == {}
    assert g.paddle.width == 120
