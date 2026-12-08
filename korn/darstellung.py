"""Korngrößenachse, Bodenartenbänder und Linienstile der Kurven."""
from __future__ import annotations

from .i18n import N_

XMIN, XMAX = 0.001, 100.0


# Bodenarten nach DIN EN ISO 14688-1: (Name, von, bis, Unterteilung); Namen als Slugs (N_), beim Zeichnen tr()
FRACTIONS = [
    (N_("common.clay"), 0.001, 0.002, []),
    (N_("common.silt"), 0.002, 0.063, [(N_("plot.fine"), 0.002, 0.0063), (N_("plot.medium"), 0.0063, 0.02), (N_("plot.coarse"), 0.02, 0.063)]),
    (N_("common.sand"), 0.063, 2.0, [(N_("plot.fine"), 0.063, 0.2), (N_("plot.medium"), 0.2, 0.63), (N_("plot.coarse"), 0.63, 2.0)]),
    (N_("common.gravel"), 2.0, 63.0, [(N_("plot.fine"), 2.0, 6.3), (N_("plot.medium"), 6.3, 20.0), (N_("plot.coarse"), 20.0, 63.0)]),
    (N_("common.cobbles"), 63.0, XMAX, []),
]
TICKS = [0.002, 0.0063, 0.02, 0.063, 0.2, 0.63, 2, 6.3, 20, 63]


# erweiterte Achse bis 630 mm: Steine 63–200 mm, Blöcke 200–630 mm (DIN EN ISO 14688-1)
FRACTIONS_630 = FRACTIONS[:-1] + [(N_("common.cobbles"), 63.0, 200.0, []), (N_("common.boulders"), 200.0, 630.0, [])]
TICKS_630 = TICKS + [200]


def axis_config(meta: dict):
    """(xmax, Bodenartenbänder, Achsbeschriftungen) je nach gewählter Achslänge."""
    if str(meta.get("achse_bis", "100")) == "630":
        return 630.0, FRACTIONS_630, TICKS_630
    return XMAX, FRACTIONS, TICKS


COLORS = ["#1f3b73", "#b2182b", "#1b7837", "#e08214", "#6a3d9a", "#01665e", "#8c510a", "#c51b7d"]
LINESTYLES = ["-", "--", "-.", ":"]
MARKERS = ["o", "s", "^", "D", "v", "P", "X", "*"]
# Schlüssel sind Slugs (N_): bei der Anzeige mit tr() übersetzen; gespeichert werden die Werte
LINIEN = {N_("plot.solid"): "-", N_("plot.dashed"): "--", N_("plot.dash_dot"): "-.", N_("plot.dotted"): ":"}
MARKER = {N_("plot.circle"): "o", N_("plot.square"): "s", N_("plot.triangle"): "^", N_("plot.diamond"): "D", N_("plot.triangle_down"): "v",
          N_("plot.plus"): "P", N_("plot.cross"): "X", N_("plot.star"): "*", N_("common.none"): ""}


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
