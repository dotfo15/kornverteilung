"""Formblatt zeichnen: Rahmen, Kopf, Diagramm, Tabelle."""
from __future__ import annotations

from matplotlib.figure import Figure

from .diagramm import draw_diagram
from .kopf import META_LEFT, META_RIGHT, auto_title, draw_header
from .layout import H, W, X0, X1, Y0, YB, YH, YP, YV, _line, new_sheet_figure
from .tabelle import draw_table

__all__ = ["META_LEFT", "META_RIGHT", "W", "H", "auto_title", "draw_sheet", "new_sheet_figure"]


def draw_sheet(fig: Figure, project: dict, results: list) -> None:
    fig.clear()
    for a in [(X0, Y0, X1, Y0), (X0, YB, X1, YB), (X0, Y0, X0, YB), (X1, Y0, X1, YB),
              (X0, YH, X1, YH), (X0, YP, X1, YP), (X0, YV, X1, YV)]:
        _line(fig, *a)
    draw_header(fig, project, results)
    draw_diagram(fig, project, results)
    draw_table(fig, project, results)
