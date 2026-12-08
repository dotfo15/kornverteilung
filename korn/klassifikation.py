"""Bodengruppe (DIN 18196), Frostempfindlichkeit (ZTV E-StB 17), kf-Wert, Kornkennziffer."""
from __future__ import annotations

import math

from .i18n import tr


def plastizitaet(wl: float | None, wp: float | None):
    """Einordnung im Plastizitätsdiagramm nach DIN 18196.
    Rückgabe (Feinkornart 'U' | 'T' | 'UT', Plastizität 'L' | 'M' | 'A', Ip, A-Linie) oder None."""
    if wl is None or wp is None:
        return None
    ip = wl - wp
    a_line = 0.73 * (wl - 20)
    if ip < 4 or ip < a_line:
        typ = "U"
    elif ip >= 7:
        typ = "T"
    else:
        typ = "UT"          # Zwischenbereich 4 ≤ Ip < 7 oberhalb der A-Linie
    grad = "L" if wl < 35 else "M" if wl <= 50 else "A"
    return typ, grad, ip, a_line


def bodengruppe(f, kies, cu, cc, fines_type: str, plast=None) -> str:
    """Bodengruppe nach DIN 18196 (ohne organische Böden)."""
    if f is None:
        return "–"
    if plast:                       # Laborwerte gehen vor der Auswahl U/T
        fines_type = {"U": "U", "T": "T"}.get(plast[0], "")
    main = "G" if (kies is not None and kies > 40) else "S"
    if f <= 5:
        if cu is None:
            return main + "?"
        if cu < 6:
            return main + "E"
        return main + ("W" if cc is not None and 1 <= cc <= 3 else "I")
    if f <= 40:
        star = "*" if f > 15 else ""
        if fines_type in ("U", "T"):
            return f"{main}{fines_type}{star}"
        return f"{main}U{star} / {main}T{star}"
    if not plast:
        return tr("class.gruppe_w_l_needed", gruppe=fines_type or "U/T")
    typ, grad = plast[0], plast[1]
    if typ == "UT":
        return "UL / TL"
    return typ + grad


# Frostempfindlichkeitsklassen nach ZTV E-StB 17, Tabelle 1 (ohne organische Böden)
FROST_F1 = {"GE", "GW", "GI", "SE", "SW", "SI"}
FROST_F2 = {"TA", "ST", "GT", "SU", "GU"}
FROST_F3 = {"TL", "TM", "UL", "UM", "UA", "ST*", "GT*", "SU*", "GU*"}


def _frost_one(group: str, f, cu):
    if group in ("SU", "GU") and f is not None and cu is not None:
        # Fußnote: F1, wenn Feinkornanteil ≤ 15 % bei Cu ≤ 6 bzw. ≤ 5 % bei Cu ≥ 15 (dazwischen linear)
        limit = 15.0 if cu <= 6 else 5.0 if cu >= 15 else 15.0 - (cu - 6) / 9 * 10
        if f <= limit:
            return "F1"
    if group in FROST_F1:
        return "F1"
    if group in FROST_F2:
        return "F2"
    if group in FROST_F3:
        return "F3"
    return None


def frostklasse(group: str, f, cu) -> str:
    """Frostempfindlichkeitsklasse F1–F3; bei mehrdeutiger Bodengruppe (z. B. 'SU / ST') alle Möglichkeiten."""
    classes = []
    for g in (x.strip() for x in group.split("/")):
        c = _frost_one(g, f, cu)
        if c is None:
            return "–"
        if c not in classes:
            classes.append(c)
    return " / ".join(sorted(classes))


KF_VERFAHREN = ["Beyer", "Hazen", "Seelheim", "Mallet/Pacquant"]
# ältere Projekte: „USBR“ ist dieselbe Formel (siehe kf_value)
KF_ALIAS = {"usbr": "Mallet/Pacquant"}


def kf_verfahren(name) -> str:
    """Name des kf-Verfahrens aus dem Projekt vereinheitlichen; unbekannt oder leer -> Beyer."""
    s = str(name or "").strip()
    if s.lower() in KF_ALIAS:
        return KF_ALIAS[s.lower()]
    return next((v for v in KF_VERFAHREN if v.lower() == s.lower()), "Beyer")


def kf_value(c: dict, method: str):
    """kf [m/s] und ob die Kennwerte im Gültigkeitsbereich des Verfahrens liegen (d in mm)."""
    d10, d20, d50, cu = c.get("d10"), c.get("d20"), c.get("d50"), c.get("Cu")
    m = kf_verfahren(method).lower()
    if m.startswith("h"):            # Hazen: kf = 0,0116 · d10²
        if d10 is None:
            return None, False
        return 0.0116 * d10 ** 2, cu is not None and cu < 5 and 0.1 <= d10 <= 3
    if m.startswith("se"):           # Seelheim: kf = 0,00357 · d50²
        if d50 is None:
            return None, False
        return 0.00357 * d50 ** 2, cu is not None and cu < 5   # nur gleichförmige Sande
    if m.startswith("m"):
        # Mallet/Pacquant (1954), auch „USBR“: kf = 0,0036 · d20^2,3 für gemischtkörnige Böden.
        # Gültig für d10 < 0,02 mm und d20 > 0,002 mm (kf etwa 1e-8 … 1e-6 m/s);
        # nach LfULG Sachsen, Programmdokumentation UK32, Abschnitt 4.6 / Tabelle 6.
        if d20 is None:
            return None, False
        return 0.0036 * d20 ** 2.3, d10 is not None and d10 < 0.02 and d20 > 0.002
    if d10 is None or cu is None:    # Beyer: kf = C(Cu) · d10²
        return None, False
    C = 0.011 if cu < 2 else 0.010 if cu < 3 else 0.009 if cu < 5 else 0.008 if cu < 10 else 0.007 if cu < 20 else 0.006
    return C * d10 ** 2, 0.06 <= d10 <= 0.6 and 1 <= cu <= 20


def kornkennziffer(parts) -> str:
    if any(v is None for v in parts):
        return "–"
    vals = [max(v, 0.0) / 10 for v in parts]
    s = sum(vals) or 1
    vals = [v * 10 / s for v in vals]
    fl = [math.floor(v) for v in vals]
    for i in sorted(range(5), key=lambda i: -(vals[i] - fl[i]))[: 10 - sum(fl)]:
        fl[i] += 1
    return "".join(str(min(v, 9)) for v in fl)
