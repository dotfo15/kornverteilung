"""Englisch: Formblatt, Berechnungsprotokoll, Warnungen und Hinweise aus korn/.

Begriffe nach der englischen Fassung von ISO 17892-4 (Determination of particle size distribution)
und ISO 14688-1 (Clay, Silt, Sand, Gravel, Cobbles, Boulders; Fine/Medium/Coarse).
"""
TEXTE: dict[str, str] = {
    # --- Kommandozeile, Projektdatei, Logo
    "Aufruf: uv run python -m korn projekt.korn [ausgabe.pdf]":
        "Usage: uv run python -m korn project.korn [output.pdf]",
    "Kornverteilung-Projekt": "Kornverteilung project",
    "Ältere Projekte (JSON)": "Older projects (JSON)",
    "Alle Dateien": "All files",
    "Die Datei stammt aus einer neueren Programmversion ({version}). "
    "Bitte Kornverteilung aktualisieren (installiert: {installiert}).":
        "The file was saved by a newer program version ({version}). "
        "Please update Kornverteilung (installed: {installiert}).",
    "Format {endung} wird nicht unterstützt ({formate})": "Format {endung} is not supported ({formate})",

    # --- Formblatt: Kopf
    "Prüfungs-Nr.": "Test no.",
    "Bauvorhaben": "Project",
    "Ausgeführt durch": "Performed by",
    "am": "on",
    "Bemerkung": "Remark",
    "Entnahmestelle": "Sampling point",
    "Station [m rechts der Achse]": "Station [m right of axis]",
    "Entnahmetiefe [m unter GOK]": "Sampling depth [m below ground level]",
    "Bodenart": "Soil type",
    "Art der Entnahme": "Sampling method",
    "Entnahme am": "Sampled on",
    "Entnahme durch": "Sampled by",
    "Station": "Station",
    "Entnahmetiefe": "Sampling depth",
    "m rechts der Achse": "m right of axis",
    "m unter GOK": "m below ground level",
    "durch": "by",
    "Bestimmung der Korngrößenverteilung": "Determination of particle size distribution",
    "Sieb-/Sedimentationsanalyse": "Sieve / sedimentation analysis",
    "Naß-/Trockensiebung": "Wet / dry sieving",
    "nach DIN EN ISO 17892-4": "according to DIN EN ISO 17892-4",

    # --- Formblatt: Diagramm
    "Massenanteile a der Körner < d der Gesamtmenge [%]": "Percentage by mass a of particles < d [%]",
    "Korndurchmesser d [mm]": "Particle size d [mm]",
    "Körnungsbänder": "Grading envelopes",
    "Band {n}": "Envelope {n}",
    "Ton": "Clay",
    "Schluff": "Silt",
    "Sand": "Sand",
    "Kies": "Gravel",
    "Steine": "Cobbles",
    "Blöcke": "Boulders",
    "Fein": "Fine",
    "Mittel": "Medium",
    "Grob": "Coarse",
    "rechts unten": "lower right",
    "links oben": "upper left",
    "rechts oben": "upper right",
    "links unten": "lower left",
    "ohne": "none",

    # --- Formblatt: Tabelle
    "Kurve Nr.:": "Curve no.:",
    "Arbeitsweise": "Method",
    "$C_u = d_{60}/d_{10}$ / $C_c$ / Median": "$C_u = d_{60}/d_{10}$ / $C_c$ / Median",
    "Bodengruppe / Frostempf.kl.": "Soil group / frost class",
    "Geologische Bezeichnung": "Geological description",
    "kf-Wert ({verfahren})": "Permeability kf ({verfahren})",
    "Kornkennziffer (T U S G X)": "Grading index (Cl Si Sa Gr Co)",
    "Bemerkungen": "Remarks",
    "Kurve {n}": "Curve {n}",
    "Visuelle Beschreibung der Probe nach ISO 14688-1:": "Visual description of the sample according to ISO 14688-1:",
    "Nasssiebung": "Wet sieving",
    "Trockensiebung": "Dry sieving",
    "Sedimentation": "Sedimentation",

    # --- Darstellung (Linien, Marker, Kurvenform, Eingabearten)
    "durchgezogen": "solid",
    "gestrichelt": "dashed",
    "Strichpunkt": "dash-dot",
    "gepunktet": "dotted",
    "Kreis": "circle",
    "Quadrat": "square",
    "Dreieck": "triangle",
    "Raute": "diamond",
    "Dreieck unten": "triangle down",
    "Plus": "plus",
    "Kreuz": "cross",
    "Stern": "star",
    "linear (Polygonzug)": "linear (polyline)",
    "Spline (glatt, durch alle Punkte)": "spline (smooth, through all points)",
    "Polynom (Ausgleichskurve)": "polynomial (best-fit curve)",
    "Rückstand je Sieb [g]": "Retained per sieve [g]",
    "Rückstand Summe [g]": "Retained cumulative [g]",
    "Rückstand je Sieb [%]": "Retained per sieve [%]",
    "Durchgang [%]": "Passing [%]",

    # --- Aräometer
    "Kalibrierung: Ablesung R₁": "Calibration: reading R₁",
    "  Abstand Marke R₁ – Birnenhals H₁ [mm]": "  Distance mark R₁ – neck of bulb H₁ [mm]",
    "Kalibrierung: Ablesung R₂": "Calibration: reading R₂",
    "  Abstand Marke R₂ – Birnenhals H₂ [mm]": "  Distance mark R₂ – neck of bulb H₂ [mm]",
    "Länge der Birne h [mm]": "Length of bulb h [mm]",
    "Volumen der Birne V_h [cm³]": "Volume of bulb V_h [cm³]",
    "Querschnitt Messzylinder A_c [cm²]": "Cross-section of cylinder A_c [cm²]",
    "Meniskuskorrektur C_m": "Meniscus correction C_m",

    # --- Siebung
    "Siebung: negative Werte ignoriert": "Sieving: negative values ignored",
    "Siebung: Durchgang nimmt zu kleineren Sieben hin zu": "Sieving: passing increases towards smaller sieves",
    "Siebung: Summe der Rückstände {summe} % > 100 %": "Sieving: sum of retained masses {summe} % > 100 %",
    "Eingabe: {art}": "Input: {art}",
    "Siebung: Summe bei {d} mm kleiner als beim gröberen Sieb":
        "Sieving: cumulative mass at {d} mm smaller than at the coarser sieve",
    "Nasssiebung: Trockenmasse gesamt fehlt": "Wet sieving: total dry mass missing",
    "Trockenmasse gesamt {m_gesamt} g, Summe Rückstände {m_rueck} g, Schale {m_schale} g, ausgewaschen {m_ausgew} g":
        "Total dry mass {m_gesamt} g, sum retained {m_rueck} g, pan {m_schale} g, washed out {m_ausgew} g",
    "Summe der Rückstände größer als Trockenmasse gesamt": "Sum of retained masses larger than total dry mass",
    "Summe Rückstände inkl. Schale {m} g": "Sum retained incl. pan {m} g",
    "Trockenmasse vor Siebung {m} g, Siebverlust {verlust} %":
        "Dry mass before sieving {m} g, sieving loss {verlust} %",
    "Siebverlust {verlust} % (> 1 %)": "Sieving loss {verlust} % (> 1 %)",

    # --- Sedimentation
    "Trockenmasse": "dry mass",
    "Korndichte": "particle density",
    "Birnenlänge": "bulb length",
    "Birnenvolumen": "bulb volume",
    "Zylinderquerschnitt": "cylinder cross-section",
    "Sedimentation: fehlt {was}": "Sedimentation: missing {was}",
    "Sedimentation: Kalibrierung/Trockenmasse ungültig": "Sedimentation: calibration/dry mass invalid",
    "Sedimentation: Bezugskorngröße angegeben, aber keine Siebung":
        "Sedimentation: reference particle size given, but no sieving",
    "Sedimentation: Durchgang bei {d} mm nicht bestimmbar": "Sedimentation: passing at {d} mm cannot be determined",
    "Trockenmasse {m} g, ρs = {rho_s} g/cm³, V = {V} cm³, Nullablesung R0 = {R0}, Bezug: {bezug}":
        "Dry mass {m} g, ρs = {rho_s} g/cm³, V = {V} cm³, zero reading R0 = {R0}, reference: {bezug}",
    "Anteil < {d} mm = {anteil} % der Gesamtprobe": "fraction < {d} mm = {anteil} % of the total sample",
    "Gesamtprobe": "total sample",

    # --- Berechnung, Klassifikation, Kurvenform
    "Ausrollgrenze größer als Fließgrenze": "Plastic limit greater than liquid limit",
    "kf nach {verfahren} außerhalb des Gültigkeitsbereichs": "kf by {verfahren} outside its range of validity",
    "außerhalb von „{name}“": "outside “{name}”",
    "{gruppe} (w_L nötig)": "{gruppe} (w_L needed)",
    "Polynom Grad {grad} in log d, größte Abweichung zu den Messpunkten {abw} %":
        "Polynomial of degree {grad} in log d, largest deviation from the measured points {abw} %",
    "Polynom weicht bis {abw} % von Messpunkten ab": "Polynomial deviates up to {abw} % from measured points",

    # --- Körnungsbänder, Anpassung
    "liegt im Band": "within the envelope",
    "außerhalb: {abweichungen}": "outside: {abweichungen}",
    "bis {p} % über der Obergrenze (bei d = {d} mm)": "up to {p} % above the upper limit (at d = {d} mm)",
    "bis {p} % unter der Untergrenze (bei d = {d} mm)": "up to {p} % below the lower limit (at d = {d} mm)",
    " (geprüft nur {von}–{bis} mm, Kurve deckt das Band nicht ganz ab)":
        " (checked only {von}–{bis} mm, the curve does not cover the whole envelope)",
    "nicht prüfbar (kein gemeinsamer Korngrößenbereich)": "cannot be checked (no common particle size range)",
    "Mischung liegt im Band": "Mixture lies within the envelope",
    "; kleinster Abstand zu einer Grenze {abstand} % (bei d = {d} mm)":
        "; smallest distance to a limit {abstand} % (at d = {d} mm)",
    "Band mit diesen Ausgangskurven nicht erreichbar; beste Mischung {abweichungen}":
        "Envelope cannot be reached with these source curves; best mixture {abweichungen}",
    " (geprüft nur {von}–{bis} mm, die Ausgangskurven decken das Band nicht ganz ab)":
        " (checked only {von}–{bis} mm, the source curves do not cover the whole envelope)",
    "keine Ausgangskurve gewählt": "no source curve selected",
    "höchstens {n} Ausgangskurven": "at most {n} source curves",
    "„{name}“ hat keine Körnungslinie": "“{name}” has no grading curve",
    "Ausgangskurven und Band haben keinen gemeinsamen Korngrößenbereich":
        "Source curves and envelope have no common particle size range",

    # --- Mischung
    "K{n}": "C{n}",
    "Mischung {kurven} ({anteile})": "Mixture {kurven} ({anteile})",
    "Mischung": "Mixture",
    "Anteile: {liste}": "Proportions: {liste}",
    "Kurve {n} „{name}“ {anteil} %": "Curve {n} “{name}” {anteil} %",
    "Mischung: keine Anteile angegeben": "Mixture: no proportions given",
    "Mischung: Ausgangskurve nicht mehr vorhanden": "Mixture: source curve no longer exists",
    "Mischung: Kurve {n} hat keine Körnungslinie": "Mixture: curve {n} has no grading curve",
    "Mischung: Anteile ergeben {summe} %, auf 100 % bezogen":
        "Mixture: proportions add up to {summe} %, scaled to 100 %",
    "Mischung: kein gemeinsamer Korngrößenbereich der Ausgangskurven":
        "Mixture: source curves have no common particle size range",
    "Kurve {n} endet bei {d} mm mit {p} % Durchgang": "curve {n} ends at {d} mm with {p} % passing",
    "Unterhalb {d} mm nicht bestimmbar ({enden}; Verteilung darunter unbekannt).":
        "Cannot be determined below {d} mm ({enden}; distribution below unknown).",
    "Mischung: Annahme 100 % Durchgang bei {d} mm für Kurve {n} (gröbster Punkt {d0} mm mit {p} %)":
        "Mixture: assumed 100 % passing at {d} mm for curve {n} (coarsest point {d0} mm with {p} %)",
    "Mischung: oberhalb {d} mm nicht bestimmbar ({enden})":
        "Mixture: cannot be determined above {d} mm ({enden})",

    # --- Berechnungsprotokoll
    "Berechnungsprotokoll Korngrößenverteilung – {nr}   (Seite {seite})":
        "Calculation report particle size distribution – {nr}   (page {seite})",
    "Kurve {n}: {name}   ({arbeitsweise}; Kurvenform: {form})":
        "Curve {n}: {name}   ({arbeitsweise}; curve type: {form})",
    "Siebung": "Sieving",
    "Sieb [mm]": "Sieve [mm]",
    "Rückstand [g]": "Retained [g]",
    "Rückst. [%]": "Retained [%]",
    "Σ Rückst. [%]": "Σ retained [%]",
    "Sedimentation (Aräometer)": "Sedimentation (hydrometer)",
    "a Probe [%]": "a sample [%]",
    "a gesamt [%]": "a total [%]",
    "Mischung   P_mix(d) = Σ a_i · P_i(d) / Σ a_i": "Mixture   P_mix(d) = Σ a_i · P_i(d) / Σ a_i",
    "Mischung [%]": "Mixture [%]",
    "Kennwerte (aus der gezeichneten Kurve abgelesen)": "Characteristic values (read from the drawn curve)",
    "  weitere: {werte}": "  further: {werte}",
    "  Anteile: {werte}": "  Fractions: {werte}",
    "unterhalb der A-Linie": "below the A-line",
    "oberhalb der A-Linie": "above the A-line",
    "Zwischenbereich U/T": "intermediate zone silt/clay",
    "leicht plastisch": "low plasticity",
    "mittel plastisch": "intermediate plasticity",
    "ausgeprägt plastisch": "high plasticity",
    "  Plastizität: Ip = {ip} %, A-Linie bei Ip = {a_linie} % ({lage}) -> Feinkorn {feinkorn}, {plastisch}":
        "  Plasticity: Ip = {ip} %, A-line at Ip = {a_linie} % ({lage}) -> fines: {feinkorn}, {plastisch}",
    "  Bodengruppe DIN 18196: {gruppe}   Frostempfindlichkeitsklasse (ZTV E-StB 17): {frost}   "
    "Kornkennziffer (T U S G X): {kkz}":
        "  Soil group DIN 18196: {gruppe}   Frost susceptibility class (ZTV E-StB 17): {frost}   "
        "Grading index (Cl Si Sa Gr Co): {kkz}",
    " (außerh. Gültigk.)": " (outside validity)",
    "  kf [m/s]: {werte}   (* = im Formblatt)": "  kf [m/s]: {werte}   (* = on the sheet)",
    "  Körnungsband „{band}“: {ergebnis}": "  Grading envelope “{band}”: {ergebnis}",
    "Hinweise: {hinweise}": "Notes: {hinweise}",
    "Berechnung: Stokes-Gesetz, d = √(18·η·H_r / ((ρs−ρw)·g·t)); H_r = H + ½·(h − V_h/A_c); "
    "a = 100·(R−R0)·V/1000·ρs/(ρs−ρw)/m_d":
        "Calculation: Stokes' law, d = √(18·η·H_r / ((ρs−ρw)·g·t)); H_r = H + ½·(h − V_h/A_c); "
        "a = 100·(R−R0)·V/1000·ρs/(ρs−ρw)/m_d",
    "η(T), ρw(T) von Wasser temperaturabhängig. Sedimentationsanteile mit dem Durchgang der "
    "Bezugskorngröße auf die Gesamtprobe umgerechnet.":
        "η(T), ρw(T) of water depend on temperature. Sedimentation percentages converted to the total sample "
        "with the passing at the reference particle size.",
    "kf: Beyer C(Cu)·d10², Hazen 0,0116·d10², Seelheim 0,00357·d50², Mallet/Pacquant (USBR) "
    "0,0036·d20^2,3 (d in mm). Plastizität: A-Linie Ip = 0,73·(wL − 20).":
        "kf: Beyer C(Cu)·d10², Hazen 0.0116·d10², Seelheim 0.00357·d50², Mallet/Pacquant (USBR) "
        "0.0036·d20^2.3 (d in mm). Plasticity: A-line Ip = 0.73·(wL − 20).",
    "Export mit eingebettetem Projekt (PDF, PNG)": "Export with embedded project (PDF, PNG)",
    "Die Datei enthält kein eingebettetes Projekt. Nur PDF- und PNG-Dateien, die Kornverteilung mit eingebetteten "
    "Daten exportiert hat, lassen sich öffnen.":
        "The file contains no embedded project. Only PDF and PNG files exported by Kornverteilung with embedded "
        "data can be opened.",
}
