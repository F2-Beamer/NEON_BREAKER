import pygame

from neon_breaker.display import Display, scale_rect
from neon_breaker.settings import LOGICAL_H, LOGICAL_W


def test_scale_rect_fills_width_when_window_is_wide():
    r = scale_rect(1920, 1080)
    assert r.h == 1080 and r.w == 1440 and r.x == 240 and r.y == 0


def test_scale_rect_fills_height_when_window_is_tall():
    r = scale_rect(960, 1080)
    assert r.w == 960 and r.h == 720 and r.x == 0 and r.y == 180


def test_toggle_fullscreen_twice_and_present_under_dummy_driver():
    pygame.init()
    try:
        display = Display()
        display.toggle_fullscreen()
        display.toggle_fullscreen()
        display.present(pygame.Surface((LOGICAL_W, LOGICAL_H)))
    finally:
        pygame.quit()


def test_main_runs_headless_for_three_frames():
    from main import main

    main(max_frames=3)
