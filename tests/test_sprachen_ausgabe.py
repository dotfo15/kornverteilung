"""Formblatt, Protokoll und Meldungen auf Englisch; Deutsch bleibt Standard."""
from __future__ import annotations

import copy
import re
from pathlib import Path

import pytest

import korn
from korn import i18n

ROOT = Path(__file__).resolve().parent.parent
DEUTSCHE_WOERTER = ["Kurve", "Siebung", "Durchgang", "Mischung", "Anteile", "Rückstand", "Trockenmasse",
                    "Kennwerte", "Bodengruppe", "Hinweise", "Körnungsband", "außerhalb", "Nasssiebung",
                    "Trockensiebung", "Gesamtprobe", "Berechnung", "Plastizität", "Ton ", "Kies", "Steine"]


@pytest.fixture
def projekt():
    p = korn.load_project(ROOT / "beispiel.korn")
    p = copy.deepcopy(p)
    kurven = p["kurven"]
    # Mischkurve aus den beiden gemessenen Kurven und Plastizitätsgrenzen, damit alle Protokollteile vorkommen
    for j, k in enumerate(kurven):
        k.setdefault("id", f"k{j}")
    ids = [k["id"] for k in kurven[:2]]
    kurven.append({"art": "mischung", "name": "Mix", "id": "mix",
                   "mischung": {"anteile": {ids[0]: "60", ids[1]: "40"}}})
    kurven[0]["w_l"], kurven[0]["w_p"] = "38", "20"
    kurven[0]["weitere_d"] = "15; 85,5"
    return p


def test_blatt_sprache_standard():
    assert korn.blatt_sprache({}) == "de"
    assert korn.blatt_sprache({"meta": {}}) == "de"
    assert korn.blatt_sprache({"meta": {"sprache": "xx"}}) == "de"
    assert korn.blatt_sprache({"meta": {"sprache": "en"}}) == "en"
    assert set(korn.SPRACHEN) >= {"de", "en"}


def test_zahlen_je_sprache():
    assert korn.fmt(1.5) == "1,50" and korn.fmt_d(0.063) == "0,063" and korn.fmt_sci_plain(2e-4) == "2,0e-4"
    with korn.use("en"):
        assert korn.fmt(1.5) == "1.50" and korn.fmt_d(0.063) == "0.063" and korn.fmt_sci_plain(2e-4) == "2.0e-4"
        assert korn.num("1,5") == korn.num("1.5") == 1.5
    assert korn.fmt(1.5) == "1,50"


def test_protokoll_englisch(projekt):
    with korn.use("en"):
        lines = korn.report_lines(projekt, korn.calc_all(projekt))
    text = "\n".join(lines)
    for wort in DEUTSCHE_WOERTER:
        assert wort not in text, wort
    assert "Mixture C1/C2 (60/40)" in text
    assert "Dry sieving" in text and "Wet sieving" in text
    assert "Fractions: Clay" in text and "Grading envelope" in text and "Plasticity" in text
    # Zahlen mit Dezimalpunkt, kein Dezimalkomma (Benutzertexte wie Namen ausgenommen)
    assert not re.search(r"\d,\d", text.replace("85,5", "")), re.findall(r".{20}\d,\d.{20}", text)
    assert re.search(r"\d\.\d", text)
    assert korn.i18n.current() == "de"


def test_protokoll_deutsch_unveraendert(projekt):
    lines = korn.report_lines(projekt, korn.calc_all(projekt))
    text = "\n".join(lines)
    assert "Mischung K1/K2 (60/40)" in text and "Anteile: Ton" in text
    assert "Kornkennziffer (T U S G X)" in text
    assert "Hazen 0,0116·d10²" in text


def test_warnung_englisch():
    p = {"kurven": [{"siebung": {"nass": True, "siebe": [[2, 10], [0.063, 5]]}}]}
    with i18n.use("en"):
        r = korn.calc_all(p)[0]
    assert r.warnings == ["Wet sieving: total dry mass missing"]
    assert korn.calc_all(p)[0].warnings == ["Nasssiebung: Trockenmasse gesamt fehlt"]


def test_blatt_und_pdf_englisch(projekt, tmp_path):
    projekt["meta"]["sprache"] = "en"
    korn.export_png(tmp_path / "en.png", projekt, dpi=50)
    korn.export_pdf(tmp_path / "en.pdf", projekt)
    assert (tmp_path / "en.png").stat().st_size > 0 and (tmp_path / "en.pdf").stat().st_size > 0
    assert i18n.current() == "de"
    import pymupdf
    doc = pymupdf.open(tmp_path / "en.pdf")
    blatt = doc[0].get_text()
    assert "Determination of particle size distribution" in blatt and "Sieve / sedimentation analysis" in blatt
    assert "Bestimmung der Korngrößenverteilung" not in blatt
    assert "Calculation report" in doc[1].get_text()


def test_blatt_englisch_zeichnen(projekt):
    fig = korn.new_sheet_figure()
    with korn.use("en"):
        res = korn.calc_all(projekt)
        korn.draw_sheet(fig, projekt, res)
        pages = korn.draw_report_pages(projekt, res)
    texte = [t.get_text() for t in fig.findobj(lambda a: hasattr(a, "get_text"))]
    assert "Grading index (Cl Si Sa Gr Co)" in texte and "Mixture C1/C2 (60/40)" in texte
    assert "Kurve Nr.:" not in texte
    assert pages


def test_statische_texte_markiert():
    """Statische Anzeigetexte sind Slugs, tr() übersetzt sie; gespeicherte Werte bleiben unverändert."""
    assert korn.tr(korn.KURVENFORMEN["linear"]) == "linear (Polygonzug)"
    # gespeicherter Wert im Projekt (meta.band_legende) bleibt deutsch, nur die Anzeige ist übersetzt
    assert "rechts unten" in korn.BAND_LEGENDE and set(korn.BAND_LEGENDE_TEXT) == set(korn.BAND_LEGENDE)
    with korn.use("en"):
        assert korn.tr(korn.KURVENFORMEN["linear"]) == "linear (polyline)"
        assert korn.tr(korn.BAND_LEGENDE_TEXT["rechts unten"]) == "lower right"
        assert [korn.tr(lab) for _, lab in korn.META_LEFT][0] == "Test no."
