# Kornverteilung

Sieb- und Sedimentationsanalyse nach DIN EN ISO 17892-4: aus Rohdaten (Siebrückstände, Aräometer-Ablesungen) die Körnungslinie berechnen und das Formblatt mit Berechnungsprotokoll als PDF/PNG ausgeben. Mit Live-Vorschau, beliebig vielen Kurven, Körnungsbändern, Bodengruppe (DIN 18196), Frostklasse (ZTV E-StB 17) und kf-Werten.

## Starten (Entwicklung)

```powershell
uv sync
uv run app.py                      # GUI, optional mit Projektdatei: uv run app.py beispiel.korn
uv run python -m korn beispiel.korn # ohne GUI: PDF + Protokoll in der Konsole
```

Projektdateien haben die Endung **`.korn`** (lesbares JSON). Ältere `.json`-Projekte lassen sich weiter öffnen.

## Aufbau

| Ordner | Inhalt |
|---|---|
| `korn/` | Berechnung und Zeichnen (ohne GUI); Übersicht in `korn/__init__.py` |
| `korn/blatt/` | Formblatt: Layout, Kopf, Diagramm, Tabelle |
| `gui/` | Tkinter-Oberfläche, ein Modul je Reiter |
| `installer/` | PyInstaller-Spec, Inno-Setup-Skript, `build.py` |
| `assets/` | Programmsymbol (`make_icon.py` erzeugt es neu) |

Einstellungen (Standardlogo, gespeicherte Siebsätze, Aräometer, Bänder) liegen in `%APPDATA%\Kornverteilung\einstellungen.json`.

## Version und Updates

Die Version steht in **`korn/version.py`** und muss in `pyproject.toml` gleich sein (`build.py` bricht sonst ab). Sie steht

- in der Titelleiste des Programms,
- in den Dateieigenschaften von `Kornverteilung.exe` und des Setups,
- in jeder gespeicherten Projektdatei (`"programmversion"`), dazu `"format"`: die Version des Dateiaufbaus (`korn/projekt.py`, `PROJEKT_FORMAT`). Öffnet ein älteres Programm eine Datei mit neuerem Format, meldet es, dass ein Update nötig ist.
- im PDF (Ersteller).

Für ein Update: Version in beiden Dateien erhöhen, Setup bauen, verteilen. Das Setup hat eine feste `AppId` und installiert deshalb über die vorhandene Version (ein Eintrag unter „Apps“, Einstellungen bleiben erhalten). Ändert sich der Aufbau der Projektdatei, `PROJEKT_FORMAT` erhöhen und in `load_project` ältere Formate umwandeln.

## Setup bauen

Voraussetzung: Inno Setup 6 (`winget install --id JRSoftware.InnoSetup --exact --scope user`).

```powershell
uv run installer/build.py
```

Ergebnis: `dist/Kornverteilung-Setup-<Version>.exe` (Python und alle Bibliotheken enthalten, kein Python beim Anwender nötig). Das Setup

- installiert ohne Administratorrechte für den eigenen Benutzer (mit Rechten wahlweise für alle),
- legt einen Startmenü-Eintrag und optional ein Desktop-Symbol an,
- verknüpft `.korn`-Dateien mit dem Programm (abwählbar),
- entfernt beim Deinstallieren Programm, Verknüpfung und Startmenü-Eintrag.

`build/` und `dist/` sind Bauordner und nicht im Git.
