"""Körnungsbänder: Stützstellen lesen und Kurven dagegen prüfen."""
from __future__ import annotations

import numpy as np

from .ergebnis import CurveResult
from .i18n import N_, tr
from .zahlen import fmt, fmt_d, num


BAND_FARBEN = ["#4d9221", "#7b3294", "#d6604d", "#2166ac", "#8c6d31"]
# Gespeicherte Werte (meta.band_legende, deutsch, unverändert) -> Legendenposition für matplotlib
BAND_LEGENDE = {"rechts unten": "lower right", "links oben": "upper left", "rechts oben": "upper right",
                "links unten": "lower left", "ohne": None}
# Anzeigetexte zu den gespeicherten Werten (mit tr() übersetzen)
BAND_LEGENDE_TEXT = {"rechts unten": N_("envelope.lower_right"), "links oben": N_("envelope.upper_left"),
                     "rechts oben": N_("envelope.upper_right"), "links unten": N_("envelope.lower_left"), "ohne": N_("common.none")}


def band_style(j: int, b: dict) -> str:
    return b.get("farbe") or BAND_FARBEN[j % len(BAND_FARBEN)]


def band_points(b: dict):
    """Stützstellen eines Körnungsbands: (d, unten, oben) aufsteigend nach d.
    Leere Untergrenze = 0 %, leere Obergrenze = 100 %. None, wenn weniger als 2 Stützstellen."""
    rows = []
    for row in b.get("punkte", []):
        row = list(row) + ["", "", ""]
        d, lo, hi = num(row[0]), num(row[1]), num(row[2])
        if d is None or d <= 0 or (lo is None and hi is None):
            continue
        lo = 0.0 if lo is None else lo
        hi = 100.0 if hi is None else hi
        rows.append((d, min(lo, hi), max(lo, hi)))
    if len(rows) < 2:
        return None
    rows.sort()
    a = np.array(rows, float)
    return a[:, 0], a[:, 1], a[:, 2]


def band_check(r: CurveResult, b: dict, tol: float = 0.05):
    """Prüft, ob die gezeichnete Kurve im Band liegt (im gemeinsamen Korngrößenbereich)."""
    pts = band_points(b)
    if pts is None or len(r.curve_d) < 2:
        return None
    bd, lo, hi = pts
    cd, cp = np.asarray(r.curve_d, float), np.asarray(r.curve_p, float)
    # oberhalb des größten Siebs ist der Durchgang 100 %, wenn die Kurve dort schon 100 % erreicht
    top = cd[-1] if cp[-1] < 99.95 else max(cd[-1], bd[-1])
    x0, x1 = max(bd[0], cd[0]), min(bd[-1], top)
    if x0 >= x1:
        return None, tr("envelope.cannot_be_checked_no_common_particle")
    xs = np.concatenate([bd, cd, [x0, x1]])
    xs = np.unique(xs[(xs >= x0) & (xs <= x1)])
    lx = np.log10(xs)
    pc = np.interp(lx, np.log10(cd), cp, right=100.0)
    plo = np.interp(lx, np.log10(bd), lo)
    phi = np.interp(lx, np.log10(bd), hi)
    over, under = pc - phi, plo - pc
    notes = []
    if over.max() > tol:
        k = int(over.argmax())
        notes.append(tr("common.up_to_p_pct_above_upper", p=fmt(over[k], 1), d=fmt_d(xs[k])))
    if under.max() > tol:
        k = int(under.argmax())
        notes.append(tr("common.up_to_p_pct_below_lower", p=fmt(under[k], 1), d=fmt_d(xs[k])))
    ok = not notes
    txt = tr("envelope.within_envelope") if ok else tr("envelope.outside_abweichungen", abweichungen=", ".join(notes))
    if x0 > bd[0] * 1.0001 or x1 < bd[-1] * 0.9999:
        txt += tr("envelope.checked_only_von_bis_mm_curve", von=fmt_d(x0), bis=fmt_d(x1))
    return ok, txt
