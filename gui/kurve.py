"""Reiter einer Kurve: Angaben, Darstellung, Siebung, Sedimentation oder Mischung."""
from __future__ import annotations

import tkinter as tk
import uuid
from tkinter import colorchooser, ttk

import korn

from .widgets import LibraryBar, Scrollable, Table, field

ARTEN = {"messung": "Messung (Siebung / Sedimentation)", "mischung": "Mischung aus anderen Kurven"}


class CurveTab(ttk.Frame):
    def __init__(self, master, idx, on_change):
        super().__init__(master)
        self.on_change = on_change
        self.cid = uuid.uuid4().hex[:8]        # feste Kennung, auf die Mischkurven verweisen
        self.mix_vars: dict[str, tk.StringVar] = {}
        self._mix_sources = None
        sc = Scrollable(self)
        sc.pack(fill="both", expand=True)
        f = sc.inner
        self.v = {}

        def sv(key, val=""):
            v = tk.StringVar(value=val)
            v.trace_add("write", lambda *a: on_change())
            self.v[key] = v
            return v

        def bv(key, val=False):
            v = tk.BooleanVar(value=val)
            v.trace_add("write", lambda *a: on_change())
            self.v[key] = v
            return v

        top = ttk.Frame(f, padding=6)
        top.pack(fill="x")
        ttk.Checkbutton(top, text="Kurve anzeigen", variable=bv("aktiv", True)).grid(row=0, column=0, sticky="w")
        art = ttk.Frame(top)
        art.grid(row=0, column=1, columnspan=2, sticky="w")
        ttk.Label(art, text="Art").pack(side="left")
        ttk.Combobox(art, textvariable=sv("art_label", ARTEN["messung"]), values=list(ARTEN.values()),
                     state="readonly", width=32).pack(side="left", padx=3)
        self.v["art_label"].trace_add("write", lambda *a: self._show_art())
        self._top = top
        field(top, 1, "Name / Kurve Nr.", sv("name", f"Probe {idx + 1}"))
        field(top, 2, "Geologische Bezeichnung", sv("geol_bezeichnung"))
        ttk.Label(top, text="Konsistenzgrenzen").grid(row=3, column=0, sticky="w")
        pl = ttk.Frame(top)
        pl.grid(row=3, column=1, columnspan=2, sticky="w")
        ttk.Label(pl, text="w_L").pack(side="left")
        ttk.Entry(pl, textvariable=sv("w_l"), width=6).pack(side="left", padx=(3, 10))
        ttk.Label(pl, text="w_P").pack(side="left")
        ttk.Entry(pl, textvariable=sv("w_p"), width=6).pack(side="left", padx=3)
        ttk.Label(pl, text="%   (für die Bodengruppe bei Feinkorn > 5 %)", foreground="#666").pack(side="left")
        ttk.Label(top, text="Feinkorn ohne w_L/w_P").grid(row=4, column=0, sticky="w")
        fk = ttk.Frame(top)
        fk.grid(row=4, column=1, columnspan=2, sticky="w")
        ttk.Combobox(fk, textvariable=sv("feinkorn_typ"), values=["", "U", "T"], width=5,
                     state="readonly").pack(side="left")
        ttk.Label(fk, text="  U = Schluff, T = Ton (wird von w_L/w_P ersetzt)", foreground="#666").pack(side="left")
        field(top, 5, "Bodengruppe (überschreiben)", sv("bodengruppe"), 10, "leer = automatisch")
        field(top, 6, "Arbeitsweise (überschreiben)", sv("arbeitsweise"), 22, "leer = automatisch")
        ttk.Label(top, text="Hilfslinien einzeichnen").grid(row=7, column=0, sticky="w")
        dl = ttk.Frame(top)
        dl.grid(row=7, column=1, columnspan=2, sticky="w")
        for q in (10, 30, 60):
            ttk.Checkbutton(dl, text=f"d{q}", variable=bv(f"dl{q}")).pack(side="left", padx=(0, 8))
        ttk.Separator(dl, orient="vertical").pack(side="left", fill="y", padx=6)
        ttk.Checkbutton(dl, text="waagerecht", variable=bv("dl_waag", True)).pack(side="left", padx=(0, 8))
        ttk.Checkbutton(dl, text="senkrecht", variable=bv("dl_senk", True)).pack(side="left")
        ttk.Label(top, text="Weitere Durchgangswerte").grid(row=8, column=0, sticky="w")
        wd = ttk.Frame(top)
        wd.grid(row=8, column=1, columnspan=2, sticky="w")
        ttk.Entry(wd, textvariable=sv("weitere_d"), width=14).pack(side="left")
        ttk.Label(wd, text="%  z. B. 15; 85", foreground="#666").pack(side="left", padx=(3, 10))
        ttk.Checkbutton(wd, text="Hilfslinien dafür", variable=bv("dl_weitere")).pack(side="left")
        ttk.Label(top, text="Kurvenform").grid(row=9, column=0, sticky="w")
        kf = ttk.Frame(top)
        kf.grid(row=9, column=1, columnspan=2, sticky="w")
        ttk.Combobox(kf, textvariable=sv("kurvenform_label", korn.KURVENFORMEN["linear"]),
                     values=list(korn.KURVENFORMEN.values()), state="readonly", width=30).pack(side="left")
        ttk.Label(kf, text="  Grad").pack(side="left")
        ttk.Spinbox(kf, from_=1, to=9, width=3, textvariable=sv("polygrad", "3")).pack(side="left", padx=3)
        ttk.Label(kf, text="(nur Polynom)", foreground="#666").pack(side="left")
        ttk.Label(top, text="Darstellung").grid(row=10, column=0, sticky="w")
        ds = ttk.Frame(top)
        ds.grid(row=10, column=1, columnspan=2, sticky="w")
        self.swatch = tk.Label(ds, width=3, relief="solid", borderwidth=1)
        self.swatch.pack(side="left")
        ttk.Button(ds, text="Farbe…", command=self.pick_color).pack(side="left", padx=3)
        ttk.Button(ds, text="auto", width=5, command=lambda: self.v["farbe"].set("")).pack(side="left")
        sv("farbe").trace_add("write", lambda *a: self._show_color())
        self.idx = idx
        ttk.Label(ds, text="  Linie").pack(side="left")
        ttk.Combobox(ds, textvariable=sv("linie_label", "auto"), values=["auto"] + list(korn.LINIEN),
                     state="readonly", width=11).pack(side="left", padx=3)
        ttk.Label(ds, text="Marker").pack(side="left")
        ttk.Combobox(ds, textvariable=sv("marker_label", "auto"), values=["auto"] + list(korn.MARKER),
                     state="readonly", width=12).pack(side="left", padx=3)
        self._show_color()

        mx = ttk.LabelFrame(f, text="Mischung", padding=6)
        self.fr_mix = mx
        ttk.Label(mx, text="Massenanteil jeder Ausgangskurve an der Mischung. Leer = nicht beteiligt.\n"
                           "Ausgangskurven dürfen ausgeblendet sein; Mischungen sind selbst keine Ausgangskurven.",
                  foreground="#666", justify="left").grid(row=0, column=0, columnspan=3, sticky="w")
        self.mix_list = ttk.Frame(mx)
        self.mix_list.grid(row=1, column=0, columnspan=3, sticky="w", pady=4)
        self.mix_sum = ttk.Label(mx)
        self.mix_sum.grid(row=2, column=0, columnspan=3, sticky="w")
        self.request_fit = None                # vom Hauptfenster gesetzt: öffnet den Anpassungsdialog
        ttk.Button(mx, text="Anteile an Körnungsband anpassen…",
                   command=lambda: self.request_fit and self.request_fit()).grid(
            row=3, column=0, columnspan=3, sticky="w", pady=(6, 0))

        s = ttk.LabelFrame(f, text="Siebung", padding=6)
        s.pack(fill="x", padx=6, pady=4)
        self.fr_sieb = s
        ttk.Checkbutton(s, text="Nasssiebung (Feinanteil ausgewaschen)", variable=bv("nass")).grid(
            row=0, column=0, columnspan=3, sticky="w")
        field(s, 1, "Trockenmasse gesamt", sv("m_gesamt"), 10, "g  (bei Nasssiebung Pflicht)")
        field(s, 2, "Schale / Siebboden", sv("schale"), 10, "g")
        ttk.Label(s, text="Eingabe").grid(row=3, column=0, sticky="w")
        ttk.Combobox(s, textvariable=sv("eingabe_label", korn.EINGABEARTEN["masse"]),
                     values=list(korn.EINGABEARTEN.values()), state="readonly", width=22).grid(
            row=3, column=1, sticky="w")
        ttk.Label(s, text="bei % ohne Massen, Schale und Nasssiebung", foreground="#666").grid(
            row=3, column=2, sticky="w", padx=3)
        self.v["eingabe_label"].trace_add("write", lambda *a: self.siebe.set_heading(1, self.v["eingabe_label"].get()))
        LibraryBar(s, "siebsaetze", "Siebsatz", self._sieve_sizes, self._apply_sieve_set).grid(
            row=4, column=0, columnspan=3, sticky="w", pady=(6, 0))
        self.siebe = Table(s, "Siebrückstände", ["Sieb d [mm]", korn.EINGABEARTEN["masse"]], on_change, [11, 18])
        self.siebe.grid(row=5, column=0, columnspan=3, sticky="ew", pady=4)
        self.siebe.set([[str(d).replace(".", ","), ""] for d in korn.STANDARD_SIEBE])

        d = ttk.LabelFrame(f, text="Sedimentation (Aräometer)", padding=6)
        d.pack(fill="x", padx=6, pady=4)
        self.fr_sed = d
        ttk.Checkbutton(d, text="Sedimentation durchgeführt", variable=bv("sed_aktiv")).grid(
            row=0, column=0, columnspan=3, sticky="w")
        field(d, 1, "Trockenmasse m_d", sv("m_d"), 10, "g")
        field(d, 2, "Korndichte ρs", sv("rho_s", "2,65"), 10, "g/cm³")
        field(d, 3, "Suspensionsvolumen", sv("volumen", "1000"), 10, "cm³")
        field(d, 4, "Bezugskorngröße", sv("bezug_mm", "2"), 10, "mm  (Probe = Anteil < d; leer = Gesamtprobe)")
        field(d, 5, "Nullablesung R0 (Dispergiermittel)", sv("r0", "0"), 10)
        self.abl = Table(d, "Ablesungen", ["t [min]", "Ablesung R'", "T [°C]"], on_change, [9, 11, 8])
        self.abl.grid(row=6, column=0, columnspan=3, sticky="ew", pady=4)
        self.abl.set([[str(t).replace(".", ","), "", ""] for t in korn.STANDARD_ZEITEN])

    # Art der Kurve
    def is_mix(self) -> bool:
        return self.v["art_label"].get() == ARTEN["mischung"]

    def _show_art(self):
        if self.is_mix():
            self.fr_sieb.pack_forget()
            self.fr_sed.pack_forget()
            self.fr_mix.pack(fill="x", padx=6, pady=4, after=self._top)
        else:
            self.fr_mix.pack_forget()
            self.fr_sieb.pack(fill="x", padx=6, pady=4, after=self._top)
            self.fr_sed.pack(fill="x", padx=6, pady=4, after=self.fr_sieb)

    # Mischung
    def _mix_var(self, cid: str) -> tk.StringVar:
        if cid not in self.mix_vars:
            v = tk.StringVar()
            v.trace_add("write", lambda *a: (self._show_sum(), self.on_change()))
            self.mix_vars[cid] = v
        return self.mix_vars[cid]

    def update_sources(self, sources):
        """Mögliche Ausgangskurven [(ID, Beschriftung)] anzeigen; nur bei Änderung neu aufbauen."""
        if sources == self._mix_sources:
            return
        self._mix_sources = list(sources)
        for w in self.mix_list.winfo_children():
            w.destroy()
        if not sources:
            ttk.Label(self.mix_list, text="Keine gemessene Kurve vorhanden. Zuerst mit „+ Kurve“ anlegen.",
                      foreground="#a33").grid(row=0, column=0, sticky="w")
        for j, (cid, label) in enumerate(sources):
            ttk.Label(self.mix_list, text=label).grid(row=j, column=0, sticky="w", padx=(0, 8))
            ttk.Entry(self.mix_list, textvariable=self._mix_var(cid), width=7).grid(row=j, column=1, sticky="w")
            ttk.Label(self.mix_list, text="%").grid(row=j, column=2, sticky="w", padx=3)
        self._show_sum()

    def mix_values(self) -> dict:
        """Eingetragene Anteile {Kurven-ID: Text}; Verweise auf nicht mehr vorhandene Kurven entfallen."""
        known = None if self._mix_sources is None else {c for c, _ in self._mix_sources}
        return {c: v.get().strip() for c, v in self.mix_vars.items()
                if v.get().strip() and (known is None or c in known)}

    def _show_sum(self):
        total = sum(korn.num(x) or 0.0 for x in self.mix_values().values())
        ok = abs(total - 100) <= 0.05
        txt = f"Summe: {korn.fmt(total, 1)} %" + ("" if ok else "   (wird auf 100 % bezogen)")
        self.mix_sum.configure(text=txt, foreground="#333" if ok else "#a33")

    # Darstellung
    def pick_color(self):
        cur = self.v["farbe"].get() or korn.style(self.idx)["color"]
        rgb, hexcol = colorchooser.askcolor(color=cur, title="Kurvenfarbe", parent=self)
        if hexcol:
            self.v["farbe"].set(hexcol)

    def _show_color(self):
        col = self.v["farbe"].get() or korn.style(self.idx)["color"]
        self.swatch.configure(background=col)

    # Siebsätze
    def _sieve_sizes(self):
        return [r[0] for r in self.siebe.get() if korn.num(r[0])]

    def _apply_sieve_set(self, sizes):
        """Siebsatz übernehmen; schon eingetragene Werte gleicher Siebe bleiben erhalten."""
        old = {korn.num(r[0]): r[1] for r in self.siebe.get() if korn.num(r[0]) is not None}
        self.siebe.set([[d, old.get(korn.num(d), "")] for d in sizes])
        self.on_change()

    def get(self):
        g = lambda k: self.v[k].get()
        return {
            "id": self.cid, "art": "mischung" if self.is_mix() else "messung",
            "mischung": {"anteile": self.mix_values()},
            "aktiv": g("aktiv"), "name": g("name"), "geol_bezeichnung": g("geol_bezeichnung"),
            "feinkorn_typ": g("feinkorn_typ"), "bodengruppe": g("bodengruppe"), "arbeitsweise": g("arbeitsweise"),
            "d_linien": {**{f"d{q}": g(f"dl{q}") for q in (10, 30, 60)},
                         "waagerecht": g("dl_waag"), "senkrecht": g("dl_senk"), "weitere": g("dl_weitere")},
            "weitere_d": g("weitere_d"), "w_l": g("w_l"), "w_p": g("w_p"),
            "farbe": g("farbe"), "linie": korn.LINIEN.get(g("linie_label"), ""),
            "marker": korn.MARKER.get(g("marker_label"), "auto"),
            "kurvenform": {v: k for k, v in korn.KURVENFORMEN.items()}.get(g("kurvenform_label"), "linear"),
            "polygrad": g("polygrad"),
            "siebung": {"nass": g("nass"), "m_gesamt": g("m_gesamt"), "schale": g("schale"),
                        "eingabe": {v: k for k, v in korn.EINGABEARTEN.items()}.get(g("eingabe_label"), "masse"),
                        "siebe": self.siebe.get()},
            "sedimentation": {"aktiv": g("sed_aktiv"), "m_d": g("m_d"), "rho_s": g("rho_s"),
                              "volumen": g("volumen"), "bezug_mm": g("bezug_mm"), "r0": g("r0"),
                              "ablesungen": self.abl.get()},
        }

    def set(self, k):
        s, d = k.get("siebung", {}), k.get("sedimentation", {})
        self.cid = str(k.get("id") or uuid.uuid4().hex[:8])
        self._mix_sources = None
        for v in self.mix_vars.values():
            v.set("")
        for cid, w in ((k.get("mischung") or {}).get("anteile") or {}).items():
            self._mix_var(str(cid)).set(str(w))
        self.v["art_label"].set(ARTEN.get(k.get("art", "messung"), ARTEN["messung"]))
        vals = {"aktiv": k.get("aktiv", True), "name": k.get("name", ""),
                "geol_bezeichnung": k.get("geol_bezeichnung", ""), "feinkorn_typ": k.get("feinkorn_typ", ""),
                "bodengruppe": k.get("bodengruppe", ""), "arbeitsweise": k.get("arbeitsweise", ""),
                "nass": s.get("nass", False), "m_gesamt": s.get("m_gesamt", ""), "schale": s.get("schale", ""),
                "sed_aktiv": d.get("aktiv", False), "m_d": d.get("m_d", ""), "rho_s": d.get("rho_s", "2,65"),
                "volumen": d.get("volumen", "1000"), "bezug_mm": d.get("bezug_mm", ""), "r0": d.get("r0", "0")}
        dl = k.get("d_linien", {})
        vals.update({f"dl{q}": bool(dl.get(f"d{q}", False)) for q in (10, 30, 60)})
        inv_lin = {v: k for k, v in korn.LINIEN.items()}
        inv_mark = {v: k for k, v in korn.MARKER.items()}
        vals.update(dl_weitere=bool(dl.get("weitere", False)), weitere_d=k.get("weitere_d", ""),
                    w_l=k.get("w_l", ""), w_p=k.get("w_p", ""), farbe=k.get("farbe", ""),
                    linie_label=inv_lin.get(k.get("linie"), "auto"),
                    marker_label=inv_mark.get(k.get("marker"), "auto") if k.get("marker") != "auto" else "auto",
                    eingabe_label=korn.EINGABEARTEN.get(s.get("eingabe", "masse"), korn.EINGABEARTEN["masse"]))
        vals.update(dl_waag=bool(dl.get("waagerecht", True)), dl_senk=bool(dl.get("senkrecht", True)),
                    kurvenform_label=korn.KURVENFORMEN.get(k.get("kurvenform", "linear"), korn.KURVENFORMEN["linear"]),
                    polygrad=str(k.get("polygrad", "3")))
        for key, val in vals.items():
            self.v[key].set(val if isinstance(val, bool) else str(val))
        self.siebe.set(s.get("siebe") or [[str(x).replace(".", ","), ""] for x in korn.STANDARD_SIEBE])
        self.abl.set(d.get("ablesungen") or [[str(x).replace(".", ","), "", ""] for x in korn.STANDARD_ZEITEN])
