"""Projektdatei, Körnungsbänder, Zahlen, Gesamtberechnung des Beispielprojekts."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from conftest import sieve_project
from korn import __version__
from korn.baender import band_check, band_points
from korn.berechnung import calc_all, calc_curve
from korn.projekt import PROJEKT_FORMAT, load_project, save_project
from korn.zahlen import fmt, fmt_d, num, parse_prozente, r_units

ROOT = Path(__file__).resolve().parent.parent


# ---------------------------------------------------------------- Zahlen
def test_num():
    assert num("1,5") == 1.5 and num(" 2.25 ") == 2.25 and num(3) == 3.0
    assert num("") is None and num("abc") is None and num(None) is None


def test_formatierung():
    assert fmt(1.234) == "1,23" and fmt(None) == "–"
    assert fmt_d(0.063) == "0,063" and fmt_d(31.5) == "31,5"
    assert parse_prozente("15; 85 85 120") == [15.0, 85.0]
    assert r_units(1.0215, True) == pytest.approx(21.5) and r_units(21.5) == 21.5


# ---------------------------------------------------------------- Projektdatei
def test_speichern_laden(tmp_path):
    p = tmp_path / "x.korn"
    save_project(p, {"meta": {"bauvorhaben": "Prüfstraße"}, "kurven": []})
    data = json.loads(p.read_text(encoding="utf-8"))
    # ohne KI-Import Format 1, damit ältere Versionen die Datei öffnen (Format 2: tests/test_quellen.py)
    assert data["format"] == 1 <= PROJEKT_FORMAT and data["programmversion"] == __version__
    assert load_project(p)["meta"]["bauvorhaben"] == "Prüfstraße"


def test_neueres_format_abgelehnt(tmp_path):
    p = tmp_path / "x.korn"
    p.write_text(json.dumps({"format": PROJEKT_FORMAT + 1, "programmversion": "99.0"}), encoding="utf-8")
    with pytest.raises(ValueError, match="neueren"):
        load_project(p)


def test_alte_json_ohne_format(tmp_path):
    p = tmp_path / "alt.json"
    p.write_text(json.dumps({"kurven": []}), encoding="utf-8")
    assert load_project(p) == {"kurven": []}


def test_beispielprojekt_rechnet():
    res = calc_all(load_project(ROOT / "beispiel.korn"))
    assert any(r is not None and len(r.curve_d) for r in res)


# ---------------------------------------------------------------- Körnungsbänder
BAND = {"punkte": [["0,063", "0", "10"], ["2", "40", "80"], ["63", "", ""], ["63", "100", ""]]}


def test_band_punkte_leer_ist_0_und_100():
    d, lo, hi = band_points({"punkte": [["0,063", "", "10"], ["2", "40", ""]]})
    assert list(lo) == [0, 40] and list(hi) == [10, 100]


def test_band_zu_wenig_punkte():
    assert band_points({"punkte": [["1", "10", "20"]]}) is None


def _kurve(p_0063, p_2):
    return calc_curve(sieve_project([63, 2, 0.063], [100, p_2, p_0063]), {}, "Beyer")


def test_kurve_im_band():
    ok, txt = band_check(_kurve(5, 60), BAND)
    assert ok is True and "im Band" in txt


def test_kurve_ueber_obergrenze():
    ok, txt = band_check(_kurve(5, 90), BAND)
    assert ok is False and "über der Obergrenze" in txt and "10,0 %" in txt


def test_kurve_unter_untergrenze():
    ok, txt = band_check(_kurve(5, 30), BAND)
    assert ok is False and "unter der Untergrenze" in txt


def test_bandpruefung_in_calc_all():
    proj = {"kurven": [sieve_project([63, 2, 0.063], [100, 90, 5])],
            "baender": [dict(BAND, name="B1")]}
    (r,) = calc_all(proj)
    assert r.baender[0][0] == "B1" and r.baender[0][1] is False
    assert any("B1" in w for w in r.warnings)


# ---------------------------------------------------------------- Kennwerte aus der Kurve
def test_bodenanteile_und_kennziffer():
    r = calc_curve(sieve_project([63, 2, 0.063, 0.002], [100, 70, 20, 5]), {}, "Beyer")
    c = r.char
    assert (c["Ton"], c["Schluff"], c["Sand"], c["Kies"], c["Steine"]) == pytest.approx((5, 15, 50, 30, 0))
    assert r.kkz == "11530"   # Gleichstand der Reste (0,5 / 0,5): die feinere Fraktion bekommt die Stelle
    assert r.bodengruppe == "SU* / ST*"
    assert c["Cu"] == pytest.approx(c["d60"] / c["d10"])
    assert c["Cc"] == pytest.approx(c["d30"] ** 2 / (c["d10"] * c["d60"]))
    assert np.all(np.diff(r.curve_d) > 0)
