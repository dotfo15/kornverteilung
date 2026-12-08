"""PDF (Formblatt + Protokoll) und PNG schreiben, in der Sprache des Projekts (blatt_sprache)."""
from __future__ import annotations

from matplotlib.backends.backend_pdf import PdfPages

from .berechnung import calc_all
from .blatt import draw_sheet, new_sheet_figure
from .i18n import use
from .projekt import blatt_sprache
from .protokoll import draw_report_pages
from .version import __version__


def export_pdf(path, project: dict) -> None:
    # Ergebnisse tragen Texte (Arbeitsweise, Hinweise), daher auch die Berechnung in der Blattsprache
    with use(blatt_sprache(project)):
        results = calc_all(project)
        fig = new_sheet_figure()
        draw_sheet(fig, project, results)
        pages = draw_report_pages(project, results)
    with PdfPages(path, metadata={"Creator": f"Kornverteilung {__version__}"}) as pdf:
        pdf.savefig(fig)
        for f in pages:
            pdf.savefig(f)


def export_png(path, project: dict, dpi=200) -> None:
    fig = new_sheet_figure()
    with use(blatt_sprache(project)):
        draw_sheet(fig, project, calc_all(project))
    fig.savefig(path, dpi=dpi)
