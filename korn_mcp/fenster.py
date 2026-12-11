"""Laufende Kornverteilung-Fenster finden, eines auswählen, bei Bedarf das Programm starten
(laborkern.mcp.fenster; hier nur die Beschreibung eines Fensters mit seinen Kurven)."""
from __future__ import annotations

from laborkern.gui import steuerung
from laborkern.mcp import fenster as _lk
from laborkern.mcp.fenster import START_WARTEN_S, Fensterfehler, fenster, kurzliste, starten, waehlen

__all__ = ["START_WARTEN_S", "Fensterfehler", "fenster", "kurzliste", "starten", "waehlen"]


def _eintrag_text(f: dict) -> str:
    return steuerung.tr("mcp.window_pid_projekt_n_curves", pid=f["pid"],
                        projekt=f.get("path") or steuerung.tr("mcp.unsaved_project"),
                        n=len(f.get("curves") or []),
                        ungespeichert=steuerung.tr("mcp.unsaved_suffix") if f.get("unsaved_changes") else "")


_lk.eintrag_text = _eintrag_text
