# NEON BREAKER

Ein originales Neon-Brick-Breaker-Spiel (Python 3.11 + pygame-ce) mit 10 Leveln, Power-ups, Laser und Boss.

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

## Highscore und Optionen

Sound, Musiklautstärke und Vollbild werden in `options.json` gespeichert und beim nächsten Start übernommen.
`highscore.json` und `options.json` liegen neben der `.exe` (bzw. im Projektordner, wenn aus dem Quellcode gestartet).

## Änderungen

Siehe [RELEASE_NOTES.md](RELEASE_NOTES.md).

## Ausblick

Ein Windows-Installer ist für später geplant.
