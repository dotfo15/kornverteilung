"""Mischkurve aus Anteilen anderer Kurven.

Durchgang der Mischung bei Korngröße d:  P_mix(d) = Σ a_i · P_i(d) / Σ a_i
mit den Massenanteilen a_i [%] der Ausgangsböden und deren Durchgang P_i(d), abgelesen auf der
gezeichneten Kurve (log-linear). Ausgewertet an allen Korngrößen, an denen eine der Ausgangskurven
einen Messpunkt hat und alle Ausgangskurven bestimmt sind.

Unvollständige Ausgangskurven (gröbster Punkt unter 100 % Durchgang) sind oberhalb davon unbestimmt.
Mit mischung.ergaenzen (Vorgabe: ja) gilt für sie die Annahme 100 % Durchgang beim nächstgröberen Sieb:
dem nächstgröberen Sieb einer anderen Ausgangskurve, sonst dem nächsten Sieb der Normreihe R 20
(ISO 3310-1 / ISO 565). Die Annahme wird als Warnung ausgegeben.
"""
from __future__ import annotations

import numpy as np

from .ergebnis import CurveResult, p_at
from .i18n import tr
from .zahlen import dez, fmt, fmt_d, num


# Normreihe R 20 der Prüfsiebe (ISO 3310-1 / ISO 565), Nennweiten je Dekade
_R20 = (1, 1.12, 1.25, 1.4, 1.6, 1.8, 2, 2.24, 2.5, 2.8, 3.15, 3.55, 4, 4.5, 5, 5.6, 6.3, 7.1, 8, 9)


def naechstes_normsieb(d: float) -> float:
    """Kleinste Nennweite der Reihe R 20, die größer als d ist."""
    dek = 10.0 ** np.floor(np.log10(d))
    for f in (1, 10):
        for r in _R20:
            w = round(r * dek * f, 6)
            if w > d * 1.0001:
                return w
    return d * 1.12


def ergaenzen(k: dict) -> bool:
    """Unvollständige Ausgangskurven oben mit 100 % schließen (Vorgabe: ja)."""
    return bool((k.get("mischung") or {}).get("ergaenzen", True))


def ergaenzte_kurven(quellen: list[CurveResult], schliessen: bool = True):
    """Körnungslinien der Ausgangskurven für die Mischung: [(d, p, d_annahme | None)].
    Mit schliessen bekommt eine Kurve, deren gröbster Punkt unter 100 % liegt, einen Punkt
    (d_annahme, 100 %) beim nächstgröberen Sieb (andere Ausgangskurve, sonst Normreihe R 20)."""
    alle_d = np.unique(np.concatenate([np.asarray(q.d, float) for q in quellen])) if quellen else np.array([])
    out = []
    for q in quellen:
        d, p = np.asarray(q.curve_d, float), np.asarray(q.curve_p, float)
        if not schliessen or len(d) == 0 or p[-1] >= 99.95:
            out.append((d, p, None))
            continue
        groeber = alle_d[alle_d > d[-1] * 1.0001]
        dz = float(groeber[0]) if len(groeber) else naechstes_normsieb(float(d[-1]))
        out.append((np.append(d, dz), np.append(p, 100.0), dz))
    return out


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
    kurven = ergaenzte_kurven([src for _, src, _ in used], ergaenzen(k))
    for (nr, src, _), (_, _, dz) in zip(used, kurven):
        if dz is not None:
            res.warnings.append(tr("Mischung: Annahme 100 % Durchgang bei {d} mm für Kurve {n} (gröbster Punkt "
                                   "{d0} mm mit {p} %)", d=fmt_d(dz), n=nr, d0=fmt_d(src.curve_d[-1]),
                                   p=fmt(src.curve_p[-1], 1)))
    xs = np.unique(np.concatenate([src.d for _, src, _ in used] + [[dz] for *_, dz in kurven if dz]))
    rows = []
    for x in xs:
        ps = [p_at(d, p, x) for d, p, _ in kurven]
        if any(p is None for p in ps):
            continue
        rows.append((float(x), ps, sum(w * p for p, (*_, w) in zip(ps, used)) / total))
    if len(rows) < 2:
        res.warnings.append(tr("Mischung: kein gemeinsamer Korngrößenbereich der Ausgangskurven"))
        return None
    if rows[0][0] > xs[0] * 1.0001:
        ends = [tr("Kurve {n} endet bei {d} mm mit {p} % Durchgang", n=nr, d=fmt_d(src.curve_d[0]),
                   p=fmt(src.curve_p[0], 1))
                for (nr, src, _), (d, p, _) in zip(used, kurven) if p_at(d, p, xs[0]) is None]
        res.mix_info.append(tr("Unterhalb {d} mm nicht bestimmbar ({enden}; Verteilung darunter unbekannt).",
                               d=fmt_d(rows[0][0]), enden="; ".join(ends)))
    if rows[-1][0] < xs[-1] / 1.0001:
        ends = [tr("Kurve {n} endet bei {d} mm mit {p} % Durchgang", n=nr, d=fmt_d(src.curve_d[-1]),
                   p=fmt(src.curve_p[-1], 1))
                for (nr, src, _), (d, p, _) in zip(used, kurven) if p_at(d, p, xs[-1]) is None]
        res.warnings.append(tr("Mischung: oberhalb {d} mm nicht bestimmbar ({enden})",
                               d=fmt_d(rows[-1][0]), enden="; ".join(ends)))
    res.mix_cols = [tr("K{n}", n=nr) for nr, _, _ in used]
    res.mix_rows = rows
    return np.array([r[0] for r in rows]), np.array([r[2] for r in rows])
