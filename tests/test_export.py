"""PDF und PNG tragen Dokumentangaben (Programm, Titel, Prüfungs-Nr., Bauvorhaben, Bearbeiter, Sprache)."""
from __future__ import annotations

import datetime as dt
from pathlib import Path

import pymupdf
import pytest
from PIL import Image

import korn
from korn.export import dokument_info

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def projekt():
    p = korn.load_project(ROOT / "beispiel.korn")
    p["meta"]["sprache"] = "de"
    return p


def test_pdf_metadaten(projekt, tmp_path):
    vor = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    f = tmp_path / "a.pdf"
    korn.export_pdf(f, projekt)
    m = pymupdf.open(f).metadata
    assert m["creator"] == f"Kornverteilung {korn.__version__}"
    assert m["producer"].startswith(f"Kornverteilung {korn.__version__}")
    assert m["title"] == "Bestimmung der Korngrößenverteilung – Sieb-/Sedimentationsanalyse – 2026-001"
    assert m["author"] == "Labor"
    assert m["subject"] == "nach DIN EN ISO 17892-4 – Beispielprojekt"
    assert "2026-001" in m["keywords"] and "Probe 2" in m["keywords"]
    # Erstellungsdatum in UTC und plausibel
    d = dt.datetime.strptime(m["creationDate"][2:16], "%Y%m%d%H%M%S").replace(tzinfo=dt.timezone.utc)
    assert m["creationDate"].endswith("Z") and abs((d - vor).total_seconds()) < 120


def test_png_metadaten(projekt, tmp_path):
    f = tmp_path / "a.png"
    korn.export_png(f, projekt, dpi=50)
    t = Image.open(f).text
    assert t["Software"] == f"Kornverteilung {korn.__version__}"
    assert t["Title"].endswith("– 2026-001") and "Korngrößenverteilung" in t["Title"]
    assert t["Author"] == "Labor" and t["Language"] == "de"
    assert "Beispielprojekt" in t["Description"]
    assert dt.datetime.fromisoformat(t["Creation Time"]).tzinfo is not None


def test_metadaten_in_blattsprache(projekt, tmp_path):
    projekt["meta"]["sprache"] = "en"
    f = tmp_path / "a.png"
    korn.export_png(f, projekt, dpi=50)
    t = Image.open(f).text
    assert t["Title"].startswith("Determination of particle size distribution")
    assert t["Description"].startswith("according to DIN EN ISO 17892-4") and t["Language"] == "en"


def test_leere_angaben_fehlen():
    info = dokument_info({"kurven": []}, [])
    assert info["Author"] == "" and info["Creator"] == f"Kornverteilung {korn.__version__}"
    assert info["Keywords"] == "DIN EN ISO 17892-4"
