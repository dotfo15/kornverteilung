"""Gemeinsame Fixtures. Tests schreiben nie in die echte %APPDATA%-Einstellungsdatei."""
from __future__ import annotations

import pytest


@pytest.fixture(autouse=True)
def _settings_tmp(tmp_path, monkeypatch):
    from laborkern.gui import einstellungen
    monkeypatch.setattr(einstellungen, "SETTINGS", tmp_path / "Kornverteilung" / "einstellungen.json")
    monkeypatch.delenv("KORNVERTEILUNG_GITHUB_TOKEN", raising=False)


@pytest.fixture(scope="session")
def hauptfenster():
    """Ein Hauptfenster für alle GUI-Tests der Sitzung: Ein zweites Tk() nach destroy() findet unter Windows
    manchmal init.tcl nicht mehr. Ohne Anzeige werden die Tests übersprungen."""
    import tkinter as tk
    from gui import fenster
    from laborkern.gui import sprache, update
    update.Updater.check_on_startup = lambda self: None
    sprache.init("de")
    try:
        a = fenster.App(None)
    except tk.TclError as e:
        pytest.skip(f"keine Anzeige: {e}")
    a.update()
    yield a
    a.destroy()
    a.freigeben()


def sieve_project(sizes, passing):
    """Kurve aus Durchgangswerten [%] je Sieb [mm]."""
    return {"siebung": {"eingabe": "durchgang", "siebe": [[d, p] for d, p in zip(sizes, passing)]}}
