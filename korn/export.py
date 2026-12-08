"""PDF (Formblatt + Protokoll) und PNG schreiben, in der Sprache des Projekts (blatt_sprache).

Beide Dateien tragen Dokumentangaben: Programm und Version, Titel, Prüfungs-Nr., Bauvorhaben, Bearbeiter,
Norm, Sprache, Kurven. Im PDF als Dokumenteigenschaften (Titel, Autor, Thema, Stichwörter, Erstellt mit),
im PNG als Textfelder (Title, Author, Description, Software, Creation Time, …).
"""
from __future__ import annotations

import datetime as dt

from matplotlib.backends.backend_pdf import PdfPages

from .berechnung import calc_all
from .blatt import auto_title, draw_sheet, new_sheet_figure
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
    titel = " – ".join(x for x in (tr("Bestimmung der Korngrößenverteilung"), auto_title(project, results), nr) if x)
    thema = " – ".join(x for x in (tr("nach DIN EN ISO 17892-4"), bv) if x)
    kurven = [k.get("name") or "" for k, r in zip(project.get("kurven", []), results) if r is not None]
    stich = [x for x in (NORM, nr, bv, g("entnahmestelle"), g("entnahmetiefe"), *kurven) if x]
    return {
        "Title": titel,
        "Author": g("ausgefuehrt_durch"),
        "Subject": thema,
        "Keywords": "; ".join(stich),
        "Creator": programm(),
        "Language": current(),
        "Date": (jetzt or dt.datetime.now().astimezone()).replace(microsecond=0),
    }


def _pdf_meta(info: dict) -> dict:
    m = {k: info[k] for k in ("Title", "Author", "Subject", "Keywords", "Creator") if info[k]}
    m["Producer"] = f"{programm()} (matplotlib)"
    # in UTC: matplotlib schreibt die Zeitzone mit falschem Vorzeichen (+01:00 wird -01'00')
    m["CreationDate"] = info["Date"].astimezone(dt.timezone.utc)
    return m


def _png_meta(info: dict) -> dict:
    m = {"Title": info["Title"], "Author": info["Author"], "Description": info["Subject"],
         "Keywords": info["Keywords"], "Software": info["Creator"],
         "Creation Time": info["Date"].isoformat(), "Language": info["Language"]}
    return {k: v for k, v in m.items() if v}


def export_pdf(path, project: dict) -> None:
    # Ergebnisse tragen Texte (Arbeitsweise, Hinweise), daher auch die Berechnung in der Blattsprache
    with use(blatt_sprache(project)):
        results = calc_all(project)
        fig = new_sheet_figure()
        draw_sheet(fig, project, results)
        pages = draw_report_pages(project, results)
        info = dokument_info(project, results)
    with PdfPages(path, metadata=_pdf_meta(info)) as pdf:
        pdf.savefig(fig)
        for f in pages:
            pdf.savefig(f)


def export_png(path, project: dict, dpi=200) -> None:
    fig = new_sheet_figure()
    with use(blatt_sprache(project)):
        results = calc_all(project)
        draw_sheet(fig, project, results)
        info = dokument_info(project, results)
    fig.savefig(path, dpi=dpi, metadata=_png_meta(info))
