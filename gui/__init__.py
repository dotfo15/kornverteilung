"""Tkinter-Oberfläche mit Live-Vorschau.

Module:
    fenster        Hauptfenster (Werkzeugleiste, Reiter, Vorschau, Dateien)
    kopfdaten      Reiter Kopfdaten mit Logo
    araeometer     Reiter Aräometer
    baender        Reiter Körnungsbänder
    kurve          Reiter je Kurve
    widgets        Scrollrahmen, Eingabetabelle, gespeicherte Listen
    einstellungen  Einstellungsdatei (Standardlogo, Siebsätze, Aräometer, Bänder)
"""
from .fenster import App

__all__ = ["App"]
