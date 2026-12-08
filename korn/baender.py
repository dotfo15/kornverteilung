"""Körnungsbänder: Stützstellen lesen und Kurven dagegen prüfen."""
from __future__ import annotations

import numpy as np

from .ergebnis import CurveResult
from .zahlen import fmt, fmt_d, num


BAND_FARBEN = ["#4d9221", "#7b3294", "#d6604d", "#2166ac", "#8c6d31"]
BAND_LEGENDE = {"rechts unten": "lower right", "links oben": "upper left", "rechts oben": "upper right",
                "links unten": "lower left", "ohne": None}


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
        return None, "nicht prüfbar (kein gemeinsamer Korngrößenbereich)"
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
        notes.append(f"bis {fmt(over[k], 1)} % über der Obergrenze (bei d = {fmt_d(xs[k])} mm)")
    if under.max() > tol:
        k = int(under.argmax())
        notes.append(f"bis {fmt(under[k], 1)} % unter der Untergrenze (bei d = {fmt_d(xs[k])} mm)")
    ok = not notes
    txt = "liegt im Band" if ok else "außerhalb: " + ", ".join(notes)
    if x0 > bd[0] * 1.0001 or x1 < bd[-1] * 0.9999:
        txt += f" (geprüft nur {fmt_d(x0)}–{fmt_d(x1)} mm, Kurve deckt das Band nicht ganz ab)"
    return ok, txt
