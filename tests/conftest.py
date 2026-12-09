import os

# Tests laufen headless: kein echtes Fenster, kein echtes Audiogerät.
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pytest


@pytest.fixture(autouse=True)
def _isolated_options(tmp_path, monkeypatch):
    """Kein Test liest oder schreibt die echte options.json im Projektordner."""
    from neon_breaker import settings

    monkeypatch.setattr(settings, "OPTIONS_PATH", tmp_path / "options.json")
