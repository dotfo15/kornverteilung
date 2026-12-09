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
    steuerung      Steuerkanal: andere Programme (MCP-Server korn_mcp) bedienen ein Fenster
    befehle        Befehle des Steuerkanals (Lesen, Bearbeiten, Import mit Prüfung und Quelle)
    verlauf        Rückgängig/Wiederholen über Projekt-Schnappschüsse
    wiederherstellung  Wiederherstellungskopien und Dialog nach einem Absturz
    stil           Schriften, Farben, Tiefstellung, Auswahl mit übersetzten Texten
    sprache        Sprache der Oberfläche (T)
    einstellungen  Einstellungsdatei (Standardlogo, Siebsätze, Aräometer, Bänder)
"""
from pathlib import Path


def __getattr__(name):
    # Fenster erst bei Bedarf laden: der MCP-Server braucht nur gui.steuerung, ohne Tk und matplotlib
    if name == "App":
        from .fenster import App
        return App
    raise AttributeError(name)


def run(path: Path | None = None) -> None:
    """Programm starten. Beim Sprachwechsel wird das Fenster mit demselben Projekt neu aufgebaut.
    Der Steuerkanal (gui/steuerung.py) gilt für den ganzen Prozess und wird an jedes neue Fenster gebunden."""
    from . import sprache
    from .befehle import ausfuehren
    from .fenster import App
    from .steuerung import Steuerkanal
    try:
        kanal = Steuerkanal(ausfuehren)
    except OSError:
        kanal = None                  # ohne Steuerkanal weiterlaufen (KI-Zugriff dann nicht möglich)
    state = None
    try:
        while True:
            sprache.init(state["lang"] if state else None)
            app = App(None if state else path, state)
            if kanal:
                kanal.binden(app)
            app.mainloop()
            state = app.restart_state
            if state is None:
                app.freigeben()           # Sperrdatei des Projekts löschen
                break
    finally:
        if kanal:
            kanal.schliessen()


__all__ = ["App", "run"]
