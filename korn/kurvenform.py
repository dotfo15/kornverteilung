"""Gezeichnete Kurve: Polygonzug, monotoner Spline oder Ausgleichspolynom in log d."""
from __future__ import annotations

import numpy as np

from .ergebnis import CurveResult
from .i18n import N_, tr
from .zahlen import fmt


# Anzeigetexte (deutsch, N_): bei der Anzeige mit tr() übersetzen
KURVENFORMEN = {"linear": N_("linear (Polygonzug)"), "spline": N_("Spline (glatt, durch alle Punkte)"),
                "polynom": N_("Polynom (Ausgleichskurve)")}


def _pchip(x, y, xs):
    """Monotone kubische Hermite-Interpolation (Fritsch-Carlson): glatt, ohne Überschwinger."""
    h = np.diff(x)
    delta = np.diff(y) / h
    n = len(x)
    m = np.zeros(n)
    m[0], m[-1] = delta[0], delta[-1]
    for k in range(1, n - 1):
        if delta[k - 1] * delta[k] > 0:
            w1, w2 = 2 * h[k] + h[k - 1], h[k] + 2 * h[k - 1]
            m[k] = (w1 + w2) / (w1 / delta[k - 1] + w2 / delta[k])
    k = np.clip(np.searchsorted(x, xs) - 1, 0, n - 2)
    t = (xs - x[k]) / h[k]
    return ((2 * t**3 - 3 * t**2 + 1) * y[k] + (t**3 - 2 * t**2 + t) * h[k] * m[k]
            + (-2 * t**3 + 3 * t**2) * y[k + 1] + (t**3 - t**2) * h[k] * m[k + 1])


def smooth_curve(d, p, form: str, grad: int, res: CurveResult):
    """Gezeichnete Kurve (log-d-Achse). Gibt (d, p) zurück; bei 'linear' die Messpunkte selbst."""
    if form == "linear" or len(d) < 3:
        return d, p
    x = np.log10(d)
    # gleiche Korngrößen zusammenfassen (x muss streng steigen)
    ux, inv = np.unique(x, return_inverse=True)
    uy = np.bincount(inv, weights=p) / np.bincount(inv)
    if len(ux) < 3:
        return d, p
    xs = np.linspace(ux[0], ux[-1], 400)
    if form == "spline":
        ys = _pchip(ux, uy, xs)
    else:  # polynom
        # Plateaus bei 100 % bzw. 0 % auf je einen Punkt kürzen, sonst verbiegen sie das Polynom
        keep = np.ones(len(ux), bool)
        top = np.nonzero(uy >= 99.95)[0]
        if len(top) > 1:
            keep[top[1:]] = False
        bot = np.nonzero(uy <= 0.05)[0]
        if len(bot) > 1:
            keep[bot[:-1]] = False
        fx, fy = ux[keep], uy[keep]
        # Plateau-Randpunkte (erster 100-%-Punkt, letzter 0-%-Punkt) stark gewichten, damit die Kurve dort ansetzt
        w = np.where((fy >= 99.95) | (fy <= 0.05), 10.0, 1.0)
        deg = max(1, min(int(grad or 3), len(fx) - 1))
        coef = np.polyfit(fx, fy, deg, w=w)
        xs = np.linspace(fx[0], fx[-1], 400)
        ys = np.maximum.accumulate(np.clip(np.polyval(coef, xs), 0, 100))  # Summenlinie muss monoton steigen
        resid = np.abs(fy - np.polyval(coef, fx)).max()
        res.curve_note = tr("Polynom Grad {grad} in log d, größte Abweichung zu den Messpunkten {abw} %",
                             grad=deg, abw=fmt(resid, 1))
        if resid > 3:
            res.warnings.append(tr("Polynom weicht bis {abw} % von Messpunkten ab", abw=fmt(resid, 1)))
        # die gekürzten Plateaupunkte außerhalb des Ausgleichsbereichs unverändert anhängen
        lo, hi = ux < fx[0], ux > fx[-1]
        xs = np.concatenate([ux[lo], xs, ux[hi]])
        ys = np.concatenate([uy[lo], ys, uy[hi]])
    return 10**xs, ys
