"""Laufende Kornverteilung-Fenster finden, eines auswählen, bei Bedarf das Programm starten."""
from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path

from gui import steuerung

ROOT = Path(__file__).resolve().parent.parent
START_WARTEN_S = 60


class Fensterfehler(Exception):
    pass


def fenster() -> list[dict]:
    """Infos aller erreichbaren Fenster (tote Pipes werden übersprungen)."""
    out = []
    for pid in steuerung.fenster_pids():
        try:
            out.append(steuerung.senden(pid, "info", timeout=30))
        except (OSError, TimeoutError, RuntimeError, EOFError):
            continue
    return out


def _startbefehl(projekt: str | None) -> list[str]:
    extra = [projekt] if projekt else []
    if getattr(sys, "frozen", False):
        exe = Path(sys.executable).with_name("Kornverteilung.exe")
        if not exe.exists():
            raise Fensterfehler(steuerung.tr("mcp.exe_not_found_next_to_pfad", pfad=sys.executable))
        return [str(exe), *extra]
    py = Path(sys.executable)
    pyw = py.with_name("pythonw.exe")
    return [str(pyw if pyw.exists() else py), str(ROOT / "app.py"), *extra]


def starten(projekt: str | None = None) -> dict:
    """Programm starten und warten, bis sein Steuerkanal antwortet."""
    vorher = set(steuerung.fenster_pids())
    flags = 0
    if sys.platform == "win32":
        flags = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
    # stdin/stdout nicht erben: darüber spricht der MCP-Server mit dem Client
    subprocess.Popen(_startbefehl(projekt), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL, creationflags=flags, close_fds=True, cwd=str(ROOT))
    ende = time.monotonic() + START_WARTEN_S
    while time.monotonic() < ende:
        for pid in set(steuerung.fenster_pids()) - vorher:
            try:
                return steuerung.senden(pid, "info", timeout=10)
            except (OSError, TimeoutError, RuntimeError, EOFError):
                pass
        time.sleep(0.25)
    raise Fensterfehler(steuerung.tr("mcp.started_but_not_responding"))


def _passt(info: dict, wahl: str) -> bool:
    if str(info.get("pid")) == wahl.strip():
        return True
    pfad = info.get("path") or ""
    if not pfad:
        return False
    w = wahl.strip().strip('"').casefold()
    p = pfad.casefold()
    return p == w or os.path.normcase(p) == os.path.normcase(w) or Path(p).name == w or Path(p).stem == w


def waehlen(window: str | int | None, starten_wenn_keins: bool = True) -> int:
    """pid des gemeinten Fensters: pid, Projektpfad oder Dateiname; ohne Angabe das einzige Fenster."""
    # pid oder einziges Fenster: direkt über die offene Pipe, ohne jedes Fenster erst nach info zu fragen
    # (ein beschäftigtes Fenster, z. B. beim Neuzeichnen, darf die Auswahl nicht verfehlen)
    pids = steuerung.fenster_pids()
    if window not in (None, "") and str(window).strip().isdigit() and int(str(window).strip()) in pids:
        return int(str(window).strip())
    if window in (None, "") and len(pids) == 1:
        return pids[0]
    alle = fenster()
    if window not in (None, ""):
        treffer = [f for f in alle if _passt(f, str(window))]
        if len(treffer) == 1:
            return treffer[0]["pid"]
        raise Fensterfehler(steuerung.tr("mcp.no_unique_window_for", window=window, offen=kurzliste(alle)))
    if len(alle) == 1:
        return alle[0]["pid"]
    if not alle:
        if starten_wenn_keins:
            return starten()["pid"]
        raise Fensterfehler(steuerung.tr("mcp.no_window_open"))
    raise Fensterfehler(steuerung.tr("mcp.several_windows_open", offen=kurzliste(alle)))


def kurzliste(alle: list[dict]) -> str:
    return "; ".join(steuerung.tr("mcp.window_pid_projekt_n_curves", pid=f["pid"],
                                  projekt=f.get("path") or steuerung.tr("mcp.unsaved_project"),
                                  n=len(f.get("curves") or []),
                                  ungespeichert=steuerung.tr("mcp.unsaved_suffix") if f.get("unsaved_changes") else "")
                     for f in alle) or steuerung.tr("mcp.no_windows")
