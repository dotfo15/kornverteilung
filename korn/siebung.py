"""Siebung: Rückstände (Masse, Summe, %, Durchgang) -> Durchgangslinie."""
from __future__ import annotations

import numpy as np

from .ergebnis import CurveResult
from .i18n import N_, tr
from .zahlen import fmt, fmt_d, num


STANDARD_SIEBE = [63, 31.5, 16, 8, 4, 2, 1, 0.5, 0.25, 0.125, 0.063]
# Anzeigetexte (deutsch, mit N_ markiert): bei der Anzeige mit tr() übersetzen
EINGABEARTEN = {"masse": N_("Rückstand je Sieb [g]"), "summe": N_("Rückstand Summe [g]"),
                "prozent": N_("Rückstand je Sieb [%]"), "durchgang": N_("Durchgang [%]")}


def calc_sieve(s: dict, res: CurveResult):
    mode = s.get("eingabe") or "masse"
    rows = [(num(a), num(b)) for a, b in s.get("siebe", [])]
    rows = [(d, m) for d, m in rows if d is not None and d > 0 and m is not None]
    if not rows:
        return None
    rows.sort(key=lambda r: -r[0])
    if any(m < 0 for _, m in rows):
        res.warnings.append(tr("Siebung: negative Werte ignoriert"))
        rows = [(d, m) for d, m in rows if m >= 0]
    if mode in ("prozent", "durchgang"):
        # Prozentwerte direkt: Bezug 100 %, Massen/Schale/Nasssiebung spielen keine Rolle
        if mode == "durchgang":
            passing = [m for _, m in rows]
            if any(b > a + 1e-9 for a, b in zip(passing, passing[1:])):
                res.warnings.append(tr("Siebung: Durchgang nimmt zu kleineren Sieben hin zu"))
            prev = 100.0
            for d, pas in rows:
                res.sieve_rows.append((d, None, prev - pas, 100 - pas, pas))
                prev = pas
        else:
            cum = 0.0
            for d, pc in rows:
                cum += pc
                res.sieve_rows.append((d, None, pc, cum, 100 - cum))
            if cum > 100.05:
                res.warnings.append(tr("Siebung: Summe der Rückstände {summe} % > 100 %", summe=fmt(cum)))
        res.sieve_info.append(tr("Eingabe: {art}", art=tr(EINGABEARTEN[mode])))
        d = np.array([r[0] for r in res.sieve_rows][::-1])
        p = np.array([r[4] for r in res.sieve_rows][::-1])
        return d, p
    if mode == "summe":
        # aufsummierte Rückstände -> Rückstand je Sieb
        conv, prev = [], 0.0
        for d, c in rows:
            if c < prev - 1e-9:
                res.warnings.append(tr("Siebung: Summe bei {d} mm kleiner als beim gröberen Sieb", d=fmt_d(d)))
            conv.append((d, max(c - prev, 0.0)))
            prev = max(prev, c)
        rows = conv
        res.sieve_info.append(tr("Eingabe: {art}", art=tr(EINGABEARTEN[mode])))
    m_ret = sum(m for _, m in rows)
    pan = num(s.get("schale")) or 0.0
    m_in = num(s.get("m_gesamt"))
    if s.get("nass"):
        if not m_in:
            res.warnings.append(tr("Nasssiebung: Trockenmasse gesamt fehlt"))
            return None
        m_tot = m_in
        wash = m_tot - m_ret - pan
        res.sieve_info.append(tr("Trockenmasse gesamt {m_gesamt} g, Summe Rückstände {m_rueck} g, "
                                 "Schale {m_schale} g, ausgewaschen {m_ausgew} g",
                                 m_gesamt=fmt(m_tot), m_rueck=fmt(m_ret), m_schale=fmt(pan), m_ausgew=fmt(wash)))
        if wash < -1e-9:
            res.warnings.append(tr("Summe der Rückstände größer als Trockenmasse gesamt"))
    else:
        m_tot = m_ret + pan
        if m_tot <= 0:
            return None
        res.sieve_info.append(tr("Summe Rückstände inkl. Schale {m} g", m=fmt(m_tot)))
        if m_in:
            loss = (m_in - m_tot) / m_in * 100
            res.sieve_info.append(tr("Trockenmasse vor Siebung {m} g, Siebverlust {verlust} %",
                                     m=fmt(m_in), verlust=fmt(loss)))
            if abs(loss) > 1.0:
                res.warnings.append(tr("Siebverlust {verlust} % (> 1 %)", verlust=fmt(loss)))
    cum = 0.0
    for d, m in rows:
        cum += m
        res.sieve_rows.append((d, m, m / m_tot * 100, cum / m_tot * 100, 100 - cum / m_tot * 100))
    d = np.array([r[0] for r in res.sieve_rows][::-1])
    p = np.array([r[4] for r in res.sieve_rows][::-1])
    return d, p
