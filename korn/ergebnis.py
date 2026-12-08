"""Ergebnis einer Kurve und Ablesen von Durchgang / Korngröße auf der Kurve."""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np


@dataclass
class CurveResult:
    name: str
    arbeitsweise: str = ""
    sieve_rows: list = field(default_factory=list)   # (d, m, %, Σ%, Durchgang%)
    sieve_info: list = field(default_factory=list)
    sed_rows: list = field(default_factory=list)     # dicts
    sed_info: list = field(default_factory=list)
    d: np.ndarray = field(default_factory=lambda: np.array([]))
    p: np.ndarray = field(default_factory=lambda: np.array([]))
    is_sieve: np.ndarray = field(default_factory=lambda: np.array([], bool))
    curve_d: np.ndarray = field(default_factory=lambda: np.array([]))  # gezeichnete Kurve
    curve_p: np.ndarray = field(default_factory=lambda: np.array([]))
    kurvenform: str = "linear"
    frost: str = "–"
    plast: tuple | None = None
    kf_alle: dict = field(default_factory=dict)
    curve_note: str = ""
    char: dict = field(default_factory=dict)
    bodengruppe: str = "–"
    kf: float | None = None
    kf_valid: bool = False
    kf_text: str = "–"
    kkz: str = "–"
    warnings: list = field(default_factory=list)
    baender: list = field(default_factory=list)      # (Bandname, ok, Text) je geprüftem Band
    mix_info: list = field(default_factory=list)     # Mischkurve: Anteile, Hinweise
    mix_cols: list = field(default_factory=list)     # Mischkurve: Spaltenköpfe der Ausgangskurven
    mix_rows: list = field(default_factory=list)     # Mischkurve: (d, [P_i], P_mix)


def p_at(d, p, x) -> float | None:
    """Durchgang [%] bei Korngröße x (log-linear interpoliert)."""
    if len(d) == 0:
        return None
    if x < d[0]:
        return 0.0 if p[0] <= 1.0 else None
    if x > d[-1]:
        return 100.0 if p[-1] >= 99.95 else None
    return float(np.interp(math.log10(x), np.log10(d), p))


def d_at(d, p, target) -> float | None:
    """Korngröße [mm] bei Durchgang target [%] (erste Überschreitung von fein nach grob)."""
    ld = np.log10(d)
    for i in range(len(d) - 1):
        p0, p1 = p[i], p[i + 1]
        if p0 <= target <= p1 and p1 > p0:
            return float(10 ** (ld[i] + (target - p0) / (p1 - p0) * (ld[i + 1] - ld[i])))
    return None
