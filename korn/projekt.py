"""Projektdatei: lesbares JSON mit eigener Endung .korn (ältere .json-Projekte lassen sich weiter öffnen)."""
from __future__ import annotations

import json
from pathlib import Path

from .i18n import N_, sprache_ok, tr
from .version import __version__

PROJEKT_EXT = ".korn"
PROJEKT_FORMAT = 1      # erhöhen, wenn sich der Aufbau der Datei ändert (ältere Dateien dann umwandeln)
# Bezeichnungen deutsch (N_): bei der Anzeige mit tr() übersetzen
PROJEKT_FILETYPES = [(N_("Kornverteilung-Projekt"), "*" + PROJEKT_EXT), (N_("Ältere Projekte (JSON)"), "*.json"),
                     (N_("Alle Dateien"), "*.*")]


def blatt_sprache(project: dict) -> str:
    """Sprache von Formblatt und Protokoll (meta.sprache: "de" | "en"; fehlt oder unbekannt -> "de")."""
    return sprache_ok((project.get("meta") or {}).get("sprache"))


def load_project(path) -> dict:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    fmt = data.get("format", 1)
    if not isinstance(fmt, int) or fmt > PROJEKT_FORMAT:
        raise ValueError(tr("Die Datei stammt aus einer neueren Programmversion ({version}). "
                            "Bitte Kornverteilung aktualisieren (installiert: {installiert}).",
                            version=data.get("programmversion", "?"), installiert=__version__))
    return data


def save_project(path, project: dict) -> None:
    data = {"format": PROJEKT_FORMAT, "programmversion": __version__,
            **{k: v for k, v in project.items() if k not in ("format", "programmversion")}}
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
