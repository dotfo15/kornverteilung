"""Mischungsanteile für ein Körnungsband: von Hand nachgerechnete Fälle."""
from __future__ import annotations

import pytest

from korn.anpassung import _kombinationen, _umgebung, fit_anteile
from korn.berechnung import calc_all, calc_quellen


def messung(cid, sizes, passing):
    return {"id": cid, "name": f"Boden {cid}", "aktiv": True,
            "siebung": {"eingabe": "durchgang", "siebe": [[d, p] for d, p in zip(sizes, passing)]}}


A = messung("A", [63, 2, 0.063], [100, 20, 0])     # Kies
B = messung("B", [63, 2, 0.063], [100, 80, 10])    # Sand
BAND = {"name": "Ziel", "punkte": [["0,063", "2", "6"], ["2", "40", "50"], ["63", "100", "100"]]}


def quellen(*kurven):
    q = calc_quellen({"kurven": list(kurven)})
    return [q[k["id"]][1] for k in kurven]


def test_zwei_kurven_handrechnung():
    """Mit a = Anteil A [%]:  P(0,063) = 10 − 0,1·a,  P(2) = 80 − 0,6·a.
    Bezogener Abstand zur nächsten Grenze: bei 0,063 mm (0,1·a − 4)/4, bei 2 mm (40 − 0,6·a)/10;
    gleich bei a = 58,8. Ganzzahlig: a = 59 -> min(0,475; 0,46) = 0,46, a = 58 -> 0,45, a = 60 -> 0,40."""
    f = fit_anteile(quellen(A, B), BAND)
    assert f.anteile == [59, 41]
    assert f.ok and f.abweichung == 0
    # absoluter Abstand: 0,063 mm: P = 4,1 -> 1,9 zur Obergrenze;  2 mm: P = 44,6 -> 4,6
    assert f.abstand == pytest.approx(1.9)
    assert "1,9 %" in f.text and "0,063 mm" in f.text


def test_band_nicht_erreichbar():
    """Bei 2 mm 85–95 % gefordert, mehr als 80 % (reines B) geht nicht: beste Mischung ist 0/100."""
    band = {"punkte": [["0,063", "2", "6"], ["2", "85", "95"], ["63", "100", "100"]]}
    f = fit_anteile(quellen(A, B), band)
    assert f.anteile == [0, 100]
    assert not f.ok
    assert f.abweichung == pytest.approx(5.0)
    assert "nicht erreichbar" in f.text and "5,0 % unter der Untergrenze (bei d = 2 mm)" in f.text


def test_ergebnis_besteht_die_bandpruefung():
    c = messung("C", [63, 16, 2, 0.063], [100, 30, 5, 0])
    band = {"name": "Ziel", "punkte": [["0,063", "0", "8"], ["2", "25", "40"], ["16", "55", "75"], ["63", "100", "100"]]}
    f = fit_anteile(quellen(A, B, c), band)
    assert f.ok and sum(f.anteile) == 100
    mix = {"id": "M", "art": "mischung", "aktiv": True,
           "mischung": {"anteile": {k: str(a) for k, a in zip("ABC", f.anteile)}}}
    r = calc_all({"kurven": [A, B, c, mix], "baender": [band]})[-1]
    assert r.baender == [("Ziel", True, r.baender[0][2])]


def test_viele_kurven_grob_dann_fein():
    """Fünf Ausgangskurven: erst 5-%-Raster, dann 1-%-Schritte um den besten Punkt."""
    ks = [messung(str(i), [63, 2, 0.063], [100, 10 + 15 * i, i]) for i in range(5)]
    f = fit_anteile(quellen(*ks), BAND)
    assert f.ok and sum(f.anteile) == 100 and min(f.anteile) >= 0


def test_kurve_endet_ueber_null():
    """B endet bei 0,063 mm mit 10 %: unterhalb ist nichts prüfbar, das wird gesagt."""
    band = {"punkte": [["0,002", "0", "5"], ["2", "40", "50"], ["63", "100", "100"]]}
    f = fit_anteile(quellen(A, B), band)
    assert "geprüft nur 0,063–63 mm" in f.text


def test_band_ohne_stuetzstellen_und_grenzfaelle():
    assert fit_anteile(quellen(A, B), {"punkte": [["2", "40", "50"]]}) is None
    with pytest.raises(ValueError):
        fit_anteile([], BAND)
    ks = [messung(str(i), [63, 2, 0.063], [100, 50, 5]) for i in range(7)]
    with pytest.raises(ValueError, match="höchstens 6"):
        fit_anteile(quellen(*ks), BAND)
    assert fit_anteile(quellen(B), {"punkte": [["2", "40", "90"], ["63", "100", "100"]]}).anteile == [100]


def test_raster():
    k = _kombinationen(3, 10)
    assert len(k) == 66 and (k.sum(axis=1) == 100).all() and k.min() == 0
    u = _umgebung(k[0], 5)
    assert (u.sum(axis=1) == 100).all() and u.min() >= 0


def test_unvollstaendige_kurven_wie_in_der_mischung():
    """Der Optimierer schließt unvollständige Kurven wie die Mischung, sonst fehlt der grobe Bandbereich."""
    from korn.berechnung import calc_all
    def m(cid, sizes, passing):
        return {"id": cid, "name": cid, "siebung": {"eingabe": "durchgang",
                                                   "siebe": [[d, p] for d, p in zip(sizes, passing)]}}
    res = calc_all({"kurven": [m("G", [1.25, 1, 0.5, 0.25], [86.4, 59.8, 0.8, 0]),
                               m("F", [0.5, 0.25, 0.125], [98.8, 22, 0])]})
    band = {"punkte": [["0,125", "0", "10"], ["0,5", "30", "70"], ["1,4", "100", "100"]]}
    fit = fit_anteile(res, band)
    assert fit is not None and fit.ok
    with pytest.raises(ValueError):
        fit_anteile(res, {"punkte": [["0,63", "50", "70"], ["1,4", "100", "100"]]}, ergaenzen=False)
