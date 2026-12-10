"""Deutsch (Standardsprache). Schlüssel: englische Slugs „bereich.text“, siehe korn/i18n.py."""
TEXTE: dict[str, str] = {
    # --- calc
    "calc.plastic_limit_greater_than_liquid_limit": "Ausrollgrenze größer als Fließgrenze",
    "calc.sedimentation": "Sedimentation",
    "calc.kf_by_verfahren_outside_its_range": "kf nach {verfahren} außerhalb des Gültigkeitsbereichs",
    "calc.wet_sieving": "Nasssiebung",
    "calc.outside_name": "außerhalb von „{name}“",
    # --- class
    "class.gruppe_w_l_needed": "{gruppe} (w_L nötig)",
    # --- cli
    "cli.usage_uv_run_python_m_korn": "Aufruf: uv run python -m korn projekt.korn [ausgabe.pdf]",
    # --- common
    "common.envelope_n": "Band {n}",
    "common.grading_envelopes": "Körnungsbänder",
    "common.curve_n": "Kurve {n}",
    "common.all_files": "Alle Dateien",
    "common.geological_description": "Geologische Bezeichnung",
    "common.mixture": "Mischung",
    "common.sieving": "Siebung",
    "common.sedimentation_hydrometer": "Sedimentation (Aräometer)",
    "common.up_to_p_pct_above_upper": "bis {p} % über der Obergrenze (bei d = {d} mm)",
    "common.up_to_p_pct_below_lower": "bis {p} % unter der Untergrenze (bei d = {d} mm)",
    "common.none": "ohne",
    "common.dry_sieving": "Trockensiebung",
    "common.determination_of_particle_size_distribution": "Bestimmung der Korngrößenverteilung",
    "common.according_to_din_en_iso_17892": "nach DIN EN ISO 17892-4",
    "common.clay": "Ton",
    "common.silt": "Schluff",
    "common.sand": "Sand",
    "common.gravel": "Kies",
    "common.cobbles": "Steine",
    "common.boulders": "Blöcke",
    "common.passing_pct": "Durchgang [%]",
    # --- curveform
    "curveform.linear_polyline": "linear (Polygonzug)",
    "curveform.spline_smooth_through_all_points": "Spline (glatt, durch alle Punkte)",
    "curveform.polynomial_best_fit_curve": "Polynom (Ausgleichskurve)",
    "curveform.polynomial_of_degree_grad_in_log":
        "Polynom Grad {grad} in log d, größte Abweichung zu den Messpunkten {abw} %",
    "curveform.polynomial_deviates_up_to_abw_pct": "Polynom weicht bis {abw} % von Messpunkten ab",
    # --- envelope
    "envelope.lower_right": "rechts unten",
    "envelope.upper_left": "links oben",
    "envelope.upper_right": "rechts oben",
    "envelope.lower_left": "links unten",
    "envelope.within_envelope": "liegt im Band",
    "envelope.outside_abweichungen": "außerhalb: {abweichungen}",
    "envelope.checked_only_von_bis_mm_curve": " (geprüft nur {von}–{bis} mm, Kurve deckt das Band nicht ganz ab)",
    "envelope.cannot_be_checked_no_common_particle": "nicht prüfbar (kein gemeinsamer Korngrößenbereich)",
    # --- fit
    "fit.mixture_lies_within_envelope": "Mischung liegt im Band",
    "fit.envelope_cannot_be_reached_with_these":
        "Band mit diesen Ausgangskurven nicht erreichbar; beste Mischung {abweichungen}",
    "fit.checked_only_von_bis_mm_source":
        " (geprüft nur {von}–{bis} mm, die Ausgangskurven decken das Band nicht ganz ab)",
    "fit.no_source_curve_selected": "keine Ausgangskurve gewählt",
    "fit.at_most_n_source_curves": "höchstens {n} Ausgangskurven",
    "fit.source_curves_and_envelope_have_no": "Ausgangskurven und Band haben keinen gemeinsamen Korngrößenbereich",
    "fit.smallest_distance_to_limit_abstand_pct": "; kleinster Abstand zu einer Grenze {abstand} % (bei d = {d} mm)",
    "fit.name_has_no_grading_curve": "„{name}“ hat keine Körnungslinie",
    # --- logo
    "logo.format_endung_is_not_supported_formate": "Format {endung} wird nicht unterstützt ({formate})",
    # --- mixture
    "mixture.c_n": "K{n}",
    "mixture.mixture_kurven_anteile": "Mischung {kurven} ({anteile})",
    "mixture.proportions_liste": "Anteile: {liste}",
    "mixture.mixture_no_proportions_given": "Mischung: keine Anteile angegeben",
    "mixture.mixture_proportions_add_up_to_summe": "Mischung: Anteile ergeben {summe} %, auf 100 % bezogen",
    "mixture.mixture_source_curves_have_no_common": "Mischung: kein gemeinsamer Korngrößenbereich der Ausgangskurven",
    "mixture.curve_n_ends_at_d_mm": "Kurve {n} endet bei {d} mm mit {p} % Durchgang",
    "mixture.cannot_be_determined_below_d_mm":
        "Unterhalb {d} mm nicht bestimmbar ({enden}; Verteilung darunter unbekannt).",
    "mixture.mixture_cannot_be_determined_above_d": "Mischung: oberhalb {d} mm nicht bestimmbar ({enden})",
    "mixture.mixture_source_curve_no_longer_exists": "Mischung: Ausgangskurve nicht mehr vorhanden",
    "mixture.mixture_curve_n_has_no_grading": "Mischung: Kurve {n} hat keine Körnungslinie",
    "mixture.mixture_assumed_100_pct_passing_at":
        "Mischung: Annahme 100 % Durchgang bei {d} mm für Kurve {n} (gröbster Punkt {d0} mm mit {p} %)",
    "mixture.curve_n_name_anteil_pct": "Kurve {n} „{name}“ {anteil} %",
    # --- plot
    "plot.solid": "durchgezogen",
    "plot.dashed": "gestrichelt",
    "plot.dash_dot": "Strichpunkt",
    "plot.dotted": "gepunktet",
    "plot.circle": "Kreis",
    "plot.square": "Quadrat",
    "plot.triangle": "Dreieck",
    "plot.diamond": "Raute",
    "plot.triangle_down": "Dreieck unten",
    "plot.plus": "Plus",
    "plot.cross": "Kreuz",
    "plot.star": "Stern",
    "plot.fine": "Fein",
    "plot.medium": "Mittel",
    "plot.coarse": "Grob",
    # --- project
    "project.kornverteilung_project": "Kornverteilung-Projekt",
    "project.export_with_embedded_project_pdf_png": "Export mit eingebettetem Projekt (PDF, PNG)",
    "project.older_projects_json": "Ältere Projekte (JSON)",
    "project.file_was_saved_by_newer_program":
        "Die Datei stammt aus einer neueren Programmversion ({version}). Bitte Kornverteilung aktualisieren "
        "(installiert: {installiert}).",
    "project.file_contains_no_embedded_project_only":
        "Die Datei enthält kein eingebettetes Projekt. Nur PDF- und PNG-Dateien, die Kornverteilung mit "
        "eingebetteten Daten exportiert hat, lassen sich öffnen.",
    # --- report
    "report.calculation_stokes_law_d_18_h":
        "Berechnung: Stokes-Gesetz, d = √(18·η·H_r / ((ρs−ρw)·g·t)); H_r = H + ½·(h − V_h/A_c); a = "
        "100·(R−R0)·V/1000·ρs/(ρs−ρw)/m_d",
    "report.t_w_t_of_water_depend":
        "η(T), ρw(T) von Wasser temperaturabhängig. Sedimentationsanteile mit dem Durchgang der "
        "Bezugskorngröße auf die Gesamtprobe umgerechnet.",
    "report.kf_beyer_c_cu_d102_hazen":
        "kf: Beyer C(Cu)·d10², Hazen 0,0116·d10², Seelheim 0,00357·d50², Mallet/Pacquant (USBR) "
        "0,0036·d20^2,3 (d in mm). Plastizität: A-Linie Ip = 0,73·(wL − 20).",
    "report.curve_n_name_arbeitsweise_curve_type": "Kurve {n}: {name}   ({arbeitsweise}; Kurvenform: {form})",
    "report.calculation_report_particle_size_distribution_nr":
        "Berechnungsprotokoll Korngrößenverteilung – {nr}   (Seite {seite})",
    "report.mixture_p_mix_d_cum_i": "Mischung   P_mix(d) = Σ a_i · P_i(d) / Σ a_i",
    "report.characteristic_values_read_from_drawn_curve": "Kennwerte (aus der gezeichneten Kurve abgelesen)",
    "report.fractions_werte": "  Anteile: {werte}",
    "report.soil_group_din_18196_gruppe_frost":
        "  Bodengruppe DIN 18196: {gruppe}   Frostempfindlichkeitsklasse (ZTV E-StB 17): {frost}   "
        "Kornkennziffer (T U S G X): {kkz}",
    "report.kf_m_s_werte_on_sheet": "  kf [m/s]: {werte}   (* = im Formblatt)",
    "report.notes_hinweise": "Hinweise: {hinweise}",
    "report.further_werte": "  weitere: {werte}",
    "report.below_line": "unterhalb der A-Linie",
    "report.above_line": "oberhalb der A-Linie",
    "report.plasticity_ip_ip_pct_line_at":
        "  Plastizität: Ip = {ip} %, A-Linie bei Ip = {a_linie} % ({lage}) -> Feinkorn {feinkorn}, "
        "{plastisch}",
    "report.grading_envelope_band_ergebnis": "  Körnungsband „{band}“: {ergebnis}",
    "report.sieve_mm": "Sieb [mm]",
    "report.retained_g": "Rückstand [g]",
    "report.retained_pct": "Rückst. [%]",
    "report.cum_retained_pct": "Σ Rückst. [%]",
    "report.sample_pct": "a Probe [%]",
    "report.total_pct": "a gesamt [%]",
    "report.intermediate_zone_silt_clay": "Zwischenbereich U/T",
    "report.low_plasticity": "leicht plastisch",
    "report.intermediate_plasticity": "mittel plastisch",
    "report.high_plasticity": "ausgeprägt plastisch",
    "report.outside_validity": " (außerh. Gültigk.)",
    "report.mixture_pct": "Mischung [%]",
    # --- sed
    "sed.calibration_reading_r1": "Kalibrierung: Ablesung R₁",
    "sed.distance_mark_r1_neck_of_bulb": "  Abstand Marke R₁ – Birnenhals H₁ [mm]",
    "sed.calibration_reading_r2": "Kalibrierung: Ablesung R₂",
    "sed.distance_mark_r2_neck_of_bulb": "  Abstand Marke R₂ – Birnenhals H₂ [mm]",
    "sed.length_of_bulb_h_mm": "Länge der Birne h [mm]",
    "sed.volume_of_bulb_v_h_cm3": "Volumen der Birne V_h [cm³]",
    "sed.cross_section_of_cylinder_c_cm2": "Querschnitt Messzylinder A_c [cm²]",
    "sed.meniscus_correction_c_m": "Meniskuskorrektur C_m",
    "sed.dry_mass_m_g_s_rho":
        "Trockenmasse {m} g, ρs = {rho_s} g/cm³, V = {V} cm³, Nullablesung R0 = {R0}, Bezug: {bezug}",
    "sed.sedimentation_missing_was": "Sedimentation: fehlt {was}",
    "sed.sedimentation_calibration_dry_mass_invalid": "Sedimentation: Kalibrierung/Trockenmasse ungültig",
    "sed.sedimentation_reference_particle_size_given_but":
        "Sedimentation: Bezugskorngröße angegeben, aber keine Siebung",
    "sed.dry_mass": "Trockenmasse",
    "sed.particle_density": "Korndichte",
    "sed.bulb_length": "Birnenlänge",
    "sed.bulb_volume": "Birnenvolumen",
    "sed.cylinder_cross_section": "Zylinderquerschnitt",
    "sed.sedimentation_passing_at_d_mm_cannot": "Sedimentation: Durchgang bei {d} mm nicht bestimmbar",
    "sed.fraction_d_mm_anteil_pct_of": "Anteil < {d} mm = {anteil} % der Gesamtprobe",
    "sed.total_sample": "Gesamtprobe",
    # --- sheet
    "sheet.percentage_by_mass_of_particles_d": "Massenanteile a der Körner < d der Gesamtmenge [%]",
    "sheet.particle_size_d_mm": "Korndurchmesser d [mm]",
    "sheet.test_no": "Prüfungs-Nr.",
    "sheet.project": "Bauvorhaben",
    "sheet.performed_by": "Ausgeführt durch",
    "sheet.on": "am",
    "sheet.remark": "Bemerkung",
    "sheet.sampling_point": "Entnahmestelle",
    "sheet.station_m_right_of_axis": "Station [m rechts der Achse]",
    "sheet.sampling_depth_m_below_ground_level": "Entnahmetiefe [m unter GOK]",
    "sheet.soil_type": "Bodenart",
    "sheet.sampling_method": "Art der Entnahme",
    "sheet.sampled_on": "Entnahme am",
    "sheet.sampled_by": "Entnahme durch",
    "sheet.sieve_sedimentation_analysis": "Sieb-/Sedimentationsanalyse",
    "sheet.wet_dry_sieving": "Naß-/Trockensiebung",
    "sheet.m_right_of_axis": "m rechts der Achse",
    "sheet.m_below_ground_level": "m unter GOK",
    "sheet.by": "durch",
    "sheet.station": "Station",
    "sheet.sampling_depth": "Entnahmetiefe",
    "sheet.curve_no": "Kurve Nr.:",
    "sheet.method": "Arbeitsweise",
    "sheet.c_u_d_60_d_10": "$C_u = d_{60}/d_{10}$ / $C_c$ / Median",
    "sheet.soil_group_frost_class": "Bodengruppe / Frostempf.kl.",
    "sheet.permeability_kf_verfahren": "kf-Wert ({verfahren})",
    "sheet.grading_index_cl_si_sa_gr": "Kornkennziffer (T U S G X)",
    "sheet.remarks": "Bemerkungen",
    "sheet.visual_description_of_sample_according_to": "Visuelle Beschreibung der Probe nach ISO 14688-1:",
    # --- sieve
    "sieve.retained_per_sieve_g": "Rückstand je Sieb [g]",
    "sieve.retained_cumulative_g": "Rückstand Summe [g]",
    "sieve.retained_per_sieve_pct": "Rückstand je Sieb [%]",
    "sieve.sieving_negative_values_ignored": "Siebung: negative Werte ignoriert",
    "sieve.input_art": "Eingabe: {art}",
    "sieve.total_dry_mass_m_gesamt_g":
        "Trockenmasse gesamt {m_gesamt} g, Summe Rückstände {m_rueck} g, Schale {m_schale} g, ausgewaschen "
        "{m_ausgew} g",
    "sieve.sum_retained_incl_pan_m_g": "Summe Rückstände inkl. Schale {m} g",
    "sieve.wet_sieving_total_dry_mass_missing": "Nasssiebung: Trockenmasse gesamt fehlt",
    "sieve.sum_of_retained_masses_larger_than": "Summe der Rückstände größer als Trockenmasse gesamt",
    "sieve.dry_mass_before_sieving_m_g": "Trockenmasse vor Siebung {m} g, Siebverlust {verlust} %",
    "sieve.sieving_passing_increases_towards_smaller_sieves": "Siebung: Durchgang nimmt zu kleineren Sieben hin zu",
    "sieve.sieving_sum_of_retained_masses_summe": "Siebung: Summe der Rückstände {summe} % > 100 %",
    "sieve.sieving_cumulative_mass_at_d_mm": "Siebung: Summe bei {d} mm kleiner als beim gröberen Sieb",
    "sieve.sieving_loss_verlust_pct_1_pct": "Siebverlust {verlust} % (> 1 %)",
    # --- ui
    "ui.saved": "Gespeichert",
    "ui.colour_dialog": "Farbe…",
    "ui.sample_n": "Probe {n}",
    "ui.save_as_dialog": "Speichern unter…",
    "ui.evaluation_and_presentation": "Auswertung und Darstellung",
    "ui.vertical": "senkrecht",
    # --- ui.curve
    "ui.curve.measurement_sieving_sedimentation": "Messung (Siebung / Sedimentation)",
    "ui.curve.mixture_of_other_curves": "Mischung aus anderen Kurven",
    "ui.curve.name_curve_no": "Name / Kurve Nr.",
    "ui.curve.method_override": "Arbeitsweise (überschreiben)",
    "ui.curve.soil_classification": "Bodenklassifikation",
    "ui.curve.consistency_limits": "Konsistenzgrenzen",
    "ui.curve.fines_without_w_l_w_p": "Feinkorn ohne w_L/w_P",
    "ui.curve.soil_group_override": "Bodengruppe (überschreiben)",
    "ui.curve.total_dry_mass": "Trockenmasse gesamt",
    "ui.curve.required_for_wet_sieving": "bei Nasssiebung Pflicht",
    "ui.curve.pan": "Schale / Siebboden",
    "ui.curve.input": "Eingabe",
    "ui.curve.sieve_residues": "Siebrückstände",
    "ui.curve.dry_mass_m_d": "Trockenmasse m_d",
    "ui.curve.particle_density_s": "Korndichte ρ_s",
    "ui.curve.suspension_volume": "Suspensionsvolumen",
    "ui.curve.reference_grain_size": "Bezugskorngröße",
    "ui.curve.sample_fraction_d_empty_whole_sample": "Probe = Anteil < d; leer = Gesamtprobe",
    "ui.curve.zero_reading_r_0": "Nullablesung R_0",
    "ui.curve.readings": "Ablesungen",
    "ui.curve.curve_shape": "Kurvenform",
    "ui.curve.further_passing_values": "Weitere Durchgangswerte",
    "ui.curve.colour": "Farbe",
    "ui.curve.line": "Linie",
    "ui.curve.guide_lines": "Hilfslinien",
    "ui.curve.total_summe_pct": "Summe: {summe} %",
    "ui.curve.details": "Angaben",
    "ui.curve.empty_automatic": "leer = automatisch",
    "ui.curve.sieve_d_mm": "Sieb d [mm]",
    "ui.curve.with_dispersant": "mit Dispergiermittel",
    "ui.curve.reading_r": "Ablesung R'",
    "ui.curve.curve_colour": "Kurvenfarbe",
    "ui.curve.for_soil_group_with_fines_5": "für die Bodengruppe bei Feinkorn > 5 %",
    "ui.curve.u_silt_t_clay_consistency_limits": "U = Schluff, T = Ton (Konsistenzgrenzen haben Vorrang)",
    "ui.curve.mass_share_of_each_component_curve":
        "Massenanteil jeder Ausgangskurve an der Mischung. Leer = nicht beteiligt. Ausgangskurven dürfen "
        "ausgeblendet sein; Mischungen sind selbst keine Ausgangskurven.",
    "ui.curve.assumption_source_curve_whose_coarsest_point":
        "Annahme: Eine Ausgangskurve, deren gröbster Punkt unter 100 % liegt, erreicht 100 % beim "
        "nächstgröberen Sieb (einer anderen Ausgangskurve, sonst der Normreihe R 20). Wird als Warnung "
        "angezeigt. Ausgeschaltet endet die Mischung beim gröbsten Punkt dieser Kurve.",
    "ui.curve.with_pct_no_masses_pan_or": "bei % ohne Massen, Schale und Nasssiebung",
    "ui.curve.sieve_set": "Siebsatz",
    "ui.curve.polynomial_only": "(nur Polynom)",
    "ui.curve.e_g_15_85_grain_size": "z. B. 15; 85 – Korngröße wird abgelesen",
    "ui.curve.scaled_to_100_pct": "(wird auf 100 % bezogen)",
    "ui.curve.type": "Art",
    "ui.curve.close_incomplete_source_curves_at_100": "Unvollständige Ausgangskurven oben mit 100 % schließen",
    "ui.curve.fit_shares_to_grading_envelope_dialog": "Anteile an Körnungsband anpassen…",
    "ui.curve.wet_sieving_fines_washed_out": "Nasssiebung (Feinanteil ausgewaschen)",
    "ui.curve.sedimentation_performed": "Sedimentation durchgeführt",
    "ui.curve.show_curve": "Kurve anzeigen",
    "ui.curve.degree": "Grad",
    "ui.curve.auto": "auto",
    "ui.curve.marker": "Marker",
    "ui.curve.further": "weitere",
    "ui.curve.horizontal": "waagerecht",
    "ui.curve.no_measured_curve_yet_add_one": "Keine gemessene Kurve vorhanden. Zuerst mit „+ Kurve“ anlegen.",
    # --- ui.envelopes
    "ui.envelopes.name_legend": "Name (Legende)",
    "ui.envelopes.points_empty_lower_0_pct_upper": "Stützstellen (leer: unten = 0 %, oben = 100 %)",
    "ui.envelopes.lower_pct": "unten [%]",
    "ui.envelopes.upper_pct": "oben [%]",
    "ui.envelopes.envelope_colour": "Bandfarbe",
    "ui.envelopes.limit_lines_from_specification_or_contract":
        "Grenzlinien aus Vorschrift oder Vertrag (z. B. Sieblinienbereich). Untere und obere Grenze je "
        "Korngröße; dazwischen wird im logarithmischen Maßstab linear verbunden.",
    "ui.envelopes.remove_envelope": "Band entfernen",
    "ui.envelopes.remove_name_with_all_its_points": "„{name}“ mit allen Stützstellen entfernen?",
    "ui.envelopes.show": "anzeigen",
    "ui.envelopes.fill_area": "Fläche füllen",
    "ui.envelopes.check_curves_against_it": "Kurven dagegen prüfen",
    "ui.envelopes.add_envelope": "+ Band",
    "ui.envelopes.legend": "Legende",
    "ui.envelopes.envelope": "Band",
    # --- ui.fit
    "ui.fit.fit_shares_to_grading_envelope": "Anteile an Körnungsband anpassen",
    "ui.fit.apply": "Übernehmen",
    "ui.fit.no_grading_envelope_with_at_least":
        "Kein Körnungsband mit mindestens zwei Stützstellen vorhanden.\nZuerst im Reiter „Körnungsbänder“ "
        "anlegen.",
    "ui.fit.no_grading_curve_kurven": "Ohne Körnungslinie: {kurven}",
    "ui.fit.shares_are_searched_in_whole_percent":
        "Gesucht wird in ganzen Prozent. Geprüft wird an den Stützstellen des Bands und den Messpunkten der "
        "Ausgangskurven; die Bandprüfung im Formblatt gilt danach wie immer.",
    "ui.fit.apply_shares": "Anteile übernehmen",
    "ui.fit.no_split_keeps_mixture_fully_inside":
        "Die Mischung liegt mit keiner Aufteilung ganz im Band.\nDie beste gefundene Aufteilung trotzdem "
        "übernehmen?",
    "ui.fit.grading_envelope": "Körnungsband",
    "ui.fit.component_curves": "Ausgangskurven",
    "ui.fit.share": "Anteil",
    "ui.fit.close": "Schließen",
    # --- ui.header
    "ui.header.left": "links",
    "ui.header.right": "rechts",
    "ui.header.top": "oben",
    "ui.header.middle": "mitte",
    "ui.header.bottom": "unten",
    "ui.header.logo_in_header": "Logo im Kopf",
    "ui.header.details_on_test_sheet": "Angaben im Formblatt",
    "ui.header.export": "Export",
    "ui.header.datei_will_now_be_used_in": "„{datei}“ wird ab jetzt in neue Projekte übernommen.",
    "ui.header.new_projects_will_now_start_without": "Neue Projekte starten ab jetzt ohne Logo.",
    "ui.header.no_logo": "kein Logo",
    "ui.header.choose_logo": "Logo wählen",
    "ui.header.png_jpg_gif_bmp_tiff_webp":
        "PNG, JPG, GIF, BMP, TIFF, WebP, SVG, PDF, EPS – wird in die Projektdatei eingebettet.",
    "ui.header.visual_description": "Visuelle Beschreibung",
    "ui.header.title_empty_automatic": "Titel (leer = automatisch)",
    "ui.header.also_report_and_pdf_independent_of":
        "auch Protokoll und PDF; unabhängig von der Sprache des Programms",
    "ui.header.on_test_sheet_report_shows_all": "im Formblatt; das Protokoll zeigt alle",
    "ui.header.630_cobbles_up_to_200_mm": "630: Steine bis 200 mm, Blöcke darüber",
    "ui.header.project_measured_points_csv_and_results":
        "Projekt, Messpunkte (CSV) und Ergebnisse (JSON); das Projekt lässt sich aus dem Export wieder öffnen",
    "ui.header.pdf_3b_iso_19005_3_pdf":
        "PDF/A-3b: ISO 19005-3, PDF 1.7, verbreitet. PDF/A-4f: ISO 19005-4, PDF 2.0, neuer; manche "
        "Archivsysteme kennen es noch nicht. Beide mit eingebetteten Schriften und Farbprofil, Anhänge als "
        "Quelle/Daten gekennzeichnet.",
    "ui.header.datei_unreadable": "{datei} (nicht lesbar)",
    "ui.header.logo": "Logo",
    "ui.header.file_could_not_be_read_as": "Datei konnte nicht als Logo gelesen werden:\n{fehler}",
    "ui.header.settings_could_not_be_saved_fehler": "Einstellungen konnten nicht gespeichert werden:\n{fehler}",
    "ui.header.choose_logo_dialog": "Logo wählen…",
    "ui.header.remove": "Entfernen",
    "ui.header.max_width": "max. Breite",
    "ui.header.side": "Seite",
    "ui.header.use_as_default_for_new_projects": "Als Standard für neue Projekte",
    "ui.header.remarks_box_at_bottom_right": "Bemerkungen (Kasten rechts unten)",
    "ui.header.test_sheet_language": "Sprache des Formblatts",
    "ui.header.kf_method": "kf-Verfahren",
    "ui.header.grain_size_axis_up_to": "Korngrößenachse bis",
    "ui.header.embed_data_in_pdf_and_png": "Daten in PDF und PNG einbetten",
    "ui.header.pdf_archival_format": "PDF-Archivformat",
    "ui.header.images_and_graphics": "Bilder und Grafiken",
    "ui.header.no_pdf": "kein PDF/A",
    # --- ui.hydrometer
    "ui.hydrometer.calibration_and_dimensions": "Kalibrierung und Abmessungen",
    "ui.hydrometer.applies_to_all_curves_readings_as":
        "Gilt für alle Kurven. Ablesungen als R = (ρ − 1)·1000 oder direkt als Dichte (Häkchen setzen).",
    "ui.hydrometer.readings_are_densities_e_g_1": "Ablesungen sind Dichten (z. B. 1,0215)",
    # --- ui.update
    "ui.update.release_contains_no_setup_with_checksum": "Das Release enthält kein Setup mit Prüfsumme.",
    "ui.update.checksum_file_is_invalid": "Die Prüfsummendatei ist ungültig.",
    "ui.update.checksum_of_downloaded_setup_does_not":
        "Die Prüfsumme des geladenen Setups stimmt nicht. Das Update wurde nicht installiert.",
    "ui.update.install_update": "Update installieren",
    "ui.update.app_will_close_for_update_and":
        "Die App wird für das Update geschlossen und danach neu gestartet.\n\nVorher das aktuelle Projekt "
        "speichern?",
    "ui.update.update_available": "Update verfügbar",
    "ui.update.updates": "Updates",
    "ui.update.this_kornverteilung_runs_from_source_code":
        "Diese Kornverteilung läuft aus dem Quellcode und kann sich nicht selbst aktualisieren. Die "
        "Release-Seite wird geöffnet.",
    "ui.update.update_now": "Jetzt aktualisieren",
    "ui.update.no_connection_to_github_fehler": "Keine Verbindung zu GitHub:\n{fehler}",
    "ui.update.kornverteilung_version_is_up_to_date": "Kornverteilung {version} ist aktuell.",
    "ui.update.update": "Update",
    "ui.update.update_could_not_be_downloaded_fehler":
        "Das Update konnte nicht geladen werden:\n{fehler}\n\nDie Release-Seite wird geöffnet.",
    "ui.update.without_token_only_public_releases_are": "Ohne Token sind nur öffentliche Releases sichtbar.",
    "ui.update.no_release_found_or_no_access": "Kein Release gefunden oder kein Zugriff (HTTP {code}).",
    "ui.update.while_repository_is_private_updates_only":
        "Ist das Repository noch privat, sind Updates erst nach der Veröffentlichung sichtbar.",
    "ui.update.downloading_update_version_dialog": "Update {version} wird geladen …",
    "ui.update.kornverteilung_version_is_available_installed_installiert":
        "Kornverteilung {version} ist verfügbar (installiert: {installiert}).",
    "ui.update.check_for_updates_automatically_at_startup": "Beim Start automatisch nach Updates suchen",
    "ui.update.open_release_page": "Release-Seite öffnen",
    "ui.update.skip_this_version": "Diese Version überspringen",
    "ui.update.later": "Später",
    "ui.update.changes": "Änderungen:",
    # --- ui.widgets
    "ui.widgets.name": "Name:",
    "ui.widgets.remove_name_from_list": "„{name}“ aus der Liste löschen?",
    "ui.widgets.overwrite_name": "„{name}“ überschreiben?",
    "ui.widgets.could_not_be_saved_fehler": "Konnte nicht gespeichert werden:\n{fehler}",
    "ui.widgets.add_row": "+ Zeile",
    "ui.widgets.paste_from_excel": "Aus Excel einfügen",
    "ui.widgets.clear": "Leeren",
    "ui.widgets.load": "Laden",
    "ui.widgets.delete": "Löschen",
    # --- ui.lock
    "ui.lock.title":
        "Projekt bereits geöffnet",
    "ui.lock.held_by":
        "„{datei}“ ist geöffnet von {benutzer} auf {rechner} seit {seit} ({programm}).",
    "ui.lock.explain":
        "Bearbeiten beide gleichzeitig, überschreibt beim Speichern einer die Änderungen des anderen. Schreibgeschützt geöffnet lässt sich das Projekt nur unter neuem Namen speichern. Die Sperre verschwindet von selbst, sobald das andere Programm die Datei schließt oder beendet wird.",
    "ui.lock.open_read_only":
        "Schreibgeschützt öffnen",
    "ui.lock.edit_anyway":
        "Trotzdem bearbeiten",
    "ui.lock.cancel":
        "Abbrechen",
    "ui.lock.read_only":
        "schreibgeschützt",
    "ui.lock.not_locked":
        "nicht gesperrt",
    "ui.lock.read_only_status":
        "Schreibgeschützt geöffnet. Zum Speichern „Speichern unter…“ wählen.",
    "ui.lock.unlocked_status":
        "⚠  Ohne Sperre geöffnet: {benutzer} auf {rechner} hat die Datei ebenfalls offen.",
    "ui.lock.no_lock_status":
        "⚠  Projekt nicht gesperrt (Sperrdatei nicht anlegbar: {fehler}).",
    "ui.lock.save_title":
        "Speichern",
    "ui.lock.save_while_held":
        "„{datei}“ ist geöffnet von {benutzer} auf {rechner} seit {seit} ({programm}).\n\nTrotzdem speichern? Dessen Änderungen gehen verloren, wenn es danach ebenfalls speichert.",
    "ui.lock.target_held":
        "„{datei}“ ist geöffnet von {benutzer} auf {rechner} seit {seit} ({programm}) und kann nicht überschrieben werden. Bitte einen anderen Namen wählen.",
    # --- ui.recent
    "ui.recent.recent":
        "Zuletzt",
    "ui.recent.empty":
        "(noch keine Projekte)",
    "ui.recent.clear":
        "Liste leeren",
    "ui.recent.missing":
        "„{datei}“ gibt es nicht mehr. Es wird aus der Liste entfernt.",
    # --- ui.recovery
    "ui.recovery.title":
        "Projekt wiederherstellen",
    "ui.recovery.intro":
        "Kornverteilung wurde nicht regulär beendet. Diese ungespeicherten Änderungen wurden gesichert:",
    "ui.recovery.explain":
        "Ein wiederhergestelltes Projekt gilt als ungespeichert – erst „Speichern“ übernimmt es in die Projektdatei. „Später“ behält die Kopien bis zum nächsten Start.",
    "ui.recovery.restore":
        "Wiederherstellen",
    "ui.recovery.discard":
        "Verwerfen",
    "ui.recovery.later":
        "Später",
    "ui.recovery.saved_at":
        "gesichert {zeit}",
    "ui.recovery.discard_confirm":
        "Die gesicherten Änderungen an „{name}“ vom {zeit} endgültig löschen?",
    "ui.recovery.untitled":
        "Unbenanntes Projekt",
    "ui.recovery.restored_status":
        "Änderungen vom {zeit} wiederhergestellt. Zum Übernehmen speichern.",
    # --- ui.undo
    "ui.undo.undo":
        "↶ Rückgängig",
    "ui.undo.redo":
        "↷ Wiederholen",
    "ui.undo.nothing_to_undo":
        "Nichts rückgängig zu machen.",
    "ui.undo.nothing_to_redo":
        "Nichts zu wiederholen.",
    # --- ui.unsaved
    "ui.unsaved.title":
        "Ungespeicherte Änderungen",
    "ui.unsaved.save_changes":
        "Änderungen an „{name}“ speichern?",
    "ui.unsaved.save_failed":
        "„{datei}“ konnte nicht gespeichert werden:\n{fehler}",
    # --- ui.update (Fortschritt)
    "ui.update.installing_update":
        "Update wird installiert",
    "ui.update.connecting":
        "Verbindung wird aufgebaut …",
    "ui.update.app_closes_after_download":
        "Nach dem Download schließt sich Kornverteilung, installiert das Update und startet neu.",
    "ui.update.cancel_download":
        "Abbrechen",
    "ui.update.downloaded_of_total":
        "{geladen} von {gesamt} MB ({prozent} %)",
    "ui.update.downloaded_mb":
        "{geladen} MB geladen",
    "ui.update.cancelling":
        "Wird abgebrochen …",
    "ui.update.starting_installation":
        "Installation wird gestartet …",
    "ui.update.download_verified":
        "Download vollständig, Prüfsumme in Ordnung.",
    "ui.update.app_closes_now":
        "Kornverteilung schließt sich jetzt und startet nach der Installation neu.",
    "ui.update.update_cancelled":
        "Update abgebrochen.",
    # --- check
    "check.sieve_size_invalid":
        "Sieb ohne gültige Größe.",
    "check.sieve_size_implausible":
        "Siebgröße {d} mm ist unplausibel.",
    "check.sieve_twice":
        "Sieb {d} mm kommt doppelt vor.",
    "check.value_unreadable":
        "Wert bei {d} mm ist keine Zahl.",
    "check.value_negative":
        "Negativer Wert bei {d} mm.",
    "check.coarsest_below_100":
        "Am gröbsten Sieb ({d} mm) gehen nur {wert} % durch. Fehlt ein gröberes Sieb mit 100 %?",
    "check.percent_over_100":
        "{wert} % bei {d} mm liegt über 100 %.",
    "check.gap":
        "Kein Wert bei {d} mm zwischen ausgefüllten Sieben.",
    "check.written_sum_differs":
        "Notierte Summe {notiert} g, die Werte ergeben {berechnet} g (Differenz {differenz} g).",
    "check.written_sum_without_pan_differs":
        "Notierte Summe ohne Schale {notiert} g, die Werte ergeben {berechnet} g (Differenz {differenz} g).",
    "check.written_loss_differs":
        "Notierter Verlust {notiert} g, berechnet {berechnet} g.",
    "check.written_loss_pct_differs":
        "Notierter Verlust {notiert} %, berechnet {berechnet} %.",
    "check.total_mass_missing":
        "Trockenmasse vor dem Sieben fehlt; der Siebverlust lässt sich nicht prüfen.",
    "check.temperature_implausible":
        "Temperatur {temp} °C bei {t} min ist unplausibel.",
    "check.times_not_increasing":
        "Ablesezeit {t} min ist nicht größer als die vorige.",
    "check.reading_increases":
        "Ablesung bei {t} min ist größer als die vorige.",
    "check.percent_out_of_range":
        "{wert} % bei {d} mm liegt außerhalb 0–100 %.",
    "check.envelope_min_above_max":
        "Bei {d} mm liegt die Untergrenze über der Obergrenze.",
    # --- source
    "source.file_too_large":
        "„{datei}“ ist zu groß zum Einbetten (höchstens {mb} MB).",
    "source.unknown_ai":
        "unbekannter KI",
    "source.read_by_from_file_on":
        "gelesen von {leser} aus „{datei}“ am {datum}",
    "source.not_embedded":
        "Quelle nicht eingebettet",
    "source.read_by_from_description_on":
        "gelesen von {leser} aus {quelle} am {datum}",
    # --- ui.ai
    "ui.ai.status_prefix":
        "KI: {aktion} ({zeit})",
    "ui.ai.curve_added_name":
        "Kurve „{name}“ angelegt",
    "ui.ai.curve_changed_name":
        "Kurve „{name}“ geändert",
    "ui.ai.curve_deleted_name":
        "Kurve „{name}“ gelöscht",
    "ui.ai.curve_imported_name":
        "Kurve „{name}“ importiert",
    "ui.ai.default_logo_changed":
        "Standardlogo geändert",
    "ui.ai.envelope_changed_name":
        "Körnungsband „{name}“ geändert",
    "ui.ai.envelope_imported_name":
        "Körnungsband „{name}“ importiert",
    "ui.ai.exported_datei":
        "„{datei}“ exportiert",
    "ui.ai.header_changed":
        "Kopfdaten geändert",
    "ui.ai.hydrometer_imported_name":
        "Aräometer-Ablesungen für „{name}“ importiert",
    "ui.ai.library_changed_name":
        "Gespeicherte Liste „{name}“ geändert",
    "ui.ai.mixture_fitted_name":
        "Anteile der Mischung „{name}“ angepasst",
    "ui.ai.new_project":
        "neues Projekt",
    "ui.ai.opened_datei":
        "„{datei}“ geöffnet",
    "ui.ai.project_changed":
        "Projekt geändert",
    "ui.ai.saved_datei":
        "„{datei}“ gespeichert",
    "ui.ai.source_attached_name":
        "Quelle an „{name}“ angehängt",
    "ui.ai.history_entry":
        "{zeit}  {aktion}",
    "ui.ai.history_title":
        "KI-Aktionen in diesem Fenster ({n})",
    # --- ui.ai_import
    "source.unchecked_ai_import":
        "ungeprüfter KI-Import",
    "source.checked_by_on":
        "geprüft von {von} am {datum}",
    "source.report_ai_import":
        "KI-Import: {notiz}; {status}",
    "source.report_flagged":
        "  Auffällig: {text}",
    "source.sheet_unchecked_kurven":
        "* Ungeprüfter KI-Import: {kurven}",
    "ui.ai_import.title":
        "KI-Import",
    "ui.ai_import.unchecked_compare":
        "Ungeprüft: Werte mit der Quelle vergleichen, dann „Geprüft“ klicken. Bis dahin ist die Kurve auf dem Formblatt markiert.",
    "ui.ai_import.unchecked_compare_envelope":
        "Ungeprüft: Grenzen mit der Quelle vergleichen, dann „Geprüft“ klicken. Bis dahin ist das Band auf dem Formblatt markiert.",
    "ui.ai_import.flagged":
        "Auffälligkeiten",
    "ui.ai_import.mark_checked":
        "Geprüft",
    "ui.ai_import.mark_unchecked":
        "Prüfung zurücknehmen",
    "ui.ai_import.open_source":
        "Quelle öffnen",
    "ui.ai_import.attach_source":
        "Quelle anhängen…",
    "ui.ai_import.replace_source":
        "Andere Quelle anhängen…",
    "ui.ai_import.choose_source":
        "Quelldokument wählen",
    "ui.ai_import.scans_and_pdf":
        "Scans und PDF",
    "ui.ai_import.all_files":
        "Alle Dateien",
    # --- ui.update (pre-release)
    "ui.update.pre_release":
        "Vorabversion",
    "ui.update.pre_release_available":
        "Vorabversion verfügbar",
    "ui.update.pre_release_version_is_available_installed":
        "Vorabversion {version} ist verfügbar (installiert: {installiert}).",
    "ui.update.pre_release_warning":
        "Eine Vorabversion ist zum Testen gedacht und kann Fehler enthalten. Projekte, die damit gespeichert werden, lassen sich mit älteren Versionen eventuell nicht mehr öffnen. Vorabversionen werden nur bei „Nach Updates suchen…“ angeboten, nie beim Start.",
    "ui.update.really_install_pre_release":
        "Vorabversion {version} wirklich installieren?\n\nSie ersetzt die installierte Version {installiert}. Zurück zu einer stabilen Version geht über deren Setup von der Release-Seite.",
    # --- ui.update (choice)
    "ui.update.choose_version_installed":
        "Welche Version soll installiert werden? (installiert: {installiert})",
    "ui.update.choice_stable":
        "Version {version} (stabil)",
    "ui.update.choice_pre_release":
        "Vorabversion {version} (zum Testen)",
    # --- ui.window
    "ui.window.test_sheet": "Formblatt",
    "ui.window.calculation_report": "Berechnungsprotokoll",
    "ui.window.this_curve": "diese Kurve",
    "ui.window.grain_size_distribution": "Kornverteilung",
    "ui.window.header": "Kopfdaten",
    "ui.window.hydrometer": "Aräometer",
    "ui.window.particle_size_distribution": "Korngrößenverteilung",
    "ui.window.delete_curve": "Kurve löschen",
    "ui.window.please_select_tab_of_curve_to":
        "Bitte zuerst den Reiter der Kurve auswählen, die gelöscht werden soll.",
    "ui.window.last_curve_cannot_be_deleted": "Die letzte Kurve kann nicht gelöscht werden.",
    "ui.window.it_is_component_of_kurven_its": "Sie ist Ausgangskurve von {kurven}; ihr Anteil dort entfällt.",
    "ui.window.pdf_saved_datei": "PDF gespeichert: {datei}",
    "ui.window.png_saved_datei": "PNG gespeichert: {datei}",
    "ui.window.new": "Neu",
    "ui.window.open_dialog": "Öffnen…",
    "ui.window.save": "Speichern",
    "ui.window.export_pdf_dialog": "PDF exportieren…",
    "ui.window.export_png_dialog": "PNG exportieren…",
    "ui.window.add_curve": "+ Kurve",
    "ui.window.copy_curve": "Kurve kopieren",
    "ui.window.delete_name_with_all_its_data": "„{name}“ mit allen Eingaben löschen?",
    "ui.window.project_taken_from_datei_use_save":
        "Projekt aus „{datei}“ übernommen. Zum Speichern „Speichern unter…“ wählen.",
    "ui.window.open": "Öffnen",
    "ui.window.file_could_not_be_read_fehler": "Datei konnte nicht gelesen werden:\n{fehler}",
    "ui.window.view": "Ansicht",
    "ui.window.check_for_updates_dialog": "Nach Updates suchen…",
    "ui.window.language": "Sprache",
    "ui.window.no_name": "(ohne Namen)",
    "ui.window.error_fehler": "Fehler: {fehler}",
    # --- cmd, control, mcp (Meldungen an die KI)
    "cmd.curve_not_found_ref":
        "Kurve „{ref}“ nicht eindeutig gefunden. Vorhanden: {namen}",
    "cmd.no_curves":
        "keine",
    "cmd.file_not_found_path":
        "Datei nicht gefunden: {path}",
    "cmd.source_file_not_found_path":
        "Quelldatei nicht gefunden: {path}",
    "cmd.user_kept_unsaved_changes":
        "Der Benutzer hat das Verwerfen der ungespeicherten Änderungen abgebrochen.",
    "cmd.not_opened":
        "Nicht geöffnet (Fehler oder Abbruch im Sperr-Dialog).",
    "cmd.datei_locked_by":
        "„{datei}“ ist von {benutzer} auf {rechner} geöffnet.",
    "cmd.no_writable_file":
        "Das Projekt hat noch keine (beschreibbare) Datei: path angeben.",
    "cmd.not_saved":
        "Nicht gespeichert (Fehler oder Abbruch).",
    "cmd.format_pdf_or_png":
        "format muss pdf oder png sein.",
    "cmd.unknown_header_fields":
        "Unbekannte Kopfdaten: {falsch}. Erlaubt: {erlaubt}",
    "cmd.id_import_fixed":
        "id und import lassen sich nicht ändern.",
    "cmd.last_curve_cannot_be_deleted":
        "Die letzte Kurve lässt sich nicht löschen.",
    "cmd.undo_in_window":
        "Strg+Z im Fenster",
    "cmd.no_envelope_name":
        "Kein Körnungsband „{name}“.",
    "cmd.keys_not_changeable_here":
        "{falsch} hier nicht änderbar (Kurven: update_curve/add_curve, Bänder: set_envelope). Erlaubt: {erlaubt}",
    "cmd.not_a_mixture_name":
        "„{name}“ ist keine Mischkurve (update_curve mit art=mischung).",
    "cmd.no_usable_envelope_name":
        "Kein brauchbares Körnungsband „{name}“.",
    "cmd.source_curve_without_distribution":
        "Mindestens eine Ausgangskurve hat keine Kornverteilung.",
    "cmd.kind_one_of":
        "kind muss eines von {erlaubt} sein.",
    "cmd.project_has_no_logo":
        "Das Projekt hat kein Logo.",
    "cmd.input_mode_one_of":
        "input_mode muss eines von {erlaubt} sein.",
    "cmd.unknown_command":
        "Unbekannter Befehl „{befehl}“. Bekannt: {bekannt}",
    "control.invalid_request_e":
        "Ungültige Anfrage: {e}",
    "control.window_pid_not_responding":
        "Fenster {pid} antwortet nicht (wartet es auf eine Eingabe?).",
    "control.unknown_error":
        "unbekannter Fehler",
    "mcp.exe_not_found_next_to_pfad":
        "Kornverteilung.exe nicht gefunden neben {pfad}.",
    "mcp.started_but_not_responding":
        "Kornverteilung wurde gestartet, meldet sich aber nicht (Dialog offen?).",
    "mcp.no_unique_window_for":
        "Kein eindeutiges Fenster für „{window}“. Offen: {offen}",
    "mcp.no_window_open":
        "Kein Kornverteilung-Fenster offen.",
    "mcp.several_windows_open":
        "Mehrere Fenster offen; window angeben (pid oder Projektdatei) oder den Benutzer fragen. Offen: {offen}",
    "mcp.window_pid_projekt_n_curves":
        "pid {pid}: {projekt} ({n} Kurven{ungespeichert})",
    "mcp.unsaved_project":
        "ungespeichertes Projekt",
    "mcp.unsaved_suffix":
        ", ungespeichert",
    "mcp.no_windows":
        "keine",
}
