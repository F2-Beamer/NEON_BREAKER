import os

# Tests laufen headless: kein echtes Fenster, kein echtes Audiogerät.
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
