"""Berechnungsprotokoll: Textzeilen und Seiten für die PDF (in der aktuellen Sprache, siehe i18n.use)."""
from __future__ import annotations

from matplotlib.figure import Figure

from .blatt.layout import H, W, _fx, _fy
from .i18n import N_, tr
from .klassifikation import kf_verfahren
from .kurvenform import KURVENFORMEN
from .quellen import import_zeilen
from .zahlen import dez, fmt, fmt_d, fmt_sci_plain

# Anteile im Protokoll: Schlüssel in CurveResult.char -> Bezeichnung
ANTEILE = [("Ton", N_("common.clay")), ("Schluff", N_("common.silt")), ("Sand", N_("common.sand")), ("Kies", N_("common.gravel")),
           ("Steine", N_("common.cobbles")), ("Bloecke", N_("common.boulders"))]


def report_lines(project: dict, results: list) -> list[str]:
    out = []
    method = kf_verfahren(project.get("meta", {}).get("kf_verfahren"))
    for i, r in enumerate(results):
        if r is None:
            continue
        form = KURVENFORMEN.get(r.kurvenform)
        out.append(tr("report.curve_n_name_arbeitsweise_curve_type", n=i + 1, name=r.name,
                      arbeitsweise=r.arbeitsweise, form=tr(form) if form else r.kurvenform))
        if getattr(r, "curve_note", ""):
            out.append("  " + r.curve_note)
        kurven = project.get("kurven") or []
        out += ["  " + z for z in import_zeilen(project, kurven[i] if i < len(kurven) else {})]
        out.append("=" * 100)
        if r.sieve_rows:
            out.append(tr("common.sieving"))
            out += ["  " + s for s in r.sieve_info]
            out.append(f"  {tr("report.sieve_mm"):>10} {tr("report.retained_g"):>14} {tr("report.retained_pct"):>12} "
                       f"{tr("report.cum_retained_pct"):>14} {tr("common.passing_pct"):>14}")
            for d, m, pc, cum, pas in r.sieve_rows:
                out.append(f"  {fmt_d(d):>10} {fmt(m):>14} {fmt(pc):>12} {fmt(cum):>14} {fmt(pas):>14}")
            out.append("")
        if r.sed_rows:
            out.append(tr("common.sedimentation_hydrometer"))
            out += ["  " + s for s in r.sed_info]
            out.append(f"  {'t [min]':>8} {'T [°C]':>7} {'R':>7} {'R-R0':>7} {'H_r [mm]':>9} {'d [mm]':>10} "
                       f"{tr("report.sample_pct"):>12} {tr("report.total_pct"):>13}")
            for s in r.sed_rows:
                out.append(f"  {fmt(s['t'], 1):>8} {fmt(s['T'], 1):>7} {fmt(s['R']):>7} {fmt(s['Rd']):>7} "
                           f"{fmt(s['Hr'], 1):>9} {fmt_d(s['d']):>10} {fmt(s['ps']):>12} {fmt(s['p']):>13}")
            out.append("")
        if r.mix_rows or r.mix_info:
            out.append(tr("report.mixture_p_mix_d_cum_i"))
            out += ["  " + s for s in r.mix_info]
            if r.mix_rows:
                out.append(f"  {'d [mm]':>10} " + " ".join(f"{h + ' [%]':>10}" for h in r.mix_cols)
                           + f" {tr("report.mixture_pct"):>13}")
                for d, ps, pm in r.mix_rows:
                    out.append(f"  {fmt_d(d):>10} " + " ".join(f"{fmt(p_):>10}" for p_ in ps) + f" {fmt(pm):>13}")
            out.append("")
        c = r.char
        if c:
            out.append(tr("report.characteristic_values_read_from_drawn_curve"))
            out.append("  " + "   ".join(f"d{q} = {fmt_d(c.get(f'd{q}'))} mm" for q in (10, 20, 30, 50, 60)))
            if c.get("extra"):
                weitere = "   ".join(f"d{dez(format(q, 'g'))} = {fmt_d(v)} mm" for q, v in c["extra"].items())
                out.append(tr("report.further_werte", werte=weitere))
            out.append(f"  Cu = {fmt(c.get('Cu'), 2)}   Cc = {fmt(c.get('Cc'), 2)}")
            names = [(k, lab) for k, lab in ANTEILE if k != "Bloecke" or c.get("Bloecke") is not None]
            out.append(tr("report.fractions_werte",
                          werte="   ".join(f"{tr(lab)} {fmt(c.get(k), 1)} %" for k, lab in names)))
            if r.plast:
                typ, grad, ip, a_line = r.plast
                lage = tr("report.below_line") if ip < a_line else tr("report.above_line")
                feinkorn = {"U": tr("common.silt"), "T": tr("common.clay"), "UT": tr("report.intermediate_zone_silt_clay")}[typ]
                plastisch = {"L": tr("report.low_plasticity"), "M": tr("report.intermediate_plasticity"),
                             "A": tr("report.high_plasticity")}[grad]
                out.append(tr("report.plasticity_ip_ip_pct_line_at",
                              ip=fmt(ip, 1), a_linie=fmt(a_line, 1), lage=lage, feinkorn=feinkorn,
                              plastisch=plastisch))
            out.append(tr("report.soil_group_din_18196_gruppe_frost",
                          gruppe=r.bodengruppe, frost=r.frost, kkz=r.kkz))
            kfs = []
            for m_, (k_, ok_) in r.kf_alle.items():
                t_ = "–" if k_ is None else fmt_sci_plain(k_) + ("" if ok_ else tr("report.outside_validity"))
                kfs.append(f"{m_}{' *' if m_ == method else ''}: {t_}")
            out.append(tr("report.kf_m_s_werte_on_sheet", werte="   ".join(kfs)))
            for bn, ok_, txt in r.baender:
                out.append(tr("report.grading_envelope_band_ergebnis", band=bn, ergebnis=txt))
        if r.warnings:
            out.append(tr("report.notes_hinweise", hinweise="; ".join(r.warnings)))
        out.append("")
    baender = [(j, b) for j, b in enumerate(project.get("baender") or []) if b.get("import")]
    if baender:
        out.append(tr("common.grading_envelopes"))
        out.append("=" * 100)
        for j, b in baender:
            out.append(b.get("name") or tr("common.envelope_n", n=j + 1))
            out += ["  " + z for z in import_zeilen(project, b)]
        out.append("")
    out.append(tr("report.calculation_stokes_law_d_18_h"))
    out.append(tr("report.t_w_t_of_water_depend"))
    out.append(tr("report.kf_beyer_c_cu_d102_hazen"))
    return out


def draw_report_pages(project, results, per_page=62) -> list[Figure]:
    lines = report_lines(project, results)
    figs = []
    for n, k in enumerate(range(0, len(lines), per_page), 1):
        fig = Figure(figsize=(W / 25.4, H / 25.4))
        fig.text(_fx(10), _fy(8), tr("report.calculation_report_particle_size_distribution_nr",
                                     nr=project.get("meta", {}).get("pruefungs_nr", ""), seite=n),
                 fontsize=9, weight="bold")
        for j, ln in enumerate(lines[k:k + per_page]):
            fig.text(_fx(10), _fy(14 + j * 3.0), ln, fontsize=7, family="monospace", va="center")
        figs.append(fig)
    return figs
