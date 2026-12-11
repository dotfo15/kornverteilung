"""Daten in PDF und PNG einbetten und wieder auslesen; PDF/A-3b oder PDF/A-4f (laborkern.einbetten).

Beim Öffnen eines Exports holt quellen.aus_export getrennt eingebettete Quelldokumente ins Projekt zurück.
"""
from __future__ import annotations

from laborkern import einbetten as _lk
from laborkern.einbetten import (PDFA_STUFEN, SRGB_NAME, eingebettete_dateien, pdf_fertigstellen, pdfa_stufe,
                                 png_textfelder)

PNG_PROJEKT = "Kornverteilung-Projekt"
PNG_DATEN = "Kornverteilung-Ergebnisse"

__all__ = ["PDFA_STUFEN", "PNG_DATEN", "PNG_PROJEKT", "SRGB_NAME", "eingebettete_dateien", "pdf_fertigstellen",
           "pdfa_stufe", "png_textfelder", "projekt_aus_export"]


def projekt_aus_export(path) -> dict | None:
    """Das eingebettete Projekt eines exportierten PDF oder PNG, sonst None."""
    from .quellen import aus_export
    return _lk.projekt_aus_export(path, aus_export)
