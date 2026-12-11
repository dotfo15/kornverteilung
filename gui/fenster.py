"""Hauptfenster: Werkzeugleiste, Reiter links, Live-Vorschau rechts, Dateien.

Dateien, Sperre, Rückgängig, Wiederherstellung, Sprachwechsel, Updates und Vorschau kommen aus
laborkern.gui.fenster.DokumentFenster; hier die Reiter, Kurven, Quelldokumente und das Formblatt.
"""
from __future__ import annotations

import copy

import korn
from korn import quellen
from laborkern.gui import sprache
from laborkern.gui.einstellungen import load_settings
from laborkern.gui.fenster import DokumentFenster
from laborkern.gui.sprache import T
from tkinter import messagebox

from .anpassung import FitDialog
from .araeometer import AraeometerTab
from .baender import BaenderTab
from .kopfdaten import KopfdatenTab
from .kurve import CurveTab

VIEWS = [("formblatt", korn.N_("ui.window.test_sheet")), ("protokoll", korn.N_("ui.window.calculation_report"))]


class App(DokumentFenster):
    ANSICHTEN = VIEWS
    FILETYPES = korn.PROJEKT_FILETYPES

    def __init__(self, path=None, state: dict | None = None):
        """state: beim Sprachwechsel übernommener Zustand (Projekt, Datei, Ansicht, Reiter)."""
        self.quellen: list[dict] = []         # Quelldokumente ohne Daten (korn/quellen.py)
        self._quelldaten: dict[str, str] = {} # sha256 -> Base64; nicht in den Rückgängig-Schnappschüssen
        self.curves: list[CurveTab] = []
        super().__init__(path, state)

    # ------------------------------------------------------------ DokumentFenster
    def titel_text(self) -> str:
        return T("ui.window.particle_size_distribution")

    def aufbauen(self):
        self.kopf = KopfdatenTab(self.nb, self.schedule, self.status.set)
        self.nb.add(self.kopf, text=T("ui.window.header"))
        self.araeometer = AraeometerTab(self.nb, self.schedule)
        self.nb.add(self.araeometer, text=T("ui.window.hydrometer"))
        self.baender = BaenderTab(self.nb, self.schedule)
        self.baender.app = self
        self.nb.add(self.baender, text=T("common.grading_envelopes"))
        self.add_curve(select=False)

    def werkzeuge(self, gruppe):
        gruppe([(T("ui.window.add_curve"), self.add_curve), (T("ui.window.copy_curve"), self.copy_curve),
                (T("ui.window.delete_curve"), self.remove_curve)])

    def start_leer(self):
        self.kopf.set_logo(load_settings().get("standard_logo"))

    def leeres_projekt(self) -> dict:
        return {"kurven": [{"aktiv": True, "name": T("ui.sample_n", n=1)}],
                "logo": load_settings().get("standard_logo")}

    def projekt_laden(self, path) -> dict:
        return korn.load_project(path)

    def projekt_speichern(self, path, project: dict) -> None:
        korn.save_project(path, project)

    def projekt_bytes(self, project: dict) -> bytes:
        from korn.projekt import project_bytes
        return project_bytes(project)

    def standard_name(self) -> str:
        return self.kopf.meta["pruefungs_nr"].get().strip() or T("ui.window.grain_size_distribution")

    def vorschau(self, project: dict, ansicht: str):
        self.update_mix_sources()
        blatt = korn.blatt_sprache(project)
        with korn.use(blatt):                          # Formblatt und Protokoll in der Sprache des Projekts
            results = korn.calc_all(project)
            if ansicht == "formblatt":
                fig = korn.new_sheet_figure()
                korn.draw_sheet(fig, project, results)
            else:
                fig = korn.draw_report_pages(project, results, per_page=10_000)[0]
        if blatt != sprache.UI:                        # Hinweise in der Sprache der Oberfläche
            results = korn.calc_all(project)
        warns = [T("common.curve_n", n=i + 1) + f": {w_}" for i, r in enumerate(results) if r for w_ in r.warnings]
        return fig, warns

    def exportieren(self, path, project: dict, art: str) -> None:
        if art == "pdf":
            korn.export_pdf(path, copy.deepcopy(project))
        else:
            korn.export_png(path, project)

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

