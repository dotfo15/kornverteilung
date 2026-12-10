"""Plausibilitätsprüfung importierter Werte (z. B. von der KI aus einem Scan gelesen).

Ergänzt die Warnungen der Berechnung (Verlust > 1 %, steigender Durchgang …) um das, was nur beim Import
bekannt ist: auf dem Blatt notierte Summen und Verluste, doppelt gelesene Siebe, Lücken, unplausible Werte.
Jedes Problem ist ein Slug mit Werten; text() macht daraus eine Meldung in der aktuellen Sprache.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field

from .i18n import N_, tr
from .zahlen import fmt, fmt_d, num

GROEBSTES_MIN = 99.0          # % Durchgang am gröbsten Sieb, darunter ein Hinweis
SUMME_TOLERANZ = 0.01        # g: Rundung beim Abschreiben
VERLUST_TOLERANZ = 0.05      # Prozentpunkte


@dataclass
class Problem:
    slug: str
    werte: dict = field(default_factory=dict)

    def text(self) -> str:
        return tr(self.slug, **{k: (fmt_d(v) if k.startswith("d") else fmt(v)) if isinstance(v, float) else v
                                for k, v in self.werte.items()})

    def als_dict(self) -> dict:
        return {**asdict(self), "text": self.text()}


def _zeilen(rows) -> list[tuple[float | None, float | None, bool]]:
    """[(d, wert, leer)] aus [[d, wert], …]; leer: Feld ohne Wert (None/"")."""
    out = []
    for r in rows or []:
        d = num(r[0]) if len(r) > 0 else None
        raw = r[1] if len(r) > 1 else None
        leer = raw is None or str(raw).strip() in ("", "-", "–", "—")
        out.append((d, None if leer else num(raw), leer))
    return out


def pruefe_siebung(siebung: dict, angaben: dict | None = None) -> list[Problem]:
    """siebung wie in der Projektdatei; angaben: auf dem Blatt notierte Werte
    (summe = Σ Rückstände mit Schale, summe_ohne_schale, verlust_g, verlust_prozent)."""
    angaben = angaben or {}
    p: list[Problem] = []
    mode = siebung.get("eingabe") or "masse"
    zeilen = _zeilen(siebung.get("siebe"))
    gesehen = set()
    for d, w, leer in zeilen:
        if d is None or d <= 0:
            p.append(Problem(N_("check.sieve_size_invalid")))
            continue
        if d > 250 or d < 0.001:
            p.append(Problem(N_("check.sieve_size_implausible"), {"d": d}))
        if d in gesehen:
            p.append(Problem(N_("check.sieve_twice"), {"d": d}))
        gesehen.add(d)
        if not leer and w is None:
            p.append(Problem(N_("check.value_unreadable"), {"d": d}))
        if w is not None and w < 0:
            p.append(Problem(N_("check.value_negative"), {"d": d}))
        if w is not None and mode in ("prozent", "durchgang") and w > 100:
            p.append(Problem(N_("check.percent_over_100"), {"d": d, "wert": w}))
    # Lücke: leeres Sieb zwischen gefüllten
    sortiert = sorted(zeilen, key=lambda z: -(z[0] or 0))
    gefuellt = [i for i, (_, w, _) in enumerate(sortiert) if w is not None]
    for d, w, leer in sortiert[gefuellt[0]:gefuellt[-1]] if gefuellt else []:
        if leer and d:
            p.append(Problem(N_("check.gap"), {"d": d}))
    # Durchgang: das gröbste gefüllte Sieb sollte 100 % haben, sonst fehlt oben ein Sieb
    if mode == "durchgang" and gefuellt:
        d, w, _ = sortiert[gefuellt[0]]
        if d and w is not None and w < GROEBSTES_MIN:
            p.append(Problem(N_("check.coarsest_below_100"), {"d": d, "wert": w}))
    if mode != "masse":
        return p
    rueck = sum(w for _, w, _ in zeilen if w is not None and w > 0)
    schale = num(siebung.get("schale")) or 0.0
    m = num(siebung.get("m_gesamt"))
    for key, berechnet in (("summe", rueck + schale), ("summe_ohne_schale", rueck)):
        notiert = num(angaben.get(key))
        if notiert is not None and abs(notiert - berechnet) > SUMME_TOLERANZ:
            p.append(Problem(N_("check.written_sum_differs") if key == "summe" else
                             N_("check.written_sum_without_pan_differs"),
                             {"notiert": notiert, "berechnet": berechnet, "differenz": berechnet - notiert}))
    if m:
        verlust = m - (rueck + schale)
        notiert = num(angaben.get("verlust_g"))
        if notiert is not None and abs(notiert - verlust) > SUMME_TOLERANZ:
            p.append(Problem(N_("check.written_loss_differs"), {"notiert": notiert, "berechnet": verlust}))
        notiert = num(angaben.get("verlust_prozent"))
        if notiert is not None and abs(notiert - verlust / m * 100) > VERLUST_TOLERANZ:
            p.append(Problem(N_("check.written_loss_pct_differs"), {"notiert": notiert,
                                                                    "berechnet": verlust / m * 100}))
    elif not siebung.get("nass"):
        p.append(Problem(N_("check.total_mass_missing")))
    return p


def pruefe_ablesungen(sed: dict) -> list[Problem]:
    """Aräometer-Ablesungen [[t min, R, T °C], …]: Zeiten steigend, Ablesung fallend, Temperatur plausibel."""
    p: list[Problem] = []
    rows = []
    for r in sed.get("ablesungen") or []:
        t, rd, temp = (num(r[i]) if len(r) > i else None for i in range(3))
        if t is None or rd is None:
            continue
        rows.append((t, rd, temp))
        if temp is not None and not 5 <= temp <= 40:
            p.append(Problem(N_("check.temperature_implausible"), {"t": t, "temp": temp}))
    for (t1, r1, _), (t2, r2, _) in zip(rows, rows[1:]):
        if t2 <= t1:
            p.append(Problem(N_("check.times_not_increasing"), {"t": t2}))
        elif r2 > r1 + 1e-9:
            p.append(Problem(N_("check.reading_increases"), {"t": t2}))
    return p


def pruefe_band(punkte) -> list[Problem]:
    """Körnungsband [[d, min %, max %], …]: min ≤ max, 0–100 %."""
    p: list[Problem] = []
    for r in punkte or []:
        d = num(r[0]) if r else None
        lo = num(r[1]) if len(r) > 1 else None
        hi = num(r[2]) if len(r) > 2 else None
        if d is None:
            continue
        for w in (lo, hi):
            if w is not None and not 0 <= w <= 100:
                p.append(Problem(N_("check.percent_out_of_range"), {"d": d, "wert": w}))
        if lo is not None and hi is not None and lo > hi:
            p.append(Problem(N_("check.envelope_min_above_max"), {"d": d}))
    return p


def pruefe_kurve(kurve: dict, angaben: dict | None = None) -> list[Problem]:
    p = pruefe_siebung(kurve.get("siebung") or {}, angaben)
    sed = kurve.get("sedimentation") or {}
    if sed.get("aktiv"):
        p += pruefe_ablesungen(sed)
    return p
