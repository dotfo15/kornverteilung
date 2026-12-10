"""Plausibilitätsprüfung importierter Werte, am Beispiel des gescannten Institutsblatts."""
from __future__ import annotations

from korn import pruefung
from korn.i18n import use

# Siebblatt „Sand neu 08.12.26“ (Scan): Massen je Sieb, Schale <0,063 = 0,0, Summe 504,06, Verlust 0,94
BLATT = {"eingabe": "masse", "m_gesamt": "505,0", "schale": "0,0", "nass": False,
         "siebe": [["4", None], ["2", None], ["1", "77,91"], ["0,5", "192,67"], ["0,4", "59,39"],
                   ["0,25", "131,3"], ["0,125", "41,24"], ["0,063", "1,6"]]}
ANGABEN = {"summe": 504.06, "summe_ohne_schale": 504.06, "verlust_g": 0.94}


def slugs(p):
    return [x.slug for x in p]


def test_institutsblatt_summe_passt_nicht():
    p = pruefung.pruefe_siebung(BLATT, ANGABEN)
    assert slugs(p) == ["check.written_sum_differs", "check.written_sum_without_pan_differs",
                        "check.written_loss_differs"]
    s = p[0]
    assert abs(s.werte["berechnet"] - 504.11) < 1e-9 and abs(s.werte["differenz"] - 0.05) < 1e-9
    with use("de"):
        assert s.text() == "Notierte Summe 504,06 g, die Werte ergeben 504,11 g (Differenz 0,05 g)."
    with use("en"):
        assert "504.11 g" in s.text()


def test_stimmige_werte_ohne_probleme():
    blatt = {**BLATT, "siebe": [*BLATT["siebe"][:5], ["0,25", "131,25"], *BLATT["siebe"][6:]]}
    assert pruefung.pruefe_siebung(blatt, ANGABEN) == []


def test_luecke_doppelt_negativ_unlesbar():
    s = {"eingabe": "masse", "m_gesamt": "100", "siebe": [["2", "10"], ["1", ""], ["0,5", "x"], ["0,5", "-1"],
                                                          ["0,25", "20"], ["0,125", None]]}
    got = slugs(pruefung.pruefe_siebung(s))
    assert got.count("check.gap") == 1                # 1 mm leer zwischen 2 und 0,25 mm; 0,125 am Ende nicht
    assert "check.sieve_twice" in got and "check.value_negative" in got and "check.value_unreadable" in got


def test_prozent_und_masse_fehlt():
    s = {"eingabe": "durchgang", "siebe": [["2", "101"], ["1", "80"]]}
    assert slugs(pruefung.pruefe_siebung(s)) == ["check.percent_over_100"]
    s = {"eingabe": "masse", "siebe": [["1", "5"]]}
    assert slugs(pruefung.pruefe_siebung(s)) == ["check.total_mass_missing"]
    assert slugs(pruefung.pruefe_siebung({**s, "nass": True})) == []


def test_verlust_in_prozent():
    s = {**BLATT, "siebe": [["1", "500"]]}
    assert pruefung.pruefe_siebung(s, {"verlust_prozent": 0.99}) == []
    assert slugs(pruefung.pruefe_siebung(s, {"verlust_prozent": 2})) == ["check.written_loss_pct_differs"]


def test_ablesungen():
    sed = {"aktiv": True, "ablesungen": [["1", "10", "20"], ["2", "11", "20"], ["2", "9", "60"], ["5", "", ""]]}
    assert slugs(pruefung.pruefe_ablesungen(sed)) == ["check.temperature_implausible", "check.reading_increases",
                                                      "check.times_not_increasing"]


def test_band():
    assert slugs(pruefung.pruefe_band([["1", "60", "40"], ["2", "-5", "120"], ["4", "95", ""]])) == [
        "check.envelope_min_above_max", "check.percent_out_of_range", "check.percent_out_of_range"]


def test_als_dict():
    d = pruefung.Problem("check.sieve_twice", {"d": 0.5}).als_dict()
    assert d["slug"] == "check.sieve_twice" and d["werte"] == {"d": 0.5} and "0" in d["text"]


def test_durchgang_groebstes_sieb_unter_100():
    """S1 aus dem Testbericht: K103 endet bei 86,4 % am 1,25-mm-Sieb."""
    from korn.pruefung import pruefe_siebung
    s = {"eingabe": "durchgang", "siebe": [["1,25", "86,4"], ["0,5", "40"], ["0,063", "1"]]}
    assert [x.slug for x in pruefe_siebung(s)] == ["check.coarsest_below_100"]
    s["siebe"].insert(0, ["2", "100"])
    assert pruefe_siebung(s) == []
