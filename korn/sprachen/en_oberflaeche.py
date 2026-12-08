"""Englisch: Programmfenster und Dialoge (gui/)."""
TEXTE: dict[str, str] = {
    # Hauptfenster
    "Korngrößenverteilung": "Particle size distribution",
    "Kornverteilung": "Grain size distribution",
    "Neu": "New",
    "Öffnen": "Open",
    "Öffnen…": "Open…",
    "Speichern": "Save",
    "Speichern unter…": "Save as…",
    "PDF exportieren…": "Export PDF…",
    "PNG exportieren…": "Export PNG…",
    "+ Kurve": "+ Curve",
    "Kurve kopieren": "Copy curve",
    "Kurve löschen": "Delete curve",
    "Ansicht": "View",
    "Formblatt": "Test sheet",
    "Berechnungsprotokoll": "Calculation report",
    "Sprache": "Language",
    "Nach Updates suchen…": "Check for updates…",
    "Kopfdaten": "Header",
    "Aräometer": "Hydrometer",
    "Probe {n}": "Sample {n}",
    "diese Kurve": "this curve",
    "(ohne Namen)": "(no name)",
    "Bitte zuerst den Reiter der Kurve auswählen, die gelöscht werden soll.":
        "Please select the tab of the curve to delete first.",
    "Die letzte Kurve kann nicht gelöscht werden.": "The last curve cannot be deleted.",
    "„{name}“ mit allen Eingaben löschen?": "Delete “{name}” with all its data?",
    "Sie ist Ausgangskurve von {kurven}; ihr Anteil dort entfällt.":
        "It is a component of {kurven}; its share there will be dropped.",
    "Datei konnte nicht gelesen werden:\n{fehler}": "The file could not be read:\n{fehler}",
    "PDF gespeichert: {datei}": "PDF saved: {datei}",
    "PNG gespeichert: {datei}": "PNG saved: {datei}",
    "Fehler: {fehler}": "Error: {fehler}",

    # Allgemeine Bausteine
    "+ Zeile": "+ Row",
    "Aus Excel einfügen": "Paste from Excel",
    "Leeren": "Clear",
    "Laden": "Load",
    "Löschen": "Delete",
    "Name:": "Name:",
    "„{name}“ überschreiben?": "Overwrite “{name}”?",
    "„{name}“ aus der Liste löschen?": "Remove “{name}” from the list?",
    "Konnte nicht gespeichert werden:\n{fehler}": "Could not be saved:\n{fehler}",
    "Gespeichert": "Saved",
    "auto": "auto",

    # Kopfdaten
    "Logo im Kopf": "Logo in the header",
    "kein Logo": "no logo",
    "Logo": "Logo",
    "Logo wählen": "Choose logo",
    "Logo wählen…": "Choose logo…",
    "Entfernen": "Remove",
    "max. Breite": "max. width",
    "Seite": "Side",
    "senkrecht": "vertical",
    "links": "left",
    "rechts": "right",
    "oben": "top",
    "mitte": "middle",
    "unten": "bottom",
    "Als Standard für neue Projekte": "Use as default for new projects",
    "PNG, JPG, GIF, BMP, TIFF, WebP, SVG, PDF, EPS – wird in die Projektdatei eingebettet.":
        "PNG, JPG, GIF, BMP, TIFF, WebP, SVG, PDF, EPS – embedded in the project file.",
    "{datei} (nicht lesbar)": "{datei} (unreadable)",
    "Bilder und Grafiken": "Images and graphics",
    "Alle Dateien": "All files",
    "Datei konnte nicht als Logo gelesen werden:\n{fehler}": "The file could not be read as a logo:\n{fehler}",
    "„{datei}“ wird ab jetzt in neue Projekte übernommen.": "“{datei}” will now be used in new projects.",
    "Neue Projekte starten ab jetzt ohne Logo.": "New projects will now start without a logo.",
    "Einstellungen konnten nicht gespeichert werden:\n{fehler}": "Settings could not be saved:\n{fehler}",
    "Angaben im Formblatt": "Details on the test sheet",
    "Auswertung und Darstellung": "Evaluation and presentation",
    "Visuelle Beschreibung": "Visual description",
    "Titel (leer = automatisch)": "Title (empty = automatic)",
    "Bemerkungen (Kasten rechts unten)": "Remarks (box at bottom right)",
    "Sprache des Formblatts": "Test sheet language",
    "auch Protokoll und PDF; unabhängig von der Sprache des Programms":
        "also report and PDF; independent of the program language",
    "kf-Verfahren": "kf method",
    "im Formblatt; das Protokoll zeigt alle": "on the test sheet; the report shows all",
    "Korngrößenachse bis": "Grain size axis up to",
    "630: Steine bis 200 mm, Blöcke darüber": "630: cobbles up to 200 mm, boulders above",
    "Export": "Export",
    "Daten in PDF und PNG einbetten": "Embed data in PDF and PNG",
    "Projekt, Messpunkte (CSV) und Ergebnisse (JSON); das Projekt lässt sich aus dem Export wieder öffnen":
        "Project, measured points (CSV) and results (JSON); the project can be reopened from the export",
    "PDF-Archivformat": "PDF archival format",
    "kein PDF/A": "no PDF/A",
    "PDF/A-3b: ISO 19005-3, PDF 1.7, verbreitet. PDF/A-4f: ISO 19005-4, PDF 2.0, neuer; "
    "manche Archivsysteme kennen es noch nicht. Beide mit eingebetteten Schriften und Farbprofil, "
    "Anhänge als Quelle/Daten gekennzeichnet.":
        "PDF/A-3b: ISO 19005-3, PDF 1.7, widely supported. PDF/A-4f: ISO 19005-4, PDF 2.0, newer; "
        "some archive systems do not accept it yet. Both with embedded fonts and colour profile, "
        "attachments marked as source/data.",
    "Projekt aus „{datei}“ übernommen. Zum Speichern „Speichern unter…“ wählen.":
        "Project taken from “{datei}”. Use “Save as…” to save it.",

    # Aräometer
    "Gilt für alle Kurven. Ablesungen als R = (ρ − 1)·1000 oder direkt als Dichte (Häkchen setzen).":
        "Applies to all curves. Readings as R = (ρ − 1)·1000, or directly as density (tick the box).",
    "Ablesungen sind Dichten (z. B. 1,0215)": "Readings are densities (e.g. 1.0215)",
    "Kalibrierung und Abmessungen": "Calibration and dimensions",

    # Körnungsbänder
    "Grenzlinien aus Vorschrift oder Vertrag (z. B. Sieblinienbereich). Untere und obere Grenze je Korngröße; "
    "dazwischen wird im logarithmischen Maßstab linear verbunden.":
        "Limit lines from a specification or contract (e.g. a grading envelope). Lower and upper limit per grain "
        "size; in between they are joined linearly on the logarithmic scale.",
    "+ Band": "+ Envelope",
    "Band": "Envelope",
    "Legende": "Legend",
    "Name (Legende)": "Name (legend)",
    "anzeigen": "show",
    "Fläche füllen": "fill area",
    "Kurven dagegen prüfen": "check curves against it",
    "Farbe…": "Colour…",
    "Band entfernen": "Remove envelope",
    "„{name}“ mit allen Stützstellen entfernen?": "Remove “{name}” with all its points?",
    "Stützstellen (leer: unten = 0 %, oben = 100 %)": "Points (empty: lower = 0 %, upper = 100 %)",
    "unten [%]": "lower [%]",
    "oben [%]": "upper [%]",
    "Bandfarbe": "Envelope colour",

    # Kurve
    "Angaben": "Details",
    "Bodenklassifikation": "Soil classification",
    "z. B. 15; 85 – Korngröße wird abgelesen": "e.g. 15; 85 – grain size is read off",
    "Art": "Type",
    "Messung (Siebung / Sedimentation)": "Measurement (sieving / sedimentation)",
    "Mischung aus anderen Kurven": "Mixture of other curves",
    "Name / Kurve Nr.": "Name / curve no.",
    "Konsistenzgrenzen": "Consistency limits",
    "für die Bodengruppe bei Feinkorn > 5 %": "for the soil group with fines > 5 %",
    "Feinkorn ohne w_L/w_P": "Fines without w_L/w_P",
    "U = Schluff, T = Ton (Konsistenzgrenzen haben Vorrang)": "U = silt, T = clay (consistency limits take precedence)",
    "Bodengruppe (überschreiben)": "Soil group (override)",
    "Arbeitsweise (überschreiben)": "Method (override)",
    "leer = automatisch": "empty = automatic",
    "Weitere Durchgangswerte": "Further passing values",
    "z. B. 15; 85": "e.g. 15; 85",
    "Massenanteil jeder Ausgangskurve an der Mischung. Leer = nicht beteiligt. Ausgangskurven dürfen ausgeblendet "
    "sein; Mischungen sind selbst keine Ausgangskurven.":
        "Mass share of each component curve in the mixture. Empty = not included. Component curves may be hidden; "
        "mixtures cannot be components themselves.",
    "Anteile an Körnungsband anpassen…": "Fit shares to a grading envelope…",
    "Unvollständige Ausgangskurven oben mit 100 % schließen": "Close incomplete source curves at 100 %",
    "Annahme: Eine Ausgangskurve, deren gröbster Punkt unter 100 % liegt, erreicht 100 % beim "
    "nächstgröberen Sieb (einer anderen Ausgangskurve, sonst der Normreihe R 20). Wird als Warnung "
    "angezeigt. Ausgeschaltet endet die Mischung beim gröbsten Punkt dieser Kurve.":
        "Assumption: a source curve whose coarsest point is below 100 % reaches 100 % at the next coarser "
        "sieve (of another source curve, otherwise of the R 20 standard series). Shown as a warning. "
        "When off, the mixture ends at that curve's coarsest point.",
    "Keine gemessene Kurve vorhanden. Zuerst mit „+ Kurve“ anlegen.":
        "No measured curve yet. Add one with “+ Curve” first.",
    "Summe: {summe} %": "Total: {summe} %",
    "(wird auf 100 % bezogen)": "(scaled to 100 %)",
    "Nasssiebung (Feinanteil ausgewaschen)": "Wet sieving (fines washed out)",
    "Trockenmasse gesamt": "Total dry mass",
    "bei Nasssiebung Pflicht": "required for wet sieving",
    "Schale / Siebboden": "Pan",
    "Eingabe": "Input",
    "bei % ohne Massen, Schale und Nasssiebung": "with % no masses, pan or wet sieving",
    "Siebsatz": "Sieve set",
    "Siebrückstände": "Sieve residues",
    "Sieb d [mm]": "Sieve d [mm]",
    "Sedimentation durchgeführt": "Sedimentation performed",
    "Suspensionsvolumen": "Suspension volume",
    "Bezugskorngröße": "Reference grain size",
    "Probe = Anteil < d; leer = Gesamtprobe": "sample = fraction < d; empty = whole sample",
    "Trockenmasse m_d": "Dry mass m_d",
    "Korndichte ρ_s": "Particle density ρ_s",
    "Nullablesung R_0": "Zero reading R_0",
    "Ablesung R'": "Reading R'",
    "mit Dispergiermittel": "with dispersant",
    "Ablesungen": "Readings",
    "Darstellung": "Presentation",
    "Kurve anzeigen": "Show curve",
    "Kurvenform": "Curve shape",
    "Grad": "Degree",
    "(nur Polynom)": "(polynomial only)",
    "Farbe": "Colour",
    "Linie": "Line",
    "Marker": "Marker",
    "Hilfslinien": "Guide lines",
    "weitere": "further",
    "waagerecht": "horizontal",
    "Kurvenfarbe": "Curve colour",

    # Anteile an ein Körnungsband anpassen
    "Anteile an Körnungsband anpassen": "Fit shares to a grading envelope",
    "Körnungsband": "Grading envelope",
    "Ausgangskurven": "Component curves",
    "Anteil": "Share",
    "Übernehmen": "Apply",
    "Schließen": "Close",
    "Kein Körnungsband mit mindestens zwei Stützstellen vorhanden.\nZuerst im Reiter „Körnungsbänder“ anlegen.":
        "No grading envelope with at least two points.\nAdd one on the “Grading envelopes” tab first.",
    "Ohne Körnungslinie: {kurven}": "No grading curve: {kurven}",
    "Gesucht wird in ganzen Prozent. Geprüft wird an den Stützstellen des Bands und den Messpunkten der "
    "Ausgangskurven; die Bandprüfung im Formblatt gilt danach wie immer.":
        "Shares are searched in whole percent and checked at the envelope's points and the components' measured "
        "points; the envelope check on the test sheet still applies afterwards.",
    "Anteile übernehmen": "Apply shares",
    "Die Mischung liegt mit keiner Aufteilung ganz im Band.\nDie beste gefundene Aufteilung trotzdem übernehmen?":
        "No split keeps the mixture fully inside the envelope.\nApply the best split found anyway?",

    # Updates
    "Updates": "Updates",
    "Update": "Update",
    "Ohne Token sind nur öffentliche Releases sichtbar.": "Without a token only public releases are visible.",
    "Kein Release gefunden oder kein Zugriff (HTTP {code}).": "No release found or no access (HTTP {code}).",
    "Das Release enthält kein Setup mit Prüfsumme.": "The release contains no setup with a checksum.",
    "Die Prüfsummendatei ist ungültig.": "The checksum file is invalid.",
    "Die Prüfsumme des geladenen Setups stimmt nicht. Das Update wurde nicht installiert.":
        "The checksum of the downloaded setup does not match. The update was not installed.",
    "Ist das Repository noch privat, sind Updates erst nach der Veröffentlichung sichtbar.":
        "While the repository is private, updates only become visible once it is published.",
    "Keine Verbindung zu GitHub:\n{fehler}": "No connection to GitHub:\n{fehler}",
    "Kornverteilung {version} ist aktuell.": "Kornverteilung {version} is up to date.",
    "Diese Kornverteilung läuft aus dem Quellcode und kann sich nicht selbst aktualisieren. Die Release-Seite "
    "wird geöffnet.":
        "This Kornverteilung runs from source code and cannot update itself. The release page will be opened.",
    "Update installieren": "Install update",
    "Die App wird für das Update geschlossen und danach neu gestartet.\n\nVorher das aktuelle Projekt speichern?":
        "The app will close for the update and restart afterwards.\n\nSave the current project first?",
    "Update {version} wird geladen …": "Downloading update {version} …",
    "Das Update konnte nicht geladen werden:\n{fehler}\n\nDie Release-Seite wird geöffnet.":
        "The update could not be downloaded:\n{fehler}\n\nThe release page will be opened.",
    "Update {version} wird installiert …": "Installing update {version} …",
    "Update verfügbar": "Update available",
    "Kornverteilung {version} ist verfügbar (installiert: {installiert}).":
        "Kornverteilung {version} is available (installed: {installiert}).",
    "Änderungen:": "Changes:",
    "Beim Start automatisch nach Updates suchen": "Check for updates automatically at startup",
    "Jetzt aktualisieren": "Update now",
    "Release-Seite öffnen": "Open release page",
    "Diese Version überspringen": "Skip this version",
    "Später": "Later",
}
