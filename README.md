# NEON BREAKER

Ein originales Neon-Brick-Breaker-Spiel (Python 3.11 + pygame-ce) mit 10 Leveln, Power-ups, Laser und Boss.

## Screenshots

![Spielszene in Level 3](docs/screenshots/gameplay.png)

| Hauptmenü | Power-ups: Multiball, Laser, Bonussteine |
|---|---|
| ![Hauptmenü](docs/screenshots/menu.png) | ![Power-ups mit Multiball und Laser](docs/screenshots/powerups.png) |
| **Level 10: der Kernwächter** | **Anleitung im Spiel** |
| ![Bosskampf in Level 10](docs/screenshots/boss.png) | ![Anleitung: Bonussteine](docs/screenshots/help.png) |

## Steuerung

- Schläger: Maus oder Pfeiltasten / A und D
- Ball starten: Mausklick oder Leertaste
- Esc: Pause
- F: Vollbild an/aus

Eine ausführliche Erklärung von Spiel, Steinen, Bonussteinen und Tasten steht im Hauptmenü unter **ANLEITUNG**.

## Aus dem Quellcode starten

```powershell
.venv\Scripts\python.exe main.py
```

## Windows-.exe bauen

```powershell
.\build.ps1
```

Ergebnis: `dist\NEON_BREAKER.exe` (eine einzige Datei, Python wird nicht benötigt).

## Windows-Installer bauen

Benötigt [Inno Setup 6](https://jrsoftware.org/isinfo.php) (`winget install JRSoftware.InnoSetup`).

```powershell
.\build_installer.ps1
```

Ergebnis: `dist\NEON_BREAKER_Setup_<Version>.exe`. Der Installer

- installiert nur für den aktuellen Benutzer (keine Administratorrechte nötig),
- legt einen Startmenü-Eintrag und auf Wunsch eine Desktop-Verknüpfung an,
- trägt das Spiel unter „Apps“ in den Windows-Einstellungen ein, wo es deinstalliert werden kann,
- fragt beim Deinstallieren, ob Highscores und Optionen ebenfalls gelöscht werden sollen.

Das Programmsymbol `assets\neon_breaker.ico` wird mit `tools\make_icon.py` erzeugt.

Die Screenshots in `docs\screenshots` erzeugt `tools\make_screenshots.py` (läuft ohne Fenster):

```powershell
.venv\Scripts\python.exe tools\make_screenshots.py
```

## Highscore und Optionen

Sound, Musiklautstärke und Vollbild werden in `options.json` gespeichert und beim nächsten Start übernommen.
`highscore.json` und `options.json` liegen neben der `.exe` (bzw. im Projektordner, wenn aus dem Quellcode gestartet).

## Änderungen

Siehe [RELEASE_NOTES.md](RELEASE_NOTES.md).
