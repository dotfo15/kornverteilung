"""Siebauswertung (DIN EN ISO 17892-4, Abschnitt 5.3): alle Eingabearten ergeben dieselbe Durchgangslinie."""
from __future__ import annotations

import numpy as np
import pytest

from korn.ergebnis import CurveResult, d_at, p_at
from korn.siebung import calc_sieve

SIEBE = [8, 4, 2, 1, 0.5, 0.25, 0.063]
MASSE = [0, 50, 100, 150, 300, 200, 150]          # Rückstand je Sieb [g], Schale 50 g -> Summe 1000 g
DURCHGANG = [100, 95, 85, 70, 40, 20, 5]           # von Hand: 100 − Σ Rückstand / 1000 g · 100


def _run(s):
    res = CurveResult("t")
    return res, calc_sieve(s, res)


def test_masse_handrechnung():
    res, (d, p) = _run({"eingabe": "masse", "siebe": list(zip(SIEBE, MASSE)), "schale": "50"})
    assert list(d) == sorted(SIEBE)
    assert p[::-1] == pytest.approx(DURCHGANG)
    assert not res.warnings


@pytest.mark.parametrize("eingabe, werte, extra", [
    ("summe", list(np.cumsum(MASSE)), {"schale": "50"}),
    ("prozent", [m / 10 for m in MASSE], {}),
    ("durchgang", DURCHGANG, {}),
])
def test_eingabearten_gleichwertig(eingabe, werte, extra):
    _, (d, p) = _run({"eingabe": eingabe, "siebe": list(zip(SIEBE, werte)), **extra})
    assert p[::-1] == pytest.approx(DURCHGANG)


def test_komma_als_dezimalzeichen_und_reihenfolge():
    rows = [(str(d).replace(".", ","), str(m)) for d, m in zip(SIEBE, MASSE)][::-1]
    _, (d, p) = _run({"eingabe": "masse", "siebe": rows, "schale": "50"})
    assert p[::-1] == pytest.approx(DURCHGANG)


def test_nasssiebung_bezieht_auf_trockenmasse():
    """Nasssiebung: Bezug ist die Trockenmasse vor dem Waschen, Ausgewaschenes zählt als Feinkorn."""
    res, (d, p) = _run({"eingabe": "masse", "nass": True, "m_gesamt": "1000",
                        "siebe": list(zip(SIEBE, MASSE)), "schale": "0"})
    assert p[::-1] == pytest.approx(DURCHGANG)
    assert any("ausgewaschen 50,00 g" in i for i in res.sieve_info)


def test_nasssiebung_ohne_trockenmasse():
    res, out = _run({"eingabe": "masse", "nass": True, "siebe": list(zip(SIEBE, MASSE))})
    assert out is None and res.warnings


def test_siebverlust_ueber_1_prozent_warnt():
    res, _ = _run({"eingabe": "masse", "m_gesamt": "1020", "siebe": list(zip(SIEBE, MASSE)), "schale": "50"})
    assert any("Siebverlust" in w for w in res.warnings)
    res, _ = _run({"eingabe": "masse", "m_gesamt": "1005", "siebe": list(zip(SIEBE, MASSE)), "schale": "50"})
    assert not res.warnings


def test_durchgang_zunehmend_warnt():
    res, _ = _run({"eingabe": "durchgang", "siebe": [(2, 80), (1, 90)]})
    assert res.warnings


def test_p_at_log_linear():
    d, p = np.array([0.063, 2.0]), np.array([10.0, 90.0])
    mid = 10 ** ((np.log10(0.063) + np.log10(2.0)) / 2)
    assert p_at(d, p, mid) == pytest.approx(50.0)
    assert p_at(d, p, 0.063) == pytest.approx(10.0)
    assert p_at(d, p, 0.01) is None                  # unterhalb der Kurve, Durchgang noch 10 %
    assert p_at(np.array([0.1, 1]), np.array([0.5, 100]), 0.01) == 0.0
    assert p_at(np.array([0.1, 1]), np.array([0.5, 100]), 10) == 100.0


def test_d_at_log_linear_handrechnung():
    """d10 zwischen 0,25 mm (7,4 %) und 0,5 mm (12,3 %): d = 0,25 · 2^((10 − 7,4)/4,9) = 0,36114 mm."""
    d = np.array([0.25, 0.5]); p = np.array([7.4, 12.3])
    assert d_at(d, p, 10) == pytest.approx(0.25 * 2 ** (2.6 / 4.9))
    assert d_at(d, p, 10) == pytest.approx(0.36114, abs=1e-5)
    assert d_at(d, p, 50) is None
