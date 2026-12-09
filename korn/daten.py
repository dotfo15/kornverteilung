"""Maschinenlesbare Daten zu einem Export: Messpunkte als CSV, Ergebnisse als JSON, das Projekt selbst.

Sie werden in PDF (als Dateianhänge, bei PDF/A-3 mit AFRelationship) und PNG (als Textfelder) eingebettet,
damit andere Programme die Werte lesen und Kornverteilung das Projekt aus dem Export wieder öffnen kann.
Schlüssel in CSV und JSON sind englisch (Austauschformat); Zahlen mit Dezimalpunkt, Korngrößen in mm,
Anteile in %. Aufbau des JSON: DATEN_FORMAT, Version DATEN_VERSION (bei Änderungen erhöhen).
"""
from __future__ import annotations

import csv
import io
import json
import math

from .ergebnis import CurveResult
from .mischung import anteile
from .zahlen import num
from .projekt import blatt_sprache, project_bytes
from .quellen import fuer_export

DATEN_FORMAT = "kornverteilung-results"
DATEN_VERSION = 1
NORM = "DIN EN ISO 17892-4"
PROJEKT_NAME = "projekt.korn"
DATEN_NAME = "kornverteilung-ergebnisse.json"
PUNKTE_NAME = "kornverteilung-messpunkte.csv"


def _f(x):
    """Zahl für JSON (None statt NaN/inf, numpy -> float)."""
    if x is None:
        return None
    x = float(x)
    return x if math.isfinite(x) else None


def _kurve(nr: int, k: dict, r: CurveResult) -> dict:
    c = r.char or {}
    sieb = list(r.is_sieve) if len(r.is_sieve) == len(r.d) else [True] * len(r.d)
    fraktionen = {key: _f(c.get(src)) for key, src in (("clay", "Ton"), ("silt", "Schluff"), ("sand", "Sand"),
                                                    ("gravel", "Kies"), ("cobbles", "Steine"),
                                                    ("boulders", "Bloecke"), ("fines", "Feinkorn"))}
    return {
        "no": nr,
        "id": k.get("id"),
        "name": r.name,
        "type": "mixture" if k.get("art") == "mischung" else "measurement",
        "method": r.arbeitsweise,
        "curve_shape": r.kurvenform,
        "points": [{"d_mm": _f(d), "passing_percent": _f(p), "source": "sieve" if s else "sedimentation"}
                   for d, p, s in zip(r.d, r.p, sieb)],
        "characteristic_mm": {f"d{q}": _f(c.get(f"d{q}")) for q in (10, 20, 30, 50, 60)}
        | {f"d{q:g}": _f(v) for q, v in (c.get("extra") or {}).items()},
        "Cu": _f(c.get("Cu")),
        "Cc": _f(c.get("Cc")),
        "fractions_percent": fraktionen,
        "soil_group_din18196": r.bodengruppe,
        "frost_class": r.frost,
        "kf_m_per_s": {m: {"value": _f(v), "valid": bool(ok)} for m, (v, ok) in (r.kf_alle or {}).items()},
        "kf_sheet": _f(r.kf),
        "grading_index": r.kkz,
        "plasticity": None if not r.plast else {"w_L": _f(num(k.get("w_l"))), "w_P": _f(num(k.get("w_p"))),
                                                "I_P": _f(r.plast[2]), "fines_type": r.plast[0],
                                                "plasticity": r.plast[1]},
        "mixture": None if k.get("art") != "mischung" else
        [{"component_id": cid, "share": w} for cid, w in anteile(k)],
        "envelope_checks": [{"envelope": n, "inside": ok, "text": t} for n, ok, t in r.baender],
        "warnings": list(r.warnings),
    }


def ergebnis_daten(project: dict, results: list, info: dict) -> dict:
    """Ergebnisse aller angezeigten Kurven. info: Dokumentangaben aus export.dokument_info."""
    meta = project.get("meta", {})
    kurven = [_kurve(i + 1, k, r) for i, (k, r) in enumerate(zip(project.get("kurven", []), results))
              if r is not None]
    return {
        "format": DATEN_FORMAT,
        "format_version": DATEN_VERSION,
        "program": info["Creator"],
        "created": info["Date"].isoformat(),
        "standard": NORM,
        "language": blatt_sprache(project),
        "test_no": meta.get("pruefungs_nr", ""),
        "project": meta.get("bauvorhaben", ""),
        "sampling_point": meta.get("entnahmestelle", ""),
        "sampling_depth": meta.get("entnahmetiefe", ""),
        "units": {"d": "mm", "passing": "% by mass", "kf": "m/s"},
        "curves": kurven,
        "envelopes": [{"name": b.get("name", ""), "points": [list(p) for p in b.get("punkte", [])]}
                      for b in project.get("baender", []) or [] if b.get("aktiv", True)],
    }


def ergebnis_json(daten: dict) -> bytes:
    return json.dumps(daten, ensure_ascii=False, indent=2).encode("utf-8")


def messpunkte_csv(daten: dict) -> bytes:
    """Eine Zeile je Messpunkt; Semikolon, Dezimalpunkt, UTF-8 mit BOM (öffnet in Excel richtig)."""
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=";", lineterminator="\r\n")
    w.writerow(["curve_no", "curve_name", "d_mm", "passing_percent", "source"])
    for k in daten["curves"]:
        for p in k["points"]:
            w.writerow([k["no"], k["name"], f"{p['d_mm']:.6g}", f"{p['passing_percent']:.3f}", p["source"]])
    return ("﻿" + buf.getvalue()).encode("utf-8")


def anhaenge(project: dict, results: list, info: dict, projekt_name: str = PROJEKT_NAME,
             quellen_getrennt: bool = True) -> list[dict]:
    """Dateien zum Einbetten: Name, Inhalt, MIME-Typ, Beschreibung, Beziehung zum Dokument (PDF/A-3).
    quellen_getrennt: Quelldokumente (Scans) als eigene Anhänge, das Projekt verweist nur darauf (PDF);
    sonst stecken sie im Projekt (PNG kennt nur Textfelder)."""
    daten = ergebnis_daten(project, results, info)
    quell_anh = []
    if quellen_getrennt:
        project, quell_anh = fuer_export(project)
    return quell_anh + [
        {"name": projekt_name, "data": project_bytes(project), "mime": "application/json",
         "desc": "Kornverteilung project (open with Kornverteilung)", "rel": "Source"},
        {"name": DATEN_NAME, "data": ergebnis_json(daten), "mime": "application/json",
         "desc": "Results per curve: points, characteristic grain sizes, soil group, kf", "rel": "Data"},
        {"name": PUNKTE_NAME, "data": messpunkte_csv(daten), "mime": "text/csv",
         "desc": "Measured points: grain size d [mm] and passing [%]", "rel": "Data"},
    ]
