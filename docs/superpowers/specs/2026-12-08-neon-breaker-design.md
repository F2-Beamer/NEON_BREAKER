# NEON BREAKER – Design-Spezifikation

**Stand:** 2026-12-08
**Quelle:** Ergebnis der Grill-Me-Sitzung (alle Entscheidungen getroffen)

## Ziel

Ein eigenständiges Brick-Breaker-Spiel für Windows 11 im Neon-Synthwave-Look. Spielprinzip: Schläger, Ball, Steine, fallende Power-ups, Boss am Ende. Alle Grafik, Sounds, Levels und Figuren entstehen im Code bzw. sind eigene Entwürfe. Keine fremden Bild-, Audio- oder Levelinhalte.

## Entscheidungen

| Bereich | Festlegung |
|---|---|
| Sprache / Libs | Python 3.11, pygame-ce, PyInstaller (nur zum Bauen) |
| Umgebung | `.venv` im Projektordner, System-Python bleibt unverändert |
| Name | NEON BREAKER |
| Umfang | 10 handgemachte Levels, 5 Power-ups, Boss am Ende, Highscore-Liste |
| Steuerung | Maus und Tastatur gleichzeitig (Maus folgt; Pfeiltasten bzw. A/D) |
| Ball starten | Linksklick oder Leertaste |
| Power-ups | Breit, Multiball, Laser, Langsam, Extraleben |
| Power-up-Dauer | 10 Sekunden (Breit, Laser, Langsam); Multiball und Extraleben sofort |
| Boss | Kernwächter: rotierender Blockring um einen Kern, drei Phasen |
| Boss-Phasen | 1: Ring dreht langsam. 2: Ring schneller, schießt Funken nach unten. 3: Kern sichtbar und angreifbar |
| Sound | Effekte und Synthwave-Schleife, im Code erzeugt, Ein-/Aus-Schalter und Lautstärke im Optionsmenü |
| Highscore | Lokal, Top 10, drei Buchstaben als Name, Datei `highscore.json` neben der `.exe` |
| Leben | 3 |
| Schwierigkeit | Ab Level 6 wird der Ball schneller |
| Anzeige | Fenster; Taste F schaltet Vollbild um; Spielfläche logisch 960 × 720 skaliert |
| Menüs | Hauptmenü (Spielen, Highscore, Optionen, Beenden), Pause mit Esc, Game Over mit Namenseingabe |
| Tastenbelegung | fest |
| Auslieferung | Eine einzelne `.exe`; Installer ist später geplant (nicht Teil dieses Plans) |
| Grafik | komplett im Code gezeichnet (Glow, Partikel, Raster-Hintergrund) |

## Außerhalb des Umfangs

- Gamepad-Unterstützung (später möglich)
- Online-Highscore
- Installer
- Level-Editor
