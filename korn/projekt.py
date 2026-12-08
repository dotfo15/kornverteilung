"""Projektdatei: lesbares JSON mit eigener Endung .korn (ältere .json-Projekte lassen sich weiter öffnen)."""
from __future__ import annotations

import json
from pathlib import Path

from .version import __version__

PROJEKT_EXT = ".korn"
PROJEKT_FORMAT = 1      # erhöhen, wenn sich der Aufbau der Datei ändert (ältere Dateien dann umwandeln)
PROJEKT_FILETYPES = [("Kornverteilung-Projekt", "*" + PROJEKT_EXT), ("Ältere Projekte (JSON)", "*.json"),
                     ("Alle Dateien", "*.*")]


def load_project(path) -> dict:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    fmt = data.get("format", 1)
    if not isinstance(fmt, int) or fmt > PROJEKT_FORMAT:
        raise ValueError(f"Die Datei stammt aus einer neueren Programmversion ({data.get('programmversion', '?')}). "
                         f"Bitte Kornverteilung aktualisieren (installiert: {__version__}).")
    return data


def save_project(path, project: dict) -> None:
    data = {"format": PROJEKT_FORMAT, "programmversion": __version__,
            **{k: v for k, v in project.items() if k not in ("format", "programmversion")}}
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
