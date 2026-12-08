"""Siebung: Rückstände (Masse, Summe, %, Durchgang) -> Durchgangslinie."""
from __future__ import annotations

import numpy as np

from .ergebnis import CurveResult
from .i18n import N_, tr
from .zahlen import fmt, fmt_d, num


STANDARD_SIEBE = [63, 31.5, 16, 8, 4, 2, 1, 0.5, 0.25, 0.125, 0.063]
# Anzeigetexte als Slugs (N_): bei der Anzeige mit tr() übersetzen
EINGABEARTEN = {"masse": N_("sieve.retained_per_sieve_g"), "summe": N_("sieve.retained_cumulative_g"),
                "prozent": N_("sieve.retained_per_sieve_pct"), "durchgang": N_("common.passing_pct")}


def calc_sieve(s: dict, res: CurveResult):
    mode = s.get("eingabe") or "masse"
    rows = [(num(a), num(b)) for a, b in s.get("siebe", [])]
    rows = [(d, m) for d, m in rows if d is not None and d > 0 and m is not None]
    if not rows:
        return None
    rows.sort(key=lambda r: -r[0])
    if any(m < 0 for _, m in rows):
        res.warnings.append(tr("sieve.sieving_negative_values_ignored"))
        rows = [(d, m) for d, m in rows if m >= 0]
    if mode in ("prozent", "durchgang"):
        # Prozentwerte direkt: Bezug 100 %, Massen/Schale/Nasssiebung spielen keine Rolle
        if mode == "durchgang":
            passing = [m for _, m in rows]
            if any(b > a + 1e-9 for a, b in zip(passing, passing[1:])):
                res.warnings.append(tr("sieve.sieving_passing_increases_towards_smaller_sieves"))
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
                res.warnings.append(tr("sieve.sieving_sum_of_retained_masses_summe", summe=fmt(cum)))
        res.sieve_info.append(tr("sieve.input_art", art=tr(EINGABEARTEN[mode])))
        d = np.array([r[0] for r in res.sieve_rows][::-1])
        p = np.array([r[4] for r in res.sieve_rows][::-1])
        return d, p
    if mode == "summe":
        # aufsummierte Rückstände -> Rückstand je Sieb
        conv, prev = [], 0.0
        for d, c in rows:
            if c < prev - 1e-9:
                res.warnings.append(tr("sieve.sieving_cumulative_mass_at_d_mm", d=fmt_d(d)))
            conv.append((d, max(c - prev, 0.0)))
            prev = max(prev, c)
        rows = conv
        res.sieve_info.append(tr("sieve.input_art", art=tr(EINGABEARTEN[mode])))
    m_ret = sum(m for _, m in rows)
    pan = num(s.get("schale")) or 0.0
    m_in = num(s.get("m_gesamt"))
    if s.get("nass"):
        if not m_in:
            res.warnings.append(tr("sieve.wet_sieving_total_dry_mass_missing"))
            return None
        m_tot = m_in
        wash = m_tot - m_ret - pan
        res.sieve_info.append(tr("sieve.total_dry_mass_m_gesamt_g",
                                 m_gesamt=fmt(m_tot), m_rueck=fmt(m_ret), m_schale=fmt(pan), m_ausgew=fmt(wash)))
        if wash < -1e-9:
            res.warnings.append(tr("sieve.sum_of_retained_masses_larger_than"))
    else:
        m_tot = m_ret + pan
        if m_tot <= 0:
            return None
        res.sieve_info.append(tr("sieve.sum_retained_incl_pan_m_g", m=fmt(m_tot)))
        if m_in:
            loss = (m_in - m_tot) / m_in * 100
            res.sieve_info.append(tr("sieve.dry_mass_before_sieving_m_g",
                                     m=fmt(m_in), verlust=fmt(loss)))
            if abs(loss) > 1.0:
                res.warnings.append(tr("sieve.sieving_loss_verlust_pct_1_pct", verlust=fmt(loss)))
    cum = 0.0
    for d, m in rows:
        cum += m
        res.sieve_rows.append((d, m, m / m_tot * 100, cum / m_tot * 100, 100 - cum / m_tot * 100))
    d = np.array([r[0] for r in res.sieve_rows][::-1])
    p = np.array([r[4] for r in res.sieve_rows][::-1])
    return d, p
