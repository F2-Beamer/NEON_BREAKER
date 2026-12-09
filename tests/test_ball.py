# tests/test_ball.py
from neon_breaker.ball import Ball, MIN_VERTICAL_RATIO
from neon_breaker.paddle import Paddle
import math

def test_ball_reflects_from_left_wall():
    b = Ball(); b.x = 3; b.y = 300; b.vx = -200; b.vy = 100
    b.bounce_walls()
    assert b.vx > 0

def test_ball_reports_loss_below_bottom():
    b = Ball(); b.y = 800
    assert b.bounce_walls() is True

def test_paddle_center_hit_goes_straight_up():
    p = Paddle(); p.move_to(400)
    b = Ball(); b.x = 400; b.y = 650
    b.bounce_paddle(p)
    assert abs(b.vx) < 1e-6 and b.vy < 0

def test_paddle_edge_hit_angles_outward():
    p = Paddle(); p.move_to(400)
    b = Ball(); b.x = p.x + p.width - 1; b.y = 650
    b.bounce_paddle(p)
    assert b.vx > 0

def test_vertical_ratio_never_drops_below_minimum():
    p = Paddle(); p.move_to(400)
    b = Ball(); b.x = p.x + p.width; b.y = 650
    b.bounce_paddle(p)
    ratio = abs(b.vy) / math.hypot(b.vx, b.vy)
    assert ratio >= MIN_VERTICAL_RATIO - 1e-9


def test_multiball_split_keeps_min_vertical_ratio():
    import math

    from neon_breaker.ball import MIN_VERTICAL_RATIO
    from neon_breaker.game_state import GameState

    g = GameState.new()
    b = g.balls[0]
    b.attached = False
    a = math.radians(60)
    b.vx, b.vy = b.speed * math.sin(a), -b.speed * math.cos(a)
    g.apply_powerup("multiball")
    assert len(g.balls) == 3
    for ball in g.balls:
        s = math.hypot(ball.vx, ball.vy)
        assert abs(ball.vy) / s >= MIN_VERTICAL_RATIO - 1e-9
        assert abs(s - b.speed) < 1e-6
        assert ball.vy < 0
