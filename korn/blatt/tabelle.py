"""Tabelle unter dem Diagramm: Kennwerte je Kurve, Bemerkungen, visuelle Beschreibung."""
from __future__ import annotations

import textwrap

from matplotlib.lines import Line2D

from ..darstellung import style
from ..i18n import tr
from ..klassifikation import kf_verfahren
from ..quellen import ungeprueft
from ..zahlen import fmt, fmt_d
from .layout import ROW, WARNROT, X0, YP, YV, _fx, _fy, _line, _text


def draw_table(fig, project: dict, results: list) -> None:
    meta = project.get("meta", {})
    g = lambda k: str(meta.get(k, "") or "")
    kurven = project.get("kurven", [])
    # Tabelle: beliebig viele Kurven, Spalten teilen sich die Breite (mind. 3 Spalten wie im Formblatt)
    method = kf_verfahren(meta.get("kf_verfahren"))
    shown = [(i, r) for i, r in enumerate(results) if r is not None]
    TX0, TX1 = 53.0, 225.8
    ncol = max(3, len(shown))
    cw = (TX1 - TX0) / ncol
    fs = min(7.5, max(4.5, cw / 5.5))
    CX = [X0] + [TX0 + j * cw for j in range(ncol)] + [TX1]
    labels = [tr("sheet.curve_no"), tr("sheet.method"), tr("sheet.c_u_d_60_d_10"),
              tr("sheet.soil_group_frost_class"), tr("common.geological_description"), tr("sheet.permeability_kf_verfahren", verfahren=method),
              tr("sheet.grading_index_cl_si_sa_gr")]
    for j in range(1, 7):
        _line(fig, X0, YP + j * ROW, TX1, YP + j * ROW, lw=0.6)
    for x in CX[1:]:
        _line(fig, x, YP, x, YV, lw=0.6)
    for j, lab in enumerate(labels):
        _text(fig, X0 + 2.2, YP + (j + 0.5) * ROW, lab, 7.5)
    for col, (i, r) in enumerate(shown):
        x0, x1 = CX[col + 1], CX[col + 2]
        xc = (x0 + x1) / 2
        st = style(i, kurven[i] if i < len(kurven) else None)
        y0 = YP + 0.5 * ROW
        ll = min(10.0, cw * 0.25)
        _line(fig, x0 + 1.5, y0, x0 + 1.5 + ll, y0, lw=1.4, color=st["color"], ls=st["ls"])
        fig.add_artist(Line2D([_fx(x0 + 1.5 + ll / 2)], [_fy(y0)], transform=fig.transFigure,
                              marker=st["marker"], ms=4, color=st["color"]))
        kurve = kurven[i] if i < len(kurven) else None
        if ungeprueft(kurve):                    # ungeprüfter KI-Import: rot mit Stern, Fußnote bei den Bemerkungen
            _text(fig, x0 + 3 + ll, y0, (r.name or tr("common.curve_n", n=i + 1)) + " *", fs, color=WARNROT,
                  fontweight="bold")
        else:
            _text(fig, x0 + 3 + ll, y0, r.name or tr("common.curve_n", n=i + 1), fs)
        c = r.char
        geol = kurven[i].get("geol_bezeichnung", "") if i < len(kurven) else ""
        cells = [r.arbeitsweise,
                 f"{fmt(c.get('Cu'), 1)} / {fmt(c.get('Cc'), 2)} / {fmt_d(c.get('d50'))} mm",
                 r.bodengruppe + (f" / {r.frost}" if r.frost != "–" else ""), geol,
                 r.kf_text if r.kf is not None else "–",
                 r.kkz]
        for j, s in enumerate(cells, 1):
            _text(fig, xc, YP + (j + 0.5) * ROW, s, fs, ha="center")
    _text(fig, TX1 + 2.2, YP + 0.5 * ROW, tr("sheet.remarks"), 7.5)
    lines = []
    for para in g("bemerkungen").splitlines():
        lines += textwrap.wrap(para, 46) or [""]
    ki = [r.name or tr("common.curve_n", n=i + 1) for i, r in shown if i < len(kurven) and ungeprueft(kurven[i])]
    ki += [b.get("name") or tr("common.envelope_n", n=j + 1) for j, b in enumerate(project.get("baender") or [])
           if b.get("aktiv", True) and ungeprueft(b)]
    fuss = textwrap.wrap(tr("source.sheet_unchecked_kurven", kurven=", ".join(ki)), 46) if ki else []
    lines = lines[:8 - len(fuss)] if fuss else lines
    for j, ln in enumerate(lines[:8]):
        _text(fig, TX1 + 2.2, YP + 0.5 * ROW + 3.4 * (j + 1), ln, 7)
    for j, ln in enumerate(fuss[:8], start=min(len(lines), 8)):
        _text(fig, TX1 + 2.2, YP + 0.5 * ROW + 3.4 * (j + 1), ln, 7, color=WARNROT, fontweight="bold")
    _text(fig, X0 + 2.2, YV + 2.3, tr("sheet.visual_description_of_sample_according_to") + "   " + g("visuelle_beschreibung"), 7.5)
