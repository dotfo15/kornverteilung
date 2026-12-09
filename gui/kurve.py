"""Reiter einer Kurve: Angaben, Siebung und Sedimentation oder Mischung, Darstellung."""
from __future__ import annotations

import getpass
import os
import sys
import tempfile
import tkinter as tk
import uuid
from pathlib import Path
from tkinter import colorchooser, filedialog, messagebox, ttk

import korn
from korn import quellen

from . import sprache
from .sprache import T
from .stil import Choice, Section, hint, label, unicode_sub
from .widgets import LibraryBar, Scrollable, Table, field

ARTEN = {"messung": korn.N_("ui.curve.measurement_sieving_sedimentation"), "mischung": korn.N_("ui.curve.mixture_of_other_curves")}


def zahl(x) -> str:
    """Zahl für ein Eingabefeld, mit dem Dezimalzeichen der Oberfläche."""
    s = str(x)
    return s.replace(".", ",") if sprache.UI == "de" else s.replace(",", ".")


class CurveTab(ttk.Frame):
    def __init__(self, master, idx, on_change):
        super().__init__(master)
        self.on_change = on_change
        self.cid = uuid.uuid4().hex[:8]        # feste Kennung, auf die Mischkurven verweisen
        self.import_info: dict | None = None   # KI-Import: Quelle, Modell, Probleme, geprüft (korn/quellen.py)
        self.mix_vars: dict[str, tk.StringVar] = {}
        self._mix_sources = None
        self.request_fit = None                # vom Hauptfenster gesetzt: öffnet den Anpassungsdialog
        self.app = None                        # vom Hauptfenster gesetzt: Quelldokumente (app.quellen, app._quelldaten)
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

        def row_frame(parent, row, text):
            label(parent, text).grid(row=row, column=0, sticky="w", pady=2, padx=(0, 8))
            fr = ttk.Frame(parent)
            fr.grid(row=row, column=1, columnspan=2, sticky="w", pady=2)
            return fr

        # ---------------------------------------------------------------- Angaben
        top = ttk.LabelFrame(f, text=T("ui.curve.details"), padding=8)
        top.pack(fill="x", padx=8, pady=(8, 4))
        self._top = top
        Choice(row_frame(top, 0, T("ui.curve.type")), sv("art", "messung"), [(k, T(v)) for k, v in ARTEN.items()],
               width=34).pack(side="left")
        self.v["art"].trace_add("write", lambda *a: self._show_art())
        field(top, 1, T("ui.curve.name_curve_no"), sv("name", T("ui.sample_n", n=idx + 1)), 30)
        field(top, 2, T("common.geological_description"), sv("geol_bezeichnung"), 30)
        field(top, 3, T("ui.curve.method_override"), sv("arbeitsweise"), 30, note=T("ui.curve.empty_automatic"))

        # ---------------------------------------------------------------- KI-Import (nur bei importierten Kurven)
        self.fr_ki = ttk.LabelFrame(f, text=T("ui.ai_import.title"), padding=8)
        # Texte umbrechen auf die Breite des Rahmens (feste Breiten würden abgeschnitten)
        self.fr_ki.bind("<Configure>", lambda e: self._ki_umbruch(e.width))

        # ---------------------------------------------------------------- Bodenklassifikation
        sec = Section(f, T("ui.curve.soil_classification"), "kurve.klassifikation")
        sec.pack(fill="x", padx=8, pady=4)
        kl = sec.body
        pl = row_frame(kl, 0, T("ui.curve.consistency_limits"))
        label(pl, "w_L").pack(side="left")
        ttk.Entry(pl, textvariable=sv("w_l"), width=6).pack(side="left", padx=(3, 10))
        label(pl, "w_P").pack(side="left")
        ttk.Entry(pl, textvariable=sv("w_p"), width=6).pack(side="left", padx=3)
        ttk.Label(pl, text="%").pack(side="left")
        hint(pl, T("ui.curve.for_soil_group_with_fines_5")).pack(side="left", padx=6)
        fk = row_frame(kl, 1, T("ui.curve.fines_without_w_l_w_p"))
        Choice(fk, sv("feinkorn_typ"), [("", "–"), ("U", "U"), ("T", "T")], width=5).pack(side="left")
        hint(fk, T("ui.curve.u_silt_t_clay_consistency_limits")).pack(side="left", padx=6)
        field(kl, 2, T("ui.curve.soil_group_override"), sv("bodengruppe"), 10, note=T("ui.curve.empty_automatic"))

        # ---------------------------------------------------------------- Mischung
        self.fr_mix = Section(f, T("common.mixture"), "kurve.mischung")
        mx = self.fr_mix.body
        hint(mx, T("ui.curve.mass_share_of_each_component_curve"), wrap=500).grid(
            row=0, column=0, columnspan=3, sticky="w")
        self.mix_list = ttk.Frame(mx)
        self.mix_list.grid(row=1, column=0, columnspan=3, sticky="w", pady=6)
        self.mix_sum = ttk.Label(mx)
        self.mix_sum.grid(row=2, column=0, columnspan=3, sticky="w")
        ttk.Checkbutton(mx, text=T("ui.curve.close_incomplete_source_curves_at_100"),
                        variable=bv("mix_ergaenzen", True)).grid(row=3, column=0, columnspan=3, sticky="w",
                                                                pady=(8, 0))
        hint(mx, T("ui.curve.assumption_source_curve_whose_coarsest_point"), wrap=500).grid(
            row=4, column=0, columnspan=3, sticky="w", padx=(22, 0))
        ttk.Button(mx, text=T("ui.curve.fit_shares_to_grading_envelope_dialog"),
                   command=lambda: self.request_fit and self.request_fit()).grid(
            row=5, column=0, columnspan=3, sticky="w", pady=(8, 0))

        # ---------------------------------------------------------------- Siebung
        self.fr_sieb = Section(f, T("common.sieving"), "kurve.siebung")
        s = self.fr_sieb.body
        ttk.Checkbutton(s, text=T("ui.curve.wet_sieving_fines_washed_out"), variable=bv("nass")).grid(
            row=0, column=0, columnspan=3, sticky="w")
        field(s, 1, T("ui.curve.total_dry_mass"), sv("m_gesamt"), 10, "g", T("ui.curve.required_for_wet_sieving"))
        field(s, 2, T("ui.curve.pan"), sv("schale"), 10, "g")
        ei = row_frame(s, 3, T("ui.curve.input"))
        Choice(ei, sv("eingabe", "masse"), [(k, T(v)) for k, v in korn.EINGABEARTEN.items()], width=24).pack(
            side="left")
        hint(ei, T("ui.curve.with_pct_no_masses_pan_or"), wrap=260).pack(side="left", padx=6)
        self.v["eingabe"].trace_add("write", lambda *a: self.siebe.set_heading(1, self._eingabe_text()))
        LibraryBar(s, "siebsaetze", T("ui.curve.sieve_set"), self._sieve_sizes, self._apply_sieve_set).grid(
            row=4, column=0, columnspan=3, sticky="w", pady=(6, 0))
        self.siebe = Table(s, T("ui.curve.sieve_residues"), [T("ui.curve.sieve_d_mm"), self._eingabe_text()], on_change, [11, 18])
        self.siebe.grid(row=5, column=0, columnspan=3, sticky="ew", pady=4)
        self.siebe.set([[zahl(d), ""] for d in korn.STANDARD_SIEBE])

        # ---------------------------------------------------------------- Sedimentation
        self.fr_sed = Section(f, T("common.sedimentation_hydrometer"), "kurve.sedimentation")
        d = self.fr_sed.body
        ttk.Checkbutton(d, text=T("ui.curve.sedimentation_performed"), variable=bv("sed_aktiv")).grid(
            row=0, column=0, columnspan=3, sticky="w")
        field(d, 1, T("ui.curve.dry_mass_m_d"), sv("m_d"), 10, "g")
        field(d, 2, T("ui.curve.particle_density_s"), sv("rho_s", zahl("2,65")), 10, "g/cm³")
        field(d, 3, T("ui.curve.suspension_volume"), sv("volumen", "1000"), 10, "cm³")
        field(d, 4, T("ui.curve.reference_grain_size"), sv("bezug_mm", "2"), 10, "mm",
              T("ui.curve.sample_fraction_d_empty_whole_sample"))
        field(d, 5, T("ui.curve.zero_reading_r_0"), sv("r0", "0"), 10, note=T("ui.curve.with_dispersant"))
        self.abl = Table(d, T("ui.curve.readings"), ["t [min]", T("ui.curve.reading_r"), "T [°C]"], on_change, [9, 11, 8])
        self.abl.grid(row=6, column=0, columnspan=3, sticky="ew", pady=4)
        self.abl.set([[zahl(t), "", ""] for t in korn.STANDARD_ZEITEN])

        # ---------------------------------------------------------------- Auswertung und Darstellung
        self._dar = Section(f, T("ui.evaluation_and_presentation"), "kurve.darstellung")
        self._dar.pack(fill="x", padx=8, pady=(4, 8))
        ds_ = self._dar.body
        ttk.Checkbutton(ds_, text=T("ui.curve.show_curve"), variable=bv("aktiv", True)).grid(
            row=0, column=0, columnspan=3, sticky="w", pady=(0, 2))
        kf = row_frame(ds_, 1, T("ui.curve.curve_shape"))
        Choice(kf, sv("kurvenform", "linear"), [(k, T(v)) for k, v in korn.KURVENFORMEN.items()],
               width=30).pack(side="left")
        ttk.Label(kf, text=T("ui.curve.degree")).pack(side="left", padx=(8, 0))
        ttk.Spinbox(kf, from_=1, to=9, width=3, textvariable=sv("polygrad", "3")).pack(side="left", padx=3)
        hint(kf, T("ui.curve.polynomial_only")).pack(side="left")
        wd = row_frame(ds_, 2, T("ui.curve.further_passing_values"))
        ttk.Entry(wd, textvariable=sv("weitere_d"), width=14).pack(side="left")
        ttk.Label(wd, text="%").pack(side="left", padx=(3, 0))
        hint(wd, T("ui.curve.e_g_15_85_grain_size")).pack(side="left", padx=6)
        ds = row_frame(ds_, 4, T("ui.curve.colour"))
        self.swatch = tk.Label(ds, width=3, relief="solid", borderwidth=1)
        self.swatch.pack(side="left")
        ttk.Button(ds, text=T("ui.colour_dialog"), command=self.pick_color).pack(side="left", padx=3)
        ttk.Button(ds, text=T("ui.curve.auto"), width=5, command=lambda: self.v["farbe"].set("")).pack(side="left")
        sv("farbe").trace_add("write", lambda *a: self._show_color())
        self.idx = idx
        lm = row_frame(ds_, 5, T("ui.curve.line"))
        Choice(lm, sv("linie", ""), [("", T("ui.curve.auto"))] + [(v, T(k)) for k, v in korn.LINIEN.items()],
               width=13).pack(side="left")
        ttk.Label(lm, text=T("ui.curve.marker")).pack(side="left", padx=(12, 3))
        Choice(lm, sv("marker", "auto"), [("auto", T("ui.curve.auto"))] + [(v, T(k)) for k, v in korn.MARKER.items()],
               width=13).pack(side="left")
        dl = row_frame(ds_, 3, T("ui.curve.guide_lines"))
        for q in (10, 30, 60):
            ttk.Checkbutton(dl, text=unicode_sub(f"d_{q}"), variable=bv(f"dl{q}")).pack(side="left", padx=(0, 8))
        ttk.Checkbutton(dl, text=T("ui.curve.further"), variable=bv("dl_weitere")).pack(side="left", padx=(0, 8))
        ttk.Separator(dl, orient="vertical").pack(side="left", fill="y", padx=6)
        ttk.Checkbutton(dl, text=T("ui.curve.horizontal"), variable=bv("dl_waag", True)).pack(side="left", padx=(0, 8))
        ttk.Checkbutton(dl, text=T("ui.vertical"), variable=bv("dl_senk", True)).pack(side="left")
        self._show_color()
        self._show_art()

    # Art der Kurve
    def is_mix(self) -> bool:
        return self.v["art"].get() == "mischung"

    def _show_art(self):
        if self.is_mix():
            self.fr_sieb.pack_forget()
            self.fr_sed.pack_forget()
            self.fr_mix.pack(fill="x", padx=8, pady=4, before=self._dar)
        else:
            self.fr_mix.pack_forget()
            self.fr_sieb.pack(fill="x", padx=8, pady=4, before=self._dar)
            self.fr_sed.pack(fill="x", padx=8, pady=4, before=self._dar)

    def _eingabe_text(self) -> str:
        return T(korn.EINGABEARTEN.get(self.v["eingabe"].get(), korn.EINGABEARTEN["masse"]))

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
            ttk.Label(self.mix_list, text=T("ui.curve.no_measured_curve_yet_add_one"),
                      style="Warn.TLabel").grid(row=0, column=0, sticky="w")
        for j, (cid, lab) in enumerate(sources):
            ttk.Label(self.mix_list, text=lab).grid(row=j, column=0, sticky="w", padx=(0, 12), pady=1)
            ttk.Entry(self.mix_list, textvariable=self._mix_var(cid), width=7, justify="right").grid(
                row=j, column=1, sticky="w", pady=1)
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
        txt = T("ui.curve.total_summe_pct", summe=korn.fmt(total, 1)) + ("" if ok else "   " + T("ui.curve.scaled_to_100_pct"))
        self.mix_sum.configure(text=txt, style="Ok.TLabel" if ok else "Warn.TLabel")

    # Darstellung
    def pick_color(self):
        cur = self.v["farbe"].get() or korn.style(self.idx)["color"]
        rgb, hexcol = colorchooser.askcolor(color=cur, title=T("ui.curve.curve_colour"), parent=self)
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
            "mischung": {"anteile": self.mix_values(), "ergaenzen": g("mix_ergaenzen")},
            "aktiv": g("aktiv"), "name": g("name"), "geol_bezeichnung": g("geol_bezeichnung"),
            "feinkorn_typ": g("feinkorn_typ"), "bodengruppe": g("bodengruppe"), "arbeitsweise": g("arbeitsweise"),
            "d_linien": {**{f"d{q}": g(f"dl{q}") for q in (10, 30, 60)},
                         "waagerecht": g("dl_waag"), "senkrecht": g("dl_senk"), "weitere": g("dl_weitere")},
            "weitere_d": g("weitere_d"), "w_l": g("w_l"), "w_p": g("w_p"),
            "farbe": g("farbe"), "linie": g("linie"), "marker": g("marker"),
            "kurvenform": g("kurvenform") if g("kurvenform") in korn.KURVENFORMEN else "linear",
            "polygrad": g("polygrad"),
            "siebung": {"nass": g("nass"), "m_gesamt": g("m_gesamt"), "schale": g("schale"),
                        "eingabe": g("eingabe") if g("eingabe") in korn.EINGABEARTEN else "masse",
                        "siebe": self.siebe.get()},
            "sedimentation": {"aktiv": g("sed_aktiv"), "m_d": g("m_d"), "rho_s": g("rho_s"),
                              "volumen": g("volumen"), "bezug_mm": g("bezug_mm"), "r0": g("r0"),
                              "ablesungen": self.abl.get()},
            **({"import": self.import_info} if self.import_info else {}),
        }

    def set(self, k):
        s, d = k.get("siebung", {}), k.get("sedimentation", {})
        self.cid = str(k.get("id") or uuid.uuid4().hex[:8])
        self.import_info = k.get("import") or None
        self._mix_sources = None
        for v in self.mix_vars.values():
            v.set("")
        for cid, w in ((k.get("mischung") or {}).get("anteile") or {}).items():
            self._mix_var(str(cid)).set(str(w))
        self.v["art"].set(k.get("art") if k.get("art") in ARTEN else "messung")
        vals = {"aktiv": k.get("aktiv", True), "name": k.get("name", ""),
                "geol_bezeichnung": k.get("geol_bezeichnung", ""), "feinkorn_typ": k.get("feinkorn_typ", ""),
                "bodengruppe": k.get("bodengruppe", ""), "arbeitsweise": k.get("arbeitsweise", ""),
                "nass": s.get("nass", False), "m_gesamt": s.get("m_gesamt", ""), "schale": s.get("schale", ""),
                "sed_aktiv": d.get("aktiv", False), "m_d": d.get("m_d", ""), "rho_s": d.get("rho_s", zahl("2,65")),
                "volumen": d.get("volumen", "1000"), "bezug_mm": d.get("bezug_mm", ""), "r0": d.get("r0", "0")}
        dl = k.get("d_linien", {})
        vals.update({f"dl{q}": bool(dl.get(f"d{q}", False)) for q in (10, 30, 60)})
        linie = k.get("linie") if k.get("linie") in korn.LINIEN.values() else ""
        marker = k.get("marker") if k.get("marker") in korn.MARKER.values() else "auto"
        vals.update(dl_weitere=bool(dl.get("weitere", False)), weitere_d=k.get("weitere_d", ""),
                    w_l=k.get("w_l", ""), w_p=k.get("w_p", ""), farbe=k.get("farbe", ""),
                    linie=linie, marker=marker, eingabe=s.get("eingabe", "masse"))
        vals.update(mix_ergaenzen=bool((k.get("mischung") or {}).get("ergaenzen", True)))
        vals.update(dl_waag=bool(dl.get("waagerecht", True)), dl_senk=bool(dl.get("senkrecht", True)),
                    kurvenform=k.get("kurvenform", "linear"), polygrad=str(k.get("polygrad", "3")))
        for key, val in vals.items():
            self.v[key].set(val if isinstance(val, bool) else str(val))
        self.siebe.set(s.get("siebe") or [[zahl(x), ""] for x in korn.STANDARD_SIEBE])
        self.abl.set(d.get("ablesungen") or [[zahl(x), "", ""] for x in korn.STANDARD_ZEITEN])
        self._show_import()

    # KI-Import: Herkunft, Auffälligkeiten, „Geprüft“, Quelle öffnen oder anhängen
    def _quelle(self) -> dict | None:
        if not self.import_info or self.app is None:
            return None
        return quellen.quelle_von({"quellen": self.app.quellen}, self.import_info)

    def _show_import(self):
        for w in self.fr_ki.winfo_children():
            w.destroy()
        imp = self.import_info
        if not imp:
            self.fr_ki.pack_forget()
            return
        self.fr_ki.pack(fill="x", padx=8, pady=4, after=self._top)
        q = self._quelle()
        ttk.Label(self.fr_ki, text=quellen.notiz(q, imp), justify="left").pack(anchor="w")
        geprueft = bool(imp.get("geprueft"))
        ttk.Label(self.fr_ki, text=quellen.pruef_status(imp) if geprueft else T("ui.ai_import.unchecked_compare"),
                  style="Status.TLabel" if geprueft else "Warn.TLabel", wraplength=640,
                  justify="left").pack(anchor="w", pady=(4, 0))
        probleme = quellen.probleme(imp)
        if probleme:
            ttk.Label(self.fr_ki, text=T("ui.ai_import.flagged"), style="Head.TLabel").pack(anchor="w", pady=(6, 0))
            for t in probleme:
                ttk.Label(self.fr_ki, text="• " + t, justify="left",
                          style="Warn.TLabel").pack(anchor="w")
        bf = ttk.Frame(self.fr_ki)
        bf.pack(anchor="w", pady=(8, 0))
        if self.fr_ki.winfo_width() > 1:
            self._ki_umbruch(self.fr_ki.winfo_width())
        if geprueft:
            ttk.Button(bf, text=T("ui.ai_import.mark_unchecked"), command=lambda: self._pruefen(False)).pack(side="left")
        else:
            ttk.Button(bf, text=T("ui.ai_import.mark_checked"), command=lambda: self._pruefen(True)).pack(side="left")
        if q and q.get("sha256") and self.app and q["sha256"] in self.app._quelldaten:
            ttk.Button(bf, text=T("ui.ai_import.open_source"), command=self._quelle_oeffnen).pack(side="left", padx=(6, 0))
        ttk.Button(bf, text=T("ui.ai_import.attach_source") if not q or not q.get("sha256")
                   else T("ui.ai_import.replace_source"), command=self._quelle_anhaengen).pack(side="left", padx=(6, 0))

    def _ki_umbruch(self, breite: int):
        for w in self.fr_ki.winfo_children():
            if isinstance(w, ttk.Label):
                w.configure(wraplength=max(200, breite - 24))

    def _pruefen(self, ja: bool):
        try:
            von = getpass.getuser()
        except Exception:  # noqa: BLE001
            von = ""
        self.import_info = {**self.import_info, "geprueft": {"von": von, "am": quellen.jetzt()} if ja else None}
        self._show_import()
        self.on_change()

    def _quelle_oeffnen(self):
        q = self._quelle()
        ordner = Path(tempfile.gettempdir()) / "Kornverteilung-Quellen"
        ordner.mkdir(exist_ok=True)
        ziel = ordner / quellen.anhang_name(q)
        ziel.write_bytes(quellen.daten({**q, "daten": self.app._quelldaten[q["sha256"]]}))
        try:
            if sys.platform == "win32":
                os.startfile(ziel)  # noqa: S606
            else:
                import subprocess
                subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", str(ziel)])
        except OSError as e:
            messagebox.showerror(T("ui.ai_import.title"), str(e), parent=self)

    def _quelle_anhaengen(self):
        pfad = filedialog.askopenfilename(parent=self, title=T("ui.ai_import.choose_source"),
                                          filetypes=[(T("ui.ai_import.scans_and_pdf"),
                                                      "*.pdf *.png *.jpg *.jpeg *.tif *.tiff *.bmp *.webp"),
                                                     (T("ui.ai_import.all_files"), "*.*")])
        if not pfad:
            return
        imp = self.import_info
        try:
            q = quellen.neue_quelle(Path(pfad), modell=imp.get("modell", ""), client=imp.get("client", ""))
        except (OSError, ValueError) as e:
            messagebox.showerror(T("ui.ai_import.title"), str(e), parent=self)
            return
        self.app._quelldaten[q["sha256"]] = q["daten"]
        self.app.quellen.append({k: v for k, v in q.items() if k != "daten"})
        self.import_info = {**imp, "quelle": q["id"]}
        self._show_import()
        self.on_change()
