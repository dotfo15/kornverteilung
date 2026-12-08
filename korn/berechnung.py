"""Alle Kurven eines Projekts berechnen (Siebung + Sedimentation -> Kennwerte)."""
from __future__ import annotations

import numpy as np

from .baender import band_check
from .darstellung import axis_config
from .ergebnis import CurveResult, d_at, p_at
from .i18n import tr
from .klassifikation import (KF_VERFAHREN, bodengruppe, frostklasse, kf_value, kf_verfahren, kornkennziffer,
                             plastizitaet)
from .kurvenform import smooth_curve
from .mischung import anteile, calc_mix, mix_label
from .sedimentation import calc_sed
from .siebung import calc_sieve
from .zahlen import fmt_sci, num, parse_prozente


def ist_mischung(k: dict) -> bool:
    return k.get("art") == "mischung"


def calc_curve(k: dict, ar: dict, kf_method: str, meta: dict | None = None,
               quellen: dict | None = None) -> CurveResult | None:
    """Eine Kurve auswerten. Für Mischkurven: quellen = Kurven-ID -> (Kurvennummer, CurveResult | None)."""
    res = CurveResult(name=k.get("name") or "")
    if ist_mischung(k):
        mix = calc_mix(k, quellen or {}, res)
        if mix is None:
            return res
        d, p = mix
        fl = np.full(len(d), True)
        aw = [mix_label(anteile(k), quellen or {})]
    else:
        s = k.get("siebung", {})
        sed_cfg = k.get("sedimentation", {})
        sieve = calc_sieve(s, res)
        sed = calc_sed(sed_cfg, ar, sieve, res)
        if sieve is None and sed is None:
            return res if res.warnings else None
        parts_d, parts_p, flags = [], [], []
        for arr, flag in ((sieve, True), (sed, False)):
            if arr is not None:
                parts_d.append(arr[0]); parts_p.append(arr[1]); flags.append(np.full(len(arr[0]), flag))
        d = np.concatenate(parts_d); p = np.concatenate(parts_p); fl = np.concatenate(flags)
        aw = []
        if sieve is not None:
            aw.append(tr("calc.wet_sieving") if s.get("nass") else tr("common.dry_sieving"))
        if sed is not None:
            aw.append(tr("calc.sedimentation"))
    o = np.argsort(d, kind="stable")
    res.d, res.p, res.is_sieve = d[o], p[o], fl[o]
    res.kurvenform = k.get("kurvenform") or "linear"
    res.curve_d, res.curve_p = smooth_curve(res.d, res.p, res.kurvenform, num(k.get("polygrad")) or 3, res)
    res.arbeitsweise = k.get("arbeitsweise") or " + ".join(aw)

    c = res.char
    for q in (10, 20, 30, 50, 60):
        c[f"d{q}"] = d_at(res.curve_d, res.curve_p, q)
    c["extra"] = {q: d_at(res.curve_d, res.curve_p, q) for q in parse_prozente(k.get("weitere_d"))}
    c["Cu"] = c["d60"] / c["d10"] if c["d10"] and c["d60"] else None
    c["Cc"] = c["d30"] ** 2 / (c["d10"] * c["d60"]) if c["d10"] and c["d30"] and c["d60"] else None
    P = {x: p_at(res.curve_d, res.curve_p, x) for x in (0.002, 0.063, 2.0, 63.0, 200.0)}
    c["P"] = P
    ton = P[0.002]
    fines = P[0.063]
    if ton is None and fines is not None and fines < 5:
        ton = 0.0  # Feinkorn < 5 %: Aufteilung T/U ohne Belang
    schluff = None if ton is None or fines is None else max(fines - ton, 0.0)
    sand = None if fines is None or P[2.0] is None else P[2.0] - fines
    kies = None if P[2.0] is None or P[63.0] is None else P[63.0] - P[2.0]
    steine = None if P[63.0] is None else 100 - P[63.0]     # alles > 63 mm (für die Kornkennziffer)
    c.update(Ton=ton, Schluff=schluff, Sand=sand, Kies=kies, Steine=steine, Feinkorn=fines, Bloecke=None)
    if axis_config(meta or {})[0] > 200 and P[63.0] is not None and P[200.0] is not None:
        c.update(Steine=P[200.0] - P[63.0], Bloecke=100 - P[200.0])
    res.kkz = kornkennziffer([ton, schluff, sand, kies, steine])
    res.plast = plastizitaet(num(k.get("w_l")), num(k.get("w_p")))
    if res.plast and res.plast[2] < 0:
        res.warnings.append(tr("calc.plastic_limit_greater_than_liquid_limit"))
        res.plast = None
    res.bodengruppe = k.get("bodengruppe") or bodengruppe(fines, kies, c["Cu"], c["Cc"], k.get("feinkorn_typ", ""),
                                                         res.plast)
    res.frost = frostklasse(res.bodengruppe, fines, c["Cu"])
    res.kf_alle = {m: kf_value(c, m) for m in KF_VERFAHREN}
    res.kf, res.kf_valid = kf_value(c, kf_method)
    if res.kf is not None:
        res.kf_text = f"{fmt_sci(res.kf)} m/s" if res.kf_valid else f"({fmt_sci(res.kf)}) m/s"
        if not res.kf_valid:
            res.warnings.append(tr("calc.kf_by_verfahren_outside_its_range", verfahren=kf_method))
    return res


def _messungen(project: dict):
    ar = project.get("araeometer", {})
    meta = project.get("meta", {})
    method = kf_verfahren(meta.get("kf_verfahren"))
    kurven = project.get("kurven", [])
    # gemessene Kurven zuerst, auch ausgeblendete: sie können Ausgangskurven einer Mischung sein
    alle = [None if ist_mischung(k) else calc_curve(k, ar, method, meta) for k in kurven]
    quellen = {str(k["id"]): (i + 1, alle[i]) for i, k in enumerate(kurven) if k.get("id") and not ist_mischung(k)}
    return ar, meta, method, kurven, alle, quellen


def calc_quellen(project: dict) -> dict:
    """Mögliche Ausgangskurven einer Mischung: Kurven-ID -> (Kurvennummer, CurveResult | None)."""
    return _messungen(project)[-1]


def calc_all(project: dict) -> list[CurveResult | None]:
    ar, meta, method, kurven, alle, quellen = _messungen(project)
    for i, k in enumerate(kurven):
        if ist_mischung(k) and k.get("aktiv", True):
            alle[i] = calc_curve(k, ar, method, meta, quellen)
    res = [r if k.get("aktiv", True) else None for k, r in zip(kurven, alle)]
    for j, b in enumerate(project.get("baender", []) or []):
        if not (b.get("aktiv", True) and b.get("pruefen", True)):
            continue
        name = b.get("name") or tr("common.envelope_n", n=j + 1)
        for r in res:
            if r is None:
                continue
            chk = band_check(r, b)
            if chk is None:
                continue
            r.baender.append((name, chk[0], chk[1]))
            if chk[0] is False:
                r.warnings.append(tr("calc.outside_name", name=name))
    return res
