"""Hauptfenster: Werkzeugleiste, Reiter links, Live-Vorschau rechts, Dateien."""
from __future__ import annotations

import base64
import copy
import io
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import korn

from .anpassung import FitDialog
from .araeometer import AraeometerTab
from .baender import BaenderTab
from .einstellungen import load_settings
from .kopfdaten import KopfdatenTab
from .kurve import CurveTab
from .update import Updater

ASSETS = Path(__file__).resolve().parent.parent / "assets"


class App(tk.Tk):
    def __init__(self, path: Path | None):
        super().__init__()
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
        ttk.Label(self, textvariable=self.status, anchor="w", padding=(6, 2), foreground="#a33").pack(
            side="bottom", fill="x")

        pw = ttk.PanedWindow(self, orient="horizontal")
        pw.pack(fill="both", expand=True)
        self.nb = ttk.Notebook(pw, width=560)
        pw.add(self.nb, weight=0)
        self.preview = tk.Label(pw, background="#808080")
        pw.add(self.preview, weight=1)
        self.preview.bind("<Configure>", lambda e: self.schedule())

        self.kopf = KopfdatenTab(self.nb, self.schedule, self.status.set)
        self.nb.add(self.kopf, text="Kopfdaten")
        self.araeometer = AraeometerTab(self.nb, self.schedule)
        self.nb.add(self.araeometer, text="Aräometer")
        self.baender = BaenderTab(self.nb, self.schedule)
        self.nb.add(self.baender, text="Körnungsbänder")
        self.curves: list[CurveTab] = []
        self.add_curve(select=False)

        if path:
            self.load(path)
        else:
            self.kopf.set_logo(load_settings().get("standard_logo"))
        self.bind("<Control-s>", lambda e: self.save())
        self.schedule()
        self.updater.check_on_startup()

    def _build_toolbar(self):
        bar = ttk.Frame(self, padding=4)
        bar.pack(fill="x")
        for txt, cmd in [("Neu", self.new), ("Öffnen…", self.open), ("Speichern", self.save),
                         ("Speichern unter…", self.save_as), ("PDF exportieren…", self.export_pdf),
                         ("PNG exportieren…", self.export_png)]:
            ttk.Button(bar, text=txt, command=cmd).pack(side="left", padx=2)
        ttk.Separator(bar, orient="vertical").pack(side="left", fill="y", padx=8)
        for txt, cmd in [("+ Kurve", self.add_curve), ("Kurve kopieren", self.copy_curve),
                         ("Kurve löschen", self.remove_curve)]:
            ttk.Button(bar, text=txt, command=cmd).pack(side="left", padx=2)
        ttk.Label(bar, text="   Ansicht:").pack(side="left")
        self.view = tk.StringVar(value="Formblatt")
        vb = ttk.Combobox(bar, textvariable=self.view, values=["Formblatt", "Berechnungsprotokoll"],
                          state="readonly", width=22)
        vb.pack(side="left")
        vb.bind("<<ComboboxSelected>>", lambda e: self.schedule())
        ttk.Button(bar, text="Nach Updates suchen…", command=self.updater.check).pack(side="right", padx=2)

    def _set_title(self):
        doc = self.path.name if getattr(self, "path", None) else "DIN EN ISO 17892-4"
        self.title(f"Korngrößenverteilung {korn.__version__} – {doc}")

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
    def collect(self) -> dict:
        meta, logo = self.kopf.get()
        meta["band_legende"] = self.baender.legende.get()
        return {"meta": meta, "logo": logo, "araeometer": self.araeometer.get(),
                "baender": self.baender.get(), "kurven": [c.get() for c in self.curves]}

    def apply(self, p: dict):
        self._loading = True
        try:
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
            self.nb.tab(c, text=f"Kurve {i + 1}")

    def add_curve(self, data: dict | None = None, select=True):
        ct = CurveTab(self.nb, len(self.curves), self.schedule)
        ct.request_fit = lambda: self.open_fit(ct)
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
        data["name"] = f"Probe {len(self.curves) + 1}"
        self.add_curve(data)

    def _drop_curve(self, c: CurveTab):
        self.nb.forget(c)
        c.destroy()
        self.curves.remove(c)

    def remove_curve(self):
        c = self._current_curve()
        if c is None:
            messagebox.showinfo("Kurve löschen", "Bitte zuerst den Reiter der Kurve auswählen, die gelöscht werden soll.")
            return
        if len(self.curves) == 1:
            messagebox.showinfo("Kurve löschen", "Die letzte Kurve kann nicht gelöscht werden.")
            return
        name = c.v["name"].get() or "diese Kurve"
        users = [m for m in self.curves if m is not c and m.is_mix() and c.cid in m.mix_values()]
        extra = ("\n\nSie ist Ausgangskurve von " + ", ".join(f"„{m.v['name'].get()}“" for m in users)
                 + "; ihr Anteil dort entfällt.") if users else ""
        if not messagebox.askyesno("Kurve löschen", f"„{name}“ mit allen Eingaben löschen?{extra}"):
            return
        idx = self.curves.index(c)
        self._drop_curve(c)
        self._renumber()
        self.nb.select(self.curves[min(idx, len(self.curves) - 1)])
        self.schedule()

    def update_mix_sources(self):
        """Mischkurven bieten alle gemessenen Kurven als Ausgangskurven an."""
        srcs = [(c.cid, f"Kurve {i + 1}: {c.v['name'].get() or '(ohne Namen)'}")
                for i, c in enumerate(self.curves) if not c.is_mix()]
        for c in self.curves:
            c.update_sources([s for s in srcs if s[0] != c.cid])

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

    def render(self):
        self._job = None
        w, h = self.preview.winfo_width(), self.preview.winfo_height()
        if w < 50 or h < 50:
            return
        try:
            self.update_mix_sources()
            project = self.collect()
            results = korn.calc_all(project)
            if self.view.get() == "Formblatt":
                fig = korn.new_sheet_figure()
                korn.draw_sheet(fig, project, results)
            else:
                fig = korn.draw_report_pages(project, results, per_page=10_000)[0]
            dpi = max(30, min((w - 10) / (korn.W / 25.4), (h - 10) / (korn.H / 25.4)))
            buf = io.BytesIO()
            fig.savefig(buf, format="png", dpi=dpi, facecolor="white")
            self._img = tk.PhotoImage(data=base64.b64encode(buf.getvalue()))
            self.preview.configure(image=self._img)
            warns = [f"Kurve {i + 1}: {w_}" for i, r in enumerate(results) if r for w_ in r.warnings]
            self.status.set("   |   ".join(warns))
        except Exception as e:  # noqa: BLE001  – Vorschau soll nie abstürzen
            self.status.set(f"Fehler: {e}")

    # ------------------------------------------------------------ files
    def new(self):
        self.path = None
        self._set_title()
        self.apply({"kurven": [{"aktiv": True, "name": "Probe 1"}],
                    "logo": load_settings().get("standard_logo")})

    def load(self, path: Path):
        try:
            self.apply(korn.load_project(path))
            self.path = Path(path)
            self._set_title()
        except Exception as e:  # noqa: BLE001
            messagebox.showerror("Öffnen", f"Datei konnte nicht gelesen werden:\n{e}")

    def open(self):
        p = filedialog.askopenfilename(filetypes=korn.PROJEKT_FILETYPES)
        if p:
            self.load(Path(p))

    def save(self):
        if not self.path:
            return self.save_as()
        korn.save_project(self.path, self.collect())
        self._set_title()

    def save_as(self):
        p = filedialog.asksaveasfilename(defaultextension=korn.PROJEKT_EXT, filetypes=korn.PROJEKT_FILETYPES[:1],
                                         initialfile=self._default_name(korn.PROJEKT_EXT))
        if p:
            self.path = Path(p)
            self.save()

    def _default_name(self, ext):
        nr = self.kopf.meta["pruefungs_nr"].get().strip() or "Kornverteilung"
        return (self.path.stem if self.path else nr) + ext

    def export_pdf(self):
        p = filedialog.asksaveasfilename(defaultextension=".pdf", initialfile=self._default_name(".pdf"),
                                         filetypes=[("PDF", "*.pdf")])
        if p:
            korn.export_pdf(p, copy.deepcopy(self.collect()))
            self.status.set(f"PDF gespeichert: {p}")

    def export_png(self):
        p = filedialog.asksaveasfilename(defaultextension=".png", initialfile=self._default_name(".png"),
                                         filetypes=[("PNG", "*.png")])
        if p:
            korn.export_png(p, self.collect())
            self.status.set(f"PNG gespeichert: {p}")
