"""Korngrößenachse, Bodenartenbänder und Linienstile der Kurven."""
from __future__ import annotations

XMIN, XMAX = 0.001, 100.0


# Bodenarten nach DIN EN ISO 14688-1: (Name, von, bis, Unterteilung)
FRACTIONS = [
    ("Ton", 0.001, 0.002, []),
    ("Schluff", 0.002, 0.063, [("Fein", 0.002, 0.0063), ("Mittel", 0.0063, 0.02), ("Grob", 0.02, 0.063)]),
    ("Sand", 0.063, 2.0, [("Fein", 0.063, 0.2), ("Mittel", 0.2, 0.63), ("Grob", 0.63, 2.0)]),
    ("Kies", 2.0, 63.0, [("Fein", 2.0, 6.3), ("Mittel", 6.3, 20.0), ("Grob", 20.0, 63.0)]),
    ("Steine", 63.0, XMAX, []),
]
TICKS = [0.002, 0.0063, 0.02, 0.063, 0.2, 0.63, 2, 6.3, 20, 63]


# erweiterte Achse bis 630 mm: Steine 63–200 mm, Blöcke 200–630 mm (DIN EN ISO 14688-1)
FRACTIONS_630 = FRACTIONS[:-1] + [("Steine", 63.0, 200.0, []), ("Blöcke", 200.0, 630.0, [])]
TICKS_630 = TICKS + [200]


def axis_config(meta: dict):
    """(xmax, Bodenartenbänder, Achsbeschriftungen) je nach gewählter Achslänge."""
    if str(meta.get("achse_bis", "100")) == "630":
        return 630.0, FRACTIONS_630, TICKS_630
    return XMAX, FRACTIONS, TICKS


COLORS = ["#1f3b73", "#b2182b", "#1b7837", "#e08214", "#6a3d9a", "#01665e", "#8c510a", "#c51b7d"]
LINESTYLES = ["-", "--", "-.", ":"]
MARKERS = ["o", "s", "^", "D", "v", "P", "X", "*"]
LINIEN = {"durchgezogen": "-", "gestrichelt": "--", "Strichpunkt": "-.", "gepunktet": ":"}
MARKER = {"Kreis": "o", "Quadrat": "s", "Dreieck": "^", "Raute": "D", "Dreieck unten": "v",
          "Plus": "P", "Kreuz": "X", "Stern": "*", "ohne": ""}


def style(i: int, k: dict | None = None) -> dict:
    """Linienstil für Kurve i: automatisch (Farbe, Strichart, Marker wechseln unabhängig),
    einzelne Werte durch die Kurve überschreibbar (farbe, linie, marker; leer = automatisch)."""
    st = dict(color=COLORS[i % len(COLORS)], ls=LINESTYLES[i % len(LINESTYLES)],
              marker=MARKERS[i % len(MARKERS)])
    k = k or {}
    if k.get("farbe"):
        st["color"] = k["farbe"]
    if k.get("linie") in LINIEN.values():
        st["ls"] = k["linie"]
    if k.get("marker") is not None and k.get("marker") != "auto" and k.get("marker") in MARKER.values():
        st["marker"] = k["marker"] or "None"
    return st
