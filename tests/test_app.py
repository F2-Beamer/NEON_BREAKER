import pygame
import pytest

from neon_breaker import highscore, settings
from neon_breaker.app import App


def key(k, ch=""):
    return pygame.event.Event(pygame.KEYDOWN, key=k, unicode=ch, mod=0)


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "HIGHSCORE_PATH", tmp_path / "hs.json")
    a = App()
    yield a
    pygame.quit()


def press(app, k, ch=""):
    app.tick(0.016, [key(k, ch)])


def to_game(app):
    press(app, pygame.K_RETURN)
    assert app.state == "game"


def end_game(app, status="game_over", score=500):
    app.game.state.score = score
    app.game.state.status = status
    app.tick(0.016, [])


def test_menu_to_game_pause_resume_and_menu(app):
    assert app.state == "menu"
    to_game(app)
    game = app.game
    press(app, pygame.K_ESCAPE)
    assert app.state == "pause"
    press(app, pygame.K_RETURN)  # FORTSETZEN
    assert app.state == "game" and app.game is game
    press(app, pygame.K_ESCAPE)
    press(app, pygame.K_ESCAPE)  # Esc setzt fort
    assert app.state == "game"
    press(app, pygame.K_ESCAPE)
    press(app, pygame.K_DOWN)
    press(app, pygame.K_RETURN)  # ZUM MENÜ
    assert app.state == "menu" and app.game is None


def test_options_toggle_sound_and_volume(app):
    press(app, pygame.K_DOWN)
    press(app, pygame.K_DOWN)
    press(app, pygame.K_RETURN)
    assert app.state == "options"
    app.audio.set_music_volume(0.5)
    press(app, pygame.K_RETURN)
    assert app.audio.enabled is False
    press(app, pygame.K_RETURN)
    assert app.audio.enabled is True
    press(app, pygame.K_DOWN)
    press(app, pygame.K_RIGHT)
    assert app.audio.music_volume == pytest.approx(0.6)
    press(app, pygame.K_LEFT)
    press(app, pygame.K_LEFT)
    assert app.audio.music_volume == pytest.approx(0.4)
    press(app, pygame.K_ESCAPE)
    assert app.state == "menu"


def test_name_entry_flow(app):
    to_game(app)
    end_game(app)
    assert app.state == "name_entry"
    app.tick(1.1, [])
    for k, ch in ((pygame.K_a, "a"), (pygame.K_b, "b"), (pygame.K_1, "1"), (pygame.K_x, "x")):
        press(app, k, ch)
    assert app.screen.name == "AB1"
    press(app, pygame.K_BACKSPACE)
    press(app, pygame.K_RETURN)  # ungültig, bleibt
    assert app.state == "name_entry"
    press(app, pygame.K_1, "1")
    press(app, pygame.K_RETURN)
    assert app.state == "highscore"
    assert highscore.load() == [{"name": "AB1", "score": 500}]
    assert app.screen.highlight == 1
    press(app, pygame.K_SPACE)  # gesperrt
    assert app.state == "highscore"
    app.tick(1.1, [])
    press(app, pygame.K_SPACE)
    assert app.state == "menu"


def test_end_screens_ignore_input_first_second(app):
    to_game(app)
    end_game(app)
    for ch in "abc":
        press(app, ord(ch), ch)
    press(app, pygame.K_RETURN)
    assert app.screen.name == "" and app.state == "name_entry"


def test_game_over_without_highscore_and_victory(app, monkeypatch):
    monkeypatch.setattr(highscore, "qualifies", lambda s: False)
    to_game(app)
    end_game(app, "victory")
    assert app.state == "game_over" and app.screen.victory
    press(app, pygame.K_SPACE)
    assert app.state == "game_over"
    app.tick(1.1, [])
    press(app, pygame.K_SPACE)
    assert app.state == "menu"


def test_f_toggles_fullscreen_except_in_name_entry(app, monkeypatch):
    calls = []
    monkeypatch.setattr(app.display, "toggle_fullscreen", lambda: calls.append(1))
    press(app, pygame.K_f, "f")
    assert calls == [1]
    to_game(app)
    end_game(app)
    app.tick(1.1, [])
    press(app, pygame.K_f, "f")
    assert calls == [1] and app.screen.name == "F"


def test_highscore_empty_and_back(app):
    press(app, pygame.K_DOWN)
    press(app, pygame.K_RETURN)
    assert app.state == "highscore" and app.screen.entries == []
    press(app, pygame.K_ESCAPE)
    assert app.state == "menu"


def test_quit_item_and_event(app):
    press(app, pygame.K_UP)
    press(app, pygame.K_RETURN)
    assert app.running is False


def test_main_smoke():
    import main

    main.main(max_frames=5)


def test_options_music_label_does_not_overlap_bars(app):
    from neon_breaker.screens.options_screen import OptionsScreen, STEPS

    screen = OptionsScreen(app.audio)
    label, bars = screen.layout()
    assert len(bars) == STEPS
    assert all(not label.colliderect(b) for b in bars)
    row = screen.menu.rect(1)
    assert row.contains(label) and all(row.contains(b) for b in bars)
    # Klick auf den letzten Balken setzt die volle Lautstaerke
    app.audio.set_music_volume(0.0)
    screen.menu.selected = 1
    screen.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=bars[-1].center, button=1))
    assert app.audio.music_volume == pytest.approx(1.0)


def test_mouse_hidden_only_during_gameplay(app):
    assert pygame.mouse.get_visible() is True
    to_game(app)
    assert pygame.mouse.get_visible() is False
    press(app, pygame.K_ESCAPE)
    assert app.state == "pause" and pygame.mouse.get_visible() is True
    press(app, pygame.K_RETURN)
    assert app.state == "game" and pygame.mouse.get_visible() is False
    end_game(app)
    assert pygame.mouse.get_visible() is True


@pytest.mark.parametrize("kind", ["game_over", "highscore"])
def test_wheel_buttons_do_not_dismiss_end_screens(kind):
    from neon_breaker.screens.game_over_screen import GameOverScreen
    from neon_breaker.screens.highscore_screen import HighscoreScreen

    screen = GameOverScreen(10) if kind == "game_over" else HighscoreScreen(0, 1.0)
    screen.update(1.5)
    for button in (4, 5):
        screen.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(10, 10), button=button))
        assert screen.next_screen is None
    screen.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(10, 10), button=1))
    assert screen.next_screen == "menu"
