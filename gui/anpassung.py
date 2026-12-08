"""Dialog: Mischungsanteile so wählen, dass die Mischkurve in einem Körnungsband liegt."""
from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

import korn

from .sprache import T
from .stil import OK, WARNUNG, hint


class FitDialog(tk.Toplevel):
    def __init__(self, master, curve, project: dict):
        super().__init__(master)
        self.title(T("Anteile an Körnungsband anpassen"))
        self.transient(master)
        self.resizable(False, False)
        self.curve = curve
        self.result = None
        self._job = None
        self.bands = [(b.get("name") or T("Band {n}", n=j + 1), b) for j, b in enumerate(project.get("baender") or [])
                      if korn.band_points(b) is not None]
        quellen = korn.calc_quellen(project)
        self.sources = [(cid, label, quellen.get(cid, (None, None))[1]) for cid, label in curve._mix_sources or []]

        f = ttk.Frame(self, padding=12)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text=T("Körnungsband")).grid(row=0, column=0, sticky="w")
        self.band = tk.StringVar(value=self.bands[0][0] if self.bands else "")
        ttk.Combobox(f, textvariable=self.band, values=[n for n, _ in self.bands], state="readonly",
                     width=30).grid(row=0, column=1, columnspan=2, sticky="w", padx=4)
        self.band.trace_add("write", lambda *a: self._schedule())

        ttk.Label(f, text=T("Ausgangskurven"), style="Head.TLabel").grid(row=1, column=0, sticky="w",
                                                                                pady=(10, 2))
        ttk.Label(f, text=T("Anteil"), style="Head.TLabel").grid(row=1, column=1, sticky="e", pady=(10, 2))
        vals = curve.mix_values()
        any_share = any((korn.num(x) or 0) > 0 for x in vals.values())
        self.use: dict[str, tk.BooleanVar] = {}
        self.out: dict[str, ttk.Label] = {}
        for j, (cid, label, _) in enumerate(self.sources):
            on = (korn.num(vals.get(cid)) or 0) > 0 if any_share else j < korn.MAX_QUELLEN
            v = tk.BooleanVar(value=on)
            v.trace_add("write", lambda *a: self._schedule())
            self.use[cid] = v
            ttk.Checkbutton(f, text=label, variable=v).grid(row=2 + j, column=0, sticky="w")
            self.out[cid] = ttk.Label(f, width=7, anchor="e")
            self.out[cid].grid(row=2 + j, column=1, sticky="e")
            ttk.Label(f, text="%").grid(row=2 + j, column=2, sticky="w", padx=3)
        row = 2 + len(self.sources)
        self.msg = ttk.Label(f, wraplength=470, justify="left")
        self.msg.grid(row=row, column=0, columnspan=3, sticky="w", pady=(10, 4))
        hint(f, T("Gesucht wird in ganzen Prozent. Geprüft wird an den Stützstellen des Bands und den Messpunkten "
                  "der Ausgangskurven; die Bandprüfung im Formblatt gilt danach wie immer."), wrap=470).grid(
            row=row + 1, column=0, columnspan=3, sticky="w")
        bf = ttk.Frame(f)
        bf.grid(row=row + 2, column=0, columnspan=3, sticky="e", pady=(10, 0))
        self.btn_ok = ttk.Button(bf, text=T("Übernehmen"), command=self._apply, state="disabled")
        self.btn_ok.pack(side="left", padx=3)
        ttk.Button(bf, text=T("Schließen"), command=self.destroy).pack(side="left")
        self.bind("<Escape>", lambda e: self.destroy())
        self._compute()
        self.grab_set()

    def _schedule(self):
        if self._job:
            self.after_cancel(self._job)
        self._job = self.after(150, self._compute)

    def _show(self, text, color=WARNUNG):
        self.result = None
        self.msg.configure(text=text, foreground=color)
        self.btn_ok.configure(state="disabled")
        for lab in self.out.values():
            lab.configure(text="")

    def _compute(self):
        self._job = None
        band = dict(self.bands).get(self.band.get())
        if band is None:
            return self._show(T("Kein Körnungsband mit mindestens zwei Stützstellen vorhanden.\n"
                                "Zuerst im Reiter „Körnungsbänder“ anlegen."))
        chosen = [(cid, res) for cid, _, res in self.sources if self.use[cid].get()]
        missing = [lab for cid, lab, res in self.sources if self.use[cid].get() and res is None]
        if missing:
            return self._show(T("Ohne Körnungslinie: {kurven}", kurven=", ".join(missing)))
        try:
            fit = korn.fit_anteile([res for _, res in chosen], band,
                                   ergaenzen=self.curve.v["mix_ergaenzen"].get())
        except ValueError as e:
            return self._show(str(e)[0].upper() + str(e)[1:] + ".")
        self.result = (fit, [cid for cid, _ in chosen])
        shares = dict(zip(self.result[1], fit.anteile))
        for cid, lab in self.out.items():
            lab.configure(text=str(shares[cid]) if cid in shares else "")
        self.msg.configure(text=fit.text, foreground=OK if fit.ok else WARNUNG)
        self.btn_ok.configure(state="normal")

    def _apply(self):
        if not self.result:
            return
        fit, ids = self.result
        if not fit.ok and not messagebox.askyesno(
                T("Anteile übernehmen"), T("Die Mischung liegt mit keiner Aufteilung ganz im Band.\n"
                                           "Die beste gefundene Aufteilung trotzdem übernehmen?"), parent=self):
            return
        shares = dict(zip(ids, fit.anteile))
        for cid in {c for c, _, _ in self.sources} | set(self.curve.mix_vars):
            a = shares.get(cid, 0)
            self.curve._mix_var(cid).set(str(a) if a > 0 else "")
        self.destroy()
