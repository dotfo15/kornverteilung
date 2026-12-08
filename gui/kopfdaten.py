"""Reiter „Kopfdaten“: Logo, Angaben zum Versuch, kf-Verfahren, Achse, Bemerkungen."""
from __future__ import annotations

import base64
import io
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import korn

from .einstellungen import load_settings, save_settings
from .widgets import Scrollable, field

META_DEFAULTS = {"kf_verfahren": "Beyer", "achse_bis": "100"}


class KopfdatenTab(Scrollable):
    def __init__(self, master, on_change, on_status):
        super().__init__(master)
        self.on_change, self.on_status = on_change, on_status
        self.meta: dict[str, tk.StringVar] = {}
        self._build_logo()
        self._build_fields()

    # ------------------------------------------------------------ Aufbau
    def _build_logo(self):
        on_change = self.on_change
        lf = ttk.LabelFrame(self.inner, text="Logo im Kopf", padding=6)
        lf.pack(fill="x", padx=8, pady=(8, 0))
        self.logo: dict | None = None
        self._logo_thumb = None
        self.logo_name = tk.StringVar(value="kein Logo")
        self.logo_breite = tk.StringVar(value="30")
        self.logo_breite.trace_add("write", lambda *a: on_change())
        self.logo_seite = tk.StringVar(value="links")
        self.logo_vert = tk.StringVar(value="mitte")
        for v in (self.logo_seite, self.logo_vert):
            v.trace_add("write", lambda *a: on_change())
        self.logo_preview = ttk.Label(lf)
        self.logo_preview.grid(row=0, column=0, rowspan=5, padx=(0, 10), sticky="w")
        btns = ttk.Frame(lf)
        btns.grid(row=0, column=1, sticky="w")
        ttk.Button(btns, text="Logo wählen…", command=self.choose_logo).pack(side="left")
        ttk.Button(btns, text="Entfernen", command=lambda: (self.set_logo(None), on_change())).pack(
            side="left", padx=4)
        ttk.Label(lf, textvariable=self.logo_name, foreground="#555").grid(row=1, column=1, sticky="w")
        wf = ttk.Frame(lf)
        wf.grid(row=2, column=1, sticky="w")
        ttk.Label(wf, text="max. Breite").pack(side="left")
        ttk.Spinbox(wf, from_=10, to=80, increment=5, width=5, textvariable=self.logo_breite).pack(
            side="left", padx=4)
        ttk.Label(wf, text="mm").pack(side="left")
        pf = ttk.Frame(lf)
        pf.grid(row=3, column=1, sticky="w", pady=(4, 0))
        ttk.Label(pf, text="Seite").pack(side="left")
        ttk.Combobox(pf, textvariable=self.logo_seite, values=["links", "rechts"], state="readonly",
                     width=7).pack(side="left", padx=(4, 12))
        ttk.Label(pf, text="senkrecht").pack(side="left")
        ttk.Combobox(pf, textvariable=self.logo_vert, values=["oben", "mitte", "unten"], state="readonly",
                     width=7).pack(side="left", padx=4)
        ttk.Button(lf, text="Als Standard für neue Projekte", command=self.logo_as_default).grid(
            row=4, column=1, sticky="w", pady=(4, 0))
        ttk.Label(lf, text="PNG, JPG, GIF, BMP, TIFF, WebP, SVG, PDF, EPS – wird in die Projektdatei "
                           "eingebettet.", foreground="#777").grid(row=5, column=0, columnspan=2, sticky="w")

    def _build_fields(self):
        f = ttk.Frame(self.inner, padding=8)
        f.pack(fill="x")
        row = 0
        for key, lab in korn.META_LEFT + korn.META_RIGHT + [("visuelle_beschreibung", "Visuelle Beschreibung"),
                                                             ("titel", "Titel (leer = automatisch)")]:
            field(f, row, lab, self._var(key), 40)
            row += 1
        ttk.Label(f, text="kf-Verfahren").grid(row=row, column=0, sticky="w")
        ttk.Combobox(f, textvariable=self._var("kf_verfahren"), values=korn.KF_VERFAHREN, state="readonly",
                     width=10).grid(row=row, column=1, sticky="w")
        ttk.Label(f, text="im Formblatt; das Protokoll zeigt alle", foreground="#666").grid(
            row=row, column=2, sticky="w", padx=3)
        row += 1
        ttk.Label(f, text="Korngrößenachse bis").grid(row=row, column=0, sticky="w")
        ttk.Combobox(f, textvariable=self._var("achse_bis"), values=["100", "630"], state="readonly",
                     width=10).grid(row=row, column=1, sticky="w")
        ttk.Label(f, text="mm  (630: Steine bis 200 mm, Blöcke darüber)", foreground="#666").grid(
            row=row, column=2, sticky="w", padx=3)
        row += 1
        ttk.Label(f, text="Bemerkungen (Kasten rechts unten)").grid(row=row, column=0, sticky="nw", pady=4)
        self.bem = tk.Text(f, width=40, height=6, wrap="word", font=("Segoe UI", 9))
        self.bem.grid(row=row, column=1, sticky="w", pady=4)
        self.bem.bind("<<Modified>>", self._bem_changed)

    def _var(self, key) -> tk.StringVar:
        v = tk.StringVar(value=META_DEFAULTS.get(key, ""))
        v.trace_add("write", lambda *a: self.on_change())
        self.meta[key] = v
        return v

    def _bem_changed(self, _e=None):
        if self.bem.edit_modified():
            self.bem.edit_modified(False)
            self.on_change()

    # ------------------------------------------------------------ Daten
    def get(self) -> tuple[dict, dict | None]:
        """(meta, logo) für die Projektdatei."""
        meta = {k: v.get() for k, v in self.meta.items()}
        meta["bemerkungen"] = self.bem.get("1.0", "end").rstrip()
        logo = {**self.logo, **self._logo_layout()} if self.logo else None
        return meta, logo

    def set(self, meta: dict, logo: dict | None):
        for k, v in self.meta.items():
            v.set(str(meta.get(k, META_DEFAULTS.get(k, ""))))
        self.meta["kf_verfahren"].set(korn.kf_verfahren(meta.get("kf_verfahren")))
        self.bem.delete("1.0", "end")
        self.bem.insert("1.0", meta.get("bemerkungen", ""))
        self.set_logo(logo)

    # ------------------------------------------------------------ Logo
    def _logo_layout(self) -> dict:
        return {"breite_mm": self.logo_breite.get(), "seite": self.logo_seite.get(),
                "vertikal": self.logo_vert.get()}

    def set_logo(self, logo: dict | None):
        self.logo = {"datei": logo["datei"], "daten": logo["daten"]} if logo and logo.get("daten") else None
        if logo and logo.get("breite_mm"):
            self.logo_breite.set(str(logo["breite_mm"]))
        if logo:
            self.logo_seite.set(logo.get("seite") or "links")
            self.logo_vert.set(logo.get("vertikal") or "mitte")
        self._logo_thumb = None
        arr = korn.logo_array(self.logo)
        if arr is None:
            self.logo_name.set("kein Logo" if not self.logo else f"{self.logo['datei']} (nicht lesbar)")
            self.logo_preview.configure(image="")
            return
        from PIL import Image
        im = Image.fromarray(arr)
        im.thumbnail((150, 60))
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        bg.alpha_composite(im)
        buf = io.BytesIO()
        bg.save(buf, format="PNG")
        self._logo_thumb = tk.PhotoImage(data=base64.b64encode(buf.getvalue()))
        self.logo_preview.configure(image=self._logo_thumb)
        self.logo_name.set(self.logo["datei"])

    def choose_logo(self):
        pats = " ".join("*" + e for e in korn.LOGO_EXTS)
        p = filedialog.askopenfilename(title="Logo wählen", filetypes=[("Bilder und Grafiken", pats),
                                                                        ("Alle Dateien", "*.*")])
        if not p:
            return
        try:
            self.set_logo(korn.logo_from_file(p))
        except Exception as e:  # noqa: BLE001
            messagebox.showerror("Logo", f"Datei konnte nicht als Logo gelesen werden:\n{e}")
            return
        self.on_change()

    def logo_as_default(self):
        st = load_settings()
        if self.logo:
            st["standard_logo"] = {**self.logo, **self._logo_layout()}
            msg = f"„{self.logo['datei']}“ wird ab jetzt in neue Projekte übernommen."
        else:
            st.pop("standard_logo", None)
            msg = "Neue Projekte starten ab jetzt ohne Logo."
        try:
            save_settings(st)
        except OSError as e:
            messagebox.showerror("Logo", f"Einstellungen konnten nicht gespeichert werden:\n{e}")
            return
        self.on_status(msg)
