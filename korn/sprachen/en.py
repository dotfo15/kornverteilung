"""English. Terms after the English versions of ISO 17892-4 and ISO 14688-1
(Clay, Silt, Sand, Gravel, Cobbles, Boulders; Fine/Medium/Coarse). Keys: see korn/i18n.py."""
TEXTE: dict[str, str] = {
    # --- calc
    "calc.plastic_limit_greater_than_liquid_limit": "Plastic limit greater than liquid limit",
    "calc.sedimentation": "Sedimentation",
    "calc.kf_by_verfahren_outside_its_range": "kf by {verfahren} outside its range of validity",
    "calc.wet_sieving": "Wet sieving",
    "calc.outside_name": "outside “{name}”",
    # --- class
    "class.gruppe_w_l_needed": "{gruppe} (w_L needed)",
    # --- cli
    "cli.usage_uv_run_python_m_korn": "Usage: uv run python -m korn project.korn [output.pdf]",
    # --- common
    "common.envelope_n": "Envelope {n}",
    "common.grading_envelopes": "Grading envelopes",
    "common.curve_n": "Curve {n}",
    "common.all_files": "All files",
    "common.geological_description": "Geological description",
    "common.mixture": "Mixture",
    "common.sieving": "Sieving",
    "common.sedimentation_hydrometer": "Sedimentation (hydrometer)",
    "common.up_to_p_pct_above_upper": "up to {p} % above the upper limit (at d = {d} mm)",
    "common.up_to_p_pct_below_lower": "up to {p} % below the lower limit (at d = {d} mm)",
    "common.none": "none",
    "common.dry_sieving": "Dry sieving",
    "common.determination_of_particle_size_distribution": "Determination of particle size distribution",
    "common.according_to_din_en_iso_17892": "according to DIN EN ISO 17892-4",
    "common.clay": "Clay",
    "common.silt": "Silt",
    "common.sand": "Sand",
    "common.gravel": "Gravel",
    "common.cobbles": "Cobbles",
    "common.boulders": "Boulders",
    "common.passing_pct": "Passing [%]",
    # --- curveform
    "curveform.linear_polyline": "linear (polyline)",
    "curveform.spline_smooth_through_all_points": "spline (smooth, through all points)",
    "curveform.polynomial_best_fit_curve": "polynomial (best-fit curve)",
    "curveform.polynomial_of_degree_grad_in_log":
        "Polynomial of degree {grad} in log d, largest deviation from the measured points {abw} %",
    "curveform.polynomial_deviates_up_to_abw_pct": "Polynomial deviates up to {abw} % from measured points",
    # --- envelope
    "envelope.lower_right": "lower right",
    "envelope.upper_left": "upper left",
    "envelope.upper_right": "upper right",
    "envelope.lower_left": "lower left",
    "envelope.within_envelope": "within the envelope",
    "envelope.outside_abweichungen": "outside: {abweichungen}",
    "envelope.checked_only_von_bis_mm_curve":
        " (checked only {von}–{bis} mm, the curve does not cover the whole envelope)",
    "envelope.cannot_be_checked_no_common_particle": "cannot be checked (no common particle size range)",
    # --- fit
    "fit.mixture_lies_within_envelope": "Mixture lies within the envelope",
    "fit.envelope_cannot_be_reached_with_these":
        "Envelope cannot be reached with these source curves; best mixture {abweichungen}",
    "fit.checked_only_von_bis_mm_source":
        " (checked only {von}–{bis} mm, the source curves do not cover the whole envelope)",
    "fit.no_source_curve_selected": "no source curve selected",
    "fit.at_most_n_source_curves": "at most {n} source curves",
    "fit.source_curves_and_envelope_have_no": "Source curves and envelope have no common particle size range",
    "fit.smallest_distance_to_limit_abstand_pct": "; smallest distance to a limit {abstand} % (at d = {d} mm)",
    "fit.name_has_no_grading_curve": "“{name}” has no grading curve",
    # --- logo
    "logo.format_endung_is_not_supported_formate": "Format {endung} is not supported ({formate})",
    # --- mixture
    "mixture.c_n": "C{n}",
    "mixture.mixture_kurven_anteile": "Mixture {kurven} ({anteile})",
    "mixture.proportions_liste": "Proportions: {liste}",
    "mixture.mixture_no_proportions_given": "Mixture: no proportions given",
    "mixture.mixture_proportions_add_up_to_summe": "Mixture: proportions add up to {summe} %, scaled to 100 %",
    "mixture.mixture_source_curves_have_no_common": "Mixture: source curves have no common particle size range",
    "mixture.curve_n_ends_at_d_mm": "curve {n} ends at {d} mm with {p} % passing",
    "mixture.cannot_be_determined_below_d_mm":
        "Cannot be determined below {d} mm ({enden}; distribution below unknown).",
    "mixture.mixture_cannot_be_determined_above_d": "Mixture: cannot be determined above {d} mm ({enden})",
    "mixture.mixture_source_curve_no_longer_exists": "Mixture: source curve no longer exists",
    "mixture.mixture_curve_n_has_no_grading": "Mixture: curve {n} has no grading curve",
    "mixture.mixture_assumed_100_pct_passing_at":
        "Mixture: assumed 100 % passing at {d} mm for curve {n} (coarsest point {d0} mm with {p} %)",
    "mixture.curve_n_name_anteil_pct": "Curve {n} “{name}” {anteil} %",
    # --- plot
    "plot.solid": "solid",
    "plot.dashed": "dashed",
    "plot.dash_dot": "dash-dot",
    "plot.dotted": "dotted",
    "plot.circle": "circle",
    "plot.square": "square",
    "plot.triangle": "triangle",
    "plot.diamond": "diamond",
    "plot.triangle_down": "triangle down",
    "plot.plus": "plus",
    "plot.cross": "cross",
    "plot.star": "star",
    "plot.fine": "Fine",
    "plot.medium": "Medium",
    "plot.coarse": "Coarse",
    # --- project
    "project.kornverteilung_project": "Kornverteilung project",
    "project.export_with_embedded_project_pdf_png": "Export with embedded project (PDF, PNG)",
    "project.older_projects_json": "Older projects (JSON)",
    "project.file_was_saved_by_newer_program":
        "The file was saved by a newer program version ({version}). Please update Kornverteilung (installed: "
        "{installiert}).",
    "project.file_contains_no_embedded_project_only":
        "The file contains no embedded project. Only PDF and PNG files exported by Kornverteilung with "
        "embedded data can be opened.",
    # --- report
    "report.calculation_stokes_law_d_18_h":
        "Calculation: Stokes' law, d = √(18·η·H_r / ((ρs−ρw)·g·t)); H_r = H + ½·(h − V_h/A_c); a = "
        "100·(R−R0)·V/1000·ρs/(ρs−ρw)/m_d",
    "report.t_w_t_of_water_depend":
        "η(T), ρw(T) of water depend on temperature. Sedimentation percentages converted to the total sample "
        "with the passing at the reference particle size.",
    "report.kf_beyer_c_cu_d102_hazen":
        "kf: Beyer C(Cu)·d10², Hazen 0.0116·d10², Seelheim 0.00357·d50², Mallet/Pacquant (USBR) "
        "0.0036·d20^2.3 (d in mm). Plasticity: A-line Ip = 0.73·(wL − 20).",
    "report.curve_n_name_arbeitsweise_curve_type": "Curve {n}: {name}   ({arbeitsweise}; curve type: {form})",
    "report.calculation_report_particle_size_distribution_nr":
        "Calculation report particle size distribution – {nr}   (page {seite})",
    "report.mixture_p_mix_d_cum_i": "Mixture   P_mix(d) = Σ a_i · P_i(d) / Σ a_i",
    "report.characteristic_values_read_from_drawn_curve": "Characteristic values (read from the drawn curve)",
    "report.fractions_werte": "  Fractions: {werte}",
    "report.soil_group_din_18196_gruppe_frost":
        "  Soil group DIN 18196: {gruppe}   Frost susceptibility class (ZTV E-StB 17): {frost}   Grading "
        "index (Cl Si Sa Gr Co): {kkz}",
    "report.kf_m_s_werte_on_sheet": "  kf [m/s]: {werte}   (* = on the sheet)",
    "report.notes_hinweise": "Notes: {hinweise}",
    "report.further_werte": "  further: {werte}",
    "report.below_line": "below the A-line",
    "report.above_line": "above the A-line",
    "report.plasticity_ip_ip_pct_line_at":
        "  Plasticity: Ip = {ip} %, A-line at Ip = {a_linie} % ({lage}) -> fines: {feinkorn}, {plastisch}",
    "report.grading_envelope_band_ergebnis": "  Grading envelope “{band}”: {ergebnis}",
    "report.sieve_mm": "Sieve [mm]",
    "report.retained_g": "Retained [g]",
    "report.retained_pct": "Retained [%]",
    "report.cum_retained_pct": "Σ retained [%]",
    "report.sample_pct": "a sample [%]",
    "report.total_pct": "a total [%]",
    "report.intermediate_zone_silt_clay": "intermediate zone silt/clay",
    "report.low_plasticity": "low plasticity",
    "report.intermediate_plasticity": "intermediate plasticity",
    "report.high_plasticity": "high plasticity",
    "report.outside_validity": " (outside validity)",
    "report.mixture_pct": "Mixture [%]",
    # --- sed
    "sed.calibration_reading_r1": "Calibration: reading R₁",
    "sed.distance_mark_r1_neck_of_bulb": "  Distance mark R₁ – neck of bulb H₁ [mm]",
    "sed.calibration_reading_r2": "Calibration: reading R₂",
    "sed.distance_mark_r2_neck_of_bulb": "  Distance mark R₂ – neck of bulb H₂ [mm]",
    "sed.length_of_bulb_h_mm": "Length of bulb h [mm]",
    "sed.volume_of_bulb_v_h_cm3": "Volume of bulb V_h [cm³]",
    "sed.cross_section_of_cylinder_c_cm2": "Cross-section of cylinder A_c [cm²]",
    "sed.meniscus_correction_c_m": "Meniscus correction C_m",
    "sed.dry_mass_m_g_s_rho":
        "Dry mass {m} g, ρs = {rho_s} g/cm³, V = {V} cm³, zero reading R0 = {R0}, reference: {bezug}",
    "sed.sedimentation_missing_was": "Sedimentation: missing {was}",
    "sed.sedimentation_calibration_dry_mass_invalid": "Sedimentation: calibration/dry mass invalid",
    "sed.sedimentation_reference_particle_size_given_but":
        "Sedimentation: reference particle size given, but no sieving",
    "sed.dry_mass": "dry mass",
    "sed.particle_density": "particle density",
    "sed.bulb_length": "bulb length",
    "sed.bulb_volume": "bulb volume",
    "sed.cylinder_cross_section": "cylinder cross-section",
    "sed.sedimentation_passing_at_d_mm_cannot": "Sedimentation: passing at {d} mm cannot be determined",
    "sed.fraction_d_mm_anteil_pct_of": "fraction < {d} mm = {anteil} % of the total sample",
    "sed.total_sample": "total sample",
    # --- sheet
    "sheet.percentage_by_mass_of_particles_d": "Percentage by mass a of particles < d [%]",
    "sheet.particle_size_d_mm": "Particle size d [mm]",
    "sheet.test_no": "Test no.",
    "sheet.project": "Project",
    "sheet.performed_by": "Performed by",
    "sheet.on": "on",
    "sheet.remark": "Remark",
    "sheet.sampling_point": "Sampling point",
    "sheet.station_m_right_of_axis": "Station [m right of axis]",
    "sheet.sampling_depth_m_below_ground_level": "Sampling depth [m below ground level]",
    "sheet.soil_type": "Soil type",
    "sheet.sampling_method": "Sampling method",
    "sheet.sampled_on": "Sampled on",
    "sheet.sampled_by": "Sampled by",
    "sheet.sieve_sedimentation_analysis": "Sieve / sedimentation analysis",
    "sheet.wet_dry_sieving": "Wet / dry sieving",
    "sheet.m_right_of_axis": "m right of axis",
    "sheet.m_below_ground_level": "m below ground level",
    "sheet.by": "by",
    "sheet.station": "Station",
    "sheet.sampling_depth": "Sampling depth",
    "sheet.curve_no": "Curve no.:",
    "sheet.method": "Method",
    "sheet.c_u_d_60_d_10": "$C_u = d_{60}/d_{10}$ / $C_c$ / Median",
    "sheet.soil_group_frost_class": "Soil group / frost class",
    "sheet.permeability_kf_verfahren": "Permeability kf ({verfahren})",
    "sheet.grading_index_cl_si_sa_gr": "Grading index (Cl Si Sa Gr Co)",
    "sheet.remarks": "Remarks",
    "sheet.visual_description_of_sample_according_to": "Visual description of the sample according to ISO 14688-1:",
    # --- sieve
    "sieve.retained_per_sieve_g": "Retained per sieve [g]",
    "sieve.retained_cumulative_g": "Retained cumulative [g]",
    "sieve.retained_per_sieve_pct": "Retained per sieve [%]",
    "sieve.sieving_negative_values_ignored": "Sieving: negative values ignored",
    "sieve.input_art": "Input: {art}",
    "sieve.total_dry_mass_m_gesamt_g":
        "Total dry mass {m_gesamt} g, sum retained {m_rueck} g, pan {m_schale} g, washed out {m_ausgew} g",
    "sieve.sum_retained_incl_pan_m_g": "Sum retained incl. pan {m} g",
    "sieve.wet_sieving_total_dry_mass_missing": "Wet sieving: total dry mass missing",
    "sieve.sum_of_retained_masses_larger_than": "Sum of retained masses larger than total dry mass",
    "sieve.dry_mass_before_sieving_m_g": "Dry mass before sieving {m} g, sieving loss {verlust} %",
    "sieve.sieving_passing_increases_towards_smaller_sieves": "Sieving: passing increases towards smaller sieves",
    "sieve.sieving_sum_of_retained_masses_summe": "Sieving: sum of retained masses {summe} % > 100 %",
    "sieve.sieving_cumulative_mass_at_d_mm": "Sieving: cumulative mass at {d} mm smaller than at the coarser sieve",
    "sieve.sieving_loss_verlust_pct_1_pct": "Sieving loss {verlust} % (> 1 %)",
    # --- ui
    "ui.saved": "Saved",
    "ui.colour_dialog": "Colour…",
    "ui.sample_n": "Sample {n}",
    "ui.save_as_dialog": "Save as…",
    "ui.evaluation_and_presentation": "Evaluation and presentation",
    "ui.vertical": "vertical",
    # --- ui.curve
    "ui.curve.measurement_sieving_sedimentation": "Measurement (sieving / sedimentation)",
    "ui.curve.mixture_of_other_curves": "Mixture of other curves",
    "ui.curve.name_curve_no": "Name / curve no.",
    "ui.curve.method_override": "Method (override)",
    "ui.curve.soil_classification": "Soil classification",
    "ui.curve.consistency_limits": "Consistency limits",
    "ui.curve.fines_without_w_l_w_p": "Fines without w_L/w_P",
    "ui.curve.soil_group_override": "Soil group (override)",
    "ui.curve.total_dry_mass": "Total dry mass",
    "ui.curve.required_for_wet_sieving": "required for wet sieving",
    "ui.curve.pan": "Pan",
    "ui.curve.input": "Input",
    "ui.curve.sieve_residues": "Sieve residues",
    "ui.curve.dry_mass_m_d": "Dry mass m_d",
    "ui.curve.particle_density_s": "Particle density ρ_s",
    "ui.curve.suspension_volume": "Suspension volume",
    "ui.curve.reference_grain_size": "Reference grain size",
    "ui.curve.sample_fraction_d_empty_whole_sample": "sample = fraction < d; empty = whole sample",
    "ui.curve.zero_reading_r_0": "Zero reading R_0",
    "ui.curve.readings": "Readings",
    "ui.curve.curve_shape": "Curve shape",
    "ui.curve.further_passing_values": "Further passing values",
    "ui.curve.colour": "Colour",
    "ui.curve.line": "Line",
    "ui.curve.guide_lines": "Guide lines",
    "ui.curve.total_summe_pct": "Total: {summe} %",
    "ui.curve.details": "Details",
    "ui.curve.empty_automatic": "empty = automatic",
    "ui.curve.sieve_d_mm": "Sieve d [mm]",
    "ui.curve.with_dispersant": "with dispersant",
    "ui.curve.reading_r": "Reading R'",
    "ui.curve.curve_colour": "Curve colour",
    "ui.curve.for_soil_group_with_fines_5": "for the soil group with fines > 5 %",
    "ui.curve.u_silt_t_clay_consistency_limits": "U = silt, T = clay (consistency limits take precedence)",
    "ui.curve.mass_share_of_each_component_curve":
        "Mass share of each component curve in the mixture. Empty = not included. Component curves may be "
        "hidden; mixtures cannot be components themselves.",
    "ui.curve.assumption_source_curve_whose_coarsest_point":
        "Assumption: a source curve whose coarsest point is below 100 % reaches 100 % at the next coarser "
        "sieve (of another source curve, otherwise of the R 20 standard series). Shown as a warning. When "
        "off, the mixture ends at that curve's coarsest point.",
    "ui.curve.with_pct_no_masses_pan_or": "with % no masses, pan or wet sieving",
    "ui.curve.sieve_set": "Sieve set",
    "ui.curve.polynomial_only": "(polynomial only)",
    "ui.curve.e_g_15_85_grain_size": "e.g. 15; 85 – grain size is read off",
    "ui.curve.scaled_to_100_pct": "(scaled to 100 %)",
    "ui.curve.type": "Type",
    "ui.curve.close_incomplete_source_curves_at_100": "Close incomplete source curves at 100 %",
    "ui.curve.fit_shares_to_grading_envelope_dialog": "Fit shares to a grading envelope…",
    "ui.curve.wet_sieving_fines_washed_out": "Wet sieving (fines washed out)",
    "ui.curve.sedimentation_performed": "Sedimentation performed",
    "ui.curve.show_curve": "Show curve",
    "ui.curve.degree": "Degree",
    "ui.curve.auto": "auto",
    "ui.curve.marker": "Marker",
    "ui.curve.further": "further",
    "ui.curve.horizontal": "horizontal",
    "ui.curve.no_measured_curve_yet_add_one": "No measured curve yet. Add one with “+ Curve” first.",
    # --- ui.envelopes
    "ui.envelopes.name_legend": "Name (legend)",
    "ui.envelopes.points_empty_lower_0_pct_upper": "Points (empty: lower = 0 %, upper = 100 %)",
    "ui.envelopes.lower_pct": "lower [%]",
    "ui.envelopes.upper_pct": "upper [%]",
    "ui.envelopes.envelope_colour": "Envelope colour",
    "ui.envelopes.limit_lines_from_specification_or_contract":
        "Limit lines from a specification or contract (e.g. a grading envelope). Lower and upper limit per "
        "grain size; in between they are joined linearly on the logarithmic scale.",
    "ui.envelopes.remove_envelope": "Remove envelope",
    "ui.envelopes.remove_name_with_all_its_points": "Remove “{name}” with all its points?",
    "ui.envelopes.show": "show",
    "ui.envelopes.fill_area": "fill area",
    "ui.envelopes.check_curves_against_it": "check curves against it",
    "ui.envelopes.add_envelope": "+ Envelope",
    "ui.envelopes.legend": "Legend",
    "ui.envelopes.envelope": "Envelope",
    # --- ui.fit
    "ui.fit.fit_shares_to_grading_envelope": "Fit shares to a grading envelope",
    "ui.fit.apply": "Apply",
    "ui.fit.no_grading_envelope_with_at_least":
        "No grading envelope with at least two points.\nAdd one on the “Grading envelopes” tab first.",
    "ui.fit.no_grading_curve_kurven": "No grading curve: {kurven}",
    "ui.fit.shares_are_searched_in_whole_percent":
        "Shares are searched in whole percent and checked at the envelope's points and the components' "
        "measured points; the envelope check on the test sheet still applies afterwards.",
    "ui.fit.apply_shares": "Apply shares",
    "ui.fit.no_split_keeps_mixture_fully_inside":
        "No split keeps the mixture fully inside the envelope.\nApply the best split found anyway?",
    "ui.fit.grading_envelope": "Grading envelope",
    "ui.fit.component_curves": "Component curves",
    "ui.fit.share": "Share",
    "ui.fit.close": "Close",
    # --- ui.header
    "ui.header.left": "left",
    "ui.header.right": "right",
    "ui.header.top": "top",
    "ui.header.middle": "middle",
    "ui.header.bottom": "bottom",
    "ui.header.logo_in_header": "Logo in the header",
    "ui.header.details_on_test_sheet": "Details on the test sheet",
    "ui.header.export": "Export",
    "ui.header.datei_will_now_be_used_in": "“{datei}” will now be used in new projects.",
    "ui.header.new_projects_will_now_start_without": "New projects will now start without a logo.",
    "ui.header.no_logo": "no logo",
    "ui.header.choose_logo": "Choose logo",
    "ui.header.png_jpg_gif_bmp_tiff_webp":
        "PNG, JPG, GIF, BMP, TIFF, WebP, SVG, PDF, EPS – embedded in the project file.",
    "ui.header.visual_description": "Visual description",
    "ui.header.title_empty_automatic": "Title (empty = automatic)",
    "ui.header.also_report_and_pdf_independent_of": "also report and PDF; independent of the program language",
    "ui.header.on_test_sheet_report_shows_all": "on the test sheet; the report shows all",
    "ui.header.630_cobbles_up_to_200_mm": "630: cobbles up to 200 mm, boulders above",
    "ui.header.project_measured_points_csv_and_results":
        "Project, measured points (CSV) and results (JSON); the project can be reopened from the export",
    "ui.header.pdf_3b_iso_19005_3_pdf":
        "PDF/A-3b: ISO 19005-3, PDF 1.7, widely supported. PDF/A-4f: ISO 19005-4, PDF 2.0, newer; some "
        "archive systems do not accept it yet. Both with embedded fonts and colour profile, attachments "
        "marked as source/data.",
    "ui.header.datei_unreadable": "{datei} (unreadable)",
    "ui.header.logo": "Logo",
    "ui.header.file_could_not_be_read_as": "The file could not be read as a logo:\n{fehler}",
    "ui.header.settings_could_not_be_saved_fehler": "Settings could not be saved:\n{fehler}",
    "ui.header.choose_logo_dialog": "Choose logo…",
    "ui.header.remove": "Remove",
    "ui.header.max_width": "max. width",
    "ui.header.side": "Side",
    "ui.header.use_as_default_for_new_projects": "Use as default for new projects",
    "ui.header.remarks_box_at_bottom_right": "Remarks (box at bottom right)",
    "ui.header.test_sheet_language": "Test sheet language",
    "ui.header.kf_method": "kf method",
    "ui.header.grain_size_axis_up_to": "Grain size axis up to",
    "ui.header.embed_data_in_pdf_and_png": "Embed data in PDF and PNG",
    "ui.header.pdf_archival_format": "PDF archival format",
    "ui.header.images_and_graphics": "Images and graphics",
    "ui.header.no_pdf": "no PDF/A",
    # --- ui.hydrometer
    "ui.hydrometer.calibration_and_dimensions": "Calibration and dimensions",
    "ui.hydrometer.applies_to_all_curves_readings_as":
        "Applies to all curves. Readings as R = (ρ − 1)·1000, or directly as density (tick the box).",
    "ui.hydrometer.readings_are_densities_e_g_1": "Readings are densities (e.g. 1.0215)",
    # --- ui.update
    "ui.update.release_contains_no_setup_with_checksum": "The release contains no setup with a checksum.",
    "ui.update.checksum_file_is_invalid": "The checksum file is invalid.",
    "ui.update.checksum_of_downloaded_setup_does_not":
        "The checksum of the downloaded setup does not match. The update was not installed.",
    "ui.update.install_update": "Install update",
    "ui.update.app_will_close_for_update_and":
        "The app will close for the update and restart afterwards.\n\nSave the current project first?",
    "ui.update.update_available": "Update available",
    "ui.update.updates": "Updates",
    "ui.update.this_kornverteilung_runs_from_source_code":
        "This Kornverteilung runs from source code and cannot update itself. The release page will be opened.",
    "ui.update.update_now": "Update now",
    "ui.update.no_connection_to_github_fehler": "No connection to GitHub:\n{fehler}",
    "ui.update.kornverteilung_version_is_up_to_date": "Kornverteilung {version} is up to date.",
    "ui.update.update": "Update",
    "ui.update.update_could_not_be_downloaded_fehler":
        "The update could not be downloaded:\n{fehler}\n\nThe release page will be opened.",
    "ui.update.without_token_only_public_releases_are": "Without a token only public releases are visible.",
    "ui.update.no_release_found_or_no_access": "No release found or no access (HTTP {code}).",
    "ui.update.while_repository_is_private_updates_only":
        "While the repository is private, updates only become visible once it is published.",
    "ui.update.downloading_update_version_dialog": "Downloading update {version} …",
    "ui.update.kornverteilung_version_is_available_installed_installiert":
        "Kornverteilung {version} is available (installed: {installiert}).",
    "ui.update.check_for_updates_automatically_at_startup": "Check for updates automatically at startup",
    "ui.update.open_release_page": "Open release page",
    "ui.update.skip_this_version": "Skip this version",
    "ui.update.later": "Later",
    "ui.update.changes": "Changes:",
    # --- ui.widgets
    "ui.widgets.name": "Name:",
    "ui.widgets.remove_name_from_list": "Remove “{name}” from the list?",
    "ui.widgets.overwrite_name": "Overwrite “{name}”?",
    "ui.widgets.could_not_be_saved_fehler": "Could not be saved:\n{fehler}",
    "ui.widgets.add_row": "+ Row",
    "ui.widgets.paste_from_excel": "Paste from Excel",
    "ui.widgets.clear": "Clear",
    "ui.widgets.load": "Load",
    "ui.widgets.delete": "Delete",
    # --- ui.lock
    "ui.lock.title":
        "Project already open",
    "ui.lock.held_by":
        "“{datei}” is open by {benutzer} on {rechner} since {seit} ({programm}).",
    "ui.lock.explain":
        "If both edit at the same time, whoever saves last overwrites the other's changes. Opened read-only, the project can only be saved under a new name. The lock disappears by itself as soon as the other program closes the file or exits.",
    "ui.lock.open_read_only":
        "Open read-only",
    "ui.lock.edit_anyway":
        "Edit anyway",
    "ui.lock.cancel":
        "Cancel",
    "ui.lock.read_only":
        "read-only",
    "ui.lock.not_locked":
        "not locked",
    "ui.lock.read_only_status":
        "Opened read-only. Use “Save as…” to save.",
    "ui.lock.unlocked_status":
        "⚠  Opened without lock: {benutzer} on {rechner} also has the file open.",
    "ui.lock.no_lock_status":
        "⚠  Project not locked (lock file could not be created: {fehler}).",
    "ui.lock.save_title":
        "Save",
    "ui.lock.save_while_held":
        "“{datei}” is open by {benutzer} on {rechner} since {seit} ({programm}).\n\nSave anyway? Their changes will be lost if they save afterwards.",
    "ui.lock.target_held":
        "“{datei}” is open by {benutzer} on {rechner} since {seit} ({programm}) and cannot be overwritten. Please choose another name.",
    # --- ui.recent
    "ui.recent.recent":
        "Recent",
    "ui.recent.empty":
        "(no projects yet)",
    "ui.recent.clear":
        "Clear list",
    "ui.recent.missing":
        "“{datei}” no longer exists. It is removed from the list.",
    # --- ui.recovery
    "ui.recovery.title":
        "Recover project",
    "ui.recovery.intro":
        "Kornverteilung was not closed properly. These unsaved changes were backed up:",
    "ui.recovery.explain":
        "A recovered project counts as unsaved; only “Save” writes it to the project file. “Later” keeps the copies until the next start.",
    "ui.recovery.restore":
        "Recover",
    "ui.recovery.discard":
        "Discard",
    "ui.recovery.later":
        "Later",
    "ui.recovery.saved_at":
        "backed up {zeit}",
    "ui.recovery.discard_confirm":
        "Permanently delete the backed-up changes to “{name}” from {zeit}?",
    "ui.recovery.untitled":
        "Untitled project",
    "ui.recovery.restored_status":
        "Changes from {zeit} recovered. Save to keep them.",
    # --- ui.undo
    "ui.undo.undo":
        "↶ Undo",
    "ui.undo.redo":
        "↷ Redo",
    "ui.undo.nothing_to_undo":
        "Nothing to undo.",
    "ui.undo.nothing_to_redo":
        "Nothing to redo.",
    # --- ui.unsaved
    "ui.unsaved.title":
        "Unsaved changes",
    "ui.unsaved.save_changes":
        "Save changes to “{name}”?",
    "ui.unsaved.save_failed":
        "“{datei}” could not be saved:\n{fehler}",
    # --- ui.update (Fortschritt)
    "ui.update.installing_update":
        "Installing update",
    "ui.update.connecting":
        "Connecting …",
    "ui.update.app_closes_after_download":
        "After the download, Kornverteilung closes, installs the update and restarts.",
    "ui.update.cancel_download":
        "Cancel",
    "ui.update.downloaded_of_total":
        "{geladen} of {gesamt} MB ({prozent} %)",
    "ui.update.downloaded_mb":
        "{geladen} MB downloaded",
    "ui.update.cancelling":
        "Cancelling …",
    "ui.update.starting_installation":
        "Starting installation …",
    "ui.update.download_verified":
        "Download complete, checksum verified.",
    "ui.update.app_closes_now":
        "Kornverteilung closes now and restarts after the installation.",
    "ui.update.update_cancelled":
        "Update cancelled.",
    # --- check
    "check.sieve_size_invalid":
        "Sieve without a valid size.",
    "check.sieve_size_implausible":
        "Sieve size {d} mm is implausible.",
    "check.sieve_twice":
        "Sieve {d} mm appears twice.",
    "check.value_unreadable":
        "Value at {d} mm is not a number.",
    "check.value_negative":
        "Negative value at {d} mm.",
    "check.coarsest_below_100":
        "Only {wert} % pass the coarsest sieve ({d} mm). Is a coarser sieve with 100 % missing?",
    "check.percent_over_100":
        "{wert} % at {d} mm is above 100 %.",
    "check.gap":
        "No value at {d} mm between filled sieves.",
    "check.written_sum_differs":
        "Written sum {notiert} g, the values add up to {berechnet} g (difference {differenz} g).",
    "check.written_sum_without_pan_differs":
        "Written sum without pan {notiert} g, the values add up to {berechnet} g (difference {differenz} g).",
    "check.written_loss_differs":
        "Written loss {notiert} g, calculated {berechnet} g.",
    "check.written_loss_pct_differs":
        "Written loss {notiert} %, calculated {berechnet} %.",
    "check.total_mass_missing":
        "Dry mass before sieving is missing; the sieving loss can't be checked.",
    "check.temperature_implausible":
        "Temperature {temp} °C at {t} min is implausible.",
    "check.times_not_increasing":
        "Reading time {t} min is not later than the previous one.",
    "check.reading_increases":
        "Reading at {t} min is higher than the previous one.",
    "check.percent_out_of_range":
        "{wert} % at {d} mm is outside 0–100 %.",
    "check.envelope_min_above_max":
        "At {d} mm the lower limit is above the upper limit.",
    # --- source
    "source.file_too_large":
        "“{datei}” is too large to embed (at most {mb} MB).",
    "source.unknown_ai":
        "unknown AI",
    "source.read_by_from_file_on":
        "read by {leser} from “{datei}” on {datum}",
    "source.not_embedded":
        "source not embedded",
    "source.read_by_from_description_on":
        "read by {leser} from {quelle} on {datum}",
    # --- ui.ai
    "ui.ai.status_prefix":
        "AI: {aktion} ({zeit})",
    "ui.ai.curve_added_name":
        "curve “{name}” added",
    "ui.ai.curve_changed_name":
        "curve “{name}” changed",
    "ui.ai.curve_deleted_name":
        "curve “{name}” deleted",
    "ui.ai.curve_imported_name":
        "curve “{name}” imported",
    "ui.ai.default_logo_changed":
        "default logo changed",
    "ui.ai.envelope_changed_name":
        "grading envelope “{name}” changed",
    "ui.ai.envelope_imported_name":
        "grading envelope “{name}” imported",
    "ui.ai.exported_datei":
        "“{datei}” exported",
    "ui.ai.header_changed":
        "header data changed",
    "ui.ai.hydrometer_imported_name":
        "hydrometer readings for “{name}” imported",
    "ui.ai.library_changed_name":
        "saved list “{name}” changed",
    "ui.ai.mixture_fitted_name":
        "shares of mixture “{name}” fitted",
    "ui.ai.new_project":
        "new project",
    "ui.ai.opened_datei":
        "“{datei}” opened",
    "ui.ai.project_changed":
        "project changed",
    "ui.ai.saved_datei":
        "“{datei}” saved",
    "ui.ai.source_attached_name":
        "source attached to “{name}”",
    "ui.ai.history_entry":
        "{zeit}  {aktion}",
    "ui.ai.history_title":
        "AI actions in this window ({n})",
    # --- ui.ai_import
    "source.unchecked_ai_import":
        "unchecked AI import",
    "source.checked_by_on":
        "checked by {von} on {datum}",
    "source.report_ai_import":
        "AI import: {notiz}; {status}",
    "source.report_flagged":
        "  Flagged: {text}",
    "source.sheet_unchecked_kurven":
        "* Unchecked AI import: {kurven}",
    "ui.ai_import.title":
        "AI import",
    "ui.ai_import.unchecked_compare":
        "Unchecked: compare the values with the source, then click “Checked”. Until then the curve is marked on the sheet.",
    "ui.ai_import.unchecked_compare_envelope":
        "Unchecked: compare the limits with the source, then click “Checked”. Until then the envelope is marked on the sheet.",
    "ui.ai_import.flagged":
        "Flagged",
    "ui.ai_import.mark_checked":
        "Checked",
    "ui.ai_import.mark_unchecked":
        "Withdraw check",
    "ui.ai_import.open_source":
        "Open source",
    "ui.ai_import.attach_source":
        "Attach source…",
    "ui.ai_import.replace_source":
        "Attach another source…",
    "ui.ai_import.choose_source":
        "Choose source document",
    "ui.ai_import.scans_and_pdf":
        "Scans and PDF",
    "ui.ai_import.all_files":
        "All files",
    # --- ui.update (pre-release)
    "ui.update.pre_release":
        "Pre-release",
    "ui.update.pre_release_available":
        "Pre-release available",
    "ui.update.pre_release_version_is_available_installed":
        "Pre-release {version} is available (installed: {installiert}).",
    "ui.update.pre_release_warning":
        "A pre-release is meant for testing and may contain errors. Projects saved with it may not open in older versions. Pre-releases are only offered by “Check for updates…”, never at startup.",
    "ui.update.really_install_pre_release":
        "Really install pre-release {version}?\n\nIt replaces the installed version {installiert}. To go back to a stable version, run its setup from the release page.",
    # --- ui.update (choice)
    "ui.update.choose_version_installed":
        "Which version should be installed? (installed: {installiert})",
    "ui.update.choice_stable":
        "Version {version} (stable)",
    "ui.update.choice_pre_release":
        "Pre-release {version} (for testing)",
    # --- ui.window
    "ui.window.test_sheet": "Test sheet",
    "ui.window.calculation_report": "Calculation report",
    "ui.window.this_curve": "this curve",
    "ui.window.grain_size_distribution": "Grain size distribution",
    "ui.window.header": "Header",
    "ui.window.hydrometer": "Hydrometer",
    "ui.window.particle_size_distribution": "Particle size distribution",
    "ui.window.delete_curve": "Delete curve",
    "ui.window.please_select_tab_of_curve_to": "Please select the tab of the curve to delete first.",
    "ui.window.last_curve_cannot_be_deleted": "The last curve cannot be deleted.",
    "ui.window.it_is_component_of_kurven_its": "It is a component of {kurven}; its share there will be dropped.",
    "ui.window.pdf_saved_datei": "PDF saved: {datei}",
    "ui.window.png_saved_datei": "PNG saved: {datei}",
    "ui.window.new": "New",
    "ui.window.open_dialog": "Open…",
    "ui.window.save": "Save",
    "ui.window.export_pdf_dialog": "Export PDF…",
    "ui.window.export_png_dialog": "Export PNG…",
    "ui.window.add_curve": "+ Curve",
    "ui.window.copy_curve": "Copy curve",
    "ui.window.delete_name_with_all_its_data": "Delete “{name}” with all its data?",
    "ui.window.project_taken_from_datei_use_save": "Project taken from “{datei}”. Use “Save as…” to save it.",
    "ui.window.open": "Open",
    "ui.window.file_could_not_be_read_fehler": "The file could not be read:\n{fehler}",
    "ui.window.view": "View",
    "ui.window.check_for_updates_dialog": "Check for updates…",
    "ui.window.language": "Language",
    "ui.window.no_name": "(no name)",
    "ui.window.error_fehler": "Error: {fehler}",
    # --- cmd, control, mcp (messages to the AI)
    "cmd.curve_not_found_ref":
        "Curve “{ref}” not found or not unique. Available: {namen}",
    "cmd.no_curves":
        "none",
    "cmd.file_not_found_path":
        "File not found: {path}",
    "cmd.source_file_not_found_path":
        "Source file not found: {path}",
    "cmd.user_kept_unsaved_changes":
        "The user cancelled discarding the unsaved changes.",
    "cmd.not_opened":
        "Not opened (error, or cancelled in the lock dialog).",
    "cmd.datei_locked_by":
        "“{datei}” is open by {benutzer} on {rechner}.",
    "cmd.no_writable_file":
        "The project has no (writable) file yet: give path.",
    "cmd.not_saved":
        "Not saved (error or cancelled).",
    "cmd.format_pdf_or_png":
        "format must be pdf or png.",
    "cmd.unknown_header_fields":
        "Unknown header fields: {falsch}. Allowed: {erlaubt}",
    "cmd.id_import_fixed":
        "id and import cannot be changed.",
    "cmd.last_curve_cannot_be_deleted":
        "The last curve cannot be deleted.",
    "cmd.undo_in_window":
        "Ctrl+Z in the window",
    "cmd.no_envelope_name":
        "No grading envelope “{name}”.",
    "cmd.keys_not_changeable_here":
        "{falsch} cannot be changed here (curves: update_curve/add_curve, envelopes: set_envelope). Allowed: {erlaubt}",
    "cmd.not_a_mixture_name":
        "“{name}” is not a mixture curve (update_curve with art=mischung).",
    "cmd.no_usable_envelope_name":
        "No usable grading envelope “{name}”.",
    "cmd.source_curve_without_distribution":
        "At least one source curve has no particle size distribution.",
    "cmd.kind_one_of":
        "kind must be one of {erlaubt}.",
    "cmd.project_has_no_logo":
        "The project has no logo.",
    "cmd.input_mode_one_of":
        "input_mode must be one of {erlaubt}.",
    "cmd.unknown_command":
        "Unknown command “{befehl}”. Known: {bekannt}",
    "control.invalid_request_e":
        "Invalid request: {e}",
    "control.window_pid_not_responding":
        "Window {pid} does not respond (is it waiting for input?).",
    "control.unknown_error":
        "unknown error",
    "mcp.exe_not_found_next_to_pfad":
        "Kornverteilung.exe not found next to {pfad}.",
    "mcp.started_but_not_responding":
        "Kornverteilung was started but does not respond (dialog open?).",
    "mcp.no_unique_window_for":
        "No unique window for “{window}”. Open: {offen}",
    "mcp.no_window_open":
        "No Kornverteilung window open.",
    "mcp.several_windows_open":
        "Several windows open; give window (pid or project file) or ask the user. Open: {offen}",
    "mcp.window_pid_projekt_n_curves":
        "pid {pid}: {projekt} ({n} curves{ungespeichert})",
    "mcp.unsaved_project":
        "unsaved project",
    "mcp.unsaved_suffix":
        ", unsaved",
    "mcp.no_windows":
        "none",
}
