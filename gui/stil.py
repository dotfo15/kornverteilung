"""Aussehen: Schriften, Farben, ttk-Stile, Beschriftung mit Tiefstellung, Auswahlfeld mit übersetzten Texten."""
from __future__ import annotations

import re
import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk

from .sprache import T

AKZENT = "#1f4e79"     # Überschriften
HINWEIS = "#6b6b6b"    # graue Erläuterungen
WARNUNG = "#a33333"
OK = "#2a7a2a"
VORSCHAU = "#5f6670"   # Hintergrund hinter dem Blatt
SCHRIFT = "Segoe UI"


def apply_theme(root: tk.Misc) -> None:
    style = ttk.Style(root)
    if "vista" in style.theme_names():
        style.theme_use("vista")
    for name in ("TkDefaultFont", "TkTextFont", "TkMenuFont"):
        try:
            tkfont.nametofont(name).configure(family=SCHRIFT, size=9)
        except tk.TclError:
            pass
    style.configure("TNotebook.Tab", padding=(10, 4))
    style.configure("TLabelframe.Label", font=(SCHRIFT, 9, "bold"), foreground=AKZENT)
    style.configure("Hint.TLabel", foreground=HINWEIS)
    style.configure("Warn.TLabel", foreground=WARNUNG)
    style.configure("Ok.TLabel", foreground=OK)
    style.configure("Head.TLabel", font=(SCHRIFT, 9, "bold"))
    style.configure("Toolbar.TButton", padding=(8, 3))
    style.configure("Status.TLabel", padding=(8, 3))


def hint(parent, text: str, wrap: int = 0, **kw) -> ttk.Label:
    """Graue Erläuterung."""
    return ttk.Label(parent, text=text, style="Hint.TLabel", wraplength=wrap, justify="left", **kw)


# ---------------------------------------------------------------- Tiefstellung
_SUB = re.compile(r"_(\{[^}]*\}|[A-Za-z0-9]+)")
_UNICODE_SUB = str.maketrans("0123456789+-=()aehijklmnoprstuvx",
                             "₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₕᵢⱼₖₗₘₙₒₚᵣₛₜᵤᵥₓ")


def sub_parts(text: str) -> list[tuple[str, bool]]:
    """'w_L / w_{P,x}' -> [('w', False), ('L', True), (' / w', False), ('P,x', True)]."""
    out, pos = [], 0
    for m in _SUB.finditer(text):
        if m.start() > pos:
            out.append((text[pos:m.start()], False))
        out.append((m.group(1).strip("{}"), True))
        pos = m.end()
    if pos < len(text):
        out.append((text[pos:], False))
    return out


def unicode_sub(text: str) -> str:
    """Tiefstellung mit Unicode-Zeichen, für Stellen ohne eigene Zeichnung (Häkchen, Auswahllisten).
    Ziffern immer; Buchstaben nur, wenn es sie tiefgestellt gibt, sonst bleibt der Unterstrich."""
    def rep(m):
        s = m.group(1).strip("{}")
        t = s.translate(_UNICODE_SUB)
        return t if all(c != o or not c.isalnum() for c, o in zip(t, s)) else m.group(0)
    return _SUB.sub(rep, text)


class SubLabel(tk.Canvas):
    """Beschriftung mit echter Tiefstellung: 'w_L', 'ρ_s', 'd_{10}'."""

    def __init__(self, master, text: str, foreground: str = "black", bold: bool = False, **kw):
        bg = ttk.Style(master).lookup("TFrame", "background") or "SystemButtonFace"
        super().__init__(master, highlightthickness=0, borderwidth=0, background=bg, **kw)
        base = tkfont.nametofont("TkDefaultFont").actual()
        self._f = tkfont.Font(family=base["family"], size=base["size"], weight="bold" if bold else "normal")
        self._fs = tkfont.Font(family=base["family"], size=max(6, round(base["size"] * 0.78)),
                               weight="bold" if bold else "normal")
        self.fg = foreground
        self.set(text)

    def set(self, text: str) -> None:
        self.delete("all")
        asc, asc_s = self._f.metrics("ascent"), self._fs.metrics("ascent")
        shift = round(asc * 0.35)
        x, top, h = 0, 1, 0
        for seg, is_sub in sub_parts(text):
            f = self._fs if is_sub else self._f
            y = top + (asc - asc_s + shift if is_sub else 0)
            self.create_text(x, y, text=seg, font=f, anchor="nw", fill=self.fg)
            x += f.measure(seg)
            h = max(h, y + f.metrics("linespace"))
        self.configure(width=x + 1, height=h + 1)


def label(parent, text: str, **kw):
    """ttk.Label oder, wenn der Text Tiefstellungen enthält, SubLabel."""
    if _SUB.search(text):
        return SubLabel(parent, text, **kw)
    return ttk.Label(parent, text=text, **kw)


# ---------------------------------------------------------------- Auswahl mit übersetzten Texten
class Choice(ttk.Combobox):
    """Auswahlliste, die übersetzte Texte zeigt, in var aber den gespeicherten Schlüssel hält.
    options: Schlüssel (Text = T(Schlüssel)) oder Paare (Schlüssel, Text)."""

    def __init__(self, master, var: tk.StringVar, options, width: int | None = None, **kw):
        self.var = var
        self.shown = tk.StringVar()
        super().__init__(master, textvariable=self.shown, state="readonly", width=width, **kw)
        self.set_options(options)
        self.bind("<<ComboboxSelected>>", self._picked)
        var.trace_add("write", lambda *a: self._sync())

    def set_options(self, options) -> None:
        self.opts = [(o, T(o)) if isinstance(o, str) else (o[0], o[1]) for o in options]
        self.configure(values=[lab for _, lab in self.opts])
        self._sync()

    def _picked(self, _e=None):
        key = next((k for k, lab in self.opts if lab == self.shown.get()), self.shown.get())
        if self.var.get() != key:
            self.var.set(key)

    def _sync(self):
        self.shown.set(next((lab for k, lab in self.opts if k == self.var.get()), self.var.get()))
