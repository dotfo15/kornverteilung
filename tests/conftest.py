"""Gemeinsame Fixtures. Tests schreiben nie in die echte %APPDATA%-Einstellungsdatei."""
from __future__ import annotations

import pytest


@pytest.fixture(autouse=True)
def _settings_tmp(tmp_path, monkeypatch):
    from gui import einstellungen
    monkeypatch.setattr(einstellungen, "SETTINGS", tmp_path / "Kornverteilung" / "einstellungen.json")
    monkeypatch.delenv("KORNVERTEILUNG_GITHUB_TOKEN", raising=False)


def sieve_project(sizes, passing):
    """Kurve aus Durchgangswerten [%] je Sieb [mm]."""
    return {"siebung": {"eingabe": "durchgang", "siebe": [[d, p] for d, p in zip(sizes, passing)]}}
