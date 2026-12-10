"""Blattmaße, Schrift und Zeichenhilfen in mm (A4 quer, Ursprung links oben)."""
from __future__ import annotations

from matplotlib import rcParams
from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties
from matplotlib.lines import Line2D
from matplotlib.textpath import TextPath

WARNROT = "#c00000"   # ungeprüfter KI-Import (Kurvenname, Bandlegende, Fußnote)

rcParams["font.family"] = ["Arial", "Liberation Sans", "DejaVu Sans"]
rcParams["mathtext.default"] = "regular"
rcParams["pdf.fonttype"] = 42
# matplotlib 3.11 bemisst die Größe der Schrift-Teilmengen im PDF nach ps.fonttype: bei 3 (Standard)
# kommen Zeichen über U+00FF (z. B. „–“) in eine zweite Teilmenge, deren erstes Zeichen den Code 0 hat.
# Code 0 ist in PDF/A dem .notdef-Glyph vorbehalten (ISO 19005-3, 6.2.11.8), veraPDF lehnt das ab.
rcParams["ps.fonttype"] = 42


W, H = 297.0, 210.0  # A4 quer, mm


# Rahmen des Formblatts [mm von links oben]
X0, X1, Y0 = 10.0, 287.0, 10.0
YH = Y0 + 31            # Unterkante Kopf
YP = YH + 126           # Oberkante Tabelle
ROW = 29 / 7            # Zeilenhöhe der Tabelle
YV = YP + 7 * ROW       # Zeile „Visuelle Beschreibung“
YB = YV + 4.6           # Unterkante Blatt


def _fx(x): return x / W


def _fy(y): return 1 - y / H


def _line(fig, x0, y0, x1, y1, lw=0.8, color="k", **kw):
    fig.add_artist(Line2D([_fx(x0), _fx(x1)], [_fy(y0), _fy(y1)], transform=fig.transFigure,
                          color=color, lw=lw, **kw))


def _text(fig, x, y, s, size=8.5, ha="left", va="center", **kw):
    if s:
        fig.text(_fx(x), _fy(y), s, fontsize=size, ha=ha, va=va, **kw)


def _text_mm(s: str, size: float) -> float:
    """Breite eines Textes in mm (ohne Renderer, über den Textpfad)."""
    if not s:
        return 0.0
    w = TextPath((0, 0), s, size=size, prop=FontProperties(family=rcParams["font.family"])).get_extents().width
    return w * 25.4 / 72


def _wrap_mm(s: str, max_mm: float, size: float) -> list[str]:
    """Text wortweise auf Zeilen von höchstens max_mm umbrechen."""
    lines, cur = [], ""
    for word in s.split():
        t = f"{cur} {word}".strip()
        if cur and _text_mm(t, size) > max_mm:
            lines.append(cur)
            cur = word
        else:
            cur = t
    return lines + ([cur] if cur else [])


def _fit_text(fig, x, y, s, max_mm, size=8.5, min_size=7.0, ha="left"):
    """Benutzertext; wird verkleinert und notfalls mit … gekürzt, damit er in max_mm passt."""
    s = str(s or "")
    if not s or max_mm <= 0:
        return
    w = _text_mm(s, size)
    if w > max_mm:
        size = max(min_size, size * max_mm / w)
        while len(s) > 1 and _text_mm(s, size) > max_mm:
            s = s[:-2] + "…"
    fig.text(_fx(x), _fy(y), s, fontsize=size, ha=ha, va="center", parse_math=False)


def _rect(x0, y0, x1, y1):
    return [_fx(x0), _fy(y1), (x1 - x0) / W, (y1 - y0) / H]


def new_sheet_figure() -> Figure:
    return Figure(figsize=(W / 25.4, H / 25.4))
