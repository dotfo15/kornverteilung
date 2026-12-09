"""beispiel.pdf/.png müssen zur Programmversion und zu beispiel.korn passen (sonst: uv run installer/beispiele.py)."""
from __future__ import annotations

import importlib.util
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _modul():
    spec = importlib.util.spec_from_file_location("beispiele", ROOT / "installer" / "beispiele.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_beispiele_aktuell():
    gruende = _modul().veraltet()
    assert not gruende, "Beispiele veraltet – uv run installer/beispiele.py\n" + "\n".join(gruende)


def test_pruefung_erkennt_veraltete(tmp_path, monkeypatch):
    m = _modul()
    for f in ("beispiel.korn", "beispiel.pdf", "beispiel.png"):
        shutil.copy(ROOT / f, tmp_path / f)
    monkeypatch.setattr(m, "QUELLE", tmp_path / "beispiel.korn")
    monkeypatch.setattr(m, "AUSGABEN", (tmp_path / "beispiel.pdf", tmp_path / "beispiel.png"))
    assert m.veraltet() == []
    monkeypatch.setattr(m.korn, "__version__", "99.0.0")
    assert len(m.veraltet()) == 2 and "99.0.0" in m.veraltet()[0]
    monkeypatch.undo()
    monkeypatch.setattr(m, "QUELLE", tmp_path / "beispiel.korn")
    monkeypatch.setattr(m, "AUSGABEN", (tmp_path / "beispiel.pdf", tmp_path / "beispiel.png"))
    proj = m.korn.load_project(tmp_path / "beispiel.korn")
    proj["meta"]["pruefungs_nr"] = "anders"
    m.korn.save_project(tmp_path / "beispiel.korn", proj)
    assert any("passt nicht" in g for g in m.veraltet())
    m.erzeugen()
    assert m.veraltet() == []
    (tmp_path / "beispiel.png").unlink()
    assert m.veraltet() == ["beispiel.png fehlt"]
