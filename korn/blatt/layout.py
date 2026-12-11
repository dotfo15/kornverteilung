"""Blattmaße und Zeichenhilfen in mm (A4 quer, Ursprung links oben); Schrift und Hilfen aus laborkern.blatt."""
from __future__ import annotations

from laborkern.blatt.seite import WARNROT, Seite, text_mm as _text_mm, wrap_mm as _wrap_mm

W, H = 297.0, 210.0  # A4 quer, mm
SEITE = Seite(W, H)


# Rahmen des Formblatts [mm von links oben]
X0, X1, Y0 = 10.0, 287.0, 10.0
YH = Y0 + 31            # Unterkante Kopf
YP = YH + 126           # Oberkante Tabelle
ROW = 29 / 7            # Zeilenhöhe der Tabelle
YV = YP + 7 * ROW       # Zeile „Visuelle Beschreibung“
YB = YV + 4.6           # Unterkante Blatt

_fx = SEITE.fx
_fy = SEITE.fy
_line = SEITE.linie
_text = SEITE.text
_fit_text = SEITE.text_passend
_rect = SEITE.rechteck
new_sheet_figure = SEITE.figur

__all__ = ["H", "ROW", "SEITE", "W", "WARNROT", "X0", "X1", "Y0", "YB", "YH", "YP", "YV", "_fit_text", "_fx", "_fy",
           "_line", "_rect", "_text", "_text_mm", "_wrap_mm", "new_sheet_figure"]
