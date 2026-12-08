from neon_breaker.paddle import Paddle
from neon_breaker.settings import LOGICAL_W


def test_move_to_centers_paddle_on_mouse_x():
    p = Paddle()
    p.move_to(400)
    assert abs(p.x + p.width / 2 - 400) < 0.001


def test_paddle_stays_inside_field():
    p = Paddle()
    p.move_to(-500)
    assert p.x >= 0
    p.move_to(LOGICAL_W + 500)
    assert p.x + p.width <= LOGICAL_W


def test_keys_move_at_600_px_per_second():
    p = Paddle()
    p.move_to(400)
    start = p.x
    p.move_keys(+1, 0.5)
    assert abs((p.x - start) - 300) < 0.001


def test_widen_and_reset():
    p = Paddle()
    p.widen(1.5)
    assert p.width == 180
    p.reset_width()
    assert p.width == 120
