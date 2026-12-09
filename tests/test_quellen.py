"""Quelldokumente (Scans) im Projekt: Format, Einbetten in PDF/PNG, Wiederöffnen, Herkunftsvermerk."""
from __future__ import annotations

import base64
import json
from pathlib import Path

import pytest

import korn
from korn import projekt, quellen
from korn.einbetten import eingebettete_dateien
from korn.i18n import use

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def scan(tmp_path):
    f = tmp_path / "Siebblatt BB X01-1.png"
    f.write_bytes(b"\x89PNG\r\n\x1a\n" + bytes(range(256)) * 40)
    return f


def mit_import(scan):
    p = korn.load_project(ROOT / "beispiel.korn")
    q = quellen.neue_quelle(scan, modell="Claude Opus 5.5", client="Claude Desktop 1.0")
    p["quellen"] = [q]
    p["kurven"][0]["import"] = {"quelle": q["id"], "modell": "Claude Opus 5.5", "client": "Claude Desktop 1.0",
                                "datum": q["datum"], "probleme": [{"slug": "check.gap", "werte": {"d": 1.0}}],
                                "geprueft": None}
    return p, q


def test_neue_quelle(scan):
    q = quellen.neue_quelle(scan, beschreibung="Blatt 1", modell="M", client="C")
    assert q["name"] == scan.name and q["mime"] == "image/png" and q["groesse"] == scan.stat().st_size
    assert quellen.daten(q) == scan.read_bytes() and quellen.eingebettet(q)
    leer = quellen.neue_quelle(beschreibung="Bild aus dem Chat", modell="M")
    assert not quellen.eingebettet(leer) and quellen.daten(leer) is None


def test_zu_gross(scan, monkeypatch):
    monkeypatch.setattr(quellen, "MAX_GROESSE", 10)
    with pytest.raises(ValueError):
        quellen.neue_quelle(scan)


def test_notiz(scan):
    p, q = mit_import(scan)
    with use("de"):
        n = quellen.notiz(q, p["kurven"][0]["import"])
        assert n.startswith("gelesen von Claude Opus 5.5 (Claude Desktop 1.0) aus „Siebblatt BB X01-1.png“ am ")
        assert "Bild aus dem Chat" in quellen.notiz(quellen.neue_quelle(beschreibung="Bild aus dem Chat"))
    with use("en"):
        assert quellen.notiz(q).startswith("read by Claude Opus 5.5 (Claude Desktop 1.0) from")


def test_format_nur_mit_ki_angaben(tmp_path, scan):
    p = korn.load_project(ROOT / "beispiel.korn")
    assert json.loads(projekt.project_bytes(p))["format"] == 1
    p2, _ = mit_import(scan)
    assert json.loads(projekt.project_bytes(p2))["format"] == 2
    p3 = korn.load_project(ROOT / "beispiel.korn")
    p3["kurven"][0]["import"] = {"quelle": None, "modell": "M", "geprueft": None}
    assert json.loads(projekt.project_bytes(p3))["format"] == 2
    f = tmp_path / "x.korn"
    korn.save_project(f, p2)
    assert korn.load_project(f)["quellen"][0]["daten"] == p2["quellen"][0]["daten"]


def test_aeltere_version_lehnt_format_2_ab(tmp_path, scan, monkeypatch):
    p, _ = mit_import(scan)
    f = tmp_path / "x.korn"
    korn.save_project(f, p)
    monkeypatch.setattr(projekt, "PROJEKT_FORMAT", 1)          # so prüft 0.4.x
    with use("de"), pytest.raises(ValueError, match="neueren"):
        korn.load_project(f)


def test_pdf_scan_einmal_als_anhang(tmp_path, scan):
    p, q = mit_import(scan)
    f = tmp_path / "bericht.pdf"
    korn.export_pdf(f, p)
    dateien = eingebettete_dateien(f)
    assert dateien[quellen.anhang_name(q)] == scan.read_bytes()
    kp = json.loads(dateien["bericht.korn"])
    assert "daten" not in kp["quellen"][0] and kp["quellen"][0]["anhang"] == quellen.anhang_name(q)
    assert kp["format"] == 2
    wieder = korn.load_project(f)                                # Scan wird wieder eingesetzt
    assert quellen.daten(wieder["quellen"][0]) == scan.read_bytes() and "anhang" not in wieder["quellen"][0]
    assert wieder["kurven"][0]["import"]["quelle"] == q["id"]


def test_png_enthaelt_scan(tmp_path, scan):
    p, q = mit_import(scan)
    f = tmp_path / "bericht.png"
    korn.export_png(f, p, dpi=50)
    wieder = korn.load_project(f)
    assert base64.b64decode(wieder["quellen"][0]["daten"]) == scan.read_bytes()


def test_pdf_ohne_einbetten_ohne_scan(tmp_path, scan):
    p, _ = mit_import(scan)
    f = tmp_path / "bericht.pdf"
    korn.export_pdf(f, p, einbetten=False)
    assert eingebettete_dateien(f) == {}
