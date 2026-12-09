"""PDF/A-Export (3b und 4f) mit veraPDF (Referenzprüfer der PDF Association) prüfen.

Wird übersprungen, wenn veraPDF nicht gefunden wird. Gesucht wird in dieser Reihenfolge:
Umgebungsvariable VERAPDF (Pfad zu verapdf bzw. verapdf.bat), `verapdf` im PATH,
%LOCALAPPDATA%\\Programs\\veraPDF. veraPDF braucht Java (JAVA_HOME oder java im PATH).
Mit VERAPDF_PFLICHT=1 (in der CI) schlägt der Test fehl statt übersprungen zu werden.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

import korn

ROOT = Path(__file__).resolve().parent.parent


def _verapdf() -> str | None:
    if os.environ.get("VERAPDF"):
        return os.environ["VERAPDF"]
    if found := shutil.which("verapdf"):
        return found
    local = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "veraPDF" / "verapdf.bat"
    return str(local) if local.is_file() else None


def _java_env() -> dict:
    env = dict(os.environ)
    if not env.get("JAVA_HOME") and not shutil.which("java"):
        # frisch installiertes Java ist im PATH laufender Prozesse noch nicht eingetragen
        for base in (Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Eclipse Adoptium",):
            for java in sorted(base.glob("*/bin/java.exe"), reverse=True):
                env["JAVA_HOME"] = str(java.parent.parent)
                env["PATH"] = str(java.parent) + os.pathsep + env.get("PATH", "")
                break
    return env


VERAPDF = _verapdf()
if VERAPDF is None and os.environ.get("VERAPDF_PFLICHT"):
    raise RuntimeError("VERAPDF_PFLICHT gesetzt, aber veraPDF nicht gefunden")
pytestmark = pytest.mark.skipif(VERAPDF is None, reason="veraPDF nicht installiert")


def _pruefen(pdf: Path, flavour: str = "3b") -> tuple[bool, list[str]]:
    out = subprocess.run([VERAPDF, "--flavour", flavour, "--format", "xml", str(pdf)],
                         capture_output=True, env=_java_env(), timeout=300, check=False)
    text = out.stdout.decode("utf-8", errors="replace")
    start = text.find("<?xml")
    assert start >= 0, f"keine Ausgabe von veraPDF:\n{text}\n{out.stderr.decode(errors='replace')}"
    root = ET.fromstring(text[start:])
    reports = root.findall(".//validationReport")
    assert reports, f"kein Prüfbericht:\n{text[:2000]}"
    rep = reports[0]
    assert rep.get("profileName", "").startswith(f"PDF/A-{flavour.upper()[0]}"), rep.get("profileName")
    fehler = [f"{r.get('clause')}-{r.get('testNumber')}: {(r.findtext('description') or '').strip()}"
              for r in rep.iter("rule") if r.get("status") == "failed"]
    return rep.get("isCompliant") == "true", fehler


@pytest.mark.parametrize("stufe", ["3b", "4f"])
@pytest.mark.parametrize("sprache", ["de", "en"])
def test_pdfa_konform(tmp_path, sprache, stufe):
    p = korn.load_project(ROOT / "beispiel.korn")
    p["meta"].update(pdfa=stufe, sprache=sprache)
    f = tmp_path / f"bericht-{sprache}.pdf"
    korn.export_pdf(f, p)
    ok, fehler = _pruefen(f, stufe)
    assert ok, f"veraPDF meldet Verstöße gegen PDF/A-{stufe}:\n" + "\n".join(fehler)


@pytest.mark.parametrize("stufe, erwartet", [("3b", "3b"), ("4f", "4")])
def test_pdfa_ohne_anhaenge(tmp_path, stufe, erwartet):
    """Ohne Anhänge wird aus 4f PDF/A-4 (4f verlangt mindestens eine eingebettete Datei)."""
    p = korn.load_project(ROOT / "beispiel.korn")
    p["meta"].update(pdfa=stufe, daten_einbetten=False)
    korn.export_pdf(tmp_path / "a.pdf", p)
    ok, fehler = _pruefen(tmp_path / "a.pdf", erwartet)
    assert ok, "\n".join(fehler)


def test_altes_projekt_pdfa_true(tmp_path):
    """Projekte von vor PDF/A-4 speichern pdfa: true; das bleibt PDF/A-3b."""
    p = korn.load_project(ROOT / "beispiel.korn")
    p["meta"]["pdfa"] = True
    korn.export_pdf(tmp_path / "a.pdf", p)
    ok, fehler = _pruefen(tmp_path / "a.pdf", "3b")
    assert ok, "\n".join(fehler)


@pytest.mark.parametrize("stufe", ["3b", "4f"])
def test_ohne_pdfa_nicht_konform(tmp_path, stufe):
    """Gegenprobe: das normale PDF erfüllt PDF/A nicht – der Prüfer prüft also wirklich."""
    p = korn.load_project(ROOT / "beispiel.korn")
    korn.export_pdf(tmp_path / "a.pdf", p)
    ok, fehler = _pruefen(tmp_path / "a.pdf", stufe)
    assert not ok and fehler


@pytest.mark.parametrize("stufe", ["3b", "4f"])
def test_pdfa_mit_quelldokument(tmp_path, stufe):
    """Ein eingebetteter Scan (KI-Import) als zusätzlicher Anhang bleibt PDF/A-konform."""
    from korn import quellen
    scan = tmp_path / "scan.pdf"
    korn.export_pdf(scan, korn.load_project(ROOT / "beispiel.korn"), einbetten=False)
    p = korn.load_project(ROOT / "beispiel.korn")
    q = quellen.neue_quelle(scan, modell="Test-KI", client="pytest")
    p["quellen"] = [q]
    p["kurven"][0]["import"] = {"quelle": q["id"], "modell": "Test-KI", "datum": q["datum"], "probleme": [],
                                "geprueft": None}
    p["meta"]["pdfa"] = stufe
    f = tmp_path / "mit-scan.pdf"
    korn.export_pdf(f, p)
    ok, fehler = _pruefen(f, stufe)
    assert ok, f"veraPDF meldet Verstöße gegen PDF/A-{stufe}:\n" + "\n".join(fehler)
