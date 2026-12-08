"""Reiter „Aräometer“: Kalibrierung und Abmessungen, gilt für alle Kurven."""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import korn

from .sprache import T
from .stil import Section, hint
from .widgets import LibraryBar, Scrollable, field

DEFAULTS = {key: default for key, _, default in korn.ARAEOMETER_FIELDS}


class AraeometerTab(Scrollable):
    def __init__(self, master, on_change):
        super().__init__(master)
        sec = Section(self.inner, T("Kalibrierung und Abmessungen"), "araeometer")
        sec.pack(fill="x", padx=8, pady=8)
        f = sec.body
        self.ar: dict[str, tk.Variable] = {}
        hint(f, T("Gilt für alle Kurven. Ablesungen als R = (ρ − 1)·1000 oder direkt als Dichte (Häkchen setzen)."),
             wrap=480).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 6))
        self.ar["dichte"] = tk.BooleanVar(value=False)
        self.ar["dichte"].trace_add("write", lambda *a: on_change())
        ttk.Checkbutton(f, text=T("Ablesungen sind Dichten (z. B. 1,0215)"), variable=self.ar["dichte"]).grid(
            row=1, column=0, columnspan=3, sticky="w")
        for i, (key, lab, default) in enumerate(korn.ARAEOMETER_FIELDS, 2):
            v = tk.StringVar(value=default)
            v.trace_add("write", lambda *a: on_change())
            self.ar[key] = v
            field(f, i, T(lab), v, 10)
        LibraryBar(f, "araeometer", T("Gespeichert"), self.get, self.apply_saved).grid(
            row=len(korn.ARAEOMETER_FIELDS) + 3, column=0, columnspan=3, sticky="w", pady=(10, 0))

    def get(self) -> dict:
        return {k: v.get() for k, v in self.ar.items()}

    def set(self, a: dict):
        for k, v in self.ar.items():
            if k == "dichte":
                v.set(bool(a.get(k, False)))
            else:
                v.set(str(a.get(k, DEFAULTS[k])))

    def apply_saved(self, data: dict):
        """Gespeichertes Aräometer übernehmen (nur die darin enthaltenen Werte)."""
        for k, v in self.ar.items():
            if k in data:
                v.set(bool(data[k]) if k == "dichte" else str(data[k]))
