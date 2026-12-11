"""Abschnitt „KI-Import“ für Kurven und Körnungsbänder: Herkunft, Auffälligkeiten, „Geprüft“, Quelle öffnen/anhängen.

Der Abschnitt hält den Schlüssel „import“ des Eintrags (korn/quellen.py) und ist nur sichtbar, wenn es ihn gibt.
Quelldokumente verwaltet das Hauptfenster (app.quellen, app._quelldaten, app.quelle_anlegen).
"""
from __future__ import annotations

import getpass
import os
import sys
import tempfile
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from korn import quellen

from laborkern.gui.sprache import T

DATEITYPEN = "*.pdf *.png *.jpg *.jpeg *.tif *.tiff *.bmp *.webp"


class KiImport(ttk.LabelFrame):
    def __init__(self, master, on_change, app_von, platzieren, band: bool = False):
        """app_von(): Hauptfenster oder None; platzieren(): Abschnitt einblenden (pack/grid des Aufrufers);
        band: Texte für ein Körnungsband statt einer Kurve."""
        super().__init__(master, text=T("ui.ai_import.title"), padding=8)
        self.on_change, self._app_von, self._platzieren = on_change, app_von, platzieren
        self._ungeprueft = T("ui.ai_import.unchecked_compare_envelope") if band else T("ui.ai_import.unchecked_compare")
        self.info: dict | None = None
        # Texte umbrechen auf die Breite des Rahmens (feste Breiten würden abgeschnitten)
        self.bind("<Configure>", lambda e: self._umbruch(e.width))

    @property
    def app(self):
        return self._app_von()

    def setzen(self, info: dict | None):
        self.info = info or None
        self.zeigen()

    def quelle(self) -> dict | None:
        if not self.info or self.app is None:
            return None
        return quellen.quelle_von({"quellen": self.app.quellen}, self.info)

    def zeigen(self):
        for w in self.winfo_children():
            w.destroy()
        imp = self.info
        if not imp:
            if self.winfo_manager():
                self.pack_forget() if self.winfo_manager() == "pack" else self.grid_remove()
            return
        self._platzieren()
        q = self.quelle()
        ttk.Label(self, text=quellen.notiz(q, imp), justify="left").pack(anchor="w")
        geprueft = bool(imp.get("geprueft"))
        ttk.Label(self, text=quellen.pruef_status(imp) if geprueft else self._ungeprueft,
                  style="Status.TLabel" if geprueft else "Warn.TLabel", justify="left").pack(anchor="w", pady=(4, 0))
        probleme = quellen.probleme(imp)
        if probleme:
            ttk.Label(self, text=T("ui.ai_import.flagged"), style="Head.TLabel").pack(anchor="w", pady=(6, 0))
            for t in probleme:
                ttk.Label(self, text="• " + t, justify="left", style="Warn.TLabel").pack(anchor="w")
        bf = ttk.Frame(self)
        bf.pack(anchor="w", pady=(8, 0))
        if geprueft:
            ttk.Button(bf, text=T("ui.ai_import.mark_unchecked"), command=lambda: self._pruefen(False)).pack(side="left")
        else:
            ttk.Button(bf, text=T("ui.ai_import.mark_checked"), command=lambda: self._pruefen(True)).pack(side="left")
        app = self.app
        if q and q.get("sha256") and app is not None and q["sha256"] in app._quelldaten:
            ttk.Button(bf, text=T("ui.ai_import.open_source"), command=self._oeffnen).pack(side="left", padx=(6, 0))
        ttk.Button(bf, text=T("ui.ai_import.attach_source") if not q or not q.get("sha256")
                   else T("ui.ai_import.replace_source"), command=self._anhaengen).pack(side="left", padx=(6, 0))
        # Breite des Rahmens, vor dem ersten Zeichnen die des Elternelements: ungebrochene Texte würden ihn
        # sonst breiter machen als den sichtbaren Bereich
        breite = self.winfo_width() if self.winfo_width() > 1 else self.master.winfo_width() - 16
        self._umbruch(breite if breite > 1 else 480)

    def _umbruch(self, breite: int):
        for w in self.winfo_children():
            if isinstance(w, ttk.Label):
                w.configure(wraplength=max(200, breite - 24))

    def _pruefen(self, ja: bool):
        try:
            von = getpass.getuser()
        except Exception:  # noqa: BLE001
            von = ""
        self.info = {**self.info, "geprueft": {"von": von, "am": quellen.jetzt()} if ja else None}
        self.zeigen()
        self.on_change()

    def _oeffnen(self):
        q = self.quelle()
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

    def _anhaengen(self):
        pfad = filedialog.askopenfilename(parent=self, title=T("ui.ai_import.choose_source"),
                                          filetypes=[(T("ui.ai_import.scans_and_pdf"), DATEITYPEN),
                                                     (T("ui.ai_import.all_files"), "*.*")])
        if not pfad or self.app is None:
            return
        imp = self.info
        try:
            q = self.app.quelle_anlegen(Path(pfad), modell=imp.get("modell", ""), client=imp.get("client", ""),
                                        vorlage=self.quelle())
        except (OSError, ValueError) as e:
            messagebox.showerror(T("ui.ai_import.title"), str(e), parent=self)
            return
        self.info = {**imp, "quelle": q["id"]}
        self.zeigen()
        self.on_change()
