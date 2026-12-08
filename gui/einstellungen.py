"""Einstellungsdatei %APPDATA%/Kornverteilung/einstellungen.json: Standardlogo und gespeicherte Listen."""
from __future__ import annotations

import json
import os
from pathlib import Path

SETTINGS = Path(os.environ.get("APPDATA") or Path.home()) / "Kornverteilung" / "einstellungen.json"


def load_settings() -> dict:
    try:
        return json.loads(SETTINGS.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_settings(data: dict) -> None:
    SETTINGS.parent.mkdir(parents=True, exist_ok=True)
    SETTINGS.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def library(kind: str) -> dict:
    """Gespeicherte Siebsätze ('siebsaetze'), Aräometer ('araeometer') oder Bänder ('baender')."""
    return load_settings().get(kind, {})


def library_store(kind: str, name: str, value) -> None:
    st = load_settings()
    lib = st.setdefault(kind, {})
    if value is None:
        lib.pop(name, None)
    else:
        lib[name] = value
    save_settings(st)
