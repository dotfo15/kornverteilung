"""Tkinter-Oberfläche mit Live-Vorschau (Grundgerüst aus laborkern.gui).

Module:
    fenster        Hauptfenster (Reiter, Kurven, Quelldokumente; Rest in laborkern.gui.fenster)
    kopfdaten      Reiter Kopfdaten mit Logo
    araeometer     Reiter Aräometer
    baender        Reiter Körnungsbänder
    kurve          Reiter je Kurve
    anpassung      Dialog: Mischungsanteile für ein Körnungsband
    befehle        Befehle des Steuerkanals (Lesen, Bearbeiten, Import mit Prüfung und Quelle)
    ki_import      Hinweis zu KI-Importen im Kurvenreiter
Allgemeine Bausteine (Einstellungen, Sprache, Stil, Widgets, Verlauf, Wiederherstellung, Sperre, Update,
Steuerkanal) liegen in laborkern.gui.
"""
from pathlib import Path


def __getattr__(name):
    # Fenster erst bei Bedarf laden: der MCP-Server braucht nur den Steuerkanal, ohne Tk und matplotlib
    if name == "App":
        from .fenster import App
        return App
    raise AttributeError(name)


def run(path: Path | None = None) -> None:
    """Programm starten (laborkern.gui.run mit dem Steuerkanal für den MCP-Server korn_mcp)."""
    import laborkern.gui

    from .befehle import ausfuehren
    from .fenster import App
    laborkern.gui.run(App, path, ausfuehren)


__all__ = ["App", "run"]
