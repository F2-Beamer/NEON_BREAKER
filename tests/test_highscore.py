import json

import pytest

from neon_breaker import highscore, settings


@pytest.fixture
def hs_path(tmp_path, monkeypatch):
    path = tmp_path / "hs.json"
    monkeypatch.setattr(settings, "HIGHSCORE_PATH", path)
    return path


def test_missing_file_gives_empty_list(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "HIGHSCORE_PATH", tmp_path / "hs.json")
    assert highscore.load() == []


def test_corrupt_file_gives_empty_list(tmp_path, monkeypatch):
    p = tmp_path / "hs.json"
    p.write_text("{kaputt", encoding="utf-8")
    monkeypatch.setattr(settings, "HIGHSCORE_PATH", p)
    assert highscore.load() == []


def test_add_keeps_top_ten_sorted(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "HIGHSCORE_PATH", tmp_path / "hs.json")
    for i in range(12):
        highscore.add("AAA", i * 10)
    scores = [e["score"] for e in highscore.load()]
    assert len(scores) == 10 and scores == sorted(scores, reverse=True)


def test_name_must_be_three_valid_chars():
    assert highscore.is_valid_name("AB1")
    assert not highscore.is_valid_name("ab")
    assert not highscore.is_valid_name("ABCD")
    assert not highscore.is_valid_name("A-B")


def test_unwritable_file_does_not_crash(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "HIGHSCORE_PATH", tmp_path)  # Verzeichnis statt Datei
    highscore.add("AAA", 100)  # darf nicht abstürzen


# --- qualifies ---

def test_qualifies_on_empty_list(hs_path):
    assert highscore.qualifies(1) is True


def test_qualifies_rejects_score_zero(hs_path):
    assert highscore.qualifies(0) is False


def test_qualifies_on_full_list_needs_more_than_lowest(hs_path):
    for _ in range(10):
        highscore.add("AAA", 10)
    assert highscore.qualifies(10) is False  # Gleichstand mit Letztplatziertem
    assert highscore.qualifies(11) is True


# --- add ---

def test_add_returns_place(hs_path):
    assert highscore.add("AAA", 100) == 1
    assert highscore.add("BBB", 50) == 2
    assert highscore.add("CCC", 75) == 2


def test_add_returns_zero_when_not_qualifying(hs_path):
    for s in range(100, 0, -10):  # 100, 90, ..., 10
        highscore.add("AAA", s)
    assert highscore.add("ZZZ", 5) == 0
    assert highscore.add("ZZZ", 10) == 0  # Gleichstand mit Letztplatziertem
    assert highscore.add("ZZZ", 0) == 0
    assert [e["score"] for e in highscore.load()] == list(range(100, 0, -10))


def test_add_truncates_and_reports_place_in_full_list(hs_path):
    for s in range(100, 0, -10):
        highscore.add("AAA", s)
    assert highscore.add("ZZZ", 55) == 6
    scores = [e["score"] for e in highscore.load()]
    assert len(scores) == 10
    assert 10 not in scores and 55 in scores


def test_add_invalid_name_raises(hs_path):
    with pytest.raises(ValueError):
        highscore.add("ab1", 100)
    assert highscore.load() == []


def test_ties_keep_earlier_entry_first(hs_path):
    highscore.add("AAA", 50)
    highscore.add("BBB", 50)
    assert [e["name"] for e in highscore.load()] == ["AAA", "BBB"]


# --- is_valid_name ---

def test_is_valid_name_rejects_lowercase_and_non_str():
    assert not highscore.is_valid_name("ab1")
    assert not highscore.is_valid_name(None)  # type: ignore[arg-type]


# --- load robustness ---

def test_wrong_top_level_structure_gives_empty_list(hs_path):
    hs_path.write_text(json.dumps({"a": 1}), encoding="utf-8")
    assert highscore.load() == []


def test_bad_entries_are_filtered_out(hs_path):
    data = [
        {"name": "AAA", "score": 5},
        {"x": 1},
        "junk",
        {"name": "BBB", "score": "7"},
        {"name": "CCC"},
    ]
    hs_path.write_text(json.dumps(data), encoding="utf-8")
    assert highscore.load() == [{"name": "AAA", "score": 5}]


def test_load_returns_at_most_ten_sorted(hs_path):
    data = [{"name": "AAA", "score": s} for s in range(1, 13)]
    hs_path.write_text(json.dumps(data), encoding="utf-8")
    scores = [e["score"] for e in highscore.load()]
    assert len(scores) == 10
    assert scores == sorted(scores, reverse=True)


# --- session fallback ---

def test_unwritable_path_keeps_entry_for_session(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "HIGHSCORE_PATH", tmp_path)  # Verzeichnis statt Datei
    assert highscore.add("AAA", 100) == 1
    assert highscore.load() == [{"name": "AAA", "score": 100}]


def test_readable_but_unwritable_file_shows_session_entry(hs_path, monkeypatch):
    hs_path.write_text(json.dumps([{"name": "OLD", "score": 5}]), encoding="utf-8")

    def refuse(path, entries):
        raise PermissionError("schreibgeschützt")

    monkeypatch.setattr(highscore, "_write", refuse)
    assert highscore.add("NEW", 100) == 1
    assert highscore.load() == [{"name": "NEW", "score": 100}, {"name": "OLD", "score": 5}]


def test_invalid_utf8_bytes_are_treated_as_corrupt(hs_path):
    hs_path.write_bytes(b"\xff\xfe\x00")
    assert highscore.load() == []
    assert highscore.add("AAA", 10) == 1  # darf nicht abstürzen
    assert highscore.load() == [{"name": "AAA", "score": 10}]


def test_deeply_nested_json_is_treated_as_corrupt(hs_path):
    hs_path.write_text("[" * 100000, encoding="utf-8")
    assert highscore.load() == []


def test_load_drops_entries_with_invalid_names(hs_path):
    hs_path.write_text(
        json.dumps([
            {"name": "ABC", "score": 100},
            {"name": "TOOLONG", "score": 900},
            {"name": "ab1", "score": 800},
            {"name": "XY", "score": 700},
        ]),
        encoding="utf-8",
    )
    assert highscore.load() == [{"name": "ABC", "score": 100}]
