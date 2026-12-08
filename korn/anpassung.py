"""Mischungsanteile so wählen, dass die Mischkurve in einem Körnungsband liegt.

Die Mischung ist an jeder Korngröße linear in den Anteilen: P_mix(d) = Σ a_i · P_i(d) / 100.
Gesucht werden ganze Prozente a_i ≥ 0 mit Σ a_i = 100. Alle Kombinationen werden durchprobiert
(bei vielen Ausgangskurven erst in 2-, 5- oder 10-%-Schritten, dann um den besten Punkt in 1-%-Schritten).

Bewertung, geprüft an den Stützstellen des Bands und den Messpunkten der Ausgangskurven:
  1. kleinste Überschreitung der Grenzen (in Prozentpunkten), solange das Band nicht erreicht wird;
  2. liegt die Mischung im Band: möglichst mittig, d. h. größter kleinster Abstand zu einer Grenze,
     bezogen auf die Bandbreite an dieser Stelle (0 = auf der Grenze, 0,5 = in der Mitte).
     Stellen mit Bandbreite unter 0,5 % (z. B. 100 % / 100 % am Größtkorn) zählen nur als Bedingung.
"""
from __future__ import annotations

import itertools
import math
from dataclasses import dataclass

import numpy as np

from .baender import band_points
from .ergebnis import CurveResult, p_at
from .mischung import ergaenzte_kurven
from .i18n import tr
from .zahlen import fmt, fmt_d

MAX_QUELLEN = 6
_MAX_KOMBINATIONEN = 200_000
_TOL = 0.05


@dataclass
class Anpassung:
    anteile: list[int]      # ganze Prozente je Ausgangskurve, Summe 100
    ok: bool                # Mischung liegt im Band (an den geprüften Stellen)
    text: str
    abweichung: float       # größte Überschreitung einer Grenze [%], 0 wenn im Band
    abstand: float | None   # kleinster Abstand zu einer Grenze [%], wenn im Band


def _kombinationen(n: int, schritt: int) -> np.ndarray:
    """Alle Aufteilungen von 100 auf n Anteile in Vielfachen von schritt (Stäbe und Sterne)."""
    m = 100 // schritt
    rows = []
    for bars in itertools.combinations(range(m + n - 1), n - 1):
        edges = (-1, *bars, m + n - 1)
        rows.append([edges[i + 1] - edges[i] - 1 for i in range(n)])
    return np.array(rows, int) * schritt


def _umgebung(best: np.ndarray, schritt: int) -> np.ndarray:
    """Ganze Prozente in der Umgebung ±(schritt − 1) eines Rasterpunkts, Summe 100."""
    r = range(-(schritt - 1), schritt)
    rows = []
    for off in itertools.product(r, repeat=len(best) - 1):
        head = best[:-1] + np.array(off)
        last = 100 - head.sum()
        if head.min() >= 0 and last >= 0:
            rows.append([*head, last])
    return np.array(rows, int)


def _stellen(quellen: list[CurveResult], bd, ergaenzen: bool = True):
    """Prüfstellen im Band, an denen alle Ausgangskurven bestimmt sind, und deren Durchgang (n × k).
    ergaenzen: unvollständige Ausgangskurven oben mit 100 % schließen wie in der Mischung (mischung.py)."""
    kurven = ergaenzte_kurven(quellen, ergaenzen)
    xs = np.unique(np.concatenate([bd] + [np.asarray(q.d, float) for q in quellen]
                                  + [[dz] for *_, dz in kurven if dz]))
    xs = xs[(xs >= bd[0] * 0.9999) & (xs <= bd[-1] * 1.0001)]
    keep, P = [], []
    for x in xs:
        ps = [p_at(d, p, x) for d, p, _ in kurven]
        if all(p is not None for p in ps):
            keep.append(x)
            P.append(ps)
    return np.array(keep), np.array(P, float).T


def fit_anteile(quellen: list[CurveResult], band: dict, ergaenzen: bool = True) -> Anpassung | None:
    """Anteile der Ausgangskurven (in dieser Reihenfolge) für das Band. None, wenn das Band
    weniger als 2 Stützstellen hat; ValueError bei unbrauchbaren Ausgangskurven."""
    pts = band_points(band)
    if pts is None:
        return None
    if not quellen:
        raise ValueError(tr("keine Ausgangskurve gewählt"))
    if len(quellen) > MAX_QUELLEN:
        raise ValueError(tr("höchstens {n} Ausgangskurven", n=MAX_QUELLEN))
    for q in quellen:
        if len(q.curve_d) < 2:
            raise ValueError(tr("„{name}“ hat keine Körnungslinie", name=q.name))
    bd, lo, hi = pts
    xs, P = _stellen(quellen, bd, ergaenzen)
    if len(xs) < 2:
        raise ValueError(tr("Ausgangskurven und Band haben keinen gemeinsamen Korngrößenbereich"))
    lx = np.log10(xs)
    plo = np.interp(lx, np.log10(bd), lo)
    phi = np.interp(lx, np.log10(bd), hi)
    breit = (phi - plo) >= 0.5

    def bewerten(W):
        M = W @ P / 100.0                                        # Mischung je Kombination und Stelle
        V = np.maximum(M - phi, plo - M).max(axis=1)
        if breit.any():
            rel = np.minimum(M - plo, phi - M)[:, breit] / (phi - plo)[breit]
            R, Rm = rel.min(axis=1), rel.mean(axis=1)
        else:
            R = Rm = np.zeros(len(W))
        score = np.where(V > _TOL, 10.0 + V, -R - 1e-3 * Rm)
        return W[int(score.argmin())], M

    n = len(quellen)
    schritt = next(s for s in (1, 2, 5, 10, 20) if math.comb(100 // s + n - 1, n - 1) <= _MAX_KOMBINATIONEN)
    best, _ = bewerten(_kombinationen(n, schritt))
    if schritt > 1:
        best, _ = bewerten(_umgebung(best, schritt))

    m = best @ P / 100.0
    over, under = m - phi, plo - m
    V = float(max(over.max(), under.max(), 0.0))
    ok = V <= _TOL
    if ok:
        dist = np.minimum(m - plo, phi - m)[breit] if breit.any() else np.array([])
        abstand = float(dist.min()) if len(dist) else None
        txt = tr("Mischung liegt im Band")
        if abstand is not None:
            k = int(np.argmin(np.where(breit, np.minimum(m - plo, phi - m), np.inf)))
            txt += tr("; kleinster Abstand zu einer Grenze {abstand} % (bei d = {d} mm)", abstand=fmt(abstand, 1), d=fmt_d(xs[k]))
    else:
        abstand = None
        notes = []
        if over.max() > _TOL:
            k = int(over.argmax())
            notes.append(tr("bis {p} % über der Obergrenze (bei d = {d} mm)", p=fmt(over[k], 1), d=fmt_d(xs[k])))
        if under.max() > _TOL:
            k = int(under.argmax())
            notes.append(tr("bis {p} % unter der Untergrenze (bei d = {d} mm)", p=fmt(under[k], 1), d=fmt_d(xs[k])))
        txt = tr("Band mit diesen Ausgangskurven nicht erreichbar; beste Mischung {abweichungen}", abweichungen=", ".join(notes))
    if xs[0] > bd[0] * 1.0001 or xs[-1] < bd[-1] * 0.9999:
        txt += tr(" (geprüft nur {von}–{bis} mm, die Ausgangskurven decken das Band nicht ganz ab)",
                  von=fmt_d(xs[0]), bis=fmt_d(xs[-1]))
    return Anpassung([int(a) for a in best], ok, txt, V, abstand)
