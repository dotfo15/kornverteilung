"""Tkinter-Oberfläche mit Live-Vorschau.

Module:
    fenster        Hauptfenster (Werkzeugleiste, Reiter, Vorschau, Dateien)
    kopfdaten      Reiter Kopfdaten mit Logo
    araeometer     Reiter Aräometer
    baender        Reiter Körnungsbänder
    kurve          Reiter je Kurve
    widgets        Scrollrahmen, Eingabetabelle, gespeicherte Listen
    anpassung      Dialog: Mischungsanteile für ein Körnungsband
    sperre         Dialog: Projekt ist schon von einem anderen Programm geöffnet
    verlauf        Rückgängig/Wiederholen über Projekt-Schnappschüsse
    wiederherstellung  Wiederherstellungskopien und Dialog nach einem Absturz
    stil           Schriften, Farben, Tiefstellung, Auswahl mit übersetzten Texten
    sprache        Sprache der Oberfläche (T)
    einstellungen  Einstellungsdatei (Standardlogo, Siebsätze, Aräometer, Bänder)
"""
from pathlib import Path

from . import sprache
from .fenster import App


def run(path: Path | None = None) -> None:
    """Programm starten. Beim Sprachwechsel wird das Fenster mit demselben Projekt neu aufgebaut."""
    state = None
    while True:
        sprache.init(state["lang"] if state else None)
        app = App(None if state else path, state)
        app.mainloop()
        state = app.restart_state
        if state is None:
            app.freigeben()           # Sperrdatei des Projekts löschen
            break


__all__ = ["App", "run"]
