"""Sedimentation (Aräometer): Stokes-Gesetz, Wasserdichte und -viskosität."""
from __future__ import annotations

import math

import numpy as np

from .ergebnis import CurveResult, p_at
from .i18n import N_, tr
from .zahlen import fmt, fmt_d, num, r_units


G = 9.81
STANDARD_ZEITEN = [0.5, 1, 2, 5, 15, 45, 120, 360, 1440]
# (Schlüssel, Bezeichnung als Slug (N_, bei der Anzeige mit tr() übersetzen), Vorgabe)
ARAEOMETER_FIELDS = [
    ("kal_R1", N_("sed.calibration_reading_r1"), ""),
    ("kal_H1", N_("sed.distance_mark_r1_neck_of_bulb"), ""),
    ("kal_R2", N_("sed.calibration_reading_r2"), ""),
    ("kal_H2", N_("sed.distance_mark_r2_neck_of_bulb"), ""),
    ("h_birne", N_("sed.length_of_bulb_h_mm"), ""),
    ("v_birne", N_("sed.volume_of_bulb_v_h_cm3"), ""),
    ("a_zyl", N_("sed.cross_section_of_cylinder_c_cm2"), ""),
    ("c_m", N_("sed.meniscus_correction_c_m"), "0"),
]


def water_density(T: float) -> float:
    """Dichte von luftfreiem Wasser bei 101,325 kPa [g/cm³] (Tanaka et al. 2001, Metrologia 38, 301, Gl. 1)."""
    a1, a2, a3, a4, a5 = -3.983035, 301.797, 522528.9, 69.34881, 0.999974950
    return a5 * (1.0 - (T + a1) ** 2 * (T + a2) / (a3 * (T + a4)))


def water_viscosity(T: float) -> float:
    """Dynamische Viskosität von Wasser [Pa·s] (Vogel-Gleichung)."""
    return 2.414e-5 * 10 ** (247.8 / (T + 273.15 - 140.0))


def calc_sed(s: dict, ar: dict, sieve, res: CurveResult):
    if not s.get("aktiv"):
        return None
    m_d, rho_s = num(s.get("m_d")), num(s.get("rho_s"))
    V = num(s.get("volumen")) or 1000.0
    dens = bool(ar.get("dichte"))
    R0 = r_units(num(s.get("r0")), dens) or 0.0
    R1, H1 = r_units(num(ar.get("kal_R1")), dens), num(ar.get("kal_H1"))
    R2, H2 = r_units(num(ar.get("kal_R2")), dens), num(ar.get("kal_H2"))
    h, Vh, Ac = num(ar.get("h_birne")), num(ar.get("v_birne")), num(ar.get("a_zyl"))
    Cm = num(ar.get("c_m")) or 0.0
    missing = [n for n, v in [(tr("sed.dry_mass"), m_d), (tr("sed.particle_density"), rho_s), ("R₁", R1), ("H₁", H1),
                              ("R₂", R2), ("H₂", H2), (tr("sed.bulb_length"), h), (tr("sed.bulb_volume"), Vh),
                              (tr("sed.cylinder_cross_section"), Ac)] if v is None]
    if missing:
        res.warnings.append(tr("sed.sedimentation_missing_was", was=", ".join(missing)))
        return None
    if R1 == R2 or m_d <= 0:
        res.warnings.append(tr("sed.sedimentation_calibration_dry_mass_invalid"))
        return None
    factor = 1.0
    bezug = num(s.get("bezug_mm"))
    if bezug:
        if sieve is None:
            res.warnings.append(tr("sed.sedimentation_reference_particle_size_given_but"))
        else:
            P = p_at(sieve[0], sieve[1], bezug)
            if P is None:
                res.warnings.append(tr("sed.sedimentation_passing_at_d_mm_cannot", d=fmt_d(bezug)))
            else:
                factor = P / 100
    slope = (H2 - H1) / (R2 - R1)
    res.sed_info.append(
        tr("sed.dry_mass_m_g_s_rho",
           m=fmt(m_d), rho_s=fmt(rho_s, 3), V=fmt(V, 0), R0=fmt(R0),
           bezug=tr("sed.fraction_d_mm_anteil_pct_of", d=fmt_d(bezug), anteil=fmt(factor * 100))
           if bezug else tr("sed.total_sample")))
    out_d, out_p = [], []
    for row in s.get("ablesungen", []):
        t, R, T = (num(v) for v in (list(row) + [None, None, None])[:3])
        R = r_units(R, dens)
        if t is None or R is None or T is None or t <= 0:
            continue
        Hm = H1 + slope * (R + Cm - R1)
        Hr = Hm + 0.5 * (h - Vh / Ac * 10.0)  # mm
        rho_w = water_density(T)
        eta = water_viscosity(T)
        if Hr <= 0 or rho_s <= rho_w:
            continue
        d = math.sqrt(18 * eta * Hr / 1000 / ((rho_s - rho_w) * 1000 * G * t * 60)) * 1000
        Rd = R - R0
        p_s = 100 * Rd * (V / 1000) * rho_s / (rho_s - rho_w) / m_d
        res.sed_rows.append(dict(t=t, T=T, R=R, Rd=Rd, Hr=Hr, d=d, ps=p_s, p=p_s * factor))
        out_d.append(d)
        out_p.append(p_s * factor)
    if not out_d:
        return None
    return np.array(out_d), np.array(out_p)
