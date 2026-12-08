import os
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
import pytest

from neon_breaker.audio import make_tone, Audio


def test_tone_length_matches_duration():
    data = make_tone(440, 100, "square")
    # 44100 Hz, 16 Bit, Mono: 2 Byte je Sample
    assert len(data) == int(44100 * 0.1) * 2


def test_audio_without_device_does_not_crash():
    a = Audio()
    ok = a.init()
    a.play("hit")
    assert ok in (True, False)


def test_disabled_audio_plays_nothing_and_does_not_crash():
    a = Audio()
    a.set_enabled(False)
    a.play("hit")


def test_sine_length():
    assert len(make_tone(220, 50, "sine")) == int(44100 * 0.05) * 2


def test_unknown_wave_raises():
    with pytest.raises(ValueError):
        make_tone(440, 10, "saw")


def test_tone_is_not_silent_and_fades_out():
    data = make_tone(440, 100, "square")
    assert any(b for b in data)
    assert data[-2:] == b"\x00\x00"


def test_music_volume_clamps():
    a = Audio()
    a.set_music_volume(5)
    assert a.music_volume == 1.0
    a.set_music_volume(-1)
    assert a.music_volume == 0.0
    a.set_music_volume(0.3)
    assert a.music_volume == 0.3


def test_play_names_and_unknown_do_not_crash():
    a = Audio()
    a.init()
    for name in ("hit", "brick", "paddle", "powerup", "life_lost",
                 "laser", "boss_hit", "gibtsnicht"):
        a.play(name)
    a.start_music()
    a.set_enabled(False)
    a.set_enabled(True)
    a.stop_music()


def test_init_failure_returns_false_and_is_noop(monkeypatch):
    def boom(*args, **kwargs):
        raise pygame.error("kein Geraet")
    monkeypatch.setattr(pygame.mixer, "init", boom)
    monkeypatch.setattr(pygame.mixer, "get_init", lambda: None)
    a = Audio()
    assert a.init() is False
    a.play("hit")
    a.start_music()
    a.set_music_volume(0.2)
    a.set_enabled(False)
    a.set_enabled(True)
    a.stop_music()


def test_init_rejects_mismatched_mixer_format(monkeypatch):
    monkeypatch.setattr(pygame.mixer, "get_init", lambda: (48000, -16, 2))
    a = Audio()
    assert a.init() is False
    a.play("hit")
    a.start_music()
    a.set_enabled(False)
    a.set_enabled(True)


def test_music_volume_applied_to_sound_after_start():
    a = Audio()
    if not a.init():
        pytest.skip("kein Mixer")
    a.set_music_volume(0.2)
    a.start_music()
    assert abs(a._music.get_volume() - 0.2) <= 1 / 128 + 1e-6
    a.set_music_volume(0.6)
    assert abs(a._music.get_volume() - 0.6) <= 1 / 128 + 1e-6


def test_music_volume_not_applied_twice():
    a = Audio()
    if not a.init():
        pytest.skip("kein Mixer")
    a.set_music_volume(0.4)
    a.start_music()
    assert abs(a._channel.get_volume() - 1.0) <= 1 / 128 + 1e-6
    assert abs(a._music.get_volume() - 0.4) <= 1 / 128 + 1e-6
