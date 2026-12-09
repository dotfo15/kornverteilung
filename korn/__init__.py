"""Korngrößenverteilung (Siebung + Sedimentation) nach DIN EN ISO 17892-4.

Berechnung aus Rohdaten und Zeichnen des Formblatts. Wird von der GUI (app.py)
benutzt, lässt sich aber auch direkt aufrufen:

    uv run python -m korn projekt.korn         -> projekt.pdf

Module:
    version         Programmversion
    i18n            Übersetzungen (tr, N_, use); Texte in sprachen/
    projekt         Projektdatei (.korn) lesen und schreiben
    zahlen          Eingaben lesen, Zahlen formatieren
    ergebnis        CurveResult, Ablesen auf der Kurve
    siebung         Siebrückstände -> Durchgang
    sedimentation   Aräometer, Stokes-Gesetz
    kurvenform      Polygonzug / Spline / Polynom
    klassifikation  Bodengruppe, Frostklasse, kf, Kornkennziffer
    baender         Körnungsbänder
    mischung        Mischkurve aus Anteilen anderer Kurven
    daten           Messpunkte (CSV), Ergebnisse (JSON) und Projekt zum Einbetten
    einbetten       Einbetten in PDF/PNG, PDF/A-3, Projekt aus einem Export lesen
    anpassung       Mischungsanteile für ein Körnungsband suchen
    berechnung      calc_curve / calc_all
    darstellung     Korngrößenachse und Linienstile
    logo            Logo im Kopf
    blatt/          Formblatt (layout, kopf, diagramm, tabelle)
    protokoll       Berechnungsprotokoll
    export          PDF / PNG
    pruefung        Plausibilität importierter Werte (Summen, Lücken, Ablesungen, Bänder)
    quellen         Quelldokumente von KI-Importen (eingebettet, als PDF-Anhang), Herkunft und Prüfstatus
    sperre          Sperrdatei eines geöffneten Projekts
"""
from .version import __version__
from .baender import BAND_FARBEN, BAND_LEGENDE, BAND_LEGENDE_TEXT, band_check, band_points, band_style
from .anpassung import MAX_QUELLEN, Anpassung, fit_anteile
from .berechnung import calc_all, calc_curve, calc_quellen, ist_mischung
from .blatt import META_LEFT, META_RIGHT, auto_title, draw_sheet, new_sheet_figure
from .blatt.layout import H, W
from .darstellung import LINIEN, MARKER, XMAX, XMIN, axis_config, style
from .ergebnis import CurveResult, d_at, p_at
from .einbetten import PDFA_STUFEN, eingebettete_dateien, pdfa_stufe, projekt_aus_export
from .export import als_pdfa, daten_einbetten, export_pdf, export_png
from .i18n import SPRACHEN, N_, tr, use
from .klassifikation import (KF_VERFAHREN, bodengruppe, frostklasse, kf_value, kf_verfahren, kornkennziffer,
                             plastizitaet)
from .kurvenform import KURVENFORMEN, smooth_curve
from .logo import LOGO_EXTS, logo_array, logo_from_file
from .projekt import EXPORT_EXTS, PROJEKT_EXT, PROJEKT_FILETYPES, blatt_sprache, load_project, save_project
from .protokoll import draw_report_pages, report_lines
from .sedimentation import ARAEOMETER_FIELDS, STANDARD_ZEITEN, calc_sed, water_density, water_viscosity
from .siebung import EINGABEARTEN, STANDARD_SIEBE, calc_sieve
from .zahlen import fmt, fmt_d, fmt_sci, fmt_sci_plain, num, parse_prozente, r_units

__all__ = [
    "__version__", "SPRACHEN", "N_", "tr", "use", "blatt_sprache",
    "ARAEOMETER_FIELDS", "BAND_FARBEN", "BAND_LEGENDE", "BAND_LEGENDE_TEXT", "EINGABEARTEN", "H", "KF_VERFAHREN", "KURVENFORMEN",
    "LINIEN", "LOGO_EXTS", "MARKER", "META_LEFT", "META_RIGHT", "PROJEKT_EXT", "PROJEKT_FILETYPES", "STANDARD_SIEBE", "STANDARD_ZEITEN", "W",
    "XMAX", "XMIN", "CurveResult", "auto_title", "axis_config", "band_check", "band_points", "band_style",
    "bodengruppe", "calc_all", "calc_curve", "ist_mischung", "calc_quellen", "fit_anteile", "Anpassung", "MAX_QUELLEN", "calc_sed", "calc_sieve", "d_at", "draw_report_pages",
    "draw_sheet", "export_pdf", "export_png", "als_pdfa", "PDFA_STUFEN", "pdfa_stufe", "daten_einbetten", "eingebettete_dateien",
    "projekt_aus_export", "EXPORT_EXTS", "load_project", "save_project", "fmt", "fmt_d", "fmt_sci", "fmt_sci_plain", "frostklasse",
    "kf_value", "kf_verfahren", "kornkennziffer", "logo_array", "logo_from_file", "new_sheet_figure", "num", "p_at",
    "parse_prozente", "plastizitaet", "r_units", "report_lines", "smooth_curve", "style", "water_density",
    "water_viscosity",
]
