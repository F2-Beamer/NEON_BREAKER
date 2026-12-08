# NEON BREAKER Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ein eigenständiges Brick-Breaker-Spiel für Windows 11 mit 10 Levels, 5 Power-ups, Kernwächter-Boss, Sound, Menüs und lokaler Highscore-Liste, als einzelne `.exe` ausgeliefert.

**Architecture:** Python-Paket `neon_breaker/` mit einer Zustandsmaschine (Menü, Spiel, Pause, Game Over, Highscore). Spiellogik (Physik, Treffer, Power-ups, Boss) ist von Pygame-Zeichnung und Audio getrennt, damit sie ohne Fenster testbar ist. Alle Grafik wird zur Laufzeit gezeichnet, alle Sounds werden zur Laufzeit erzeugt. Levels sind Textdateien.

**Tech Stack:** Python 3.11, pygame-ce, pytest, PyInstaller (nur Build)

**Spec:** `docs/superpowers/specs/2026-12-08-neon-breaker-design.md`

## Global Constraints

- Python 3.11, Umgebung in `.venv` im Projektordner; System-Python bleibt unverändert.
- Logische Spielfläche exakt 960 × 720 Pixel, FPS 60.
- Start im Fenster; Taste F schaltet Vollbild um.
- Leben: genau 3.
- Power-up-Dauer: genau 10 Sekunden für Breit, Laser, Langsam; Multiball und Extraleben wirken sofort.
- Ab Level 6 wird der Ball schneller (Faktor 1.15 je Level ab 6, Basis = Level 5).
- Highscore: Top 10, Name exakt 3 Zeichen (A–Z, 0–9), Datei `highscore.json` neben der `.exe` bzw. im Projektordner beim Entwickeln.
- Keine fremden Bild-, Audio- oder Levelinhalte; alle Figuren, Sounds und Grafiken sind eigene Entwürfe.
- Ball starten: Linksklick oder Leertaste. Pause: Esc. Tastatur-Steuerung: Pfeiltasten oder A/D.
- Commit-Nachrichten im Format `feat:`, `test:`, `fix:`, `chore:`.

## Review Focus

1. **Ball läuft fast waagerecht endlos hin und her**, wenn er am Schläger an der Kante abprallt. Erwartung: Der vertikale Anteil bleibt mindestens 25 % der Geschwindigkeit. → Task 3
2. **`highscore.json` fehlt, ist kaputt oder nicht schreibbar.** Erwartung: Das Spiel startet, zeigt eine leere Liste und stürzt nicht ab. → Task 12
3. **Kein Audiogerät vorhanden** (z. B. Remote-Sitzung). Erwartung: Das Spiel läuft stumm weiter, ohne Absturz. → Task 9
4. **Multiball: Ein Ball geht verloren, während andere noch fliegen.** Erwartung: Es geht kein Leben verloren, solange noch ein Ball im Spiel ist. → Task 6
5. **Level-Datei fehlt oder ist fehlerhaft.** Erwartung: Eine klare Fehlermeldung statt eines Absturzes mitten im Spiel. → Task 4

---

### Task 0: Projektgerüst und Umgebung

**Files:**
- Create: `requirements.txt`
- Create: `requirements-dev.txt`
- Create: `neon_breaker/__init__.py`
- Create: `main.py`
- Create: `tests/__init__.py`
- Create: `.gitignore`

**Interfaces:**
- Consumes: nichts
- Produces: `neon_breaker.__version__: str` (Wert `"0.1.0"`); `main.main() -> None` (Startpunkt, zunächst öffnet nur ein leeres Fenster)

- [ ] **Step 1: Umgebung anlegen**

Run: `py -3.11 -m venv .venv` dann `.venv\Scripts\activate`
Expected: Prompt zeigt `(.venv)`, `python --version` meldet 3.11.x

- [ ] **Step 2: Abhängigkeiten festlegen**

`requirements.txt`: `pygame-ce` (ohne Version pinnen, aktuelle stabile Version installieren)
`requirements-dev.txt`: `-r requirements.txt`, `pytest`, `pyinstaller`

Run: `pip install -r requirements-dev.txt`
Expected: Installation ohne Fehler

- [ ] **Step 3: Leeres Fenster starten und Git anlegen**

`main.py` öffnet ein 960 × 720 Fenster mit Titel „NEON BREAKER“, schließt bei Fensterkreuz. Danach `git init`.

Run: `python main.py`
Expected: Fenster öffnet sich und schließt sich beim Klick auf das Kreuz

- [ ] **Step 4: Testlauf prüfen**

Run: `pytest -q`
Expected: `no tests ran` ohne Fehler (Exit 0 oder 5)

- [ ] **Step 5: Commit**

```bash
git add .
git commit -m "chore: project scaffold with venv requirements and empty window"
```

---

### Task 1: Anzeige, Skalierung und Vollbild

**Files:**
- Create: `neon_breaker/settings.py`
- Create: `neon_breaker/display.py`
- Modify: `main.py`
- Test: `tests/test_display.py`

**Interfaces:**
- Consumes: `settings.py` (von diesem Task angelegt)
- Produces: `settings.LOGICAL_W = 960`, `settings.LOGICAL_H = 720`, `settings.FPS = 60`, Farbkonstanten als `tuple[int,int,int]` (Namen: `BG`, `NEON_CYAN`, `NEON_PINK`, `NEON_YELLOW`, `WHITE`); `display.scale_rect(win_w: int, win_h: int) -> pygame.Rect` (größtmögliches 4:3-Rechteck, zentriert); `display.Display` mit `toggle_fullscreen() -> None` und `present(logical_surface) -> None`

- [ ] **Step 1: Failing test schreiben**

```python
# tests/test_display.py
from neon_breaker.display import scale_rect

def test_scale_rect_fills_width_when_window_is_wide():
    r = scale_rect(1920, 1080)
    assert r.h == 1080 and r.w == 1440 and r.x == 240 and r.y == 0

def test_scale_rect_fills_height_when_window_is_tall():
    r = scale_rect(960, 1080)
    assert r.w == 960 and r.h == 720 and r.x == 0 and r.y == 180
```

- [ ] **Step 2: Test ausführen, Fehlschlag prüfen**

Run: `pytest tests/test_display.py -v`
Expected: FAIL mit `ModuleNotFoundError` oder `ImportError`

- [ ] **Step 3: Implementieren**

`scale_rect` in `display.py` nach obigem Vertrag. `Display` hält das Fenster, rendert in eine 960 × 720 Oberfläche und skaliert per `pygame.transform.smoothscale` in das Zielrechteck. F ruft `toggle_fullscreen`. Fensterwechsel verwendet `pygame.display.set_mode` mit `FULLSCREEN` bzw. `RESIZABLE`.

- [ ] **Step 4: Test ausführen, Erfolg prüfen**

Run: `pytest tests/test_display.py -v`
Expected: 2 passed

- [ ] **Step 5: Manuell prüfen**

Run: `python main.py`, mit F zwischen Fenster und Vollbild wechseln
Expected: Bild bleibt im Seitenverhältnis 4:3, kein Absturz

- [ ] **Step 6: Commit**

```bash
git add neon_breaker/settings.py neon_breaker/display.py main.py tests/test_display.py
git commit -m "feat: fixed 960x720 logical canvas with fullscreen toggle"
```

---

### Task 2: Schläger

**Files:**
- Create: `neon_breaker/paddle.py`
- Test: `tests/test_paddle.py`

**Interfaces:**
- Consumes: `settings.LOGICAL_W`
- Produces: `class Paddle` mit `x: float`, `y: float`, `width: float` (Start 120), `rect() -> pygame.Rect`, `move_to(target_x: float) -> None` (Mittelpunkt, begrenzt auf Spielfeld), `move_keys(direction: int, dt: float) -> None` (direction −1/0/+1, Geschwindigkeit 600 px/s), `widen(factor: float) -> None`, `reset_width() -> None`

- [ ] **Step 1: Failing test schreiben**

```python
# tests/test_paddle.py
from neon_breaker.paddle import Paddle
from neon_breaker.settings import LOGICAL_W

def test_move_to_centers_paddle_on_mouse_x():
    p = Paddle()
    p.move_to(400)
    assert abs(p.x + p.width / 2 - 400) < 0.001

def test_paddle_stays_inside_field():
    p = Paddle()
    p.move_to(-500)
    assert p.x >= 0
    p.move_to(LOGICAL_W + 500)
    assert p.x + p.width <= LOGICAL_W

def test_keys_move_at_600_px_per_second():
    p = Paddle()
    p.move_to(400)
    start = p.x
    p.move_keys(+1, 0.5)
    assert abs((p.x - start) - 300) < 0.001

def test_widen_and_reset():
    p = Paddle()
    p.widen(1.5)
    assert p.width == 180
    p.reset_width()
    assert p.width == 120
```

- [ ] **Step 2: Test ausführen, Fehlschlag prüfen**

Run: `pytest tests/test_paddle.py -v`
Expected: FAIL mit ImportError

- [ ] **Step 3: Implementieren**

Klasse nach obigem Vertrag. `y` liegt fest bei 660. Begrenzung in `move_to` und `move_keys` gleich behandeln.

- [ ] **Step 4: Test ausführen, Erfolg prüfen**

Run: `pytest tests/test_paddle.py -v`
Expected: 4 passed

- [ ] **Step 5: Commit**

```bash
git add neon_breaker/paddle.py tests/test_paddle.py
git commit -m "feat: paddle with mouse and keyboard control"
```

---

### Task 3: Ball und Abprallen

**Files:**
- Create: `neon_breaker/ball.py`
- Test: `tests/test_ball.py`

**Interfaces:**
- Consumes: `Paddle` (Task 2): `rect()`, `x`, `width`
- Produces: `class Ball` mit `x, y, vx, vy: float`, `radius: float = 7`, `speed: float = 420`, `attached: bool`; `Ball.attach_to(paddle: Paddle) -> None`; `Ball.launch() -> None`; `Ball.update(dt: float) -> None`; `Ball.bounce_walls() -> bool` (True, wenn Ball unten rausfällt); `Ball.bounce_paddle(paddle: Paddle) -> None` (Winkel über Treffpunkt, maximal 60° von der Senkrechten); `MIN_VERTICAL_RATIO = 0.25`

- [ ] **Step 1: Failing test schreiben**

```python
# tests/test_ball.py
from neon_breaker.ball import Ball, MIN_VERTICAL_RATIO
from neon_breaker.paddle import Paddle
import math

def test_ball_reflects_from_left_wall():
    b = Ball(); b.x = 3; b.y = 300; b.vx = -200; b.vy = 100
    b.bounce_walls()
    assert b.vx > 0

def test_ball_reports_loss_below_bottom():
    b = Ball(); b.y = 800
    assert b.bounce_walls() is True

def test_paddle_center_hit_goes_straight_up():
    p = Paddle(); p.move_to(400)
    b = Ball(); b.x = 400; b.y = 650
    b.bounce_paddle(p)
    assert abs(b.vx) < 1e-6 and b.vy < 0

def test_paddle_edge_hit_angles_outward():
    p = Paddle(); p.move_to(400)
    b = Ball(); b.x = p.x + p.width - 1; b.y = 650
    b.bounce_paddle(p)
    assert b.vx > 0

def test_vertical_ratio_never_drops_below_minimum():
    p = Paddle(); p.move_to(400)
    b = Ball(); b.x = p.x + p.width; b.y = 650
    b.bounce_paddle(p)
    ratio = abs(b.vy) / math.hypot(b.vx, b.vy)
    assert ratio >= MIN_VERTICAL_RATIO - 1e-9
```

- [ ] **Step 2: Test ausführen, Fehlschlag prüfen**

Run: `pytest tests/test_ball.py -v`
Expected: FAIL mit ImportError

- [ ] **Step 3: Implementieren**

Klasse nach obigem Vertrag. Winkel bei Treffer: linear vom Mittelpunkt (0°) bis Kante (±60°). Danach Geschwindigkeitsbetrag auf `speed` normieren. Wenn der vertikale Anteil unter `MIN_VERTICAL_RATIO` liegt, auf diesen Wert anheben und horizontal entsprechend verkleinern. Ball ist vor dem Start `attached`.

- [ ] **Step 4: Test ausführen, Erfolg prüfen**

Run: `pytest tests/test_ball.py -v`
Expected: 5 passed

- [ ] **Step 5: Commit**

```bash
git add neon_breaker/ball.py tests/test_ball.py
git commit -m "feat: ball physics with angled paddle bounce and minimum vertical ratio"
```

---

### Task 4: Steine und Level-Lader

**Files:**
- Create: `neon_breaker/bricks.py`
- Create: `neon_breaker/levels.py`
- Create: `levels/level01.txt` … `levels/level10.txt` (Platzhalter, je 4 Zeilen; inhaltlich in Task 15)
- Test: `tests/test_levels.py`

**Interfaces:**
- Consumes: `settings.LOGICAL_W`
- Produces: `class Brick` mit `rect: pygame.Rect`, `hp: int`, `kind: str` (`"normal"`, `"tough"`, `"gold"`, `"explosive"`), `hit() -> bool` (True, wenn zerstört); `levels.load_level(number: int) -> list[Brick]`; `levels.LevelError(Exception)` bei fehlender oder fehlerhafter Datei; Zeichenzuordnung: `#` normal (1 HP), `=` tough (2 HP), `$` gold (1 HP, bringt Bonuspunkte), `*` explosive (1 HP, zerstört Nachbarn), `.` leer. Zeilenbreite 12 Zeichen, Blockgröße 72 × 24 Pixel, oben bei y = 80.

- [ ] **Step 1: Failing test schreiben**

```python
# tests/test_levels.py
import pytest
from neon_breaker.levels import load_level, LevelError
from neon_breaker.bricks import Brick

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
    from neon_breaker import settings
    (tmp_path / "level01.txt").write_text("#?#\n", encoding="utf-8")
    monkeypatch.setattr(settings, "LEVEL_DIR", tmp_path)
    with pytest.raises(LevelError):
        load_level(1)
```

- [ ] **Step 2: Test ausführen, Fehlschlag prüfen**

Run: `pytest tests/test_levels.py -v`
Expected: FAIL mit ImportError

- [ ] **Step 3: Implementieren**

`load_level` liest `levels/levelNN.txt` aus `settings.LEVEL_DIR` (im Build relativ zu `sys._MEIPASS`). Unbekannte Zeichen und zu breite Zeilen lösen `LevelError` aus. Der Lader muss `settings.LEVEL_DIR` zur Laufzeit lesen (nicht beim Import kopieren), damit der Test es patchen kann.

- [ ] **Step 4: Test ausführen, Erfolg prüfen**

Run: `pytest tests/test_levels.py -v`
Expected: alle passed

- [ ] **Step 5: Commit**

```bash
git add neon_breaker/bricks.py neon_breaker/levels.py levels tests/test_levels.py
git commit -m "feat: brick types and text-based level loader with error handling"
```

---

### Task 5: Spielzustand, Leben und Levelwechsel

**Files:**
- Create: `neon_breaker/game_state.py`
- Test: `tests/test_game_state.py`

**Interfaces:**
- Consumes: `Ball` (Task 3), `Paddle` (Task 2), `load_level` (Task 4)
- Produces: `class GameState` mit `level: int = 1`, `lives: int = 3`, `score: int = 0`, `balls: list[Ball]`, `bricks: list[Brick]`, `paddle: Paddle`, `step(dt: float) -> None`, `launch() -> None`, `status: str` (`"playing"`, `"level_cleared"`, `"game_over"`); Punkte: normal 10, tough 20, gold 50, explosive 30

- [ ] **Step 1: Failing test schreiben**

```python
# tests/test_game_state.py
from neon_breaker.game_state import GameState

def test_starts_with_three_lives_and_level_one():
    g = GameState.new()
    assert g.lives == 3 and g.level == 1 and g.status == "playing"

def test_losing_last_ball_costs_a_life():
    g = GameState.new()
    g.balls[0].y = 900
    g.step(0.016)
    assert g.lives == 2 and len(g.balls) == 1

def test_game_over_after_last_life():
    g = GameState.new()
    g.lives = 1
    g.balls[0].y = 900
    g.step(0.016)
    assert g.status == "game_over"

def test_clearing_all_bricks_sets_level_cleared():
    g = GameState.new()
    g.bricks = []
    g.step(0.016)
    assert g.status == "level_cleared"
```

- [ ] **Step 2: Test ausführen, Fehlschlag prüfen**

Run: `pytest tests/test_game_state.py -v`
Expected: FAIL mit ImportError

- [ ] **Step 3: Implementieren**

`step` aktualisiert Bälle, prüft Steintreffer und Schläger, zählt Punkte. Leben verlieren nur, wenn keine Bälle mehr fliegen. Levelwechsel ist ein separater Aufruf `next_level()`, der Bälle und Steine neu setzt (Schläger bleibt). Die Ball-Geschwindigkeit ist ab Level 6 um den Faktor aus den Global Constraints erhöht.

- [ ] **Step 4: Test ausführen, Erfolg prüfen**

Run: `pytest tests/test_game_state.py -v`
Expected: 4 passed

- [ ] **Step 5: Commit**

```bash
git add neon_breaker/game_state.py tests/test_game_state.py
git commit -m "feat: game state with lives, scoring and level progression"
```

---

### Task 6: Power-ups (Breit, Multiball, Langsam, Extraleben)

**Files:**
- Create: `neon_breaker/powerups.py`
- Modify: `neon_breaker/game_state.py`
- Test: `tests/test_powerups.py`

**Interfaces:**
- Consumes: `GameState` (Task 5), `Paddle.widen` / `reset_width` (Task 2), `Ball` (Task 3)
- Produces: `class PowerUp` mit `kind: str` (`"wide"`, `"multiball"`, `"slow"`, `"life"`, `"laser"`), `x, y, vy: float`; `powerups.DROP_CHANCE = 0.2`; `powerups.DURATION = 10.0`; `GameState.apply_powerup(kind: str) -> None`; `GameState.timers: dict[str, float]`

- [ ] **Step 1: Failing test schreiben**

```python
# tests/test_powerups.py
from neon_breaker.game_state import GameState
from neon_breaker.powerups import DURATION

def test_wide_widens_paddle_for_ten_seconds():
    g = GameState.new()
    g.apply_powerup("wide")
    assert g.paddle.width == 180
    g.step_timers(DURATION + 0.01)
    assert g.paddle.width == 120

def test_multiball_adds_two_balls():
    g = GameState.new()
    g.apply_powerup("multiball")
    assert len(g.balls) == 3

def test_life_adds_one_life():
    g = GameState.new()
    g.apply_powerup("life")
    assert g.lives == 4

def test_slow_halves_ball_speed_then_restores():
    g = GameState.new()
    base = g.balls[0].speed
    g.apply_powerup("slow")
    assert g.balls[0].speed == base * 0.5
    g.step_timers(DURATION + 0.01)
    assert g.balls[0].speed == base

def test_losing_one_ball_of_many_costs_no_life():
    g = GameState.new()
    g.apply_powerup("multiball")
    g.balls[0].y = 900
    g.step(0.016)
    assert g.lives == 3
```

- [ ] **Step 2: Test ausführen, Fehlschlag prüfen**

Run: `pytest tests/test_powerups.py -v`
Expected: FAIL mit AttributeError auf `apply_powerup`

- [ ] **Step 3: Implementieren**

Power-ups fallen mit `vy = 120`. Sie werden mit `DROP_CHANCE` bei zerstörten Steinen erzeugt. Fängt der Schläger ein Power-up, ruft `apply_powerup` auf. Zeitgesteuerte Effekte laufen über `timers`; `step_timers(dt)` zieht Zeit ab und setzt Effekte zurück. Der Laser-Eintrag wird in Task 7 ergänzt.

- [ ] **Step 4: Test ausführen, Erfolg prüfen**

Run: `pytest tests/test_powerups.py -v`
Expected: 5 passed

- [ ] **Step 5: Commit**

```bash
git add neon_breaker/powerups.py neon_breaker/game_state.py tests/test_powerups.py
git commit -m "feat: wide, multiball, slow and extra-life power-ups with timers"
```

---

### Task 7: Laser-Power-up

**Files:**
- Create: `neon_breaker/laser.py`
- Modify: `neon_breaker/game_state.py`
- Test: `tests/test_laser.py`

**Interfaces:**
- Consumes: `GameState` (Task 6), `Brick.hit` (Task 4)
- Produces: `class Laser` mit `x, y: float`, `speed: float = 700`, `rect() -> pygame.Rect`, `update(dt: float) -> None`; `GameState.lasers: list[Laser]`; `GameState.fire_lasers() -> None` (feuert zwei Strahlen, je ein Mal pro 0.4 s, nur wenn `timers["laser"] > 0`)

- [ ] **Step 1: Failing test schreiben**

```python
# tests/test_laser.py
from neon_breaker.game_state import GameState
from neon_breaker.laser import Laser

def test_laser_moves_up():
    l = Laser(100, 600)
    l.update(0.1)
    assert l.y < 600

def test_fire_only_while_laser_active():
    g = GameState.new()
    g.fire_lasers()
    assert g.lasers == []
    g.apply_powerup("laser")
    g.fire_lasers()
    assert len(g.lasers) == 2

def test_laser_removes_brick_it_hits():
    g = GameState.new()
    g.apply_powerup("laser")
    brick = g.bricks[0]
    g.lasers = [Laser(brick.rect.centerx, brick.rect.bottom - 2)]
    before = len(g.bricks)
    g.step(0.016)
    assert len(g.bricks) == before - 1
```

- [ ] **Step 2: Test ausführen, Fehlschlag prüfen**

Run: `pytest tests/test_laser.py -v`
Expected: FAIL mit ImportError

- [ ] **Step 3: Implementieren**

Laser verschwinden am oberen Rand. Treffer auf Steine werden in `step` geprüft. Dauerfeuer läuft über einen Cooldown-Zähler in `GameState`.

- [ ] **Step 4: Test ausführen, Erfolg prüfen**

Run: `pytest tests/test_laser.py -v`
Expected: 3 passed

- [ ] **Step 5: Commit**

```bash
git add neon_breaker/laser.py neon_breaker/game_state.py tests/test_laser.py
git commit -m "feat: laser power-up firing from paddle"
```

---

### Task 8: Kernwächter-Boss

**Files:**
- Create: `neon_breaker/boss.py`
- Modify: `neon_breaker/game_state.py`
- Test: `tests/test_boss.py`

**Interfaces:**
- Consumes: `GameState` (Task 5), `Ball` (Task 3)
- Produces: `class Boss` mit `phase: int` (1–3), `core_hp: int = 10`, `ring: list[Brick]` (8 Blöcke im Kreis), `angle: float`, `update(dt: float) -> list[Projectile]`, `ring_destroyed() -> bool`, `core_exposed: bool` (True ab Phase 3); `Boss.hit_core() -> bool` (True, wenn Kern besiegt); `class Projectile` mit `x, y, vy: float`

- [ ] **Step 1: Failing test schreiben**

```python
# tests/test_boss.py
from neon_breaker.boss import Boss

def test_boss_starts_in_phase_one_with_slow_ring():
    b = Boss()
    assert b.phase == 1
    a0 = b.angle
    b.update(1.0)
    assert 0 < b.angle - a0 < 1.0

def test_phase_two_when_ring_half_destroyed():
    b = Boss()
    for brick in b.ring[:4]:
        brick.hp = 0
    b.update(0.016)
    assert b.phase == 2

def test_core_exposed_only_in_phase_three():
    b = Boss()
    assert b.core_exposed is False
    for brick in b.ring:
        brick.hp = 0
    b.update(0.016)
    assert b.phase == 3 and b.core_exposed is True

def test_core_dies_after_ten_hits():
    b = Boss()
    for brick in b.ring:
        brick.hp = 0
    b.update(0.016)
    results = [b.hit_core() for _ in range(10)]
    assert results[-1] is True and not any(results[:-1])
```

- [ ] **Step 2: Test ausführen, Fehlschlag prüfen**

Run: `pytest tests/test_boss.py -v`
Expected: FAIL mit ImportError

- [ ] **Step 3: Implementieren**

Phasen werden aus dem Zerstörungsstand des Rings berechnet: Phase 2 ab der Hälfte zerstört, Phase 3 bei vollständig zerstörtem Ring. Winkelgeschwindigkeit: 0.6 rad/s in Phase 1, 1.4 rad/s in Phase 2 und 3. In Phase 2 erzeugt `update` alle 1.2 s einen `Projectile` nach unten. `GameState` startet den Boss-Level statt eines normalen Levels, wenn `level == 10`.

- [ ] **Step 4: Test ausführen, Erfolg prüfen**

Run: `pytest tests/test_boss.py -v`
Expected: 4 passed

- [ ] **Step 5: Commit**

```bash
git add neon_breaker/boss.py neon_breaker/game_state.py tests/test_boss.py
git commit -m "feat: three-phase ring guardian boss"
```

---

### Task 9: Sound (Effekte und Synthwave-Schleife)

**Files:**
- Create: `neon_breaker/audio.py`
- Test: `tests/test_audio.py`

**Interfaces:**
- Consumes: nichts aus dem Spiel
- Produces: `audio.Audio` mit `enabled: bool = True`, `music_volume: float = 0.5`, `init() -> bool` (False ohne Audiogerät, kein Absturz), `play(name: str) -> None` (`"hit"`, `"paddle"`, `"powerup"`, `"life_lost"`, `"laser"`, `"boss_hit"`), `start_music() -> None`, `stop_music() -> None`, `set_enabled(on: bool) -> None`, `set_music_volume(v: float) -> None`; `audio.make_tone(freq: float, ms: int, wave: str) -> bytes` (reine Funktion, testbar)

- [ ] **Step 1: Failing test schreiben**

```python
# tests/test_audio.py
import os
os.environ["SDL_AUDIODRIVER"] = "dummy"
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
```

- [ ] **Step 2: Test ausführen, Fehlschlag prüfen**

Run: `pytest tests/test_audio.py -v`
Expected: FAIL mit ImportError

- [ ] **Step 3: Implementieren**

`make_tone` erzeugt rohe 16-Bit-Samples für `square` oder `sine`. Die Schleife wird aus einer kurzen Tonfolge (Synthwave-Bassline, 120 BPM, ca. 8 Takte) gebaut und als Endlosschleife mit `pygame.mixer.Sound` abgespielt. `init` fängt jede Mixer-Exception und gibt `False` zurück. Alle Methoden prüfen zuerst, ob Audio aktiv ist.

- [ ] **Step 4: Test ausführen, Erfolg prüfen**

Run: `pytest tests/test_audio.py -v`
Expected: 3 passed

- [ ] **Step 5: Commit**

```bash
git add neon_breaker/audio.py tests/test_audio.py
git commit -m "feat: generated sound effects and synthwave loop with safe fallback"
```

---

### Task 10: Neon-Grafik und Partikel

**Files:**
- Create: `neon_breaker/graphics.py`
- Create: `neon_breaker/particles.py`
- Modify: `neon_breaker/game_state.py`
- Test: `tests/test_particles.py`

**Interfaces:**
- Consumes: `settings` (Farben aus Task 1)
- Produces: `graphics.draw_glow_rect(surf, rect, color, width=2) -> None`; `graphics.draw_grid(surf, t: float) -> None` (Raster, leicht scrollend); `particles.Particle` mit `update(dt) -> None`, `alive: bool`; `particles.burst(x, y, color, count=12) -> list[Particle]`

- [ ] **Step 1: Failing test schreiben**

```python
# tests/test_particles.py
from neon_breaker.particles import burst

def test_burst_creates_requested_count():
    ps = burst(100, 100, (255, 0, 255), count=12)
    assert len(ps) == 12

def test_particles_die_after_lifetime():
    ps = burst(100, 100, (255, 0, 255), count=5)
    for p in ps:
        p.update(10.0)
    assert all(not p.alive for p in ps)
```

- [ ] **Step 2: Test ausführen, Fehlschlag prüfen**

Run: `pytest tests/test_particles.py -v`
Expected: FAIL mit ImportError

- [ ] **Step 3: Implementieren**

Partikel: Lebensdauer 0.5 s, zufällige Richtung, Schwerkraft leicht. Glow: drei nach außen versetzte Rechtecke mit abnehmender Alpha, über `pygame.Surface` mit `SRCALPHA`. Raster: horizontale und vertikale Linien mit niedriger Helligkeit, Versatz aus `t`.

- [ ] **Step 4: Test ausführen, Erfolg prüfen**

Run: `pytest tests/test_particles.py -v`
Expected: 2 passed

- [ ] **Step 5: Manuell prüfen**

Run: `python main.py` (Sichtprüfung nach Task 11, wenn Spielbildschirm steht)
Expected: Glow und Raster sichtbar, keine Ruckler bei 60 FPS

- [ ] **Step 6: Commit**

```bash
git add neon_breaker/graphics.py neon_breaker/particles.py neon_breaker/game_state.py tests/test_particles.py
git commit -m "feat: neon glow, grid background and particle bursts"
```

---

### Task 11: Spielbildschirm verbinden

**Files:**
- Create: `neon_breaker/screens/game_screen.py`
- Modify: `main.py`

**Interfaces:**
- Consumes: `GameState` (Tasks 5–8), `Display` (Task 1), `graphics`, `particles`, `audio` (Tasks 9–10)
- Produces: `GameScreen.handle_event(event) -> None`, `GameScreen.update(dt) -> None`, `GameScreen.draw(surface) -> None`, `GameScreen.next_screen: str | None` (`"pause"`, `"game_over"`, `"level_cleared"`)

- [ ] **Step 1: Spielbildschirm implementieren**

Mausbewegung ruft `paddle.move_to`, Tasten A/D bzw. Pfeile rufen `move_keys`. Linksklick und Leertaste rufen `launch`. Esc setzt `next_screen = "pause"`. Zeichnen: Raster, Steine, Schläger, Bälle, Lasers, Power-ups, Partikel, Punktestand, Leben, Levelnummer.

- [ ] **Step 2: Manuell prüfen**

Run: `python main.py`, Spiel starten, Schläger bewegen, Ball starten, Steine treffen
Expected: Ball prallt ab, Steine verschwinden, Punktestand steigt, Leben sinken bei Verlust

- [ ] **Step 3: Commit**

```bash
git add neon_breaker/screens/game_screen.py main.py
git commit -m "feat: playable game screen wired to game state"
```

---

### Task 12: Highscore-Liste

**Files:**
- Create: `neon_breaker/highscore.py`
- Test: `tests/test_highscore.py`

**Interfaces:**
- Consumes: `settings.HIGHSCORE_PATH: pathlib.Path`
- Produces: `highscore.load() -> list[dict]` (je `{"name": str, "score": int}`, max 10, leer bei Fehler); `highscore.qualifies(score: int) -> bool`; `highscore.add(name: str, score: int) -> int` (gibt Platz 1–10 zurück); `highscore.is_valid_name(name: str) -> bool` (genau 3 Zeichen, A–Z oder 0–9)

- [ ] **Step 1: Failing test schreiben**

```python
# tests/test_highscore.py
from neon_breaker import highscore, settings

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
```

- [ ] **Step 2: Test ausführen, Fehlschlag prüfen**

Run: `pytest tests/test_highscore.py -v`
Expected: FAIL mit ImportError

- [ ] **Step 3: Implementieren**

Lesen und Schreiben über `try/except OSError` und `json.JSONDecodeError`. Bei Schreibfehler still zurückkehren, Eintrag bleibt in der laufenden Sitzung sichtbar. Die Datei wird atomar geschrieben (erst `.tmp`, dann umbenennen).

- [ ] **Step 4: Test ausführen, Erfolg prüfen**

Run: `pytest tests/test_highscore.py -v`
Expected: 5 passed

- [ ] **Step 5: Commit**

```bash
git add neon_breaker/highscore.py tests/test_highscore.py
git commit -m "feat: local top-10 highscore with robust file handling"
```

---

### Task 13: Menüs, Pause, Game Over und Namenseingabe

**Files:**
- Create: `neon_breaker/screens/menu_screen.py`
- Create: `neon_breaker/screens/options_screen.py`
- Create: `neon_breaker/screens/highscore_screen.py`
- Create: `neon_breaker/screens/pause_screen.py`
- Create: `neon_breaker/screens/name_entry_screen.py`
- Create: `neon_breaker/app.py`
- Modify: `main.py`

**Interfaces:**
- Consumes: `GameScreen` (Task 11), `audio.Audio` (Task 9), `highscore` (Task 12), `Display` (Task 1)
- Produces: `app.App` mit `run() -> None`, Zustände `"menu"`, `"game"`, `"pause"`, `"options"`, `"highscore"`, `"name_entry"`, `"game_over"`; `main.main()` ruft `App().run()` auf

- [ ] **Step 1: Screens implementieren**

Hauptmenü: Spielen, Highscore, Optionen, Beenden (Pfeiltasten/Maus). Optionen: Sound an/aus, Musik-Lautstärke (10 Stufen). Pause (Esc): Fortsetzen, Beenden zum Menü. Game Over: Namenseingabe mit A–Z und 0–9, Backspace, Enter bestätigt nur bei gültigem Namen. Highscore-Screen zeigt Top 10.

- [ ] **Step 2: Manuell prüfen**

Run: `python main.py`
Expected: Menü → Spielen → Esc → Pause → Fortsetzen; Game Over führt zur Namenseingabe; Enter speichert; Highscore-Liste zeigt den Eintrag

- [ ] **Step 3: Commit**

```bash
git add neon_breaker/screens neon_breaker/app.py main.py
git commit -m "feat: main menu, options, pause, game over and name entry"
```

---

### Task 14: Boss-Level und Schwierigkeit

**Files:**
- Modify: `neon_breaker/game_state.py`
- Modify: `neon_breaker/screens/game_screen.py`
- Test: `tests/test_difficulty.py`

**Interfaces:**
- Consumes: `Boss` (Task 8), `GameState` (Task 5)
- Produces: `game_state.ball_speed_for_level(level: int) -> float` (Basis 420 bis Level 5, danach × 1.15 je Level ab 6); Boss wird auf Level 10 gesetzt, Sieg über den Kern beendet das Spiel mit `status = "victory"`

- [ ] **Step 1: Failing test schreiben**

```python
# tests/test_difficulty.py
from neon_breaker.game_state import ball_speed_for_level

def test_speed_constant_until_level_five():
    assert ball_speed_for_level(1) == ball_speed_for_level(5) == 420

def test_speed_rises_from_level_six():
    assert abs(ball_speed_for_level(6) - 420 * 1.15) < 1e-6
    assert ball_speed_for_level(7) > ball_speed_for_level(6)
```

- [ ] **Step 2: Test ausführen, Fehlschlag prüfen**

Run: `pytest tests/test_difficulty.py -v`
Expected: FAIL mit ImportError

- [ ] **Step 3: Implementieren**

Funktion nach obigem Vertrag. Boss-Level: `GameState.next_level` startet bei Level 10 den Boss statt Steinen. Sieg setzt `status = "victory"`, Game-Screen leitet zur Highscore-Eingabe weiter.

- [ ] **Step 4: Test und Spielprobe**

Run: `pytest -q` dann `python main.py`, Level 10 erreichen (Debug-Schalter nicht nötig, Test-Level-Start über `GameState.new(level=10)`)
Expected: alle Tests grün, Boss wechselt die Phasen sichtbar

- [ ] **Step 5: Commit**

```bash
git add neon_breaker/game_state.py neon_breaker/screens/game_screen.py tests/test_difficulty.py
git commit -m "feat: speed ramp from level 6 and boss level with victory"
```

---

### Task 15: Zehn Levels mit Inhalt

**Files:**
- Modify: `levels/level01.txt` … `levels/level10.txt`
- Test: `tests/test_level_content.py`

**Interfaces:**
- Consumes: `load_level` (Task 4)
- Produces: zehn Levelmuster mit je 12 Spalten und höchstens 8 Zeilen; Level 10 ist ein Boss-Level und enthält nur die Umrandung (Steine dienen als Deko, Boss-Ring kommt aus Task 8)

- [ ] **Step 1: Failing test schreiben**

```python
# tests/test_level_content.py
from neon_breaker.levels import load_level

def test_each_level_has_between_20_and_80_bricks_except_boss():
    for n in range(1, 10):
        count = len(load_level(n))
        assert 20 <= count <= 80, f"Level {n}: {count}"

def test_levels_get_harder_in_brick_hp():
    tough_counts = [sum(1 for b in load_level(n) if b.kind == "tough") for n in range(1, 10)]
    assert tough_counts[-1] > tough_counts[0]
```

- [ ] **Step 2: Test ausführen, Fehlschlag prüfen**

Run: `pytest tests/test_level_content.py -v`
Expected: FAIL (Platzhalter-Levels haben zu wenige Steine)

- [ ] **Step 3: Levels entwerfen**

Jede Datei 12 × 8 Zeichen. Level 1: einfache Reihen. Level 2–5: Muster mit Lücken und Ecken. Level 6–9: harte Steine (`=`) und explosive Steine (`*`) mischen. Level 10: Umrandung mit `#`.

- [ ] **Step 4: Test ausführen, Erfolg prüfen**

Run: `pytest tests/test_level_content.py -v`
Expected: 2 passed

- [ ] **Step 5: Spielprobe**

Run: `python main.py`, alle Levels durchspielen
Expected: jedes Level ist lösbar, keine Steine außerhalb des Spielfelds

- [ ] **Step 6: Commit**

```bash
git add levels tests/test_level_content.py
git commit -m "feat: ten hand-designed levels with rising difficulty"
```

---

### Task 16: Windows-.exe bauen

**Files:**
- Create: `build.ps1`
- Create: `neon_breaker.spec` (PyInstaller-Spec, generiert beim ersten Build)
- Modify: `neon_breaker/levels.py` (Pfad über `sys._MEIPASS` im Build)

**Interfaces:**
- Consumes: alle Module, `levels/` als Datendateien
- Produces: `dist/NEON_BREAKER.exe` (eine Datei, Doppelklick startet das Spiel)

- [ ] **Step 1: Build-Skript schreiben**

`build.ps1`: `pyinstaller --onefile --windowed --name NEON_BREAKER --add-data "levels;levels" main.py`

- [ ] **Step 2: Bauen**

Run: `.\build.ps1`
Expected: `dist\NEON_BREAKER.exe` existiert ohne Fehler

- [ ] **Step 3: Start der .exe prüfen**

Run: Doppelklick auf `dist\NEON_BREAKER.exe`
Expected: Menü öffnet sich, Level 1 spielbar, Highscore wird neben der `.exe` angelegt, Spiel läuft ohne Python

- [ ] **Step 4: Commit**

```bash
git add build.ps1 neon_breaker.spec neon_breaker/levels.py
git commit -m "chore: single-file Windows build with bundled levels"
```

---

## Hinweis zur Reihenfolge

Die Tasks 0–5 bilden das lauffähige Grundspiel und sollten zuerst stehen. Danach können Task 6–8 in beliebiger Reihenfolge folgen, weil sie voneinander unabhängig sind. Task 9 und 10 sind unabhängig vom Spiellogik-Strang. Task 11 bindet alles zusammen, Task 13 baut die Menüs, Task 14–16 schließen ab.

**Installer:** bewusst nicht im Plan, wird später als eigener Plan angelegt.
