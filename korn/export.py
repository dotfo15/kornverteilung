"""PDF (Formblatt + Protokoll) und PNG schreiben, in der Sprache des Projekts (blatt_sprache).

Beide Dateien tragen Dokumentangaben: Programm und Version, Titel, Prüfungs-Nr., Bauvorhaben, Bearbeiter,
Norm, Sprache, Kurven. Im PDF als Dokumenteigenschaften (Titel, Autor, Thema, Stichwörter, Erstellt mit),
im PNG als Textfelder (Title, Author, Description, Software, Creation Time, …).

Standardmäßig werden Projekt, Ergebnisse (JSON) und Messpunkte (CSV) eingebettet (meta.daten_einbetten,
Vorgabe an); das PDF kann als PDF/A-3b oder PDF/A-4f geschrieben werden (meta.pdfa). Siehe daten.py und einbetten.py.
"""
from __future__ import annotations

import datetime as dt
import io
from pathlib import Path

from matplotlib.backends.backend_pdf import PdfPages

from .berechnung import calc_all
from .blatt import auto_title, draw_sheet, new_sheet_figure
from .daten import anhaenge
from .einbetten import PDFA_STUFEN, pdf_fertigstellen, pdfa_stufe, png_textfelder
from .i18n import current, tr, use
from .projekt import blatt_sprache
from .protokoll import draw_report_pages
from .version import __version__

PROGRAMM = "Kornverteilung"
NORM = "DIN EN ISO 17892-4"


def programm() -> str:
    return f"{PROGRAMM} {__version__}"


def dokument_info(project: dict, results: list, jetzt: dt.datetime | None = None) -> dict:
    """Dokumentangaben in der aktuellen Sprache (Aufruf innerhalb von use(blatt_sprache(...)))."""
    meta = project.get("meta", {})
    g = lambda k: str(meta.get(k, "") or "").strip()
    nr, bv = g("pruefungs_nr"), g("bauvorhaben")
    titel = " – ".join(x for x in (tr("common.determination_of_particle_size_distribution"), auto_title(project, results), nr) if x)
    thema = " – ".join(x for x in (tr("common.according_to_din_en_iso_17892"), bv) if x)
    kurven = [k.get("name") or "" for k, r in zip(project.get("kurven", []), results) if r is not None]
    stich = [x for x in (NORM, nr, bv, g("entnahmestelle"), g("entnahmetiefe"), *kurven) if x]
    return {
        "Title": titel,
        "Author": g("ausgefuehrt_durch"),
        "Subject": thema,
        "Keywords": "; ".join(stich),
        "Creator": programm(),
        "Producer": f"{programm()} (matplotlib, PyMuPDF)",
        "Language": current(),
        "Date": (jetzt or dt.datetime.now().astimezone()).replace(microsecond=0),
    }


def daten_einbetten(project: dict) -> bool:
    """Projekt und Ergebnisse in PDF/PNG einbetten (Vorgabe: ja)."""
    return bool((project.get("meta") or {}).get("daten_einbetten", True))


def als_pdfa(project: dict) -> str:
    """PDF/A-Stufe des Projekts: "" (Vorgabe), "3b" oder "4f"."""
    return pdfa_stufe((project.get("meta") or {}).get("pdfa"))


def _anhaenge(path, project, results, info, einbetten, quellen_getrennt=True):
    if not einbetten:
        return []
    return anhaenge(project, results, info, projekt_name=(Path(path).stem or "projekt") + ".korn",
                    quellen_getrennt=quellen_getrennt)


def _png_meta(info: dict) -> dict:
    m = {"Title": info["Title"], "Author": info["Author"], "Description": info["Subject"],
         "Keywords": info["Keywords"], "Software": info["Creator"],
         "Creation Time": info["Date"].isoformat(), "Language": info["Language"]}
    return {k: v for k, v in m.items() if v}


def export_pdf(path, project: dict, einbetten: bool | None = None, pdfa: str | bool | None = None) -> None:
    """einbetten / pdfa: None = Einstellung des Projekts; pdfa "", "3b" oder "4f" (True = "3b")."""
    einbetten = daten_einbetten(project) if einbetten is None else einbetten
    pdfa = als_pdfa(project) if pdfa is None else pdfa_stufe(pdfa)
    # Ergebnisse tragen Texte (Arbeitsweise, Hinweise), daher auch die Berechnung in der Blattsprache
    with use(blatt_sprache(project)):
        results = calc_all(project)
        fig = new_sheet_figure()
        draw_sheet(fig, project, results)
        pages = draw_report_pages(project, results)
        info = dokument_info(project, results)
    buf = io.BytesIO()
    with PdfPages(buf) as pdf:
        pdf.savefig(fig)
        for f in pages:
            pdf.savefig(f)
    pdf_fertigstellen(buf.getvalue(), path, info, _anhaenge(path, project, results, info, einbetten), pdfa)


def export_png(path, project: dict, dpi=200, einbetten: bool | None = None) -> None:
    einbetten = daten_einbetten(project) if einbetten is None else einbetten
    fig = new_sheet_figure()
    with use(blatt_sprache(project)):
        results = calc_all(project)
        draw_sheet(fig, project, results)
        info = dokument_info(project, results)
    meta = _png_meta(info) | png_textfelder(_anhaenge(path, project, results, info, einbetten, quellen_getrennt=False))
    fig.savefig(path, dpi=dpi, metadata=meta)
