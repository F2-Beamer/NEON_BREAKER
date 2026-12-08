import pytest

from neon_breaker import settings
from neon_breaker.bricks import Brick
from neon_breaker.levels import LevelError, load_level


def test_all_ten_levels_load():
    for n in range(1, 11):
        assert len(load_level(n)) > 0


def test_missing_level_raises_level_error():
    with pytest.raises(LevelError):
        load_level(99)


def test_tough_brick_survives_one_hit():
    b = Brick(0, 0, "tough")
    assert b.hit() is False
    assert b.hit() is True


def test_unknown_character_raises(tmp_path, monkeypatch):
    (tmp_path / "level01.txt").write_text("#?#\n", encoding="utf-8")
    monkeypatch.setattr(settings, "LEVEL_DIR", tmp_path)
    with pytest.raises(LevelError):
        load_level(1)


def test_brick_rect_and_hp_per_kind():
    b = Brick(48, 80, "normal")
    assert b.rect.x == 48 and b.rect.y == 80
    assert b.rect.width == 72 and b.rect.height == 24
    assert b.hp == 1
    assert Brick(0, 0, "tough").hp == 2
    assert Brick(0, 0, "gold").hp == 1
    assert Brick(0, 0, "explosive").hp == 1
    assert Brick(0, 0, "gold").kind == "gold"


def test_unknown_brick_kind_raises_value_error():
    with pytest.raises(ValueError):
        Brick(0, 0, "bogus")


def test_brick_alive_and_hit_destroys_once():
    b = Brick(0, 0, "normal")
    assert b.alive is True
    assert b.hit() is True
    assert b.alive is False
    assert b.hp == 0


def test_grid_positions_map_characters_to_kinds(tmp_path, monkeypatch):
    (tmp_path / "level01.txt").write_text("#=$*\n\n  \n", encoding="utf-8")
    monkeypatch.setattr(settings, "LEVEL_DIR", tmp_path)
    bricks = load_level(1)
    by_pos = {(b.rect.x, b.rect.y): b for b in bricks}
    assert [b.kind for b in bricks] == ["normal", "tough", "gold", "explosive"]
    assert by_pos[(48, 80)].kind == "normal"
    assert by_pos[(48 + 72, 80)].kind == "tough"
    assert by_pos[(48 + 2 * 72, 80)].kind == "gold"
    assert by_pos[(48 + 3 * 72, 80)].kind == "explosive"


def test_row_offsets_use_24_pixel_rows(tmp_path, monkeypatch):
    (tmp_path / "level01.txt").write_text("\n\n#\n", encoding="utf-8")
    monkeypatch.setattr(settings, "LEVEL_DIR", tmp_path)
    (brick,) = load_level(1)
    assert (brick.rect.x, brick.rect.y) == (48, 80 + 2 * 24)


def test_short_lines_are_allowed(tmp_path, monkeypatch):
    (tmp_path / "level01.txt").write_text("#\n", encoding="utf-8")
    monkeypatch.setattr(settings, "LEVEL_DIR", tmp_path)
    assert len(load_level(1)) == 1


def test_line_longer_than_12_chars_raises(tmp_path, monkeypatch):
    (tmp_path / "level01.txt").write_text("#" * 13 + "\n", encoding="utf-8")
    monkeypatch.setattr(settings, "LEVEL_DIR", tmp_path)
    with pytest.raises(LevelError, match="level01.txt"):
        load_level(1)


def test_unknown_char_message_names_file_line_and_char(tmp_path, monkeypatch):
    (tmp_path / "level01.txt").write_text("##\n#?#\n", encoding="utf-8")
    monkeypatch.setattr(settings, "LEVEL_DIR", tmp_path)
    with pytest.raises(LevelError) as excinfo:
        load_level(1)
    message = str(excinfo.value)
    assert "level01.txt" in message
    assert "2" in message
    assert "?" in message


def test_file_without_bricks_raises(tmp_path, monkeypatch):
    (tmp_path / "level01.txt").write_text("....\n\n", encoding="utf-8")
    monkeypatch.setattr(settings, "LEVEL_DIR", tmp_path)
    with pytest.raises(LevelError):
        load_level(1)


def test_trailing_blank_lines_are_ignored(tmp_path, monkeypatch):
    (tmp_path / "level01.txt").write_text("#\n\n\n", encoding="utf-8")
    monkeypatch.setattr(settings, "LEVEL_DIR", tmp_path)
    assert len(load_level(1)) == 1


def test_level_path_that_is_a_directory_raises_level_error(tmp_path, monkeypatch):
    (tmp_path / "level01.txt").mkdir()
    monkeypatch.setattr(settings, "LEVEL_DIR", tmp_path)
    with pytest.raises(LevelError, match="level01.txt"):
        load_level(1)


def test_undecodable_level_file_raises_level_error(tmp_path, monkeypatch):
    (tmp_path / "level01.txt").write_bytes(b"\xff\xfe\x00#")
    monkeypatch.setattr(settings, "LEVEL_DIR", tmp_path)
    with pytest.raises(LevelError, match="level01.txt"):
        load_level(1)


def test_brick_positions_use_brick_width_constant(tmp_path, monkeypatch):
    from neon_breaker import levels
    from neon_breaker.bricks import BRICK_W

    (tmp_path / "level01.txt").write_text("..#\n", encoding="utf-8")
    monkeypatch.setattr(settings, "LEVEL_DIR", tmp_path)
    (brick,) = load_level(1)
    x_offset = (settings.LOGICAL_W - levels.COLUMNS * BRICK_W) // 2
    assert brick.rect.x == x_offset + 2 * BRICK_W
