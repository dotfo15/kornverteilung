"""Mischkurve aus Anteilen anderer Kurven.

Durchgang der Mischung bei Korngröße d:  P_mix(d) = Σ a_i · P_i(d) / Σ a_i
mit den Massenanteilen a_i [%] der Ausgangsböden und deren Durchgang P_i(d), abgelesen auf der
gezeichneten Kurve (log-linear). Ausgewertet an allen Korngrößen, an denen eine der Ausgangskurven
einen Messpunkt hat und alle Ausgangskurven bestimmt sind.
"""
from __future__ import annotations

import numpy as np

from .ergebnis import CurveResult, p_at
from .i18n import tr
from .zahlen import dez, fmt, fmt_d, num


def anteile(k: dict) -> list[tuple[str, float]]:
    """(Kurven-ID, Anteil) mit Anteil > 0, in der gespeicherten Reihenfolge."""
    raw = (k.get("mischung") or {}).get("anteile") or {}
    out = []
    for cid, w in raw.items():
        w = num(w)
        if w is not None and w > 0:
            out.append((str(cid), w))
    return out


def _w(x: float) -> str:
    return dez(f"{x:g}")


def mix_label(shares, quellen: dict) -> str:
    """Kurztext für die Arbeitsweise, z. B. „Mischung K1/K2 (60/40)“."""
    nrs = [tr("K{n}", n=quellen[c][0]) for c, _ in shares if c in quellen]
    ws = [_w(w) for c, w in shares if c in quellen]
    return tr("Mischung {kurven} ({anteile})", kurven="/".join(nrs), anteile="/".join(ws)) if nrs else tr("Mischung")


def calc_mix(k: dict, quellen: dict, res: CurveResult):
    """Durchgangslinie der Mischung. quellen: Kurven-ID -> (Kurvennummer, CurveResult | None).
    Rückgabe (d, p) wie calc_sieve, oder None."""
    shares = anteile(k)
    if not shares:
        res.warnings.append(tr("Mischung: keine Anteile angegeben"))
        return None
    used = []
    for cid, w in shares:
        nr, src = quellen.get(cid, (None, None))
        if nr is None:
            res.warnings.append(tr("Mischung: Ausgangskurve nicht mehr vorhanden"))
            return None
        if src is None or len(src.curve_d) < 2:
            res.warnings.append(tr("Mischung: Kurve {n} hat keine Körnungslinie", n=nr))
            return None
        used.append((nr, src, w))
    total = sum(w for *_, w in used)
    res.mix_info.append(tr("Anteile: {liste}", liste=", ".join(
        tr("Kurve {n} „{name}“ {anteil} %", n=nr, name=src.name, anteil=_w(w)) for nr, src, w in used)))
    if abs(total - 100) > 0.05:
        res.warnings.append(tr("Mischung: Anteile ergeben {summe} %, auf 100 % bezogen", summe=fmt(total, 1)))
    xs = np.unique(np.concatenate([src.d for _, src, _ in used]))
    rows = []
    for x in xs:
        ps = [p_at(src.curve_d, src.curve_p, x) for _, src, _ in used]
        if any(p is None for p in ps):
            continue
        rows.append((float(x), ps, sum(w * p for p, (*_, w) in zip(ps, used)) / total))
    if len(rows) < 2:
        res.warnings.append(tr("Mischung: kein gemeinsamer Korngrößenbereich der Ausgangskurven"))
        return None
    if rows[0][0] > xs[0] * 1.0001:
        ends = [tr("Kurve {n} endet bei {d} mm mit {p} % Durchgang", n=nr, d=fmt_d(src.curve_d[0]),
                   p=fmt(src.curve_p[0]))
                for nr, src, _ in used if p_at(src.curve_d, src.curve_p, xs[0]) is None]
        res.mix_info.append(tr("Unterhalb {d} mm nicht bestimmbar ({enden}; Verteilung darunter unbekannt).",
                               d=fmt_d(rows[0][0]), enden="; ".join(ends)))
    res.mix_cols = [tr("K{n}", n=nr) for nr, _, _ in used]
    res.mix_rows = rows
    return np.array([r[0] for r in rows]), np.array([r[2] for r in rows])
