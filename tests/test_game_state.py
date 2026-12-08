from neon_breaker.bricks import Brick
from neon_breaker.game_state import GameState


def test_starts_with_three_lives_and_level_one():
    g = GameState.new()
    assert g.lives == 3 and g.level == 1 and g.status == "playing"


def test_losing_last_ball_costs_a_life():
    g = GameState.new()
    g.balls[0].attached = False
    g.balls[0].y = 900
    g.step(0.016)
    assert g.lives == 2 and len(g.balls) == 1
    assert g.balls[0].attached


def test_game_over_after_last_life():
    g = GameState.new()
    g.lives = 1
    g.balls[0].attached = False
    g.balls[0].y = 900
    g.step(0.016)
    assert g.status == "game_over"
    assert g.balls == []


def test_clearing_all_bricks_sets_level_cleared():
    g = GameState.new()
    g.bricks = []
    g.step(0.016)
    assert g.status == "level_cleared"


def test_attached_ball_follows_paddle():
    g = GameState.new()
    g.paddle.move_to(300)
    g.step(0.016)
    assert g.balls[0].x == 300


def test_launch_releases_attached_balls():
    g = GameState.new()
    g.launch()
    assert not g.balls[0].attached and g.balls[0].vy < 0


def _free_ball(g, x, y, vx, vy):
    b = g.balls[0]
    b.attached = False
    b.x, b.y, b.vx, b.vy = x, y, vx, vy
    return b


def test_brick_hit_reflects_ball_and_scores():
    g = GameState.new()
    g.bricks = [Brick(400, 300, "normal"), Brick(0, 0, "gold")]
    b = _free_ball(g, 436, 340, 0, -420)
    for _ in range(20):
        g.step(0.01)
    assert b.vy > 0
    assert g.score == 10
    assert len(g.bricks) == 1


def test_tough_brick_needs_two_hits_and_scores_on_destroy():
    g = GameState.new()
    g.bricks = [Brick(400, 300, "tough"), Brick(0, 0, "gold")]
    _free_ball(g, 436, 340, 0, -420)
    g.step(0.1)
    assert g.score == 0 and len(g.bricks) == 2


def test_brick_event_emitted_with_center_and_cleared_each_step():
    g = GameState.new()
    g.bricks = [Brick(400, 300, "normal"), Brick(0, 0, "gold")]
    _free_ball(g, 436, 330, 0, -420)
    seen = []
    for _ in range(10):
        g.step(0.01)
        seen += g.events
    assert ("brick", 436.0, 312.0) in seen
    g.step(0.001)
    assert ("brick", 436.0, 312.0) not in g.events


def test_paddle_bounce_event():
    g = GameState.new()
    p = g.paddle
    _free_ball(g, p.x + p.width / 2, p.y - 10, 0, 420)
    g.step(0.02)
    assert g.balls[0].vy < 0
    assert any(e[0] == "paddle" for e in g.events)


def test_life_lost_event():
    g = GameState.new()
    g.balls[0].attached = False
    g.balls[0].y = 900
    g.step(0.016)
    assert any(e[0] == "life_lost" for e in g.events)


def test_explosive_chain_destroys_neighbours_and_scores_each():
    g = GameState.new()
    far = Brick(0, 0, "gold")
    e1 = Brick(400, 300, "explosive")
    e2 = Brick(472, 300, "explosive")   # neighbour, chains
    n = Brick(544, 324, "normal")       # neighbour of e2 (diagonal)
    out = Brick(700, 500, "normal")     # untouched
    g.bricks = [far, e1, e2, n, out]
    _free_ball(g, 436, 340, 0, -420)
    for _ in range(10):
        g.step(0.01)
    assert g.score == 30 + 30 + 10
    assert set(map(id, g.bricks)) == {id(far), id(out)}
    assert sum(1 for _ in g.bricks if not _.alive) == 0


def test_next_level_resets_balls_and_bricks():
    g = GameState.new()
    g.bricks = []
    g.step(0.016)
    g.launch()
    g.next_level()
    assert g.level == 2 and g.status == "playing"
    assert len(g.bricks) > 0
    assert len(g.balls) == 1 and g.balls[0].attached
