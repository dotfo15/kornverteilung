"""Programmversion und Programmangaben für laborkern. Für ein Update hier und in pyproject.toml erhöhen
(installer/build.py prüft beides).

Ohne matplotlib ladbar: der MCP-Server liest diese Datei direkt (korn_mcp/server.py), denn „import korn“
lüde das ganze Paket.
"""
from pathlib import Path

from laborkern import App, einrichten

__version__ = "0.6.0b3"

APP = einrichten(App(name="Kornverteilung", kurz="kornverteilung", version=__version__, projekt_ext=".korn",
                     norm="DIN EN ISO 17892-4", repo="dotfo15/kornverteilung",
                     ordner=Path(__file__).resolve().parent.parent,
                     app_id="Kornverteilung.DIN-EN-ISO-17892-4"))
