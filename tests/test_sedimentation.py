"""Wasserdichte, Viskosität, Stokes-Gesetz und Aräometerauswertung (DIN EN ISO 17892-4, Abschnitt 5.4)."""
from __future__ import annotations

import math

import pytest

from korn.ergebnis import CurveResult
from korn.sedimentation import G, calc_sed, water_density, water_viscosity


# Dichte von luftfreiem Wasser bei 101,325 kPa [g/cm³], auf 6 Stellen
# (Tanaka et al. 2001, Metrologia 38, 301; gleichlautend CRC Handbook of Chemistry and Physics)
@pytest.mark.parametrize("T, rho", [
    (4.0, 0.999975),
    (10.0, 0.999702),
    (20.0, 0.998207),
    (25.0, 0.997047),
    (30.0, 0.995649),
])
def test_wasserdichte_tanaka(T, rho):
    assert water_density(T) == pytest.approx(rho, abs=2e-6)


# IAPWS R12-08 (2008), Tabelle: Viskosität von Wasser bei 0,1 MPa [mPa·s]
@pytest.mark.parametrize("T, eta_mpas", [
    (10.0, 1.3059),
    (15.0, 1.1375),
    (20.0, 1.0016),
    (25.0, 0.8900),
    (30.0, 0.7972),
])
def test_viskositaet_iapws(T, eta_mpas):
    # Vogel-Gleichung: im Laborbereich 10–30 °C besser als 0,5 % gegenüber IAPWS
    assert water_viscosity(T) * 1000 == pytest.approx(eta_mpas, rel=5e-3)


AR_EINFACH = {
    # Kalibrierung so gewählt, dass die wirksame Tiefe immer H_r = 100 mm ist:
    # H1 = H2 = 100 mm (keine Abhängigkeit von R), h - V_h/A_c·10 = 10 - 10/10·10 = 0
    "kal_R1": "0", "kal_H1": "100", "kal_R2": "30", "kal_H2": "100",
    "h_birne": "10", "v_birne": "10", "a_zyl": "10", "c_m": "0",
}


def _sed(rows, **kw):
    s = {"aktiv": True, "m_d": "50", "rho_s": "2,65", "volumen": "1000", "r0": "0", "ablesungen": rows, **kw}
    res = CurveResult("t")
    out = calc_sed(s, AR_EINFACH, None, res)
    return res, out


def test_stokes_handrechnung():
    """d = sqrt(18·η·H_r / ((ρs − ρw)·g·t)), von Hand mit SI-Einheiten gerechnet."""
    res, _ = _sed([["1", "10", "20"]])           # t = 1 min, R = 10, T = 20 °C
    row = res.sed_rows[0]
    assert row["Hr"] == pytest.approx(100.0)
    eta = 1.0016e-3                               # Pa·s bei 20 °C (IAPWS)
    rho_w = 998.2067                              # kg/m³ bei 20 °C (Tanaka)
    d_m = math.sqrt(18 * eta * 0.100 / ((2650 - rho_w) * 9.81 * 60))
    assert d_m * 1000 == pytest.approx(0.04306, rel=1e-3)   # Kontrollwert der Handrechnung
    assert row["d"] == pytest.approx(d_m * 1000, rel=2e-3)


def test_durchgang_handrechnung():
    """Massenanteil kleiner d: p = 100 · ρs/(ρs − ρw) · V/m_d · (R − R0)/1000  [%]."""
    res, (d, p) = _sed([["1", "10", "20"]])
    expected = 100 * 2.65 / (2.65 - 0.9982067) * 1000 / 50 * 10 / 1000
    assert expected == pytest.approx(32.087, rel=1e-4)
    assert p[0] == pytest.approx(expected, rel=1e-5)


def test_doppelte_zeit_kleinere_korngroesse():
    """Bei gleicher Tiefe gilt d ~ 1/sqrt(t)."""
    res, (d, _) = _sed([["1", "10", "20"], ["4", "8", "20"]])
    assert d[1] == pytest.approx(d[0] / 2, rel=1e-9)


def test_temperatur_wirkt_ueber_viskositaet():
    res, (d, _) = _sed([["1", "10", "10"], ["1", "10", "30"]])
    ratio = math.sqrt(water_viscosity(30) / (2.65 - water_density(30)) / (water_viscosity(10) / (2.65 - water_density(10))))
    assert d[1] / d[0] == pytest.approx(ratio, rel=1e-9)


def test_dichteablesung_wie_r_wert():
    """Ablesung als Dichte 1,0100 g/cm³ entspricht R = 10."""
    ar = dict(AR_EINFACH, dichte=True, kal_R1="1,000", kal_R2="1,030")
    s = {"aktiv": True, "m_d": "50", "rho_s": "2,65", "r0": "1,000", "ablesungen": [["1", "1,010", "20"]]}
    res = CurveResult("t")
    calc_sed(s, ar, None, res)
    ref, _ = _sed([["1", "10", "20"]])
    assert res.sed_rows[0]["p"] == pytest.approx(ref.sed_rows[0]["p"])
    assert res.sed_rows[0]["d"] == pytest.approx(ref.sed_rows[0]["d"])


def test_wirksame_tiefe_kalibrierung():
    """H_r = H1 + (H2 − H1)/(R2 − R1)·(R + C_m − R1) + ½·(h − V_h/A_c)  (ISO 17892-4, Gl. für H_r)."""
    ar = {"kal_R1": "0", "kal_H1": "155", "kal_R2": "30", "kal_H2": "30",
          "h_birne": "140", "v_birne": "67", "a_zyl": "27,8", "c_m": "0,5"}
    s = {"aktiv": True, "m_d": "50", "rho_s": "2,65", "ablesungen": [["2", "20", "20"]]}
    res = CurveResult("t")
    calc_sed(s, ar, None, res)
    hm = 155 + (30 - 155) / 30 * (20 + 0.5 - 0)
    hr = hm + 0.5 * (140 - 67 / 27.8 * 10)
    assert hr == pytest.approx(127.53, abs=0.01)
    assert res.sed_rows[0]["Hr"] == pytest.approx(hr)


def test_bezug_auf_siebdurchgang():
    """Bezug auf Anteil < 0,063 mm aus der Siebung: Durchgang wird mit P(0,063)/100 multipliziert."""
    import numpy as np
    sieve = (np.array([0.063, 2.0]), np.array([40.0, 100.0]))
    s = {"aktiv": True, "m_d": "50", "rho_s": "2,65", "bezug_mm": "0,063", "ablesungen": [["1", "10", "20"]]}
    res = CurveResult("t")
    _, p = calc_sed(s, AR_EINFACH, sieve, res)
    ref, (_, p0) = _sed([["1", "10", "20"]])
    assert p[0] == pytest.approx(p0[0] * 0.40)


def test_fehlende_kalibrierung_warnt():
    res = CurveResult("t")
    assert calc_sed({"aktiv": True, "m_d": "50", "rho_s": "2,65"}, {}, None, res) is None
    assert any("fehlt" in w for w in res.warnings)


def test_g_konstant():
    assert G == pytest.approx(9.81)
