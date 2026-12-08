import pygame

from neon_breaker.game_state import BOSS_LEVEL, GameState, ball_speed_for_level
from neon_breaker.powerups import DURATION
from neon_breaker.screens.game_screen import GameScreen
from neon_breaker.settings import LOGICAL_H, LOGICAL_W


def test_speed_constant_until_level_five():
    assert ball_speed_for_level(1) == ball_speed_for_level(5) == 420


def test_speed_rises_from_level_six():
    assert abs(ball_speed_for_level(6) - 420 * 1.15) < 1e-6
    assert ball_speed_for_level(7) > ball_speed_for_level(6)


def test_new_ball_uses_level_speed():
    g = GameState.new(level=7, seed=1)
    assert g.balls[0].speed == ball_speed_for_level(7)


def test_next_level_from_five_to_six_updates_ball_speed():
    g = GameState.new(level=5, seed=1)
    g.next_level()
    assert g.level == 6
    assert g.balls[0].speed == ball_speed_for_level(6)


def test_slow_on_level_eight_halves_level_speed_and_restores():
    g = GameState.new(level=8, seed=1)
    g.apply_powerup("slow")
    assert abs(g.balls[0].speed - ball_speed_for_level(8) * 0.5) < 1e-6
    g.step_timers(DURATION + 0.01)
    assert g.balls[0].speed == ball_speed_for_level(8)


def test_boss_level_has_boss_and_level_speed_ball():
    g = GameState.new(level=BOSS_LEVEL, seed=1)
    assert g.boss is not None
    assert g.balls[0].speed == ball_speed_for_level(10)


def test_boss_level_headless_run_has_no_errors():
    pygame.init()
    pygame.display.set_mode((LOGICAL_W, LOGICAL_H))
    try:
        surf = pygame.Surface((960, 720))
        screen = GameScreen(state=GameState.new(level=10, seed=1))
        for _ in range(300):
            screen.update(1 / 60)
            screen.draw(surf)
    finally:
        pygame.quit()
