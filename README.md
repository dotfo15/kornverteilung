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
| `gui/` | Tkinter-Oberfläche, ein Modul je Reiter; Steuerkanal für die KI (`steuerung.py`, `befehle.py`) |
| `korn_mcp/` | MCP-Server für KI-Clients (siehe „KI-Steuerung“) |
| `tests/` | pytest-Tests der Formeln mit Quellen (Übersicht in `docs/VERIFIKATION.md`) |
| `installer/` | PyInstaller-Spec, Inno-Setup-Skript, `build.py` |
| `assets/` | Programmsymbol (`make_icon.py` erzeugt es neu) |

Einstellungen (Standardlogo, gespeicherte Siebsätze, Aräometer, Bänder, Sprache) liegen in `%APPDATA%\Kornverteilung\einstellungen.json`.

## Sprachen

Deutsch und Englisch. Die **Sprache des Programms** wählt man oben rechts (gilt für alle Projekte, das Fenster wird mit dem offenen Projekt neu aufgebaut). Die **Sprache des Formblatts** (auch Protokoll und PDF) steht in den Kopfdaten und wird mit dem Projekt gespeichert; ältere Projekte sind deutsch.

Texte stehen nicht im Quelltext, sondern über englische Schlüssel (Slugs, z. B. `mixture.mixture_assumed_100_pct_passing_at`, `ui.curve.…`, `common.…`) in einem Katalog je Sprache: `korn/sprachen/de.py` und `korn/sprachen/en.py` (`korn/i18n.py`: `tr`, `N_`, `use`; in der Oberfläche `T`). Fehlt ein Slug in einer Sprache, erscheint der deutsche Text. `tests/test_sprachen.py` prüft, dass jeder verwendete Slug in allen Katalogen steht, mit denselben Platzhaltern, und dass keine ungenutzten Einträge bleiben. Werte, die im Projekt gespeichert werden (z. B. Legendenposition `rechts unten`), bleiben unverändert; nur ihre Anzeige läuft über Slugs. Eine weitere Sprache: `korn/sprachen/<code>.py` mit allen Slugs anlegen, in `SPRACHEN` und `katalog()` eintragen.

## Daten im Export

Standardmäßig bettet der Export die Daten ein (Kopfdaten → Export, je Projekt abschaltbar):

| Datei | im PDF (Anhang, AFRelationship) | im PNG (Textfeld) |
|---|---|---|
| Projekt (`<Name>.korn`) | Source | `Kornverteilung-Projekt` |
| `kornverteilung-ergebnisse.json` (Format `kornverteilung-results`, Version 1, englische Schlüssel) | Data | `Kornverteilung-Ergebnisse` |
| `kornverteilung-messpunkte.csv` (Semikolon, Dezimalpunkt, UTF-8) | Data | – |

Ein so exportiertes PDF oder PNG öffnet die App wieder als Projekt (`korn.projekt_aus_export`). Unter „PDF-Archivformat“ (`meta.pdfa`: `""`, `"3b"`, `"4f"`; ältere Projekte mit `true` gelten als 3b) entsteht:

- **PDF/A-3b** nach ISO 19005-3 (PDF 1.7): XMP mit `pdfaid` part 3 / conformance B, Info-Verzeichnis gleichlautend, sRGB-OutputIntent, Datei-ID.
- **PDF/A-4f** nach ISO 19005-4:2020 (PDF 2.0, Kopfzeile `%PDF-2.0`): XMP mit part 4, rev 2020, conformance F (beliebige eingebettete Dateien); kein Info-Verzeichnis, alle Angaben nur im XMP. Ohne Anhänge (Einbetten abgeschaltet) wird daraus PDF/A-4, weil 4f mindestens eine eingebettete Datei verlangt.

Aufbau in `korn/einbetten.py`, Inhalt in `korn/daten.py`. `tests/test_pdfa_verapdf.py` prüft beide mit [veraPDF](https://verapdf.org) (Profile PDF/A-3B, PDF/A-4F, PDF/A-4); der Test wird übersprungen, wenn veraPDF fehlt (gesucht über `VERAPDF`, `PATH` oder `%LOCALAPPDATA%\Programs\veraPDF`, braucht Java). In der CI läuft er unter Linux immer.

## Gleichzeitiges Bearbeiten

Ein geöffnetes Projekt ist gesperrt: Neben `projekt.korn` liegt solange die versteckte Sperrdatei `.~lock.projekt.korn#` mit Benutzer, Rechner und Zeitpunkt (`korn/sperre.py`). Öffnet ein zweites Programm – auch auf einem anderen Rechner über ein Netzlaufwerk – dieselbe Datei, nennt es den Inhaber und bietet „Schreibgeschützt öffnen“ (Speichern nur unter neuem Namen), „Trotzdem bearbeiten“ (ohne Sperre; beim Speichern wird erneut gefragt) oder „Abbrechen“. Der Fenstertitel zeigt `[schreibgeschützt]` bzw. `[nicht gesperrt]`.

Die Sperre hält das Betriebssystem, nicht das Programm: Unter Windows wird die Sperrdatei mit `FILE_FLAG_DELETE_ON_CLOSE` offen gehalten und verschwindet beim Beenden **und bei einem Absturz** von selbst (auf einem Netzlaufwerk, sobald die Verbindung des Rechners endet). Andere Systeme nutzen `flock`. Eine liegengebliebene Sperrdatei, die niemand geöffnet hält, wird ersetzt. Beim Sprachwechsel bleibt die Sperre bestehen.

## Änderungen nicht verlieren

- **Ungespeicherte Änderungen**: Der Fenstertitel zeigt dann `*` vor dem Dateinamen. Schließen, „Neu“, „Öffnen“, ein zuletzt geöffnetes Projekt und das Update fragen vorher, ob gespeichert werden soll. Wer zum gespeicherten Stand zurückkehrt (auch per Rückgängig), hat keine Änderungen mehr.
- **Rückgängig/Wiederholen** (Strg+Z, Strg+Y bzw. Strg+Umschalt+Z, Knöpfe in der Werkzeugleiste): Das Fenster merkt sich nach jeder Änderungspause von 0,4 s den ganzen Projektstand (`gui/verlauf.py`, bis 100 Schritte). Zügiges Tippen ist ein Schritt; auch neue, kopierte und gelöschte Kurven lassen sich zurücknehmen. Der Verlauf beginnt beim Öffnen neu und bleibt beim Sprachwechsel erhalten.
- **Wiederherstellung nach Absturz** (`gui/wiederherstellung.py`): Bei ungespeicherten Änderungen schreibt das Fenster jede Minute eine Kopie nach `%APPDATA%\Kornverteilung\Wiederherstellung\`. Sie ist wie ein geöffnetes Projekt gesperrt; die Sperre verschwindet beim Absturz. Speichern und normales Beenden löschen die Kopie. Findet der nächste Start Kopien ohne laufendes Fenster, bietet er sie zum Wiederherstellen an (oder Verwerfen, oder „Später“). Ein wiederhergestelltes Projekt gilt als ungespeichert, bis es gespeichert wird.
- **Zuletzt geöffnet** (Menü „Zuletzt“ neben „Öffnen“): die letzten zehn geöffneten oder gespeicherten Projekte, in der Einstellungsdatei unter `zuletzt`. Nicht mehr vorhandene Dateien fallen beim Anklicken aus der Liste.

## KI-Steuerung (MCP)

Eine KI (Claude Desktop, Claude Code oder GitHub Copilot in VS Code) kann das laufende Programm über das Model Context Protocol bedienen: Projekte lesen und bearbeiten, öffnen, speichern, exportieren, Einstellungen pflegen und Werte aus Laborblättern, Datenblättern oder Prüfberichten importieren. Die KI liest Scans und PDFs selbst; das Programm hat keine Texterkennung.

- **Live am Fenster**: Jede Änderung erscheint sofort, ist ein Rückgängig-Schritt (Strg+Z) und steht rechts in der Statuszeile („KI: Kurve „BB X01-1“ importiert (14:10)“). Gespeichert wird nur, wenn die KI ausdrücklich speichert oder man selbst speichert. Läuft kein Fenster, startet der Server eins; bei mehreren Fenstern nimmt die KI das genannte Projekt oder fragt.
- **Import mit Prüfung** (`korn/pruefung.py`): notierte Summen und Verluste gegen die Werte, Lücken, negative oder unlesbare Werte, doppelte Siebe, Temperaturen und Ablesungen der Sedimentation, Körnungsbänder mit min > max. Auffälligkeiten gehen an die KI zurück und stehen im Reiter der Kurve.
- **Ungeprüft bis zur Bestätigung**: Importierte Kurven sind auf dem Formblatt rot mit `*` und Fußnote markiert, bis jemand im Reiter der Kurve (Abschnitt „KI-Import“) auf „Geprüft“ klickt. Die KI kann das nicht.
- **Herkunft** (`korn/quellen.py`): Der Scan wird in die `.korn`-Datei eingebettet und an exportierte PDFs angehängt, mit „gelesen von <Modell> (<Programm>) aus <Datei> am <Datum>“. Ohne Datei (Bild im Chat) steht „Quelle nicht eingebettet“; die Datei lässt sich später mit „Quelle anhängen…“ ergänzen. Dateien mit eingebetteten Quellen haben Format 2; Version 0.4.x öffnet sie nicht und bittet um ein Update. Dateien ohne bleiben Format 1.
- **Gleiche Kurve schon da**: Gibt es eine Kurve mit dem Namen, meldet der Import einen Konflikt und die KI fragt, ob sie überschrieben wird.

Aufbau: Jedes Fenster lauscht auf einer lokalen benannten Pipe `\.\pipe\kornverteilung-<Benutzer>-<pid>` (`gui/steuerung.py`, Befehle in `gui/befehle.py`, JSON statt pickle). Der MCP-Server `korn_mcp/` (offizielles `mcp`-SDK, stdio) findet die Fenster darüber. Installiert liegt er als `Kornverteilung-MCP.exe` neben `Kornverteilung.exe`.

### Einrichten

Pfad nach der Installation: im Programmordner neben `Kornverteilung.exe`, also `C:\Program Files\Kornverteilung\Kornverteilung-MCP.exe` (Installation für alle Benutzer) oder `%LOCALAPPDATA%\Programs\Kornverteilung\Kornverteilung-MCP.exe` (nur für den eigenen Benutzer). Wo das Programm liegt, zeigt die Verknüpfung im Startmenü (Dateispeicherort öffnen). In der Entwicklung statt der exe: `uv --directory <Projektordner> run python -m korn_mcp`.

**Claude Desktop** – Einstellungen → Entwickler → Konfiguration bearbeiten (`%APPDATA%\Claude\claude_desktop_config.json`), danach Claude Desktop neu starten:

```json
{
  "mcpServers": {
    "kornverteilung": {
      "command": "C:\\Program Files\\Kornverteilung\\Kornverteilung-MCP.exe"
    }
  }
}
```

**Claude Code** – einmal für alle Projekte:

```powershell
claude mcp add --scope user kornverteilung -- "C:\Program Files\Kornverteilung\Kornverteilung-MCP.exe"
```

**VS Code (GitHub Copilot, Agent-Modus)** – Befehl „MCP: Open User Configuration“ und eintragen:

```json
{
  "servers": {
    "kornverteilung": {
      "type": "stdio",
      "command": "C:\\Program Files\\Kornverteilung\\Kornverteilung-MCP.exe"
    }
  }
}
```

**Entwicklung neben der installierten Version:** Beide Server lassen sich gleichzeitig registrieren. Die installierte exe meldet sich als `kornverteilung` mit dem Titel „Kornverteilung MCP“, der Quellcode als `kornverteilung-develop` mit „Kornverteilung MCP Develop“ (und startet bei Bedarf das Programm aus dem Quellcode). In Claude Code etwa:

```powershell
claude mcp add --scope user kornverteilung -- "C:\Program Files\Kornverteilung\Kornverteilung-MCP.exe"
claude mcp add --scope user kornverteilung-develop -- uv run --directory "<Projektordner>" python -m korn_mcp
```

Beide bedienen dieselben offenen Fenster.

Danach etwa: „Lies den Siebbogen C:\Scans\BB-X01.pdf und lege die Kurve in Kornverteilung an.“ Der Prompt `import_document` und die Ressourcen `kornverteilung://reading-guide` (Lesehilfe für das Institutsformblatt, Datenblätter, Prüfberichte) und `kornverteilung://data-model` helfen der KI dabei.

## Tests

```
uv run pytest
```

Die Tests prüfen die Formeln gegen zitierte Werte (Tanaka, IAPWS, DIN 18196, LfULG UK32) und Handrechnungen.
Sie laufen bei jedem Push unter Windows und Linux (`.github/workflows/tests.yml`); ein Release wird nur gebaut,
wenn sie bestehen. Welche Formel wie geprüft ist und was noch offen ist, steht in `docs/VERIFIKATION.md`.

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

## Release veröffentlichen

Repository: <https://github.com/dotfo15/kornverteilung> (privat). Releases baut GitHub selbst (`.github/workflows/release.yml`):

1. Version in `korn/version.py` und `pyproject.toml` erhöhen, z. B. auf `0.2.0`.
2. In `CHANGELOG.md` einen Abschnitt `## 0.2.0` mit den Änderungen anlegen (wird Release-Beschreibung und Update-Hinweis in der App).
3. Beispiel-Formblatt neu erzeugen: `uv run installer/beispiele.py` (schreibt `beispiel.pdf` und `beispiel.png` aus `beispiel.korn`). Vergessen fällt auf: `tests/test_beispiele.py` schlägt fehl, wenn die Beispiele von einer anderen Version stammen oder nicht zu `beispiel.korn` passen, und ohne grüne Tests baut der Release-Workflow nicht.
4. Committen und den Tag pushen:
   ```powershell
   git commit -am "Version 0.2.0"
   git tag -m "Kornverteilung 0.2.0" v0.2.0
   git push origin main v0.2.0
   ```
5. GitHub baut das Setup und legt das Release `v0.2.0` mit `Kornverteilung-Setup-0.2.0.exe` und der Prüfsumme `….exe.sha256` an (Fortschritt unter *Actions*).

Der Tag muss genau `v` + Version sein, sonst bricht der Bau ab.

### Vorabversion (zum Testen)

Gleicher Ablauf mit einer Version nach PEP 440 mit `a`, `b` oder `rc`, z. B. `0.5.0b1` (in `korn/version.py`, `pyproject.toml` und als Abschnitt `## 0.5.0b1` im CHANGELOG), Tag `v0.5.0b1`. Der Workflow markiert das Release auf GitHub als *Pre-release*. Die App bietet es nur bei **Nach Updates suchen…** an (neben einer neueren stabilen Version zur Auswahl), nie beim Start, und fragt vor der Installation noch einmal nach. Die Windows-Dateiversion der exe und des Setups ist der Zahlenteil (`0.5.0`).

Reihenfolge: `0.5.0a1` < `0.5.0b1` < `0.5.0rc1` < `0.5.0`. Wer eine Vorabversion installiert hat, bekommt die fertige `0.5.0` wieder automatisch angeboten.

Versionen bis 0.4.2 kennen keine Vorabversionen und sehen sie auch bei der Suche von Hand nicht; dort wird die erste Vorabversion (0.5.0b1) einmal von Hand von der Release-Seite installiert.

## Updates in der App

Die App fragt beim Start (höchstens einmal am Tag) und über **Nach Updates suchen…** das neueste Release ab (`gui/update.py`). Ist es neuer, zeigt sie die Änderungen und bietet an:

- **Jetzt aktualisieren:** lädt das Setup, prüft die SHA-256-Prüfsumme, installiert still über die vorhandene Version und startet die App neu (nur in der installierten App). Ein Fortschrittsfenster zeigt den Download (Balken, MB und Prozent) und lässt sich bis zum Ende des Downloads abbrechen; danach meldet es, dass sich die App für die Installation schließt. Währenddessen ist das Hauptfenster gesperrt, damit keine Eingaben verloren gehen.
- **Release-Seite öffnen**, **Später**, **Diese Version überspringen**.

Vorabversionen (Releases mit *Pre-release*-Markierung oder `a`/`b`/`rc` in der Version) sieht die Prüfung beim Start nicht; sie nutzt `releases/latest`, das GitHub nur mit stabilen Releases füllt. **Nach Updates suchen…** liest die Release-Liste und bietet das neueste stabile Release und die neueste Vorabversion an, soweit sie neuer als die installierte Version sind (die Vorabversion nur, wenn sie auch neuer als das stabile Release ist). Gibt es beides, wählt man im Update-Fenster zwischen „Version … (stabil)“ (vorgewählt) und „Vorabversion … (zum Testen)“; Änderungen und Knöpfe folgen der Wahl. Eine Vorabversion zeigt einen Warnhinweis und verlangt vor der Installation eine zusätzliche Bestätigung; „Diese Version überspringen“ gibt es für sie nicht.

„Beim Start automatisch nach Updates suchen“ lässt sich im Update-Fenster abschalten. Ohne Netz passiert nichts.

Solange das Repository privat ist, sieht die App Releases nur mit einem GitHub-Token (fein granularer Token, nur dieses Repository, Leserecht *Contents*):

- Umgebungsvariable `KORNVERTEILUNG_GITHUB_TOKEN`, oder
- eine Zeile `KORNVERTEILUNG_GITHUB_TOKEN=…` in `%APPDATA%\Kornverteilung\.env` (beim Start aus dem Quellcode auch `.env` im Projektordner; die ist in `.gitignore`).

Der Token geht nur an `https://api.github.com` und wird nicht gespeichert. Ohne Token funktioniert die Prüfung, sobald das Repository öffentlich ist; Code-Änderungen sind dafür nicht nötig.
