import json

import pygame
import pytest

from neon_breaker import prefs, settings
from neon_breaker.app import App


def key(k):
    return pygame.event.Event(pygame.KEYDOWN, key=k, unicode="", mod=0)


@pytest.fixture
def make_app(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "HIGHSCORE_PATH", tmp_path / "hs.json")
    apps = []

    def factory():
        a = App()
        apps.append(a)
        return a

    yield factory
    pygame.quit()


def test_defaults_without_file():
    assert prefs.load() == prefs.DEFAULTS


@pytest.mark.parametrize("content", [b"\xff\xfe", b"{kaputt", b"[1, 2]", b'"x"'])
def test_broken_file_gives_defaults(content):
    settings.OPTIONS_PATH.write_bytes(content)
    assert prefs.load() == prefs.DEFAULTS


def test_invalid_values_fall_back_individually():
    settings.OPTIONS_PATH.write_text(
        json.dumps({"sound": "ja", "music_volume": 11, "fullscreen": True}), encoding="utf-8")
    assert prefs.load() == {"sound": True, "music_volume": 5, "fullscreen": True}
    settings.OPTIONS_PATH.write_text(json.dumps({"music_volume": True}), encoding="utf-8")
    assert prefs.load()["music_volume"] == 5


def test_save_and_load_roundtrip():
    data = {"sound": False, "music_volume": 3, "fullscreen": False}
    assert prefs.save(data) is True
    assert prefs.load() == data


def test_save_failure_returns_false(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "OPTIONS_PATH", tmp_path / "fehlt" / "options.json")
    assert prefs.save(dict(prefs.DEFAULTS)) is False


def test_app_applies_saved_options(make_app):
    prefs.save({"sound": False, "music_volume": 2, "fullscreen": False})
    app = make_app()
    assert app.audio.enabled is False
    assert app.audio.music_volume == pytest.approx(0.2)
    assert app.display.fullscreen is False


def test_leaving_options_saves(make_app):
    app = make_app()
    for k in (pygame.K_DOWN, pygame.K_DOWN, pygame.K_RETURN):
        app.tick(0.016, [key(k)])
    assert app.state == "options"
    app.tick(0.016, [key(pygame.K_RETURN)])  # Sound aus
    app.tick(0.016, [key(pygame.K_DOWN)])
    app.tick(0.016, [key(pygame.K_RIGHT)])  # 5 -> 6
    assert not settings.OPTIONS_PATH.exists()
    app.tick(0.016, [key(pygame.K_ESCAPE)])
    assert app.state == "menu"
    assert prefs.load() == {"sound": False, "music_volume": 6, "fullscreen": False}


def test_closing_window_in_options_saves(make_app):
    app = make_app()
    app.tick(0.016, [key(pygame.K_DOWN), key(pygame.K_DOWN), key(pygame.K_RETURN)])
    app.tick(0.016, [key(pygame.K_RETURN)])  # Sound aus
    pygame.event.post(pygame.event.Event(pygame.QUIT))
    app.run(max_frames=3)
    assert prefs.load()["sound"] is False


def test_fullscreen_toggle_is_saved(make_app, monkeypatch):
    app = make_app()
    monkeypatch.setattr(app.display, "_fullscreen", False)
    monkeypatch.setattr(app.display, "toggle_fullscreen",
                        lambda: setattr(app.display, "_fullscreen", not app.display._fullscreen))
    app.tick(0.016, [key(pygame.K_f)])
    assert prefs.load()["fullscreen"] is True
