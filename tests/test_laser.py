from neon_breaker.game_state import GameState
from neon_breaker.laser import Laser


def test_laser_moves_up():
    l = Laser(100, 600)
    l.update(0.1)
    assert l.y < 600


def test_laser_rect_is_4x14_centered():
    r = Laser(100, 200).rect()
    assert (r.width, r.height) == (4, 14)
    assert r.center == (100, 200)


def test_fire_only_while_laser_active():
    g = GameState.new()
    g.fire_lasers()
    assert g.lasers == []
    g.apply_powerup("laser")
    g.fire_lasers()
    assert len(g.lasers) == 2


def test_fire_positions_and_event():
    g = GameState.new()
    g.apply_powerup("laser")
    g.fire_lasers()
    xs = sorted(l.x for l in g.lasers)
    assert xs == [g.paddle.x + 8, g.paddle.x + g.paddle.width - 8]
    assert all(l.y == g.paddle.y for l in g.lasers)
    assert ("laser", g.paddle.x + g.paddle.width / 2, g.paddle.y) in g.events and g.laser_cooldown == 0.4


def test_laser_removes_brick_it_hits():
    g = GameState.new()
    g.apply_powerup("laser")
    brick = g.bricks[0]
    g.lasers = [Laser(brick.rect.centerx, brick.rect.bottom - 2)]
    before = len(g.bricks)
    g.step(0.016)
    assert len(g.bricks) == before - 1


def test_cooldown_blocks_second_volley_then_allows():
    g = GameState.new()
    g.apply_powerup("laser")
    g.fire_lasers()
    g.fire_lasers()
    assert len(g.lasers) == 2
    g.step(0.2)
    g.fire_lasers()
    assert len(g.lasers) == 2
    g.step(0.25)
    g.fire_lasers()
    assert len(g.lasers) == 4


def test_lasers_leaving_top_are_removed():
    g = GameState.new()
    g.lasers = [Laser(5, 3)]
    g.step(0.1)
    assert g.lasers == []


def test_tough_brick_needs_two_laser_hits():
    g = GameState.new()
    brick = g.bricks[0]
    brick.hp = 2
    brick.kind = "tough"
    n = len(g.bricks)
    g.lasers = [Laser(brick.rect.centerx, brick.rect.bottom - 2)]
    g.step(0.016)
    assert len(g.bricks) == n and brick.hp == 1 and g.lasers == []
    g.lasers = [Laser(brick.rect.centerx, brick.rect.bottom - 2)]
    g.step(0.016)
    assert len(g.bricks) == n - 1


def test_laser_hit_awards_points():
    g = GameState.new()
    brick = g.bricks[0]
    g.lasers = [Laser(brick.rect.centerx, brick.rect.bottom - 2)]
    g.step(0.016)
    assert g.score == 10


def test_lasers_cleared_on_next_level():
    g = GameState.new()
    g.apply_powerup("laser")
    g.fire_lasers()
    g.next_level()
    assert g.lasers == [] and g.laser_cooldown == 0
