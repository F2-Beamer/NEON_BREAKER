import pygame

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
