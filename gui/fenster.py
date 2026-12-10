"""Hauptfenster: Werkzeugleiste, Reiter links, Live-Vorschau rechts, Dateien."""
from __future__ import annotations

import base64
import copy
import datetime as _dt
import io
import os
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import korn
from korn import quellen
import korn.sperre
from korn.sperre import Gesperrt, Sperre

from .anpassung import FitDialog
from .araeometer import AraeometerTab
from .baender import BaenderTab
from . import sprache
from .einstellungen import load_settings, zuletzt, zuletzt_merken
from .kopfdaten import KopfdatenTab
from .kurve import CurveTab
from .sperre import GesperrtDialog, inhaber_text
from .sprache import T
from .stil import VORSCHAU, Choice, apply_theme
from .update import Updater
from .verlauf import Verlauf, projekt as aus_schnappschuss, schnappschuss
from .wiederherstellung import Sicherung, WiederherstellenDialog, verwaiste

ASSETS = Path(__file__).resolve().parent.parent / "assets"


def _gleich(a: Path, b: Path) -> bool:
    return os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))


SICHERN_MS = 60_000           # Abstand der Wiederherstellungskopien
KI_VERLAUF_ZEIGEN = 50        # so viele KI-Aktionen zeigt die Liste unter der Statuszeile

VIEWS = [("formblatt", korn.N_("ui.window.test_sheet")), ("protokoll", korn.N_("ui.window.calculation_report"))]


class App(tk.Tk):
    def __init__(self, path: Path | None, state: dict | None = None):
        """state: beim Sprachwechsel übernommener Zustand (Projekt, Datei, Ansicht, Reiter)."""
        super().__init__()
        apply_theme(self)
        self.restart_state = None
        self.sperre: Sperre | None = None
        self.nur_lesen = False
        self.quellen: list[dict] = []         # Quelldokumente ohne Daten (korn/quellen.py)
        self._quelldaten: dict[str, str] = {} # sha256 -> Base64; nicht in den Rückgängig-Schnappschüssen
        self.verlauf = Verlauf()              # Rückgängig/Wiederholen
        self._basis: str | None = None        # Stand der Datei (zuletzt geöffnet/gespeichert); None: nie gespeichert
        self._geaendert = False
        self._hist_job = None
        self._sicherung = Sicherung()         # Wiederherstellungskopie bei ungespeicherten Änderungen
        self._sicherung_job = None
        self._set_title()
        self._set_icon()
        self.geometry("1600x950")
        try:
            self.state("zoomed")
        except tk.TclError:
            pass
        self.path: Path | None = None
        self._job = None
        self._loading = False
        self._img = None
        self.updater = Updater(self)

        self._build_toolbar()
        self.status = tk.StringVar()
        leiste = ttk.Frame(self)
        leiste.pack(side="bottom", fill="x")
        self.ki_status = tk.StringVar()            # letzte Aktion einer KI über den Steuerkanal (gui/befehle.py)
        self.ki_verlauf: list[tuple[_dt.datetime, str]] = []   # alle KI-Aktionen dieses Fensters, älteste zuerst
        self._ki_label = ttk.Label(leiste, textvariable=self.ki_status, anchor="e", style="Ki.TLabel")
        self._ki_label.pack(side="right")
        self._ki_label.bind("<Button-1>", lambda e: self.ki_verlauf_zeigen(e.x_root, e.y_root))
        self._status = ttk.Label(leiste, textvariable=self.status, anchor="w", style="Status.TLabel")
        self._status.pack(side="left", fill="x", expand=True)
        ttk.Separator(self, orient="horizontal").pack(side="bottom", fill="x")
        self.status.trace_add("write", lambda *a: self._status.configure(
            style="Warn.TLabel" if self.status.get().startswith("⚠") else "Status.TLabel"))

        pw = ttk.PanedWindow(self, orient="horizontal")
        pw.pack(fill="both", expand=True)
        self.nb = ttk.Notebook(pw, width=640)
        pw.add(self.nb, weight=0)
        self.preview = tk.Label(pw, background=VORSCHAU)
        pw.add(self.preview, weight=1)
        self.preview.bind("<Configure>", lambda e: self.schedule())

        self.kopf = KopfdatenTab(self.nb, self.schedule, self.status.set)
        self.nb.add(self.kopf, text=T("ui.window.header"))
        self.araeometer = AraeometerTab(self.nb, self.schedule)
        self.nb.add(self.araeometer, text=T("ui.window.hydrometer"))
        self.baender = BaenderTab(self.nb, self.schedule)
        self.baender.app = self
        self.nb.add(self.baender, text=T("common.grading_envelopes"))
        self.curves: list[CurveTab] = []
        self.add_curve(select=False)

        if state:
            self.apply(state["project"])
            self.path = state["path"]
            self.sperre, self.nur_lesen = state.get("sperre"), state.get("nur_lesen", False)
            self.verlauf, self._basis = state["verlauf"], state["basis"]
            self._sicherung = state["sicherung"]
            self.ki_verlauf = state.get("ki_verlauf", [])
            if self.ki_verlauf:
                self._ki_status_setzen()
            self._geaendert = self.verlauf.aktuell != self._basis
            self._set_title()
            self._knoepfe()
            self.view.set(state["view"])
            self.nb.select(min(state["tab"], len(self.nb.tabs()) - 1))
        elif path:
            self._ausgangszustand()     # leeres Fenster gilt als unverändert, auch während Dialoge beim Laden
            self.load(path)
        else:
            self.kopf.set_logo(load_settings().get("standard_logo"))
            self._ausgangszustand()
        self.bind("<Control-s>", lambda e: self.save())
        self.bind("<Control-z>", self.rueckgaengig)
        self.bind("<Control-y>", self.wiederholen)
        self.bind("<Control-Z>", self.wiederholen)          # Strg+Umschalt+Z
        self.protocol("WM_DELETE_WINDOW", self.beenden)
        self.schedule()
        self._sicherung_job = self.after(SICHERN_MS, self._sichern_zyklus)
        if not state:
            self.after(300, self._wiederherstellung_anbieten)
            self.updater.check_on_startup()

    def _build_toolbar(self):
        bar = ttk.Frame(self, padding=(6, 5))
        bar.pack(fill="x")
        ttk.Separator(self, orient="horizontal").pack(fill="x")

        def group(items):
            for txt, cmd in items:
                ttk.Button(bar, text=txt, command=cmd, style="Toolbar.TButton").pack(side="left", padx=1)
            ttk.Separator(bar, orient="vertical").pack(side="left", fill="y", padx=8, pady=2)

        for txt, cmd in [(T("ui.window.new"), self.new), (T("ui.window.open_dialog"), self.open)]:
            ttk.Button(bar, text=txt, command=cmd, style="Toolbar.TButton").pack(side="left", padx=1)
        mb = ttk.Menubutton(bar, text=T("ui.recent.recent"), style="Toolbar.TMenubutton")
        self._zuletzt_menu = tk.Menu(mb, tearoff=False, postcommand=self._zuletzt_fuellen)
        mb["menu"] = self._zuletzt_menu
        mb.pack(side="left", padx=1)
        group([(T("ui.window.save"), self.save), (T("ui.save_as_dialog"), self.save_as)])
        self._btn_zurueck = ttk.Button(bar, text=T("ui.undo.undo"), command=self.rueckgaengig,
                                       style="Toolbar.TButton", state="disabled")
        self._btn_zurueck.pack(side="left", padx=1)
        self._btn_vor = ttk.Button(bar, text=T("ui.undo.redo"), command=self.wiederholen,
                                   style="Toolbar.TButton", state="disabled")
        self._btn_vor.pack(side="left", padx=1)
        ttk.Separator(bar, orient="vertical").pack(side="left", fill="y", padx=8, pady=2)
        group([(T("ui.window.export_pdf_dialog"), self.export_pdf), (T("ui.window.export_png_dialog"), self.export_png)])
        group([(T("ui.window.add_curve"), self.add_curve), (T("ui.window.copy_curve"), self.copy_curve),
               (T("ui.window.delete_curve"), self.remove_curve)])
        ttk.Label(bar, text=T("ui.window.view")).pack(side="left", padx=(0, 4))
        self.view = tk.StringVar(value="formblatt")
        self.view.trace_add("write", lambda *a: self.schedule())
        Choice(bar, self.view, [(k, T(v)) for k, v in VIEWS], width=22).pack(side="left")
        ttk.Button(bar, text=T("ui.window.check_for_updates_dialog"), command=self.updater.check,
                   style="Toolbar.TButton").pack(side="right", padx=1)
        self.ui_lang = tk.StringVar(value=sprache.UI)
        Choice(bar, self.ui_lang, list(korn.SPRACHEN.items()), width=9).pack(side="right", padx=(4, 10))
        ttk.Label(bar, text=T("ui.window.language")).pack(side="right")
        self.ui_lang.trace_add("write", lambda *a: self.switch_language(self.ui_lang.get()))

    def switch_language(self, code: str):
        """Sprache der Oberfläche wechseln: Einstellung speichern, Fenster mit demselben Projekt neu aufbauen."""
        if code == sprache.UI:
            return
        try:
            sprache.store(code)
        except OSError:
            pass  # gilt dann nur bis zum Beenden
        self._merken()
        for job in (self._job, self._hist_job, self._sicherung_job):   # nichts mehr für das alte Fenster
            if job:
                self.after_cancel(job)
        self._job = self._hist_job = self._sicherung_job = None
        tabs = self.nb.tabs()
        self.restart_state = {"project": self.collect(), "path": self.path, "view": self.view.get(),
                              "tab": tabs.index(self.nb.select()) if self.nb.select() in tabs else 0,
                              "lang": code, "sperre": self.sperre, "nur_lesen": self.nur_lesen,
                              "verlauf": self.verlauf, "basis": self._basis, "sicherung": self._sicherung,
                              "ki_verlauf": self.ki_verlauf}
        self.sperre = self._sicherung = None          # gehen an das neue Fenster über
        self.destroy()

    def ki_meldung(self, text: str):
        """Aktion einer KI in der Statuszeile nennen (bleibt stehen, bis die nächste kommt) und im Verlauf merken."""
        self.ki_verlauf.append((_dt.datetime.now(), text))
        self._ki_status_setzen()

    def _ki_status_setzen(self):
        zeit, text = self.ki_verlauf[-1]
        self.ki_status.set(T("ui.ai.status_prefix", aktion=text, zeit=zeit.strftime("%H:%M")))
        self._ki_label.configure(cursor="hand2")

    def ki_verlauf_eintraege(self) -> list[str]:
        """Bisherige KI-Aktionen, neueste zuerst, mit Uhrzeit (Datum, wenn nicht von heute)."""
        heute = _dt.date.today()
        return [T("ui.ai.history_entry", zeit=z.strftime("%H:%M:%S" if z.date() == heute else "%d.%m.%Y %H:%M:%S"),
                  aktion=t) for z, t in reversed(self.ki_verlauf[-KI_VERLAUF_ZEIGEN:])]

    def ki_verlauf_zeigen(self, x: int, y: int):
        """Klick auf die KI-Statuszeile: Liste der bisherigen KI-Aktionen aufklappen."""
        if not self.ki_verlauf:
            return
        m = tk.Menu(self, tearoff=False)
        m.add_command(label=T("ui.ai.history_title", n=len(self.ki_verlauf)), state="disabled")
        m.add_separator()
        for zeile in self.ki_verlauf_eintraege():
            m.add_command(label=zeile)
        try:
            m.tk_popup(x, y)
        finally:
            m.grab_release()

    def _set_title(self):
        doc = self.path.name if getattr(self, "path", None) else "DIN EN ISO 17892-4"
        if getattr(self, "_geaendert", False):
            doc = "*" + doc
        if getattr(self, "path", None) and getattr(self, "nur_lesen", False):
            doc += f" [{T('ui.lock.read_only')}]"
        elif getattr(self, "path", None) and getattr(self, "sperre", None) is None:
            doc += f" [{T('ui.lock.not_locked')}]"
        self.title(T("ui.window.particle_size_distribution") + f" {korn.__version__} – {doc}")

    def _set_icon(self):
        try:
            if sys.platform == "win32" and (ASSETS / "icon.ico").exists():
                self.iconbitmap(default=str(ASSETS / "icon.ico"))   # alle Größen, auch für Dialoge
            if (ASSETS / "icon.png").exists():
                self._icon = tk.PhotoImage(file=str(ASSETS / "icon.png"))
                self.iconphoto(True, self._icon)
        except tk.TclError:
            pass  # ohne Symbol weiterlaufen

    # ------------------------------------------------------------ model
    def collect(self, daten: bool = True) -> dict:
        """Projekt aus den Eingaben. daten=False: Quelldokumente ohne eingebettete Datei (für Schnappschüsse)."""
        meta, logo = self.kopf.get()
        meta["band_legende"] = self.baender.legende.get()
        p = {"meta": meta, "logo": logo, "araeometer": self.araeometer.get(),
             "baender": self.baender.get(), "kurven": [c.get() for c in self.curves]}
        if self.quellen:
            p["quellen"] = [{**q, "daten": self._quelldaten[q["sha256"]]}
                            if daten and q.get("sha256") in self._quelldaten else dict(q) for q in self.quellen]
            quellen.aufraeumen(p)             # nur Quellen, auf die noch eine Kurve oder ein Band verweist
        return p

    def quelle_anlegen(self, path, beschreibung="", modell="", client="", vorlage=None) -> dict:
        """Quelldokument ins Projekt aufnehmen (dieselbe Datei nur einmal); die Datei liegt in _quelldaten."""
        q = quellen.anlegen(self.quellen, path, beschreibung, modell, client, vorlage)
        if "daten" in q:
            self._quelldaten[q["sha256"]] = q.pop("daten")
        return q

    def apply(self, p: dict):
        self._loading = True
        try:
            self.quellen = []
            for q in p.get("quellen") or []:
                if q.get("daten") and q.get("sha256"):
                    self._quelldaten[q["sha256"]] = q["daten"]
                self.quellen.append({k: v for k, v in q.items() if k != "daten"})
            m = p.get("meta", {})
            self.kopf.set(m, p.get("logo"))
            self.araeometer.set(p.get("araeometer", {}))
            self.baender.set(p.get("baender", []), m.get("band_legende"))
            ks = p.get("kurven", []) or [{"name": "Probe 1"}]
            while len(self.curves) > len(ks):
                self._drop_curve(self.curves[-1])
            while len(self.curves) < len(ks):
                self.add_curve(select=False)
            for c, k in zip(self.curves, ks):
                c.set(k)
        finally:
            self._loading = False
        self.schedule()

    # ------------------------------------------------------------ curves
    def _current_curve(self) -> CurveTab | None:
        sel = self.nb.select()
        return next((c for c in self.curves if str(c) == sel), None)

    def _renumber(self):
        for i, c in enumerate(self.curves):
            self.nb.tab(c, text=T("common.curve_n", n=i + 1) + (" ∑" if c.is_mix() else ""))

    def add_curve(self, data: dict | None = None, select=True):
        ct = CurveTab(self.nb, len(self.curves), self.schedule)
        ct.request_fit = lambda: self.open_fit(ct)
        ct.app = self
        self.nb.add(ct, text="")
        self.curves.append(ct)
        if data:
            ct.set(data)
        self._renumber()
        if select:
            self.nb.select(ct)
        self.schedule()

    def copy_curve(self):
        src = self._current_curve() or (self.curves[-1] if self.curves else None)
        if src is None:
            return self.add_curve()
        data = copy.deepcopy(src.get())
        data.pop("id", None)                      # die Kopie bekommt eine eigene Kennung
        data["name"] = T("ui.sample_n", n=len(self.curves) + 1)
        self.add_curve(data)

    def _drop_curve(self, c: CurveTab):
        self.nb.forget(c)
        c.destroy()
        self.curves.remove(c)

    def remove_curve(self):
        c = self._current_curve()
        if c is None:
            messagebox.showinfo(T("ui.window.delete_curve"), T("ui.window.please_select_tab_of_curve_to"))
            return
        if len(self.curves) == 1:
            messagebox.showinfo(T("ui.window.delete_curve"), T("ui.window.last_curve_cannot_be_deleted"))
            return
        name = c.v["name"].get() or T("ui.window.this_curve")
        users = [m for m in self.curves if m is not c and m.is_mix() and c.cid in m.mix_values()]
        extra = ("\n\n" + T("ui.window.it_is_component_of_kurven_its",
                             kurven=", ".join(f"„{m.v['name'].get()}“" for m in users))) if users else ""
        if not messagebox.askyesno(T("ui.window.delete_curve"), T("ui.window.delete_name_with_all_its_data", name=name) + extra):
            return
        idx = self.curves.index(c)
        self._drop_curve(c)
        self._renumber()
        self.nb.select(self.curves[min(idx, len(self.curves) - 1)])
        self.schedule()

    def update_mix_sources(self):
        """Mischkurven bieten alle gemessenen Kurven als Ausgangskurven an."""
        srcs = [(c.cid, T("common.curve_n", n=i + 1) + ": " + (c.v["name"].get() or T("ui.window.no_name")))
                for i, c in enumerate(self.curves) if not c.is_mix()]
        for c in self.curves:
            c.update_sources([s for s in srcs if s[0] != c.cid])
        self._renumber()

    def open_fit(self, c: CurveTab):
        """Anteile einer Mischkurve an ein Körnungsband anpassen."""
        self.update_mix_sources()
        FitDialog(self, c, self.collect())

    # ------------------------------------------------------------ rendering
    def schedule(self, *_):
        if self._loading:
            return
        if self._job:
            self.after_cancel(self._job)
        self._job = self.after(250, self.render)
        if self._hist_job:                             # Rückgängig-Schritt nach einer Änderungspause
            self.after_cancel(self._hist_job)
        self._hist_job = self.after(400, self._merken)

    def render(self):
        self._job = None
        w, h = self.preview.winfo_width(), self.preview.winfo_height()
        if w < 50 or h < 50:
            return
        try:
            self.update_mix_sources()
            project = self.collect()
            blatt = korn.blatt_sprache(project)
            with korn.use(blatt):                          # Formblatt und Protokoll in der Sprache des Projekts
                results = korn.calc_all(project)
                if self.view.get() == "formblatt":
                    fig = korn.new_sheet_figure()
                    korn.draw_sheet(fig, project, results)
                else:
                    fig = korn.draw_report_pages(project, results, per_page=10_000)[0]
            dpi = max(30, min((w - 10) / (korn.W / 25.4), (h - 10) / (korn.H / 25.4)))
            buf = io.BytesIO()
            fig.savefig(buf, format="png", dpi=dpi, facecolor="white")
            self._img = tk.PhotoImage(data=base64.b64encode(buf.getvalue()))
            self.preview.configure(image=self._img)
            if blatt != sprache.UI:                        # Hinweise in der Sprache der Oberfläche
                results = korn.calc_all(project)
            warns = [T("common.curve_n", n=i + 1) + f": {w_}" for i, r in enumerate(results) if r for w_ in r.warnings]
            self.status.set("⚠  " + "   |   ".join(warns) if warns else "")
        except Exception as e:  # noqa: BLE001  – Vorschau soll nie abstürzen
            self.status.set("⚠  " + T("ui.window.error_fehler", fehler=e))

    # ------------------------------------------------------------ files
    # Sperre: korn/sperre.py. self.sperre hält die Sperre auf self.path (None: keine); self.nur_lesen:
    # schreibgeschützt geöffnet, weil ein anderes Programm die Datei offen hat.
    def _sperre_setzen(self, s: Sperre | None, nur_lesen: bool = False):
        if self.sperre is not None and self.sperre is not s:
            self.sperre.freigeben()
        self.sperre, self.nur_lesen = s, nur_lesen

    def freigeben(self):
        """Beim Beenden: Sperre lösen, Wiederherstellungskopie löschen."""
        self._sperre_setzen(None)
        if self._sicherung is not None:
            self._sicherung.loeschen()

    def _sperren(self, path: Path, fragen: bool = True):
        """(Sperre | None, Modus): "ok", "lesen", "bearbeiten", "ohne" (Sperre nicht anlegbar) oder None (abbrechen).
        fragen=False: bei fremder Sperre nicht fragen, sondern Gesperrt weiterreichen."""
        if self.sperre is not None and _gleich(self.sperre.path, path):
            return self.sperre, "ok"
        try:
            return Sperre(path).sperren(), "ok"
        except Gesperrt as e:
            if not fragen:
                raise
            return None, GesperrtDialog(self, path, e.inhaber).result
        except OSError as e:
            self.status.set(T("ui.lock.no_lock_status", fehler=e.strerror or e))
            return None, "ohne"

    # ------------------------------------------------------------ Änderungen, Rückgängig, Wiederherstellung
    def _merken(self):
        """Aktuellen Zustand als Rückgängig-Schritt merken und „geändert“ nachführen."""
        if self._hist_job:
            self.after_cancel(self._hist_job)
            self._hist_job = None
        if self._loading:
            return
        snap = schnappschuss(self.collect(daten=False))
        self.verlauf.merken(snap)
        self._zustand(snap)
        self._knoepfe()

    def _knoepfe(self):
        """Rückgängig/Wiederholen nur anklickbar, wenn es einen Schritt gibt."""
        self._btn_zurueck.state(["!disabled" if self.verlauf.kann_zurueck else "disabled"])
        self._btn_vor.state(["!disabled" if self.verlauf.kann_vor else "disabled"])

    def _zustand(self, snap: str):
        geaendert = snap != self._basis
        if geaendert != self._geaendert:
            self._geaendert = geaendert
            if not geaendert:                           # wieder auf dem gespeicherten Stand
                self._sicherung.loeschen()
            self._set_title()

    def geaendert(self) -> bool:
        """Gibt es ungespeicherte Änderungen?"""
        self._merken()
        return self._geaendert

    def _ausgangszustand(self, gespeichert: bool = True):
        """Nach Öffnen/Neu: Verlauf leeren; gespeichert=False: Stand gilt als ungespeichert."""
        snap = schnappschuss(self.collect(daten=False))
        self.verlauf.neu(snap)
        self._basis = snap if gespeichert else None
        self._geaendert = not gespeichert
        if gespeichert:
            self._sicherung.loeschen()
        self._set_title()
        self._knoepfe()

    def aenderungen_sichern(self) -> bool:
        """Vor dem Verwerfen des Projekts: bei Änderungen fragen. False: abbrechen."""
        if not self.geaendert():
            return True
        name = self.path.name if self.path else T("ui.recovery.untitled")
        ans = messagebox.askyesnocancel(T("ui.unsaved.title"), T("ui.unsaved.save_changes", name=name),
                                        icon="warning", parent=self)
        if ans is None:
            return False
        return self.save() if ans else True

    def beenden(self):
        if self.updater.laeuft:                         # Update läuft: der Fortschritt schließt die App selbst
            return
        if self.aenderungen_sichern():
            self.destroy()

    def _anwenden(self, snap: str):
        sel = self.nb.select()
        tabs = self.nb.tabs()
        idx = tabs.index(sel) if sel in tabs else 0
        self.apply(aus_schnappschuss(snap))
        neu = schnappschuss(self.collect(daten=False))
        self.verlauf.ersetzen(neu)
        self._zustand(neu)
        self._knoepfe()
        self.nb.select(min(idx, len(self.nb.tabs()) - 1))

    def rueckgaengig(self, *_):
        self._merken()
        snap = self.verlauf.zurueck()
        if snap is None:
            self.status.set(T("ui.undo.nothing_to_undo"))
        else:
            self._anwenden(snap)
        return "break"

    def wiederholen(self, *_):
        self._merken()
        snap = self.verlauf.vor()
        if snap is None:
            self.status.set(T("ui.undo.nothing_to_redo"))
        else:
            self._anwenden(snap)
        return "break"

    def _sichern_zyklus(self):
        self._sicherung_job = self.after(SICHERN_MS, self._sichern_zyklus)
        self._sichern()

    def _sichern(self):
        """Wiederherstellungskopie schreiben, wenn es ungespeicherte Änderungen gibt."""
        if not self.geaendert():
            return
        try:
            self._sicherung.schreiben(self.collect(), self.path, self.verlauf.aktuell)
        except OSError:
            pass                                        # nächster Versuch beim nächsten Durchlauf

    def _wiederherstellung_anbieten(self):
        try:
            liste = verwaiste()
        except OSError:
            return
        if liste:
            e = WiederherstellenDialog(self, liste).result
            if e is not None:
                self.wiederherstellen(e)

    def wiederherstellen(self, e):
        """Projekt aus einer Wiederherstellungskopie laden; es gilt als ungespeichert."""
        if not self.aenderungen_sichern():
            return
        try:
            project = e.projekt()
        except Exception as ex:  # noqa: BLE001
            messagebox.showerror(T("ui.recovery.title"), T("ui.window.file_could_not_be_read_fehler", fehler=ex))
            return
        pfad = e.pfad if e.pfad is not None and e.pfad.exists() else None
        s, modus = (None, "ohne") if pfad is None else self._sperren(pfad)
        if modus is None:
            return
        self._sperre_setzen(s, nur_lesen=modus == "lesen")
        self.apply(project)
        self.path = pfad
        self._ausgangszustand(gespeichert=False)
        self._sichern()                                 # eigene Kopie, bevor die alte gelöscht wird
        e.verwerfen()
        self.status.set(T("ui.recovery.restored_status", zeit=e.zeit_text()))

    # ------------------------------------------------------------ Dateien
    def _zuletzt_fuellen(self):
        m = self._zuletzt_menu
        m.delete(0, "end")
        liste = zuletzt()
        if not liste:
            m.add_command(label=T("ui.recent.empty"), state="disabled")
            return
        for i, p in enumerate(liste, 1):
            m.add_command(label=f"{i}  {p.name}  –  {p.parent}", underline=0 if i < 10 else -1,
                          command=lambda p=p: self.oeffnen(p))
        m.add_separator()
        m.add_command(label=T("ui.recent.clear"), command=self._zuletzt_leeren)

    def _zuletzt_leeren(self):
        for p in zuletzt():
            zuletzt_merken(p, entfernen=True)

    def new(self):
        if not self.aenderungen_sichern():
            return
        self._sperre_setzen(None)
        self.path = None
        self.apply({"kurven": [{"aktiv": True, "name": T("ui.sample_n", n=1)}],
                    "logo": load_settings().get("standard_logo")})
        self._ausgangszustand()

    def load(self, path: Path) -> bool:
        path = Path(path)
        try:
            project = korn.load_project(path)
        except Exception as e:  # noqa: BLE001
            messagebox.showerror(T("ui.window.open"), T("ui.window.file_could_not_be_read_fehler", fehler=e))
            return False
        aus_export = path.suffix.lower() in korn.EXPORT_EXTS
        s, modus = (None, "ohne") if aus_export else self._sperren(path)
        if modus is None:
            return False
        self._sperre_setzen(s, nur_lesen=modus == "lesen")
        self.apply(project)
        self.path = None if aus_export else path   # „Speichern“ fragt dann nach einer .korn-Datei
        self._ausgangszustand()
        zuletzt_merken(path)
        if aus_export:
            self.status.set(T("ui.window.project_taken_from_datei_use_save", datei=path.name))
        elif modus == "lesen":
            self.status.set(T("ui.lock.read_only_status"))
        elif modus == "bearbeiten":
            inh = korn.sperre.lesen(path)
            if inh:
                self.status.set(T("ui.lock.unlocked_status", **inhaber_text(inh)))
        return True

    def oeffnen(self, path: Path):
        """Zuletzt geöffnetes Projekt öffnen."""
        path = Path(path)
        if not path.exists():
            messagebox.showerror(T("ui.window.open"), T("ui.recent.missing", datei=str(path)))
            zuletzt_merken(path, entfernen=True)
            return
        if self.aenderungen_sichern():
            self.load(path)

    def open(self):
        if not self.aenderungen_sichern():
            return
        p = filedialog.askopenfilename(filetypes=korn.PROJEKT_FILETYPES)
        if p:
            self.load(Path(p))

    def save(self) -> bool:
        """Speichern; False, wenn nicht gespeichert wurde (abgebrochen oder Fehler)."""
        if not self.path:
            return self.save_as()
        if self.nur_lesen:
            self.status.set(T("ui.lock.read_only_status"))
            return self.save_as()
        if self.sperre is None:
            # ohne Sperre geöffnet: jetzt sperren, falls die Datei inzwischen frei ist, sonst nachfragen
            try:
                self._sperre_setzen(Sperre(self.path).sperren())
            except Gesperrt as e:
                if not messagebox.askyesno(T("ui.lock.save_title"), T(
                        "ui.lock.save_while_held", datei=self.path.name, **inhaber_text(e.inhaber)),
                        icon="warning", default="no"):
                    return False
            except OSError:
                pass
        project = self.collect()
        try:
            korn.save_project(self.path, project)
        except OSError as e:
            messagebox.showerror(T("ui.lock.save_title"), T("ui.unsaved.save_failed", datei=str(self.path),
                                                            fehler=e.strerror or e))
            return False
        snap = schnappschuss(self.collect(daten=False))
        self.verlauf.merken(snap)
        self._knoepfe()
        self._basis = snap
        self._geaendert = False
        self._sicherung.loeschen()
        zuletzt_merken(self.path)
        self._set_title()
        return True

    def save_as(self) -> bool:
        p = filedialog.asksaveasfilename(defaultextension=korn.PROJEKT_EXT, filetypes=korn.PROJEKT_FILETYPES[:1],
                                         initialfile=self._default_name(korn.PROJEKT_EXT))
        if not p:
            return False
        p = Path(p)
        try:
            s, _ = self._sperren(p, fragen=False)
        except Gesperrt as e:
            messagebox.showerror(T("ui.lock.save_title"),
                                 T("ui.lock.target_held", datei=p.name, **inhaber_text(e.inhaber)))
            return False
        self._sperre_setzen(s)
        self.path = p
        return self.save()

    def _default_name(self, ext):
        nr = self.kopf.meta["pruefungs_nr"].get().strip() or T("ui.window.grain_size_distribution")
        return (self.path.stem if self.path else nr) + ext

    def export_pdf(self):
        p = filedialog.asksaveasfilename(defaultextension=".pdf", initialfile=self._default_name(".pdf"),
                                         filetypes=[("PDF", "*.pdf")])
        if p:
            korn.export_pdf(p, copy.deepcopy(self.collect()))
            self.status.set(T("ui.window.pdf_saved_datei", datei=p))

    def export_png(self):
        p = filedialog.asksaveasfilename(defaultextension=".png", initialfile=self._default_name(".png"),
                                         filetypes=[("PNG", "*.png")])
        if p:
            korn.export_png(p, self.collect())
            self.status.set(T("ui.window.png_saved_datei", datei=p))
