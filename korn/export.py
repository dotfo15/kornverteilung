"""PDF (Formblatt + Protokoll) und PNG schreiben."""
from __future__ import annotations

from matplotlib.backends.backend_pdf import PdfPages

from .berechnung import calc_all
from .blatt import draw_sheet, new_sheet_figure
from .protokoll import draw_report_pages
from .version import __version__


def export_pdf(path, project: dict) -> None:
    results = calc_all(project)
    fig = new_sheet_figure()
    draw_sheet(fig, project, results)
    with PdfPages(path, metadata={"Creator": f"Kornverteilung {__version__}"}) as pdf:
        pdf.savefig(fig)
        for f in draw_report_pages(project, results):
            pdf.savefig(f)


def export_png(path, project: dict, dpi=200) -> None:
    fig = new_sheet_figure()
    draw_sheet(fig, project, calc_all(project))
    fig.savefig(path, dpi=dpi)
