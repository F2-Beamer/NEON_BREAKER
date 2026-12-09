import pygame
import pytest

from neon_breaker import settings
from neon_breaker.app import App
from neon_breaker.screens.help_screen import PAGES, HelpScreen
from neon_breaker.screens.render import text_size


def key(k):
    return pygame.event.Event(pygame.KEYDOWN, key=k, unicode="", mod=0)


def click(button):
    return pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(10, 10), button=button)


def test_menu_opens_help_and_esc_returns(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "HIGHSCORE_PATH", tmp_path / "hs.json")
    app = App()
    try:
        for k in (pygame.K_DOWN, pygame.K_DOWN, pygame.K_DOWN, pygame.K_RETURN):
            app.tick(0.016, [key(k)])
        assert app.state == "help" and isinstance(app.screen, HelpScreen)
        app.tick(0.016, [key(pygame.K_ESCAPE)])
        assert app.state == "menu"
    finally:
        pygame.quit()


def test_paging_with_keys_and_mouse():
    screen = HelpScreen()
    screen.handle_event(key(pygame.K_LEFT))
    assert screen.page == 0
    screen.handle_event(key(pygame.K_RIGHT))
    screen.handle_event(click(1))
    assert screen.page == 2
    screen.handle_event(click(3))
    assert screen.page == 1
    for button in (4, 5):  # Mausrad blaettert nicht
        screen.handle_event(click(button))
    assert screen.page == 1 and screen.next_screen is None
    for _ in range(len(PAGES) - 2):
        screen.handle_event(key(pygame.K_RETURN))
    assert screen.page == len(PAGES) - 1 and screen.next_screen is None
    screen.handle_event(key(pygame.K_SPACE))  # nach der letzten Seite zurueck ins Menue
    assert screen.next_screen == "menu"


def test_all_power_ups_and_bricks_are_explained():
    from neon_breaker.bricks import HP_BY_KIND
    from neon_breaker.powerups import KINDS

    kinds = {kind: {row[0] for row in rows} for _, kind, rows in PAGES if kind != "text"}
    assert kinds["bricks"] == set(HP_BY_KIND)
    assert kinds["powerups"] == set(KINDS)


@pytest.mark.parametrize("page", range(len(PAGES)))
def test_page_draws_and_text_fits(page):
    pygame.init()
    screen = HelpScreen()
    screen.page = page
    screen.draw(pygame.Surface((settings.LOGICAL_W, settings.LOGICAL_H)))
    for text, size, x in screen.text_items(page):
        assert x + text_size(text, size)[0] <= settings.LOGICAL_W - 20, text
