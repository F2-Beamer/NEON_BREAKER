# Release Notes – NEON BREAKER

## Version 0.2.0 – 9. Dezember 2026

### Neu

- **Optionen werden gespeichert:** Sound an/aus, Musiklautstärke und Vollbild bleiben über einen
  Neustart hinaus erhalten. Sie stehen in `options.json` neben der `.exe` (beim Start aus dem
  Quellcode im Projektordner).
  - Gespeichert wird beim Verlassen des Optionen-Bildschirms, beim Umschalten des Vollbilds mit **F**
    und beim Schließen des Fensters, während die Optionen offen sind.
  - Ist die Datei beschädigt oder enthält ungültige Werte, startet das Spiel mit den Standardwerten
    (Sound an, Lautstärke 5 von 10, Fenstermodus).
- **Neuer Menüpunkt „ANLEITUNG“** im Hauptmenü mit vier Seiten:
  1. **Das Spiel:** Ziel, Leben, Level, Boss und Punkte
  2. **Die Steine:** Normal, Hart, Gold, Explosiv und Ring, mit Treffern und Punkten
  3. **Bonussteine:** Breit (W), Multiball (M), Langsam (S), Leben (L) und Laser (X) mit ihrer Wirkung
  4. **Steuerung:** alle Tasten und Mausfunktionen

  Blättern mit den Pfeiltasten links/rechts, Enter, Leertaste oder Links-/Rechtsklick; **Esc** führt
  zurück ins Menü.

- **Windows-Installer** `NEON_BREAKER_Setup_0.2.0.exe`:
  - Installation für den aktuellen Benutzer, ohne Administratorrechte
  - Startmenü-Eintrag, auf Wunsch Desktop-Verknüpfung, Start direkt nach der Installation
  - Deinstallation über „Apps“ in den Windows-Einstellungen; Highscores und Optionen werden nur
    nach Rückfrage gelöscht
- **Eigenes Programmsymbol** im Neon-Stil für Spiel und Installer.

### Sonstiges

- README um die Anleitung, die Optionen-Datei und den Installer ergänzt.
- 19 neue automatische Tests (insgesamt 192).

## Version 0.1.0 – 8. Dezember 2026

Erste Version.

- Neon-Brick-Breaker mit 10 Leveln und dem Boss „Kernwächter“ in Level 10.
- Fünf Steinarten und fünf Bonussteine (Breit, Multiball, Langsam, Leben, Laser).
- Steuerung mit Maus oder Tastatur, Pause, Vollbild mit **F**.
- Selbst erzeugte Musik und Soundeffekte (keine Audiodateien).
- Lokale Top-10-Highscore-Liste.
- Auslieferung als einzelne Windows-Datei `NEON_BREAKER.exe`.
