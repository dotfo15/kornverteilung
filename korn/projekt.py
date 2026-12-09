"""Projektdatei: lesbares JSON mit eigener Endung .korn (ältere .json-Projekte lassen sich weiter öffnen)."""
from __future__ import annotations

import json
from pathlib import Path

from .i18n import N_, sprache_ok, tr
from .version import __version__

PROJEKT_EXT = ".korn"
PROJEKT_FORMAT = 2      # höchstes lesbares Format; erhöhen, wenn sich der Aufbau der Datei ändert
# Format 1: ohne KI-Import; 2: mit Quellen/KI-Import-Angaben (korn/quellen.py). Gespeichert wird das kleinste
# passende Format, damit Dateien ohne Import auch ältere Versionen öffnen.
# Bezeichnungen als Slugs (N_): bei der Anzeige mit tr() übersetzen
PROJEKT_FILETYPES = [(N_("project.kornverteilung_project"), "*" + PROJEKT_EXT),
                     (N_("project.export_with_embedded_project_pdf_png"), "*.pdf *.png"),
                     (N_("project.older_projects_json"), "*.json"), (N_("common.all_files"), "*.*")]
EXPORT_EXTS = (".pdf", ".png")      # exportierte Formblätter, aus denen sich das Projekt wieder öffnen lässt


def blatt_sprache(project: dict) -> str:
    """Sprache von Formblatt und Protokoll (meta.sprache: "de" | "en"; fehlt oder unbekannt -> "de")."""
    return sprache_ok((project.get("meta") or {}).get("sprache"))


def load_project(path) -> dict:
    """.korn/.json, oder ein exportiertes PDF/PNG mit eingebettetem Projekt."""
    if Path(path).suffix.lower() in EXPORT_EXTS:
        from .einbetten import projekt_aus_export
        data = projekt_aus_export(path)
        if data is None:
            raise ValueError(tr("project.file_contains_no_embedded_project_only"))
    else:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    fmt = data.get("format", 1)
    if not isinstance(fmt, int) or fmt > PROJEKT_FORMAT:
        raise ValueError(tr("project.file_was_saved_by_newer_program",
                            version=data.get("programmversion", "?"), installiert=__version__))
    return data


def project_bytes(project: dict) -> bytes:
    """Inhalt einer .korn-Datei (auch zum Einbetten in PDF und PNG)."""
    from .quellen import hat_ki_angaben
    data = {"format": 2 if hat_ki_angaben(project) else 1, "programmversion": __version__,
            **{k: v for k, v in project.items() if k not in ("format", "programmversion")}}
    return json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")


def save_project(path, project: dict) -> None:
    Path(path).write_bytes(project_bytes(project))
