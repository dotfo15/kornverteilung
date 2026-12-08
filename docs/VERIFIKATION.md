# Verifikation der Berechnungen

Stand der Prüfung jeder Formel. Die Tests unter `tests/` laufen bei jedem Push unter Windows und Linux
(`.github/workflows/tests.yml`). Ein Release wird nur gebaut, wenn sie bestanden sind.

Lokal ausführen:

```
uv run pytest
```

Status:
- **geprüft**: Die Formel stimmt mit einer zitierten Quelle oder einer unabhängigen Handrechnung überein.
- **festgehalten**: Ein Test hält das jetzige Verhalten fest. Gegen den Normtext ist es noch nicht geprüft.
- **offen**: Es gibt keinen Test oder die Abweichung ist bekannt.

## Sedimentation (DIN EN ISO 17892-4, 5.4)

| Formel | Quelle der Sollwerte | Status | Test |
|---|---|---|---|
| Wasserdichte ρw(T) | Tanaka et al. 2001 (Metrologia 38, 301) / CRC, 4–30 °C, ±2·10⁻⁶ g/cm³ | geprüft | `test_sedimentation.py::test_wasserdichte_tanaka` |
| Viskosität η(T), Vogel-Gleichung | IAPWS R12-08, 10–30 °C, ±0,5 % | geprüft | `test_viskositaet_iapws` |
| Stokes: d = √(18 η H_r / ((ρs − ρw) g t)) | Handrechnung in SI-Einheiten | geprüft | `test_stokes_handrechnung` |
| Wirksame Tiefe H_r aus der Kalibrierung | Handrechnung | geprüft | `test_wirksame_tiefe_kalibrierung` |
| Massenanteil p = 100 · ρs/(ρs − ρw) · V/m_d · (R − R0)/1000 | Handrechnung | geprüft | `test_durchgang_handrechnung` |
| Bezug auf Siebdurchgang bei Bezugskorngröße | Handrechnung | geprüft | `test_bezug_auf_siebdurchgang` |
| Dichte-Ablesung (1,0xx) entspricht R-Wert | Vergleich beider Eingaben | geprüft | `test_dichteablesung_wie_r_wert` |
| Meniskuskorrektur C_m: Vorzeichen und Einsatz nur in H_r | Normtext | **offen** | gegen ISO 17892-4, Gl. für H_r, prüfen |

**Korrektur nach 0.2.0:** `water_density` zitierte Tanaka, rechnete aber mit einer vereinfachten Thiesen-Form.
Diese ist auf 1,000 g/cm³ bei 4 °C normiert und lag rund 27 ppm zu hoch. Jetzt gilt Tanaka, Gl. 1. Die
Ergebnisse ändern sich dadurch um etwa 0,002 %.

## Siebung (DIN EN ISO 17892-4, 5.3)

| Formel | Quelle | Status | Test |
|---|---|---|---|
| Durchgang aus Rückstand je Sieb, Summe, Prozent oder Durchgang | Handrechnung; alle vier Eingabearten liefern dieselbe Linie | geprüft | `test_siebung.py` |
| Nasssiebung: Bezug auf die Trockenmasse vor dem Waschen | Handrechnung | geprüft | `test_nasssiebung_bezieht_auf_trockenmasse` |
| Siebverlust > 1 % ergibt eine Warnung | Grenze nach Norm | festgehalten | `test_siebverlust_ueber_1_prozent_warnt` |
| Ablesung d_x und P(d): log-linear zwischen Messpunkten | Handrechnung | geprüft | `test_d_at_log_linear_handrechnung`, `test_p_at_log_linear` |

## Kennwerte und Klassifikation

| Formel | Quelle | Status | Test |
|---|---|---|---|
| Cu = d60/d10, Cc = d30²/(d10·d60) | Definition DIN 18196 / ISO 14688-2 | geprüft | `test_lfulg.py`, `test_projekt.py` |
| Plastizitätsdiagramm (A-Linie 0,73·(w_L − 20), Grenzen 35/50 %, Ip 4/7) | DIN 18196, Bild 1 | geprüft | `test_klassifikation.py::test_plastizitaet` |
| Bodengruppen SE/SW/SI, GE/GW/GI, SU/ST, SU*/ST*, TL/TM/TA, UL/UM | DIN 18196, Tabelle 1 | geprüft (Grenzen 5/15/40 %, Cu 6, Cc 1–3) | `test_bodengruppe_*` |
| Frostklassen F1–F3 | ZTV E-StB 17, Tabelle 1 | **festgehalten**: Zuordnung aus dem Gedächtnis, gegen die Tabelle prüfen | `test_frostklasse` |
| Fußnote SU/GU → F1 (f ≤ 15 % bei Cu ≤ 6, ≤ 5 % bei Cu ≥ 15, dazwischen linear) | ZTV E-StB 17 | **festgehalten**: Wortlaut und Interpolation prüfen | `test_frostklasse` |
| Kornkennziffer (Zehntel T/U/S/G/X, Rest nach größtem Rest) | DIN 4022 / DIN 18196 | festgehalten; bei gleichem Rest bekommt die feinere Fraktion die Stelle (nicht genormt) | `test_kornkennziffer` |

## Durchlässigkeit kf

| Verfahren | Quelle | Status | Test |
|---|---|---|---|
| Hazen 0,0116·d10² | LfULG UK32, Beispiel S. 20: kf = 1,34·10⁻⁴ m/s aus d10 = 0,1076 mm | geprüft | `test_lfulg.py::test_kf_hazen_wie_uk32` |
| Mallet/Pacquant (USBR) 0,0036·d20^2,3, gültig für d10 < 0,02 und d20 > 0,002 mm | LfULG UK32, Abschnitt 4.6, Tabelle 6, Beispiel S. 27: 5,186·10⁻⁶ m/s | geprüft | `test_kf_mallet_pacquant_wie_uk32` |
| Beyer C(U)·d10², Stufentabelle | LfULG UK32, Beispiel S. 19 (nur auf 0,001 m/s gedruckt) | **teilweise**: UK32 rechnet C(U) als Polynom, wir mit Stufen. Bei U nahe einer Stufengrenze sind Abweichungen bis etwa 10 % möglich | `test_kf_beyer_wie_uk32_gerundet` |
| Hazen-Gültigkeit 0,1 ≤ d10 ≤ 3 mm, Cu < 5 | UK32 nennt 0,1 < d10 < 0,6 mm | **offen**: Grenze abgleichen | – |
| Seelheim 0,00357·d50² | aus dem Gedächtnis | **offen**: Quelle suchen | `test_kf_seelheim` (nur Formel) |
| Kombination USBR/Beyer, 2/(1/kf₁ + 1/kf₂) (UK32 S. 29) | – | nicht umgesetzt | – |

## Ablesen der Kennkorngrößen: bekannter Unterschied zu UK32

UK32 interpoliert d10, d20 … **linear in d** zwischen zwei Sieben. Kornverteilung interpoliert
**log-linear**, wie es das halblogarithmische Körnungsdiagramm vorgibt. Bei den UK32-Beispielen liegen die
Kennkorngrößen deshalb 1–15 % auseinander. Beispiel S. 19: d10 = 0,361 mm statt 0,383 mm. Die Tests prüfen:

1. Die lineare Ablesung der Beispieldaten ergibt die UK32-Werte. Das sichert die Übertragung der Daten.
2. Unsere kf-Formeln, gefüttert mit den UK32-Kennkorngrößen, ergeben den UK32-kf.
3. Unsere Ablesung stimmt mit einer unabhängigen log-linearen Handrechnung überein.

## Mischkurven

| Formel | Quelle | Status | Test |
|---|---|---|---|
| P_mix(d) = Σ a_i·P_i(d) / Σ a_i an allen Messpunkten der Ausgangskurven | Handrechnung (gleiche und verschiedene Siebe, Anteile ≠ 100 %) | geprüft | `test_mischung.py` |
| Ausgangskurve unterhalb ihres feinsten Punkts: 0 %, wenn sie dort ≤ 1 % Durchgang hat, sonst Mischung dort nicht bestimmbar | Festlegung (wie `p_at`) | festgehalten | `test_feinere_kurve_mit_null_durchgang_darunter`, `test_unbestimmter_bereich_wird_abgeschnitten` |
| Ausgangskurve oberhalb ihres gröbsten Punkts: 100 %, wenn sie dort ≥ 99,95 % hat; sonst (Vorgabe, je Mischung abschaltbar) Annahme 100 % beim nächstgröberen Sieb einer anderen Ausgangskurve bzw. der Normreihe R 20 (ISO 3310-1 / ISO 565), mit Warnung; abgeschaltet endet die Mischung dort | Festlegung (Annahme, wird angezeigt) | festgehalten | `test_unvollstaendige_kurven_werden_mit_100_geschlossen`, `test_schliessen_abschaltbar`, `test_naechstes_normsieb`, `test_unvollstaendige_kurven_wie_in_der_mischung` |

Die Ausgangskurven werden auf der gezeichneten Kurve abgelesen. Ist eine Ausgangskurve geglättet (Spline/Polynom),
geht die Glättung in die Mischung ein.

### Anteile für ein Körnungsband

| Regel | Quelle | Status | Test |
|---|---|---|---|
| Ganze Prozente, Summe 100; alle Kombinationen (ab 5 Ausgangskurven grobes Raster, dann 1-%-Schritte um den besten Punkt) | Festlegung | geprüft | `test_raster`, `test_viele_kurven_grob_dann_fein` |
| Erst kleinste Grenzüberschreitung, im Band dann größter kleinster Abstand zur Grenze, bezogen auf die Bandbreite | Festlegung | geprüft (Handrechnung 59/41) | `test_zwei_kurven_handrechnung`, `test_band_nicht_erreichbar` |
| Gefundene Anteile bestehen die normale Bandprüfung | Gegenprobe mit `band_check` | geprüft | `test_ergebnis_besteht_die_bandpruefung` |

Gesucht wird auf den Messpunkten mit log-linearer Verbindung. Ist die Mischkurve selbst geglättet, gilt danach die
Bandprüfung der gezeichneten Kurve im Formblatt.

## Programm-Hilfsfunktionen

| Bereich | Status | Test |
|---|---|---|
| Projektdatei: Speichern, Laden, neueres Format ablehnen, alte .json-Dateien | geprüft | `test_projekt.py` |
| Körnungsbänder: Stützstellen, Prüfung über und unter dem Band | geprüft | `test_projekt.py` |
| Update: Versionsvergleich, Token-Quellen, Token nur an api.github.com, SHA-256, fremde Links | geprüft (ohne Netz) | `test_update.py` |

## Noch zu tun

- Eigene Referenzproben durchrechnen (Laborblatt oder GGU-Ausdruck) und als Testfälle unter `tests/` ablegen.
  Das ist der wichtigste End-to-End-Abgleich, besonders für die Sedimentation.
- Frosttabelle und Fußnote gegen ZTV E-StB 17 prüfen.
- Quelle für Seelheim und für die Hazen-Grenzen festlegen.
- Optional: Beyer-Beiwert als Polynom wie in UK32, und die lineare Ablesung als Einstellung für den Vergleich.
