"""Projektdatei: lesbares JSON mit eigener Endung .korn (ältere .json-Projekte lassen sich weiter öffnen).
Lesen und Schreiben über laborkern.projekt; hier Format und Dateitypen von Kornverteilung."""
from __future__ import annotations

from pathlib import Path

from laborkern import projekt as _lk
from laborkern.projekt import EXPORT_EXTS, blatt_sprache

from .i18n import N_

PROJEKT_EXT = ".korn"
PROJEKT_FORMAT = 2      # höchstes lesbares Format; erhöhen, wenn sich der Aufbau der Datei ändert
# Format 1: ohne KI-Import; 2: mit Quellen/KI-Import-Angaben (korn/quellen.py). Gespeichert wird das kleinste
# passende Format, damit Dateien ohne Import auch ältere Versionen öffnen.
# Bezeichnungen als Slugs (N_): bei der Anzeige mit tr() übersetzen
PROJEKT_FILETYPES = [(N_("project.kornverteilung_project"), "*" + PROJEKT_EXT),
                     (N_("project.export_with_embedded_project_pdf_png"), "*.pdf *.png"),
                     (N_("project.older_projects_json"), "*.json"), (N_("common.all_files"), "*.*")]

__all__ = ["EXPORT_EXTS", "PROJEKT_EXT", "PROJEKT_FILETYPES", "PROJEKT_FORMAT", "blatt_sprache", "load_project",
           "project_bytes", "save_project"]


def load_project(path) -> dict:
    """.korn/.json, oder ein exportiertes PDF/PNG mit eingebettetem Projekt."""
    from .quellen import aus_export
    return _lk.load_project(path, PROJEKT_FORMAT, aus_export)


def project_bytes(project: dict) -> bytes:
    """Inhalt einer .korn-Datei (auch zum Einbetten in PDF und PNG)."""
    from .quellen import hat_ki_angaben
    return _lk.project_bytes(project, 2 if hat_ki_angaben(project) else 1)


def save_project(path, project: dict) -> None:
    Path(path).write_bytes(project_bytes(project))
