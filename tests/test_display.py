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


def test_window_to_logical_identity_and_letterbox():
    from neon_breaker.display import window_to_logical

    assert window_to_logical((480, 360), (960, 720)) == (480.0, 360.0)
    # 1920x1080: Bild 1440x1080 ab x=240, Faktor 960/1440
    x, y = window_to_logical((240 + 720, 540), (1920, 1080))
    assert (x, y) == (480.0, 360.0)
    assert window_to_logical((0, 0), (1920, 1080))[0] < 0


def test_present_reuses_scale_buffer_and_invalidates_on_resize():
    pygame.init()
    try:
        display = Display()
        logical = pygame.Surface((LOGICAL_W, LOGICAL_H))
        display.present(logical)
        first = display._scaled
        assert first is not None
        display.present(logical)
        assert display._scaled is first
        display.on_resize((640, 480))
        assert display._scaled is None
        display.present(logical)
        assert display._scaled is not first and display._scaled.get_size() == (640, 480)
    finally:
        pygame.quit()
