"""Zahlen einlesen und für Blatt und Protokoll formatieren (Komma als Dezimalzeichen)."""
from __future__ import annotations

def num(x) -> float | None:
    """Zahl aus Eingabe (Komma oder Punkt); None bei leer/ungültig."""
    if x is None:
        return None
    if isinstance(x, (int, float)):
        return float(x)
    s = str(x).strip().replace(",", ".")
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def r_units(x: float | None, dichte: bool = False) -> float | None:
    """Aräometer-Ablesung als Dichte (1,0215 g/cm³) oder R-Wert (21,5) -> R = (ρ-1)·1000."""
    if dichte and x is not None:
        return (x - 1.0) * 1000.0
    return x


def fmt(x, nd=2) -> str:
    return "–" if x is None else f"{x:.{nd}f}".replace(".", ",")


def fmt_d(x) -> str:
    if x is None:
        return "–"
    s = f"{x:.3g}"
    if "e" in s:
        s = f"{x:.6f}".rstrip("0")
    return s.replace(".", ",")


def fmt_sci(k: float) -> str:
    m, e = f"{k:.1e}".split("e")
    return f"{m.replace('.', ',')}$\\cdot10^{{{int(e)}}}$"


def fmt_sci_plain(k: float) -> str:
    m, e = f"{k:.1e}".split("e")
    return f"{m.replace('.', ',')}e{int(e)}"


def parse_prozente(text) -> list[float]:
    """'15; 85' oder '15 85' -> [15.0, 85.0] (nur Werte zwischen 0 und 100, Komma als Dezimalzeichen)."""
    out = []
    for part in str(text or "").replace(";", " ").split():
        v = num(part)
        if v is not None and 0 < v < 100 and v not in out:
            out.append(v)
    return out
