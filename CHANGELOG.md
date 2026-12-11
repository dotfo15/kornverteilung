# Änderungen

Jede Version bekommt einen Abschnitt `## <Version>`. Beim Release wird dieser Abschnitt als Beschreibung übernommen
und in der App beim Update angezeigt.

## 0.6.0b3

- GitHub-Token: „Token bei GitHub erstellen…“ schlägt 365 Tage Laufzeit vor; 366 lehnte GitHub ab.
- GitHub-Token: „Prüfen“ warnt, wenn der Token außer dem Kornverteilung-Repository weitere private Repositorys lesen kann (z. B. „All repositories“ statt „Only select repositories“), und nennt sie. Speichern fragt dann nach.
- Unter der Haube: laborkern 0.1.1.
- Enthält alle Änderungen aus 0.6.0b2.

## 0.6.0b2

- Update: Das Update aus der App brach ab, wenn ein KI-Client (z. B. Claude) den MCP-Server `Kornverteilung-MCP.exe` geladen hatte: Seine Dateien im Programmordner waren gesperrt. Das Setup beendet den MCP-Server jetzt vor der Installation (und vor der Deinstallation); der KI-Client verbindet sich danach neu (in Claude Code: `/mcp`).
- Das Setup schreibt ein Protokoll nach `%TEMP%\Setup Log <Datum> #nnn.txt`, auch beim stillen Update.
- Enthält alle Änderungen aus 0.6.0b1.

## 0.6.0b1

- Updates: Unter „Updates > GitHub-Token…“ lässt sich ein GitHub-Token eingeben, solange das Repository privat ist. „Token bei GitHub erstellen…“ öffnet GitHub mit vorausgefüllten Angaben (nur Leserecht, 1 Jahr gültig). Der Token wird verschlüsselt gespeichert, nur für den angemeldeten Benutzer lesbar.
- Updates: Nach Updates suchen, automatische Prüfung beim Start und der Token stehen jetzt gemeinsam im Menü „Updates“ in der Werkzeugleiste.
- Unter der Haube: Allgemeine Teile (Fenster, Dateien, Sperre, Rückgängig, Wiederherstellung, Export, PDF/A, Update, KI-Steuerkanal) liegen jetzt im gemeinsamen Paket [laborkern](https://github.com/dotfo15/laborkern), das auch weitere Auswerteprogramme nutzen werden. Bedienung, Projektdateien und Formblatt bleiben gleich.
- Enthält alle Änderungen aus 0.5.0b3.

## 0.5.0b3

- MCP: Fehlermeldungen an die KI folgen der Sprache der Oberfläche (bisher immer deutsch); Meldungen des MCP-Servers selbst (z. B. „kein eindeutiges Fenster“) sind englisch.
- KI-Statuszeile: Ein Klick auf „KI: …“ rechts unten klappt die Liste aller KI-Aktionen in diesem Fenster auf, neueste zuerst, mit Uhrzeit.
- Quelldokumente: Dieselbe Datei wird nur einmal eingebettet, auch wenn mehrere Kurven oder Bänder daraus stammen. Quellen, auf die nach Überschreiben oder Ersetzen nichts mehr verweist, verschwinden aus dem Projekt und aus dem exportierten PDF. „Quelle anhängen…“ ersetzt eine Quelle ohne Datei (z. B. Bild aus dem Chat) und übernimmt ihre Beschreibung.
- Körnungsbänder aus einem KI-Import haben wie Kurven den Abschnitt „KI-Import“ (Herkunft, Auffälligkeiten, „Geprüft“, Quelle öffnen/anhängen); ungeprüfte Bänder sind in der Legende des Formblatts rot mit „*“ markiert, in der Fußnote genannt und im Protokoll mit Herkunft aufgeführt. Ein gespeichertes Band übernehmen löscht die Herkunft.
- Prüfung: Bei Eingabe als Durchgang gibt es einen Hinweis, wenn am gröbsten Sieb weniger als 99 % durchgehen (fehlt ein gröberes Sieb?).
- MCP: `overwrite=true` ersetzt bei `import_sieve_curve` und `import_envelope` den Eintrag mit demselben Namen; `attach_source` gilt auch für Bänder (`envelope`) und gibt die neue Quelle zurück.
- Enthält alle Änderungen aus 0.5.0b2.

## 0.5.0b2

- MCP: Der installierte Server meldet sich als „Kornverteilung MCP“, der aus dem Quellcode als „Kornverteilung MCP Develop“, jeweils mit Programmversion. Beide lassen sich nebeneinander einrichten (README, „KI-Steuerung“).
- MCP: Ein Fenster wird über seine Kennung (pid) oder als einziges offenes Fenster direkt gewählt; ein gerade beschäftigtes Fenster fiel bisher manchmal aus der Auswahl.
- README: Pfad der MCP-exe bei Installation für alle Benutzer (`C:\Program Files\Kornverteilung`), gültige JSON-Beispiele.
- Enthält alle Änderungen aus 0.5.0b1.

## 0.5.0b1

- KI-Steuerung über MCP: Claude Desktop, Claude Code und GitHub Copilot (VS Code) bedienen das laufende Programm – Projekte lesen und bearbeiten, öffnen, speichern, exportieren, Einstellungen pflegen. Jede Änderung ist ein Rückgängig-Schritt und steht in der Statuszeile. Einrichtung siehe README („KI-Steuerung“); dafür liegt `Kornverteilung-MCP.exe` neben dem Programm.
- Import aus Scans und PDFs: Die KI liest Siebbögen, Datenblätter und Prüfberichte und legt Kurven, Sedimentationsablesungen oder Körnungsbänder an. Das Programm prüft die Werte (z. B. notierte Summe gegen die Einzelwerte) und meldet Auffälligkeiten.
- Importierte Kurven sind auf dem Formblatt rot markiert, bis im Reiter der Kurve „Geprüft“ geklickt wird. Das Protokoll nennt Herkunft, Prüfstatus und Auffälligkeiten.
- Der Scan wird im Projekt gespeichert und an exportierte PDFs angehängt („gelesen von … aus … am …“); „Quelle öffnen“ zeigt ihn. Solche Projektdateien lassen sich mit Version 0.4.x nicht öffnen.
- Vorabversionen: Releases wie `0.5.0b1` bietet die App nur bei „Nach Updates suchen…“ an, mit Warnhinweis und eigener Bestätigung; die Prüfung beim Start sieht sie nicht. Gibt es auch eine neuere stabile Version, wählt man im Update-Fenster zwischen beiden.

## 0.4.2

- Update mit Fortschrittsfenster: Nach „Jetzt aktualisieren“ zeigt ein Fenster den Download mit Balken, MB und Prozent und lässt sich abbrechen. Danach meldet es, dass sich die App für die Installation schließt und neu startet. Bisher stand der Fortschritt nur klein in der Statuszeile.

## 0.4.1

- Beim Start mit einer gesperrten Projektdatei galt das leere Fenster hinter dem Sperr-Dialog als geändert (`*` im Titel); nach „Abbrechen“ fragte das Schließen dann nach dem Speichern eines leeren Projekts.
- Menü „Zuletzt“ zeigte zwei Pfeile.

## 0.4.0

- Mischkurven über den ganzen Kornbereich: Endet eine Ausgangskurve unter 100 % Durchgang (z. B. Datenblatt bis 0,5 mm mit 98,8 %), endete die Mischung bisher dort. Jetzt gilt die Annahme 100 % beim nächstgröberen Sieb (einer anderen Ausgangskurve, sonst der Normreihe R 20); sie wird als Warnung angezeigt und ist je Mischung abschaltbar („Unvollständige Ausgangskurven oben mit 100 % schließen“). Die Anpassung an ein Körnungsband rechnet ebenso. Abgeschaltet nennt eine Warnung, welche Kurve die Mischung begrenzt.
- Übersetzungen über Schlüssel: Texte stehen als englische Slugs im Quelltext und in je einem Katalog für Deutsch und Englisch (`korn/sprachen/de.py`, `en.py`). Projektdateien bleiben unverändert.
- Geöffnete Projekte sind gesperrt: Ein zweites Programm (auch auf einem anderen Rechner) zeigt, wer die Datei offen hat, und bietet „Schreibgeschützt öffnen“, „Trotzdem bearbeiten“ oder „Abbrechen“. Die Sperrdatei verschwindet beim Beenden und auch nach einem Absturz von selbst.
- Ungespeicherte Änderungen: `*` im Fenstertitel; Schließen, Neu, Öffnen und Update fragen vorher nach dem Speichern.
- Rückgängig und Wiederholen (Strg+Z / Strg+Y) für alle Eingaben, auch für neue und gelöschte Kurven.
- Wiederherstellung nach einem Absturz: Ungespeicherte Änderungen werden jede Minute gesichert und beim nächsten Start angeboten.
- Menü „Zuletzt“ mit den zehn zuletzt geöffneten Projekten.
- Fehler beim Speichern (z. B. Netzlaufwerk nicht erreichbar) werden gemeldet, statt still zu scheitern.

## 0.3.0

- kf nach Mallet/Pacquant (1954): 0,0036 · d20^2,3, gültig für gemischtkörnige Böden mit d10 < 0,02 mm und d20 > 0,002 mm (nach LfULG Sachsen, UK32). Dieselbe Formel hieß bisher „USBR“ und galt fälschlich nur für Cu < 5; ältere Projekte mit „USBR“ werden übernommen.
- Wasserdichte jetzt exakt nach Tanaka et al. (2001); bisher eine vereinfachte Form, rund 0,003 % zu hoch (ohne praktische Auswirkung).
- Automatische Tests der Formeln mit Quellen; Übersicht in `docs/VERIFIKATION.md`.
- Mischkurven: neue Kurvenart „Mischung aus anderen Kurven“ mit Massenanteilen der gemessenen Kurven. Durchgang P_mix(d) = Σ a·P(d) / Σ a; Kennwerte, Bodengruppe, kf und Körnungsband-Prüfung wie bei gemessenen Kurven; Mischtabelle im Berechnungsprotokoll. Ausgangskurven dürfen ausgeblendet sein.
- Mischungsanteile für ein Körnungsband suchen: Knopf „Anteile an Körnungsband anpassen…“ bei Mischkurven. Sucht in ganzen Prozent die Aufteilung, die möglichst mittig im Band liegt, oder, wenn das Band nicht erreichbar ist, die mit der kleinsten Überschreitung.
- Englisch: Programm und Formblatt getrennt einstellbar. Sprache des Programms oben rechts; Sprache des Formblatts (mit Protokoll und PDF) in den Kopfdaten, wird im Projekt gespeichert. Im englischen Formblatt Dezimalpunkt.
- Oberfläche überarbeitet: Abschnitte je Reiter, Formelzeichen mit echter Tiefstellung (w_L, ρ_s, V_h …), Hinweise umbrechen statt abgeschnitten zu werden, gruppierte Werkzeugleiste, Mischkurven-Reiter mit ∑. Abschnitte lassen sich per Klick auf die Überschrift einklappen (bleibt gespeichert); Kurvenreiter neu gegliedert in Angaben, Bodenklassifikation, Siebung/Sedimentation oder Mischung, Auswertung und Darstellung.
- PDF und PNG tragen Dokumentangaben: Programm und Version, Titel mit Prüfungs-Nr., Bauvorhaben, Bearbeiter („Ausgeführt durch“), Norm, Stichwörter (Entnahmestelle, -tiefe, Kurven), Sprache und Erstellungszeit; im PDF als Dokumenteigenschaften, im PNG als Textfelder.
- Daten im Export (Standard, abschaltbar in den Kopfdaten unter „Export“): das PDF enthält das Projekt (`.korn`), die Ergebnisse als JSON (Messpunkte, Kennwerte, Bodengruppe, kf, Bandprüfung) und die Messpunkte als CSV als Dateianhänge; das PNG Projekt und Ergebnisse als Textfelder. Ein so exportiertes PDF oder PNG lässt sich wieder als Projekt öffnen.
- Optional PDF zur Langzeitarchivierung (Kopfdaten → Export → PDF-Archivformat): PDF/A-3b (ISO 19005-3, PDF 1.7) oder PDF/A-4f (ISO 19005-4:2020, PDF 2.0; ohne Anhänge PDF/A-4). XMP-Metadaten, sRGB-Ausgabeprofil, Anhänge mit AFRelationship (Projekt „Source“, Ergebnisse „Data“). Beide mit veraPDF geprüft (automatischer Test).

## 0.2.0

- Update-Prüfung über GitHub-Releases: Hinweis mit Änderungen, automatisches Update mit Prüfsumme, Release-Seite, Version überspringen
- Optionaler GitHub-Token für private Repositorys (Umgebungsvariable oder `.env`)
- Setup startet die App nach einem Update aus der App neu

## 0.1.0

Erste Version.

- Siebung (Trocken- und Nasssiebung, vier Eingabearten) und Sedimentation mit dem Aräometer
- Formblatt nach DIN EN ISO 17892-4 mit Berechnungsprotokoll als PDF oder PNG, Logo im Kopf
- Beliebig viele Kurven: linear, Spline oder Polynom, Hilfslinien für d10/d30/d60 und weitere Werte
- Bodengruppe nach DIN 18196 (mit w_L/w_P), Frostempfindlichkeitsklasse, kf nach Beyer, Hazen, Seelheim, USBR
- Körnungsbänder mit Prüfung der Kurven
- Projektdateien `.korn`, gespeicherte Siebsätze, Aräometer und Bänder
