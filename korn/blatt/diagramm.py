"""Diagramm: Achsen und Raster, Körnungsbänder, Kurven mit Hilfslinien."""
from __future__ import annotations

import math

import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from ..baender import BAND_LEGENDE, band_points, band_style
from ..darstellung import XMIN, axis_config, style
from ..i18n import tr
from ..quellen import ungeprueft
from ..zahlen import dez, fmt_d
from .layout import WARNROT, YP, _rect, _text, _text_mm


def draw_diagram(fig, project: dict, results: list) -> None:
    meta = project.get("meta", {})
    xmax, fracs, ticks = axis_config(meta)
    PX0, PX1, BY0, BY2, GY1 = 29.3, 277.3, 45.0, 54.0, 157.4
    split = 3.9
    axb = fig.add_axes(_rect(PX0, BY0, PX1, BY2))
    axg = fig.add_axes(_rect(PX0, BY2, PX1, GY1))
    for ax in (axb, axg):
        ax.set_xscale("log")
        ax.set_xlim(XMIN, xmax)
        ax.set_xticks([], minor=True)
        for sp in ax.spines.values():
            sp.set_linewidth(0.8)
    axb.set_ylim(0, BY2 - BY0)
    axb.set_xticks([]); axb.set_yticks([])
    axb.axhline(split, color="k", lw=0.8)
    for name, lo, hi, subs in fracs:
        if lo > XMIN:
            axb.axvline(lo, color="k", lw=0.8)
        size = 8.5 if name in ("Steine", "Blöcke") else 10
        # längere Namen (z. B. englisch „Cobbles“) im schmalen Feld 63–100 mm verkleinern
        feld = (PX1 - PX0) * math.log10(min(hi, xmax) / max(lo, XMIN)) / math.log10(xmax / XMIN) - 1.0
        w = _text_mm(tr(name), size)
        if w > feld > 0:
            size *= feld / w
        axb.text(math.sqrt(lo * hi), (split + BY2 - BY0) / 2, tr(name), ha="center", va="center", fontsize=size)
        for sname, slo, shi in subs:
            if slo > lo:
                axb.plot([slo, slo], [0, split], color="k", lw=0.8)
            axb.text(math.sqrt(slo * shi), split / 2, tr(sname), ha="center", va="center", fontsize=7.5)

    axg.set_ylim(0, 100)
    for dec in range(-3, 3):
        for k in range(1, 10):
            x = k * 10.0 ** dec
            if XMIN < x < xmax:
                axg.axvline(x, color="0.6", lw=0.35, zorder=1)
    for b in ticks:
        axg.axvline(b, color="k", lw=0.8, zorder=1.5)
    for yv in range(10, 100, 10):
        axg.axhline(yv, color="k", lw=0.5, zorder=1)
    axg.set_xticks(ticks)
    axg.set_xticklabels([fmt_d(t) for t in ticks])
    axg.set_yticks(range(0, 101, 10))
    axg.tick_params(length=0, labelsize=8.5, pad=3)
    axg.set_ylabel(tr("sheet.percentage_by_mass_of_particles_d"), fontsize=9.5)
    _text(fig, PX0, YP - 4.2, tr("sheet.particle_size_d_mm"), 9.5)
    draw_bands(axg, project)
    draw_curves(axg, project, results)


def draw_bands(axg, project: dict) -> None:
    """Körnungsbänder unter den Kurven, über dem feinen Raster; Legende nach Wahl."""
    meta = project.get("meta", {})
    handles = []
    for j, b in enumerate(project.get("baender", []) or []):
        pts = band_points(b) if b.get("aktiv", True) else None
        if pts is None:
            continue
        bd, lo, hi = pts
        col = band_style(j, b)
        lx = np.linspace(math.log10(bd[0]), math.log10(bd[-1]), 300)
        lx = np.unique(np.concatenate([lx, np.log10(bd)]))
        xs = 10 ** lx
        ylo, yhi = np.interp(lx, np.log10(bd), lo), np.interp(lx, np.log10(bd), hi)
        if b.get("fuellung", True):
            axg.fill_between(xs, ylo, yhi, color=col, alpha=0.13, lw=0, zorder=1.2)
        axg.plot(xs, ylo, color=col, lw=1.0, ls=(0, (6, 2, 1.5, 2)), zorder=2.5)
        axg.plot(xs, yhi, color=col, lw=1.0, ls=(0, (6, 2, 1.5, 2)), zorder=2.5)
        label = (b.get("name") or tr("common.envelope_n", n=j + 1)) + (" *" if ungeprueft(b) else "")
        if b.get("fuellung", True):
            handles.append(Patch(facecolor=col, alpha=0.3, edgecolor=col, lw=0.8, label=label))
        else:
            handles.append(Line2D([], [], color=col, lw=1.0, ls=(0, (6, 2, 1.5, 2)), label=label))
    loc = BAND_LEGENDE.get(meta.get("band_legende") or "rechts unten", "lower right")
    if handles and loc:
        leg = axg.legend(handles=handles, loc=loc, fontsize=7,
                         frameon=True, framealpha=0.9, edgecolor="0.5", fancybox=False,
                         title=tr("common.grading_envelopes"), title_fontsize=7)
        leg.set_zorder(6)
        for text in leg.get_texts():
            if text.get_text().endswith(" *"):
                text.set_color(WARNROT)
                text.set_fontweight("bold")


def draw_curves(axg, project: dict, results: list) -> None:
    """Kurven mit Messpunkten und den gewählten Hilfslinien."""
    kurven = project.get("kurven", [])
    for i, r in enumerate(results):
        if r is None or len(r.d) == 0:
            continue
        st = style(i, kurven[i] if i < len(kurven) else None)
        axg.plot(r.curve_d, r.curve_p, color=st["color"], ls=st["ls"], lw=1.4, zorder=3)
        m = r.is_sieve
        axg.plot(r.d[m], r.p[m], ls="none", marker=st["marker"], ms=4, color=st["color"], zorder=4)
        axg.plot(r.d[~m], r.p[~m], ls="none", marker=st["marker"], ms=4, mfc="white",
                 mec=st["color"], zorder=4)
        # Hilfslinien d10 / d30 / d60 und weitere Durchgangswerte
        dl = kurven[i].get("d_linien", {}) if i < len(kurven) else {}
        wanted = [(q, r.char.get(f"d{q}")) for q in (10, 30, 60) if dl.get(f"d{q}")]
        if dl.get("weitere"):
            wanted += list(r.char.get("extra", {}).items())
        for q, dq in wanted:
            if dq is None:
                continue
            q_lab = dez(f"{q:g}")
            # über dem Raster (zorder > 1,5), damit die Waagerechte auf der 10/30/60-%-Linie sichtbar bleibt
            # Strichversatz je Kurve: liegen Waagerechte mehrerer Kurven übereinander, wechseln sich die Farben ab
            kw = dict(color=st["color"], lw=1.5, ls=(0, (5, 2.5)), zorder=3.5, solid_capstyle="butt")
            if dl.get("waagerecht", True):
                axg.plot([XMIN, dq], [q, q], **{**kw, "ls": ((i % 3) * 2.5, (2.5, 5))})
            axg.plot([dq], [q], marker="o", ms=3, color=st["color"], zorder=4.5)
            if not dl.get("senkrecht", True):
                continue
            axg.plot([dq, dq], [0, q], **kw)
            axg.annotate(f"$d_{{{q_lab}}}$ = {fmt_d(dq)} mm", xy=(dq, 0), xytext=(2, 3), textcoords="offset points",
                         rotation=90, fontsize=6.5, color=st["color"], ha="left", va="bottom", zorder=5,
                         bbox=dict(boxstyle="square,pad=0.1", fc="white", ec="none", alpha=0.8))
