"""Mischkurven: P_mix(d) = Σ a_i · P_i(d) / Σ a_i, von Hand nachgerechnet."""
from __future__ import annotations

import math

import pytest

from korn.berechnung import calc_all
from korn.protokoll import report_lines


def messung(cid, sizes, passing, **kw):
    return {"id": cid, "name": f"Boden {cid}", "aktiv": True,
            "siebung": {"eingabe": "durchgang", "siebe": [[d, p] for d, p in zip(sizes, passing)]}, **kw}


def mischung(anteile, **kw):
    return {"id": "M", "name": "Mischung", "art": "mischung", "aktiv": True,
            "mischung": {"anteile": anteile}, **kw}


A = messung("A", [63, 2, 0.063], [100, 20, 0])     # Kies
B = messung("B", [63, 2, 0.063], [100, 80, 10])    # Sand


def _mix(*kurven):
    return calc_all({"kurven": list(kurven)})[-1]


def test_gleiche_siebe_handrechnung():
    r = _mix(A, B, mischung({"A": "60", "B": "40"}))
    assert list(r.d) == [0.063, 2, 63]
    # 0,063: 0,6·0 + 0,4·10 = 4;  2: 0,6·20 + 0,4·80 = 44;  63: 100
    assert list(r.p) == pytest.approx([4, 44, 100])
    assert not [w for w in r.warnings if "Mischung" in w]
    assert r.arbeitsweise == "Mischung K1/K2 (60/40)"


def test_anteile_ungleich_100_werden_bezogen():
    r = _mix(A, B, mischung({"A": "30", "B": "20"}))
    assert list(r.p) == pytest.approx([4, 44, 100])
    assert any("50,0 %" in w for w in r.warnings)


def test_komma_und_leere_anteile():
    r = _mix(A, B, mischung({"A": "60,0", "B": "40", "X": ""}))
    assert list(r.p) == pytest.approx([4, 44, 100])


def test_unterschiedliche_siebe_log_linear():
    b = messung("B", [63, 2, 0.5, 0.063], [100, 80, 50, 10])
    r = _mix(A, b, mischung({"A": "60", "B": "40"}))
    assert list(r.d) == [0.063, 0.5, 2, 63]
    pa = 20 * math.log10(0.5 / 0.063) / math.log10(2 / 0.063)   # A bei 0,5 mm, log-linear: 11,98 %
    assert pa == pytest.approx(11.98, abs=0.01)
    assert r.p[1] == pytest.approx(0.6 * pa + 0.4 * 50)


def test_feinere_kurve_mit_null_durchgang_darunter():
    """A endet bei 0,063 mm mit 0 %: darunter trägt A nichts bei, die Mischung reicht so weit wie B."""
    b = messung("B", [63, 2, 0.063, 0.002], [100, 80, 10, 3])
    r = _mix(A, b, mischung({"A": "50", "B": "50"}))
    assert r.d[0] == 0.002 and r.p[0] == pytest.approx(1.5)


def test_unbestimmter_bereich_wird_abgeschnitten():
    a = messung("A", [63, 2, 0.063], [100, 20, 5])        # endet mit 5 %: darunter unbekannt
    b = messung("B", [63, 2, 0.063, 0.002], [100, 80, 10, 3])
    r = _mix(a, b, mischung({"A": "50", "B": "50"}))
    assert r.d[0] == 0.063
    assert any("nicht bestimmbar" in i for i in r.mix_info)


def test_ausgeblendete_ausgangskurve_zaehlt():
    res = calc_all({"kurven": [dict(A, aktiv=False), B, mischung({"A": "60", "B": "40"})]})
    assert res[0] is None
    assert list(res[2].p) == pytest.approx([4, 44, 100])


def test_ausgangskurve_fehlt():
    r = _mix(A, mischung({"A": "60", "Z": "40"}))
    assert len(r.d) == 0 and any("nicht mehr vorhanden" in w for w in r.warnings)


def test_keine_anteile():
    r = _mix(A, mischung({}))
    assert any("keine Anteile" in w for w in r.warnings)


def test_mischung_ist_keine_ausgangskurve():
    m1 = dict(mischung({"A": "100"}), id="M1")
    r = _mix(A, m1, mischung({"M1": "100"}))
    assert any("nicht mehr vorhanden" in w for w in r.warnings)


def test_kennwerte_und_band_der_mischung():
    band = {"name": "Ziel", "punkte": [["0,063", "0", "8"], ["2", "35", "55"], ["63", "100", "100"]]}
    res = calc_all({"kurven": [A, B, mischung({"A": "60", "B": "40"})], "baender": [band]})
    r = res[2]
    assert r.char["Feinkorn"] == pytest.approx(4)
    assert r.char["Kies"] == pytest.approx(56)
    assert r.baender[0][1] is True
    assert res[0].baender[0][1] is False      # Kies allein liegt nicht im Band


def test_protokoll_enthaelt_mischtabelle():
    proj = {"kurven": [A, B, mischung({"A": "60", "B": "40"})]}
    text = "\n".join(report_lines(proj, calc_all(proj)))
    assert "P_mix(d)" in text and "Kurve 1 „Boden A“ 60 %" in text
    assert "44,00" in text


# ---------------------------------------------------------------- unvollständige Ausgangskurven (oben < 100 %)
GROB = messung("G", [1.25, 1, 0.5, 0.25], [86.4, 59.8, 0.8, 0])     # endet bei 1,25 mm mit 86,4 %
FEIN = messung("F", [0.5, 0.25, 0.125], [98.8, 22, 0])              # endet bei 0,5 mm mit 98,8 %


def test_unvollstaendige_kurven_werden_mit_100_geschlossen():
    r = _mix(GROB, FEIN, mischung({"G": "50", "F": "50"}))
    # F: 100 % beim nächstgröberen Sieb einer anderen Ausgangskurve (1 mm)
    # G: kein gröberes Sieb vorhanden -> Normreihe R 20: nach 1,25 mm folgt 1,4 mm
    assert r.d[-1] == pytest.approx(1.4) and r.p[-1] == pytest.approx(100)
    i = list(r.d).index(1.0)
    assert r.p[i] == pytest.approx(0.5 * 59.8 + 0.5 * 100)
    # 0,63 liegt nicht im Raster; bei 1,25 mm: G 86,4, F 100
    assert r.p[list(r.d).index(1.25)] == pytest.approx(0.5 * 86.4 + 50)
    annahmen = [w for w in r.warnings if "Annahme 100 %" in w]
    assert len(annahmen) == 2
    assert any("1,4 mm für Kurve 1" in w and "86,4 %" in w for w in annahmen)
    assert any("1 mm für Kurve 2" in w and "98,8 %" in w for w in annahmen)
    assert r.char["d60"] is not None


def test_schliessen_abschaltbar():
    m = mischung({"G": "50", "F": "50"})
    m["mischung"]["ergaenzen"] = False
    r = _mix(GROB, FEIN, m)
    assert r.d[-1] == pytest.approx(0.5)
    assert not [w for w in r.warnings if "Annahme 100 %" in w]
    assert [w for w in r.warnings if "oberhalb 0,5 mm nicht bestimmbar" in w and "Kurve 2" in w]


def test_vollstaendige_kurven_ohne_annahme():
    r = _mix(A, B, mischung({"A": "60", "B": "40"}))
    assert not [w for w in r.warnings if "Annahme" in w or "oberhalb" in w]


@pytest.mark.parametrize("d, erwartet", [(0.5, 0.56), (1.25, 1.4), (0.063, 0.071), (9, 10), (63, 71), (2, 2.24)])
def test_naechstes_normsieb(d, erwartet):
    from korn.mischung import naechstes_normsieb
    assert naechstes_normsieb(d) == pytest.approx(erwartet)
