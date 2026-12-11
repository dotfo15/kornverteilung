"""Zahlen einlesen und formatieren (laborkern.zahlen) und Eigenes von Kornverteilung."""
from __future__ import annotations

from laborkern.zahlen import dez, fmt, fmt_d, fmt_sci, fmt_sci_plain, num

__all__ = ["dez", "fmt", "fmt_d", "fmt_sci", "fmt_sci_plain", "num", "parse_prozente", "r_units"]


def r_units(x: float | None, dichte: bool = False) -> float | None:
    """Aräometer-Ablesung als Dichte (1,0215 g/cm³) oder R-Wert (21,5) -> R = (ρ-1)·1000."""
    if dichte and x is not None:
        return (x - 1.0) * 1000.0
    return x


def parse_prozente(text) -> list[float]:
    """'15; 85' oder '15 85' -> [15.0, 85.0] (nur Werte zwischen 0 und 100, Komma als Dezimalzeichen)."""
    out = []
    for part in str(text or "").replace(";", " ").split():
        v = num(part)
        if v is not None and 0 < v < 100 and v not in out:
            out.append(v)
    return out
