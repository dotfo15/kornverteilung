"""Bodengruppe (DIN 18196), Plastizität, Frostklasse (ZTV E-StB 17), kf-Verfahren, Kornkennziffer."""
from __future__ import annotations

import pytest

from korn.klassifikation import (bodengruppe, frostklasse, kf_value, kf_verfahren, kornkennziffer,
                                 plastizitaet)


# ---------------------------------------------------------------- Plastizitätsdiagramm (DIN 18196, Bild 1)
@pytest.mark.parametrize("wl, wp, erwartet", [
    (30, 20, ("T", "L")),    # Ip 10 > A-Linie 7,3; wL < 35
    (45, 30, ("U", "M")),    # Ip 15 < A-Linie 18,25
    (60, 25, ("T", "A")),    # Ip 35 > A-Linie 29,2; wL > 50
    (25, 20, ("UT", "L")),   # Ip 5: Zwischenbereich 4 ≤ Ip < 7 oberhalb der A-Linie
    (25, 22, ("U", "L")),    # Ip 3 < 4
    (35, 20, ("T", "M")),    # Grenze wL = 35 gehört zu M
    (50, 20, ("T", "M")),    # Grenze wL = 50 gehört noch zu M
])
def test_plastizitaet(wl, wp, erwartet):
    typ, grad, ip, a = plastizitaet(wl, wp)
    assert (typ, grad) == erwartet
    assert ip == wl - wp
    assert a == pytest.approx(0.73 * (wl - 20))


def test_plastizitaet_ohne_werte():
    assert plastizitaet(None, 20) is None


# ---------------------------------------------------------------- Bodengruppen DIN 18196, Tabelle 1
@pytest.mark.parametrize("f, kies, cu, cc, typ, erwartet", [
    (3, 20, 4, 1.0, "", "SE"),        # Cu < 6
    (3, 20, 8, 1.5, "", "SW"),        # Cu ≥ 6, 1 ≤ Cc ≤ 3
    (3, 20, 8, 0.5, "", "SI"),        # Cu ≥ 6, Cc < 1
    (3, 20, 8, 4.0, "", "SI"),        # Cc > 3
    (3, 50, 8, 1.5, "", "GW"),        # Kies > 40 %
    (3, 50, 3, 1.0, "", "GE"),
    (10, 20, None, None, "U", "SU"),  # 5 < f ≤ 15
    (10, 50, None, None, "T", "GT"),
    (20, 20, None, None, "U", "SU*"), # 15 < f ≤ 40
    (20, 20, None, None, "", "SU* / ST*"),
])
def test_bodengruppe_grobkoernig(f, kies, cu, cc, typ, erwartet):
    assert bodengruppe(f, kies, cu, cc, typ) == erwartet


def test_bodengruppe_grenzen_feinkorn():
    assert bodengruppe(5, 20, 8, 1.5, "U") == "SW"      # f = 5 % noch grobkörnig ohne Beimengung
    assert bodengruppe(15, 20, None, None, "U") == "SU"  # f = 15 % noch ohne Stern
    assert bodengruppe(40, 20, None, None, "T") == "ST*"


def test_bodengruppe_feinkoernig_braucht_plastizitaet():
    assert "w_L" in bodengruppe(60, 0, None, None, "U")
    assert bodengruppe(60, 0, None, None, "", plastizitaet(30, 20)) == "TL"
    assert bodengruppe(60, 0, None, None, "", plastizitaet(60, 25)) == "TA"
    assert bodengruppe(60, 0, None, None, "", plastizitaet(45, 30)) == "UM"


def test_bodengruppe_laborwerte_vor_auswahl():
    """Liegen w_L/w_P vor, entscheiden sie zwischen U und T, nicht die Auswahl in der Maske."""
    assert bodengruppe(10, 20, None, None, "U", plastizitaet(30, 20)) == "ST"


# ---------------------------------------------------------------- Frostklassen ZTV E-StB 17
# Noch nicht gegen den Normtext geprüft (siehe docs/VERIFIKATION.md): diese Tests halten den
# jetzigen Stand fest, damit Änderungen bewusst geschehen.
@pytest.mark.parametrize("gruppe, f, cu, erwartet", [
    ("SE", 2, 3, "F1"), ("GW", 2, 8, "F1"),
    ("ST", 10, 10, "F2"), ("TA", 80, None, "F2"),
    ("SU*", 20, 10, "F3"), ("TL", 80, None, "F3"), ("UL", 80, None, "F3"),
    ("SU", 12, 5, "F1"),     # Fußnote: f ≤ 15 % bei Cu ≤ 6
    ("SU", 12, 20, "F2"),    # f > 5 % bei Cu ≥ 15
    ("SU", 10, 10.5, "F1"),  # dazwischen linear: Grenze 15 − 4,5/9·10 = 10 %
    ("SU", 10.5, 10.5, "F2"),
    ("SU / ST", 12, 20, "F2"),
    ("SU* / ST*", 20, 10, "F3"),
])
def test_frostklasse(gruppe, f, cu, erwartet):
    assert frostklasse(gruppe, f, cu) == erwartet


def test_frostklasse_unbekannt():
    assert frostklasse("OU", 50, None) == "–"


# ---------------------------------------------------------------- kf-Verfahren
def test_kf_hazen():
    kf, ok = kf_value({"d10": 0.2, "Cu": 3}, "Hazen")
    assert kf == pytest.approx(0.0116 * 0.04)        # 4,64e-4 m/s
    assert ok
    assert kf_value({"d10": 0.2, "Cu": 6}, "Hazen")[1] is False    # Cu ≥ 5
    assert kf_value({"d10": 0.05, "Cu": 3}, "Hazen")[1] is False   # d10 < 0,1 mm


@pytest.mark.parametrize("cu, C", [(1.5, 0.011), (2.5, 0.010), (4, 0.009), (8, 0.008), (15, 0.007), (25, 0.006)])
def test_kf_beyer_beiwerte(cu, C):
    kf, _ = kf_value({"d10": 0.2, "Cu": cu}, "Beyer")
    assert kf == pytest.approx(C * 0.04)


def test_kf_beyer_gueltigkeit():
    assert kf_value({"d10": 0.2, "Cu": 8}, "Beyer")[1]
    assert not kf_value({"d10": 0.05, "Cu": 8}, "Beyer")[1]
    assert not kf_value({"d10": 0.2, "Cu": 25}, "Beyer")[1]


def test_kf_seelheim():
    kf, ok = kf_value({"d50": 0.4, "Cu": 3}, "Seelheim")
    assert kf == pytest.approx(0.00357 * 0.16) and ok


def test_kf_mallet_pacquant():
    kf, ok = kf_value({"d10": 0.01, "d20": 0.05}, "Mallet/Pacquant")
    assert kf == pytest.approx(0.0036 * 0.05 ** 2.3)
    assert ok
    assert not kf_value({"d10": 0.03, "d20": 0.05}, "Mallet/Pacquant")[1]     # d10 ≥ 0,02 mm
    assert not kf_value({"d10": 0.001, "d20": 0.0015}, "Mallet/Pacquant")[1]  # d20 ≤ 0,002 mm


def test_kf_fehlende_kennwerte():
    for m in ("Beyer", "Hazen", "Seelheim", "Mallet/Pacquant"):
        assert kf_value({}, m) == (None, False)


@pytest.mark.parametrize("name, erwartet", [
    ("USBR", "Mallet/Pacquant"), ("usbr", "Mallet/Pacquant"), ("hazen", "Hazen"),
    ("", "Beyer"), (None, "Beyer"), ("unbekannt", "Beyer"), ("Mallet/Pacquant", "Mallet/Pacquant"),
])
def test_kf_verfahren_namen(name, erwartet):
    assert kf_verfahren(name) == erwartet


# ---------------------------------------------------------------- Kornkennziffer
@pytest.mark.parametrize("teile, erwartet", [
    ([10, 20, 30, 40, 0], "12340"),
    ([0, 3, 92, 5, 0], "00910"),    # 0,3 / 9,2 / 0,5 -> Restverteilung nach größtem Rest
    ([2, 8, 60, 30, 0], "01630"),
    ([0, 0, 100, 0, 0], "00900"),   # höchstens 9 je Stelle
])
def test_kornkennziffer(teile, erwartet):
    assert kornkennziffer(teile) == erwartet


def test_kornkennziffer_unvollstaendig():
    assert kornkennziffer([10, None, 30, 40, 0]) == "–"
