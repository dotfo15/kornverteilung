"""Reiter „Körnungsbänder“: beliebig viele Bänder mit Stützstellen d / unten / oben."""
from __future__ import annotations

import tkinter as tk
from tkinter import colorchooser, messagebox, ttk

import korn

from .sprache import T
from .stil import Choice, Section, hint
from .widgets import LibraryBar, Scrollable, Table, field


class BandFrame(Section):
    """Ein Körnungsband: Name, Darstellung, Stützstellen d / unten / oben."""

    def __init__(self, master, idx, on_change, on_remove):
        super().__init__(master, T("Band {n}", n=idx + 1))
        body = self.body
        self.idx, self.on_change = idx, on_change
        self.v = {}
        for key, val in (("name", T("Band {n}", n=idx + 1)), ("farbe", "")):
            self.v[key] = tk.StringVar(value=val)
        for key in ("aktiv", "pruefen", "fuellung"):
            self.v[key] = tk.BooleanVar(value=True)
        for v in self.v.values():
            v.trace_add("write", lambda *a: on_change())
        field(body, 0, T("Name (Legende)"), self.v["name"], 30)
        ck = ttk.Frame(body)
        ck.grid(row=1, column=0, columnspan=3, sticky="w")
        ttk.Checkbutton(ck, text=T("anzeigen"), variable=self.v["aktiv"]).pack(side="left", padx=(0, 10))
        ttk.Checkbutton(ck, text=T("Fläche füllen"), variable=self.v["fuellung"]).pack(side="left", padx=(0, 10))
        ttk.Checkbutton(ck, text=T("Kurven dagegen prüfen"), variable=self.v["pruefen"]).pack(side="left")
        ds = ttk.Frame(body)
        ds.grid(row=2, column=0, columnspan=3, sticky="w", pady=(2, 0))
        self.swatch = tk.Label(ds, width=3, relief="solid", borderwidth=1)
        self.swatch.pack(side="left")
        ttk.Button(ds, text=T("Farbe…"), command=self.pick_color).pack(side="left", padx=3)
        ttk.Button(ds, text="auto", width=5, command=lambda: self.v["farbe"].set("")).pack(side="left")
        ttk.Button(ds, text=T("Band entfernen"), command=lambda: on_remove(self)).pack(side="left", padx=(20, 0))
        self.v["farbe"].trace_add("write", lambda *a: self._show_color())
        LibraryBar(body, "baender", T("Gespeichert"), self.get, self._apply_saved).grid(
            row=3, column=0, columnspan=3, sticky="w", pady=(6, 0))
        self.table = Table(body, T("Stützstellen (leer: unten = 0 %, oben = 100 %)"),
                           ["d [mm]", T("unten [%]"), T("oben [%]")], on_change, [10, 10, 10])
        self.table.grid(row=4, column=0, columnspan=3, sticky="ew", pady=4)
        self.table.set([["", "", ""] for _ in range(6)])
        self._show_color()

    def pick_color(self):
        cur = self.v["farbe"].get() or korn.band_style(self.idx, {})
        _, hexcol = colorchooser.askcolor(color=cur, title=T("Bandfarbe"), parent=self)
        if hexcol:
            self.v["farbe"].set(hexcol)

    def _show_color(self):
        self.swatch.configure(background=self.v["farbe"].get() or korn.band_style(self.idx, {}))

    def renumber(self, idx):
        self.idx = idx
        self.set_title(T("Band {n}", n=idx + 1))
        self._show_color()

    def get(self):
        return {**{k: v.get() for k, v in self.v.items()}, "punkte": self.table.get()}

    def _apply_saved(self, data):
        aktiv = self.v["aktiv"].get()
        self.set(data)
        self.v["aktiv"].set(aktiv)

    def set(self, b):
        for k, v in self.v.items():
            default = True if k in ("aktiv", "pruefen", "fuellung") else ""
            val = b.get(k, default)
            v.set(bool(val) if isinstance(default, bool) else str(val))
        self.table.set(b.get("punkte") or [["", "", ""] for _ in range(6)])


class BaenderTab(Scrollable):
    """Reiter mit allen Körnungsbändern und der Lage ihrer Legende."""

    def __init__(self, master, on_change):
        super().__init__(master)
        self.on_change = on_change
        top = ttk.Frame(self.inner, padding=8)
        top.pack(fill="x")
        hint(top, T("Grenzlinien aus Vorschrift oder Vertrag (z. B. Sieblinienbereich). Untere und obere Grenze "
                    "je Korngröße; dazwischen wird im logarithmischen Maßstab linear verbunden."),
             wrap=520).pack(anchor="w")
        bb = ttk.Frame(top)
        bb.pack(fill="x", pady=(6, 0))
        ttk.Button(bb, text=T("+ Band"), command=lambda: (self.add_band(), on_change())).pack(side="left")
        ttk.Label(bb, text=T("Legende")).pack(side="left", padx=(16, 0))
        self.legende = tk.StringVar(value="rechts unten")
        self.legende.trace_add("write", lambda *a: on_change())
        Choice(bb, self.legende, list(korn.BAND_LEGENDE), width=14).pack(side="left", padx=4)
        self.box = ttk.Frame(self.inner)
        self.box.pack(fill="x", padx=8)
        self.bands: list[BandFrame] = []

    def add_band(self, data: dict | None = None) -> BandFrame:
        b = BandFrame(self.box, len(self.bands), self.on_change, self.remove_band)
        b.pack(fill="x", pady=4)
        self.bands.append(b)
        if data:
            b.set(data)
        return b

    def remove_band(self, b: BandFrame, ask=True):
        if ask and any(r for r in b.table.get()) and not messagebox.askyesno(
                T("Band entfernen"), T("„{name}“ mit allen Stützstellen entfernen?", name=b.v["name"].get() or T("Band"))):
            return
        self.bands.remove(b)
        b.destroy()
        for i, x in enumerate(self.bands):
            x.renumber(i)
        self.on_change()

    def get(self) -> list[dict]:
        return [b.get() for b in self.bands]

    def set(self, bands: list, legende: str | None):
        for b in list(self.bands):
            self.remove_band(b, ask=False)
        for b in bands or []:
            self.add_band(b)
        self.legende.set(legende or "rechts unten")
