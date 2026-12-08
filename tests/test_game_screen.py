import pygame

from neon_breaker.game_state import GameState
from neon_breaker.screens.game_screen import GameScreen
from neon_breaker.settings import LOGICAL_H, LOGICAL_W


def _setup():
    pygame.init()
    pygame.display.set_mode((LOGICAL_W, LOGICAL_H))
    return pygame.Surface((LOGICAL_W, LOGICAL_H))


def _ev(t, **kw):
    return pygame.event.Event(t, **kw)


def test_smoke_input_update_draw_and_launch():
    surf = _setup()
    try:
        screen = GameScreen(state=GameState.new(seed=1))
        screen.handle_event(_ev(pygame.MOUSEMOTION, pos=(200, 300), rel=(0, 0), buttons=(0, 0, 0)))
        assert abs(screen.state.paddle.x + screen.state.paddle.width / 2 - 200) < 1
        screen.handle_event(_ev(pygame.MOUSEBUTTONDOWN, pos=(200, 300), button=1))
        screen.handle_event(_ev(pygame.KEYDOWN, key=pygame.K_SPACE))
        assert not screen.state.balls[0].attached
        for _ in range(300):
            screen.update(1 / 60)
            screen.draw(surf)
    finally:
        pygame.quit()


def test_long_run_changes_score_or_events():
    surf = _setup()
    try:
        screen = GameScreen(state=GameState.new(seed=2))
        screen.handle_event(_ev(pygame.KEYDOWN, key=pygame.K_SPACE))
        seen_events = False
        for _ in range(1200):
            ball = screen.state.balls[0] if screen.state.balls else None
            if ball is not None:
                screen.state.paddle.move_to(ball.x)
            screen.update(1 / 60)
            seen_events = seen_events or bool(screen.state.events)
            screen.draw(surf)
        assert screen.state.score > 0 or seen_events
    finally:
        pygame.quit()


def test_escape_sets_pause():
    _setup()
    try:
        screen = GameScreen(state=GameState.new(seed=1))
        screen.handle_event(_ev(pygame.KEYDOWN, key=pygame.K_ESCAPE))
        assert screen.next_screen == "pause"
    finally:
        pygame.quit()


def test_level_cleared_banner_then_next_level():
    surf = _setup()
    try:
        screen = GameScreen(state=GameState.new(seed=1))
        screen.state.bricks.clear()
        screen.update(1 / 60)
        assert screen.state.status == "level_cleared"
        screen.draw(surf)
        for _ in range(60):
            screen.update(1 / 60)
        assert screen.state.level == 1
        for _ in range(65):
            screen.update(1 / 60)
        assert screen.state.level == 2
        assert screen.state.status == "playing"
        assert screen.state.balls[0].attached
        assert screen.next_screen is None
    finally:
        pygame.quit()


def test_main_headless():
    import main

    main.main(max_frames=5)


def test_lost_mouse_up_does_not_latch_laser_fire():
    _setup()
    try:
        screen = GameScreen(state=GameState.new(seed=1))
        screen.handle_event(_ev(pygame.MOUSEBUTTONDOWN, pos=(200, 300), button=1))
        # Pause: MOUSEBUTTONUP wird nie zugestellt
        screen.reset_input()
        screen.state.timers["laser"] = 10.0
        screen.state.balls[0].launch()
        for _ in range(60):
            screen.update(1 / 60)
        assert screen.state.lasers == []
    finally:
        pygame.quit()


def test_stale_mouse_flag_cleared_by_real_button_state():
    _setup()
    try:
        screen = GameScreen(state=GameState.new(seed=1))
        screen.handle_event(_ev(pygame.MOUSEBUTTONDOWN, pos=(200, 300), button=1))
        screen.state.timers["laser"] = 10.0
        screen.state.balls[0].launch()
        for _ in range(60):
            screen.update(1 / 60)
        assert screen.state.lasers == []
    finally:
        pygame.quit()
