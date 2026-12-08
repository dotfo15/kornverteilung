"""Referenzfälle aus: LfULG Sachsen, „UK32 – Programmdokumentation“ (Berechnung von kf-Werten aus
Körnungslinien), Rechenbeispiele S. 19, 20, 27 und 29.

Wichtiger Unterschied: UK32 liest d10/d20/… durch lineare Interpolation in d zwischen den Sieben ab.
Kornverteilung interpoliert log-linear, wie es das halblogarithmische Körnungsdiagramm vorgibt
(DIN EN ISO 17892-4). Die Kennkorngrößen weichen deshalb um einige Prozent ab. Geprüft wird daher:
  1. die Übertragung der Beispieldaten (lineare Ablesung reproduziert die UK32-Werte),
  2. unsere kf-Formeln mit den UK32-Kennkorngrößen gegen den UK32-kf-Wert,
  3. unsere eigene Ablesung gegen eine unabhängige log-lineare Handrechnung derselben Daten.
"""
from __future__ import annotations

import math

import pytest

from conftest import sieve_project
from korn.berechnung import calc_curve
from korn.klassifikation import kf_value

SIEBE = [100, 63, 31.5, 16, 8, 4, 2, 1, 0.5, 0.25, 0.125, 0.063, 0.02, 0.0063, 0.002]

FAELLE = {
    # Durchgang [%] je Sieb; Kennwerte wie im Ergebnisblatt von UK32 abgedruckt
    "Beyer (S. 19)": dict(
        p=[100, 100, 100, 88.3, 73.6, 57.5, 45.6, 30.8, 12.3, 7.4, 5.0, 3.5, 0, 0],
        d10=0.3827, d20=0.7081, d30=0.9784, d60=4.621, U=12.0765, Cc=0.541, kf=0.001),
    "Hazen (S. 20)": dict(
        p=[100, 100, 100, 91.6, 83.3, 77.5, 72.2, 63.1, 50.5, 31.9, 11.4, 6.4, 0, 0],
        d10=0.1076, d20=0.1774, d30=0.2384, d60=0.877, U=8.1474, Cc=0.602, kf=1.34e-4),
    "USBR (S. 27)": dict(
        p=[100, 100, 100, 100, 100, 99.4, 97.2, 85.6, 68.9, 48.2, 28.0, 20.8, 13.7, 8.5, 6.5],
        d10=0.0103, d20=0.0582, d30=0.1374, d60=0.392, U=38.2867, Cc=4.689, kf=5.186e-6),
    "USBR/Beyer (S. 29)": dict(
        p=[100, 100, 100, 99.5, 98.5, 96.0, 92.2, 83.7, 69.0, 39.0, 19.4, 13.8, 9.0, 5.7, 3.8],
        d10=0.0290, d20=0.1288, d30=0.1926, d60=0.425, U=14.6763, Cc=3.014, kf=1.975e-5),
}
# Hinweis Hazen: UK32 druckt „0.134 E-4“ ab; gemeint ist 1,34·10⁻⁴ m/s (= 0,0116 · 0,1076²).


def _interp(sizes, passing, q, log):
    pts = sorted(zip(sizes, passing))
    for (d0, p0), (d1, p1) in zip(pts, pts[1:]):
        if p0 <= q <= p1 and p1 > p0:
            f = (q - p0) / (p1 - p0)
            if log:
                return 10 ** (math.log10(d0) + f * (math.log10(d1) - math.log10(d0)))
            return d0 + f * (d1 - d0)
    return None


@pytest.mark.parametrize("name", FAELLE)
def test_beispieldaten_lineare_ablesung_wie_uk32(name):
    c = FAELLE[name]
    for q in (10, 20, 30):
        assert _interp(SIEBE, c["p"], q, log=False) == pytest.approx(c[f"d{q}"], abs=6e-4), q
    # d60 ist in UK32 abgeschnitten gedruckt (4.621x usw.)
    assert _interp(SIEBE, c["p"], 60, log=False) == pytest.approx(c["d60"], abs=1.5e-3)


@pytest.mark.parametrize("name", FAELLE)
def test_ungleichfoermigkeit_und_kruemmung(name):
    c = FAELLE[name]
    d = {q: _interp(SIEBE, c["p"], q, log=False) for q in (10, 30, 60)}
    assert d[60] / d[10] == pytest.approx(c["U"], rel=2e-3)
    assert d[30] ** 2 / (d[10] * d[60]) == pytest.approx(c["Cc"], abs=2e-3)


def test_kf_hazen_wie_uk32():
    c = FAELLE["Hazen (S. 20)"]
    kf, _ = kf_value({"d10": c["d10"], "Cu": c["U"]}, "Hazen")
    assert kf == pytest.approx(c["kf"], rel=5e-3)


def test_kf_mallet_pacquant_wie_uk32():
    c = FAELLE["USBR (S. 27)"]
    kf, ok = kf_value({"d10": c["d10"], "d20": c["d20"]}, "Mallet/Pacquant")
    assert kf == pytest.approx(c["kf"], rel=2e-3)
    assert ok


def test_kf_beyer_wie_uk32_gerundet():
    """UK32 rechnet C(U) mit einem Polynom, wir mit der Stufentabelle; UK32 druckt nur 0,001 m/s."""
    c = FAELLE["Beyer (S. 19)"]
    kf, ok = kf_value({"d10": c["d10"], "Cu": c["U"]}, "Beyer")
    assert round(kf, 3) == c["kf"]
    assert ok


@pytest.mark.parametrize("name", FAELLE)
def test_unsere_ablesung_log_linear(name):
    c = FAELLE[name]
    r = calc_curve(sieve_project(SIEBE, c["p"]), {}, "Beyer")
    for q in (10, 20, 30, 60):
        assert r.char[f"d{q}"] == pytest.approx(_interp(SIEBE, c["p"], q, log=True), rel=1e-9), q
        # Abweichung zur linearen Ablesung von UK32 bleibt unter 15 %
        assert r.char[f"d{q}"] == pytest.approx(c[f"d{q}"], rel=0.15), q


def test_gemischtkoernig_mallet_gueltig():
    r = calc_curve(sieve_project(SIEBE, FAELLE["USBR (S. 27)"]["p"]), {}, "Mallet/Pacquant")
    assert r.kf_valid
    assert r.kf == pytest.approx(5.186e-6, rel=0.15)
