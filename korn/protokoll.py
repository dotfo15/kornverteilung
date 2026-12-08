"""Berechnungsprotokoll: Textzeilen und Seiten für die PDF (in der aktuellen Sprache, siehe i18n.use)."""
from __future__ import annotations

from matplotlib.figure import Figure

from .blatt.layout import H, W, _fx, _fy
from .i18n import N_, tr
from .klassifikation import kf_verfahren
from .kurvenform import KURVENFORMEN
from .zahlen import dez, fmt, fmt_d, fmt_sci_plain

# Anteile im Protokoll: Schlüssel in CurveResult.char -> Bezeichnung
ANTEILE = [("Ton", N_("Ton")), ("Schluff", N_("Schluff")), ("Sand", N_("Sand")), ("Kies", N_("Kies")),
           ("Steine", N_("Steine")), ("Bloecke", N_("Blöcke"))]


def report_lines(project: dict, results: list) -> list[str]:
    out = []
    method = kf_verfahren(project.get("meta", {}).get("kf_verfahren"))
    for i, r in enumerate(results):
        if r is None:
            continue
        form = KURVENFORMEN.get(r.kurvenform)
        out.append(tr("Kurve {n}: {name}   ({arbeitsweise}; Kurvenform: {form})", n=i + 1, name=r.name,
                      arbeitsweise=r.arbeitsweise, form=tr(form) if form else r.kurvenform))
        if getattr(r, "curve_note", ""):
            out.append("  " + r.curve_note)
        out.append("=" * 100)
        if r.sieve_rows:
            out.append(tr("Siebung"))
            out += ["  " + s for s in r.sieve_info]
            out.append(f"  {tr('Sieb [mm]'):>10} {tr('Rückstand [g]'):>14} {tr('Rückst. [%]'):>12} "
                       f"{tr('Σ Rückst. [%]'):>14} {tr('Durchgang [%]'):>14}")
            for d, m, pc, cum, pas in r.sieve_rows:
                out.append(f"  {fmt_d(d):>10} {fmt(m):>14} {fmt(pc):>12} {fmt(cum):>14} {fmt(pas):>14}")
            out.append("")
        if r.sed_rows:
            out.append(tr("Sedimentation (Aräometer)"))
            out += ["  " + s for s in r.sed_info]
            out.append(f"  {'t [min]':>8} {'T [°C]':>7} {'R':>7} {'R-R0':>7} {'H_r [mm]':>9} {'d [mm]':>10} "
                       f"{tr('a Probe [%]'):>12} {tr('a gesamt [%]'):>13}")
            for s in r.sed_rows:
                out.append(f"  {fmt(s['t'], 1):>8} {fmt(s['T'], 1):>7} {fmt(s['R']):>7} {fmt(s['Rd']):>7} "
                           f"{fmt(s['Hr'], 1):>9} {fmt_d(s['d']):>10} {fmt(s['ps']):>12} {fmt(s['p']):>13}")
            out.append("")
        if r.mix_rows or r.mix_info:
            out.append(tr("Mischung   P_mix(d) = Σ a_i · P_i(d) / Σ a_i"))
            out += ["  " + s for s in r.mix_info]
            if r.mix_rows:
                out.append(f"  {'d [mm]':>10} " + " ".join(f"{h + ' [%]':>10}" for h in r.mix_cols)
                           + f" {tr('Mischung [%]'):>13}")
                for d, ps, pm in r.mix_rows:
                    out.append(f"  {fmt_d(d):>10} " + " ".join(f"{fmt(p_):>10}" for p_ in ps) + f" {fmt(pm):>13}")
            out.append("")
        c = r.char
        if c:
            out.append(tr("Kennwerte (aus der gezeichneten Kurve abgelesen)"))
            out.append("  " + "   ".join(f"d{q} = {fmt_d(c.get(f'd{q}'))} mm" for q in (10, 20, 30, 50, 60)))
            if c.get("extra"):
                weitere = "   ".join(f"d{dez(format(q, 'g'))} = {fmt_d(v)} mm" for q, v in c["extra"].items())
                out.append(tr("  weitere: {werte}", werte=weitere))
            out.append(f"  Cu = {fmt(c.get('Cu'), 2)}   Cc = {fmt(c.get('Cc'), 2)}")
            names = [(k, lab) for k, lab in ANTEILE if k != "Bloecke" or c.get("Bloecke") is not None]
            out.append(tr("  Anteile: {werte}",
                          werte="   ".join(f"{tr(lab)} {fmt(c.get(k), 1)} %" for k, lab in names)))
            if r.plast:
                typ, grad, ip, a_line = r.plast
                lage = tr("unterhalb der A-Linie") if ip < a_line else tr("oberhalb der A-Linie")
                feinkorn = {"U": tr("Schluff"), "T": tr("Ton"), "UT": tr("Zwischenbereich U/T")}[typ]
                plastisch = {"L": tr("leicht plastisch"), "M": tr("mittel plastisch"),
                             "A": tr("ausgeprägt plastisch")}[grad]
                out.append(tr("  Plastizität: Ip = {ip} %, A-Linie bei Ip = {a_linie} % ({lage}) "
                              "-> Feinkorn {feinkorn}, {plastisch}",
                              ip=fmt(ip, 1), a_linie=fmt(a_line, 1), lage=lage, feinkorn=feinkorn,
                              plastisch=plastisch))
            out.append(tr("  Bodengruppe DIN 18196: {gruppe}   Frostempfindlichkeitsklasse (ZTV E-StB 17): "
                          "{frost}   Kornkennziffer (T U S G X): {kkz}",
                          gruppe=r.bodengruppe, frost=r.frost, kkz=r.kkz))
            kfs = []
            for m_, (k_, ok_) in r.kf_alle.items():
                t_ = "–" if k_ is None else fmt_sci_plain(k_) + ("" if ok_ else tr(" (außerh. Gültigk.)"))
                kfs.append(f"{m_}{' *' if m_ == method else ''}: {t_}")
            out.append(tr("  kf [m/s]: {werte}   (* = im Formblatt)", werte="   ".join(kfs)))
            for bn, ok_, txt in r.baender:
                out.append(tr("  Körnungsband „{band}“: {ergebnis}", band=bn, ergebnis=txt))
        if r.warnings:
            out.append(tr("Hinweise: {hinweise}", hinweise="; ".join(r.warnings)))
        out.append("")
    out.append(tr("Berechnung: Stokes-Gesetz, d = √(18·η·H_r / ((ρs−ρw)·g·t)); H_r = H + ½·(h − V_h/A_c); "
                  "a = 100·(R−R0)·V/1000·ρs/(ρs−ρw)/m_d"))
    out.append(tr("η(T), ρw(T) von Wasser temperaturabhängig. Sedimentationsanteile mit dem Durchgang der "
                  "Bezugskorngröße auf die Gesamtprobe umgerechnet."))
    out.append(tr("kf: Beyer C(Cu)·d10², Hazen 0,0116·d10², Seelheim 0,00357·d50², Mallet/Pacquant (USBR) "
                  "0,0036·d20^2,3 (d in mm). Plastizität: A-Linie Ip = 0,73·(wL − 20)."))
    return out


def draw_report_pages(project, results, per_page=62) -> list[Figure]:
    lines = report_lines(project, results)
    figs = []
    for n, k in enumerate(range(0, len(lines), per_page), 1):
        fig = Figure(figsize=(W / 25.4, H / 25.4))
        fig.text(_fx(10), _fy(8), tr("Berechnungsprotokoll Korngrößenverteilung – {nr}   (Seite {seite})",
                                     nr=project.get("meta", {}).get("pruefungs_nr", ""), seite=n),
                 fontsize=9, weight="bold")
        for j, ln in enumerate(lines[k:k + per_page]):
            fig.text(_fx(10), _fy(14 + j * 3.0), ln, fontsize=7, family="monospace", va="center")
        figs.append(fig)
    return figs
