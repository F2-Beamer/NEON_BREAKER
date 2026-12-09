import pygame
import pytest

import main as game_main


def test_selftest_writes_ok(tmp_path):
    out = tmp_path / "result.txt"
    try:
        assert game_main.selftest(out, frames=5) is True
    finally:
        pygame.quit()
    assert out.read_text(encoding="utf-8") == "SELFTEST OK"


def test_main_selftest_env_exits_zero(tmp_path, monkeypatch):
    out = tmp_path / "r.txt"
    monkeypatch.setattr(game_main, "_selftest_path", lambda: out)
    monkeypatch.setenv("NEON_BREAKER_SELFTEST", "1")
    monkeypatch.setattr(game_main, "selftest", lambda p, frames=60: True)
    try:
        game_main.main()
    except SystemExit as e:
        assert e.code == 0
    else:
        raise AssertionError("kein SystemExit")


def test_selftest_fail_path_returns_false_even_if_result_file_unwritable(tmp_path, monkeypatch):
    # Zielpfad ist ein Verzeichnis: write_text wirft OSError; Ergebnis muss trotzdem False sein.
    monkeypatch.setattr("neon_breaker.levels.load_level", lambda n: (_ for _ in ()).throw(RuntimeError("boom")))
    assert game_main.selftest(tmp_path, frames=1) is False


def test_selftest_fail_writes_message_and_main_exits_one(tmp_path, monkeypatch):
    out = tmp_path / "r.txt"
    monkeypatch.setattr("neon_breaker.levels.load_level", lambda n: (_ for _ in ()).throw(RuntimeError("boom")))
    assert game_main.selftest(out, frames=1) is False
    assert "SELFTEST FAIL" in out.read_text(encoding="utf-8")
    monkeypatch.setattr(game_main, "_selftest_path", lambda: out)
    monkeypatch.setenv("NEON_BREAKER_SELFTEST", "1")
    with pytest.raises(SystemExit) as e:
        game_main.main()
    assert e.value.code == 1
