"""Kopf des Formblatts: Logo, Angaben links, Titel Mitte, Entnahme rechts."""
from __future__ import annotations

from ..i18n import N_, tr
from ..logo import logo_array
from ..zahlen import num
from .layout import X0, X1, Y0, YH, _fit_text, _line, _rect, _text, _text_mm, _wrap_mm


# (Schlüssel, Bezeichnung): Bezeichnungen als Slugs (N_), bei der Anzeige mit tr() übersetzen
META_LEFT = [("pruefungs_nr", N_("sheet.test_no")), ("bauvorhaben", N_("sheet.project")),
             ("ausgefuehrt_durch", N_("sheet.performed_by")), ("am", N_("sheet.on")), ("bemerkung", N_("sheet.remark"))]
META_RIGHT = [("entnahmestelle", N_("sheet.sampling_point")), ("station", N_("sheet.station_m_right_of_axis")),
              ("entnahmetiefe", N_("sheet.sampling_depth_m_below_ground_level")), ("bodenart", N_("sheet.soil_type")),
              ("art_entnahme", N_("sheet.sampling_method")), ("entnahme_am", N_("sheet.sampled_on")),
              ("entnahme_durch", N_("sheet.sampled_by"))]


def auto_title(project, results) -> str:
    t = project.get("meta", {}).get("titel")
    if t:
        return t
    if any(r and r.sed_rows for r in results):
        return tr("sheet.sieve_sedimentation_analysis")
    if any(k.get("siebung", {}).get("nass") for k in project.get("kurven", [])):
        return tr("sheet.wet_dry_sieving")
    return tr("common.dry_sieving")


def draw_header(fig, project: dict, results: list) -> None:
    meta = project.get("meta", {})
    g = lambda k: str(meta.get(k, "") or "")
    # Logo: links im linken Kopffeld oder rechts in einem eigenen Feld; senkrecht oben / mittig / unten
    logo = project.get("logo") or {}
    arr = logo_array(logo)
    side = "rechts" if logo.get("seite") == "rechts" else "links"
    lw = 0.0
    if arr is not None:
        max_w = num(logo.get("breite_mm")) or 30.0
        max_h = YH - Y0 - 4
        aspect = arr.shape[1] / arr.shape[0]
        lw = min(max_w, max_h * aspect)
        lh = lw / aspect

    # Spaltengrenzen des Kopfes; ein rechtes Logofeld nimmt sich den Platz anteilig von allen drei Spalten
    D = lw + 5 if lw and side == "rechts" else 0.0
    c1 = 107 - 0.55 * D                 # Grenze links | Mitte
    c2 = 190 - 0.85 * D                 # Grenze Mitte | rechts
    c3 = X1 - D                         # rechter Rand der Textspalte (= linker Rand des Logofelds)
    for x in (c1, c2) + ((c3,) if D else ()):
        _line(fig, x, Y0, x, YH)

    if lw:
        lx = X0 + 2.5 if side == "links" else c3 + (D - lw) / 2
        ly = {"oben": Y0 + 2, "unten": YH - 2 - lh}.get(logo.get("vertikal"), Y0 + (YH - Y0 - lh) / 2)
        axl = fig.add_axes(_rect(lx, ly, lx + lw, ly + lh))
        axl.imshow(arr, interpolation="antialiased")
        axl.axis("off")

    # Kopf links: [Logo] Bezeichnungen: Werte
    label_r = 44.5
    if lw and side == "links":
        longest = max(_text_mm(tr(lab) + ":", 8.5) for _, lab in META_LEFT)
        label_r = max(label_r, X0 + 2.5 + lw + 3 + longest)
    val_w = c1 - 1 - label_r - 1.5
    for i, (key, lab) in zip([0, 1, 3, 4, 5], META_LEFT):
        y = Y0 + 3.8 + i * 4.2
        _text(fig, label_r, y, tr(lab) + ":", ha="right")
        if key == "bauvorhaben":   # darf in die freie Zeile darunter umbrechen
            lines = _wrap_mm(g(key), val_w, 8.5)
            _fit_text(fig, label_r + 1.5, y, lines[0] if lines else "", val_w)
            _fit_text(fig, label_r + 1.5, y + 4.2, " ".join(lines[1:]), val_w)
        else:
            _fit_text(fig, label_r + 1.5, y, g(key), val_w)
    # Kopf Mitte
    cx, cw = (c1 + c2) / 2, c2 - c1 - 4
    _fit_text(fig, cx, Y0 + 6.6, tr("common.determination_of_particle_size_distribution"), cw, 9.5, ha="center")
    _fit_text(fig, cx, Y0 + 16.4, auto_title(project, results), cw, 15, min_size=9, ha="center")
    _fit_text(fig, cx, Y0 + 25, tr("common.according_to_din_en_iso_17892"), cw, 9.5, ha="center")
    # Kopf rechts: Bezeichnungen: Werte Einheit
    einheiten = (tr("sheet.m_right_of_axis"), tr("sheet.m_below_ground_level"))
    right = [(0, tr("sheet.sampling_point") + ":", "entnahmestelle", None),
             (1, tr("sheet.station") + ":", "station", einheiten[0]),
             (2, tr("sheet.sampling_depth") + ":", "entnahmetiefe", einheiten[1]),
             (3, tr("sheet.soil_type") + ":", "bodenart", None),
             (5, tr("sheet.sampling_method") + ":", "art_entnahme", None),
             (6, tr("sheet.sampled_on") + ":", "entnahme_am", None)]
    durch = tr("sheet.by") + ":"
    lab_r = c2 + 26.6
    r_end = c3 - 1.5
    unit_x = min(256.0, r_end - max(_text_mm(u, 8.5) for u in einheiten))
    durch_x = min(255.0, r_end - 30)                                         # rechte Kante von "durch:"
    for i, lab, key, unit in right:
        y = Y0 + 3.6 + i * 4.2
        _text(fig, lab_r, y, lab, ha="right")
        if unit:
            _fit_text(fig, lab_r + 1.4, y, g(key), unit_x - 1 - lab_r - 1.4)
            _text(fig, unit_x, y, unit)
        elif key == "entnahme_am":
            _fit_text(fig, lab_r + 1.4, y, g(key), durch_x - _text_mm(durch, 8.5) - 2 - lab_r - 1.4)
        else:
            _fit_text(fig, lab_r + 1.4, y, g(key), r_end - lab_r - 1.4)
    y = Y0 + 3.6 + 6 * 4.2
    _text(fig, durch_x, y, durch, ha="right")
    _fit_text(fig, durch_x + 1.5, y, g("entnahme_durch"), r_end - durch_x - 1.5)
