"""Befehle des Steuerkanals (gui/steuerung.py), aufgerufen vom MCP-Server korn_mcp.

Jeder Befehl läuft auf dem Tk-Thread am lebenden Fenster. Ändernde Befehle arbeiten am Projekt als dict
(collect -> ändern -> apply) und werden ein Rückgängig-Schritt; die Statuszeile nennt sie („KI: …“).
Speichern bleibt beim Benutzer, außer die KI ruft save_project ausdrücklich auf.

Zahlen dürfen als Zahl oder Text kommen; gespeichert werden sie wie getippte Werte (Dezimalzeichen der
Oberfläche). In Patches löscht null einen Schlüssel (JSON Merge Patch, RFC 7386).
"""
from __future__ import annotations

import copy
import os
from pathlib import Path

import korn
from korn import pruefung, quellen
from korn.daten import ergebnis_daten
from korn.export import dokument_info
from laborkern.sperre import Gesperrt

from laborkern.gui import einstellungen, sprache
from .kurve import zahl
from laborkern.gui.sprache import T

BIBLIOTHEKEN = ("siebsaetze", "araeometer", "baender")
EINGABEARTEN = {"masses": "masse", "cumulative_masses": "summe", "percent_retained": "prozent",
                "passing": "durchgang", **{v: v for v in ("masse", "summe", "prozent", "durchgang")}}


class Befehlsfehler(Exception):
    pass


# ------------------------------------------------------------ Hilfen
def _wert(x):
    """Zahl -> Eingabetext wie getippt; Text bleibt; None -> leer."""
    if x is None:
        return ""
    if isinstance(x, bool):
        return x
    if isinstance(x, (int, float)):
        return zahl(f"{x:g}" if isinstance(x, float) else str(x))
    return str(x)


def _normalisieren(obj):
    """Zahlen in Blättern (nicht bool) zu Eingabetexten."""
    if isinstance(obj, dict):
        return {k: _normalisieren(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_normalisieren(v) for v in obj]
    if isinstance(obj, (int, float)) and not isinstance(obj, bool):
        return _wert(obj)
    return obj


def _zeilen(rows, spalten: int) -> list[list]:
    out = []
    for r in rows or []:
        r = list(r if isinstance(r, (list, tuple)) else [r])
        out.append([_wert(r[i]) if i < len(r) else "" for i in range(spalten)])
    return out


def _merge(ziel: dict, patch: dict) -> dict:
    for k, v in patch.items():
        if v is None:
            ziel.pop(k, None)
        elif isinstance(v, dict) and isinstance(ziel.get(k), dict):
            _merge(ziel[k], v)
        else:
            ziel[k] = _normalisieren(v)
    return ziel


def _norm(s) -> str:
    return " ".join(str(s or "").split()).casefold()


def _kurve(project: dict, ref) -> dict:
    """Kurve über id, Name oder Nummer (1, 2, …)."""
    ks = project.get("kurven") or []
    for k in ks:
        if str(k.get("id")) == str(ref):
            return k
    treffer = [k for k in ks if _norm(k.get("name")) == _norm(ref)]
    if len(treffer) == 1:
        return treffer[0]
    if isinstance(ref, int) or str(ref).isdigit():
        i = int(ref) - 1
        if 0 <= i < len(ks):
            return ks[i]
    namen = ", ".join(f"{i + 1}: {k.get('name') or '?'} (id {k.get('id')})" for i, k in enumerate(ks))
    raise Befehlsfehler(T("cmd.curve_not_found_ref", ref=ref, namen=namen or T("cmd.no_curves")))


def _kurz(k: dict) -> dict:
    s = k.get("siebung") or {}
    imp = k.get("import") or {}
    return {"id": k.get("id"), "name": k.get("name"), "type": "mixture" if k.get("art") == "mischung" else "measured",
            "shown": k.get("aktiv", True), "input_mode": s.get("eingabe"),
            "sieves_filled": sum(1 for r in s.get("siebe") or [] if len(r) > 1 and str(r[1]).strip()),
            "hydrometer": bool((k.get("sedimentation") or {}).get("aktiv")),
            "ai_import": bool(imp), "confirmed": bool(imp.get("geprueft")) if imp else None}


def _ergebnis_texte(project: dict) -> dict:
    """Warnungen der Berechnung je Kurven-id (Sprache des Formblatts)."""
    with korn.use(korn.blatt_sprache(project)):
        results = korn.calc_all(project)
    return {k.get("id"): list(r.warnings) if r else [] for k, r in zip(project.get("kurven") or [], results)}


def _aendern(app, meldung: str, fn, auswahl=None):
    """Projekt ändern als ein Rückgängig-Schritt; auswahl(app, project) wählt danach den Reiter."""
    app._merken()                                  # offene Eingaben des Benutzers als eigener Schritt
    project = app.collect()
    ergebnis = fn(project)
    app.apply(project)
    app.update_mix_sources()
    app._merken()
    app.ki_meldung(meldung)
    if auswahl:
        try:
            auswahl(app, project)
        except Exception:  # noqa: BLE001 – Reiterwahl ist nur Komfort
            pass
    return ergebnis


def _kurvenreiter(cid):
    def waehlen(app, project):
        for c in app.curves:
            if c.cid == cid:
                app.nb.select(c)
    return waehlen


def _quelle_anlegen(project: dict, pfad, beschreibung, modell, client, vorlage: dict | None = None) -> dict | None:
    """Quelle ins Projekt: dieselbe Datei (SHA-256) wird wiederverwendet statt erneut eingebettet. Quellen, auf
    die danach nichts mehr verweist, entfernt App.collect (quellen.aufraeumen)."""
    if not pfad and not beschreibung:
        return None
    return quellen.anlegen(project.setdefault("quellen", []), Path(pfad) if pfad else None, beschreibung or "",
                           modell or "", client or "", vorlage)


def _quelle_kurz(q: dict | None) -> dict | None:
    if not q:
        return None
    return {"id": q["id"], "name": q.get("name") or None, "embedded": bool(q.get("sha256")),
            "description": q.get("beschreibung") or None}


def _pruefung_text(probleme) -> list[str]:
    return [p.text() for p in probleme]


# ------------------------------------------------------------ Fenster und Dateien
def info(app) -> dict:
    p = app.collect(daten=False)
    return {"pid": os.getpid(), "path": str(app.path) if app.path else None, "title": app.title(),
            "unsaved_changes": app.geaendert(), "read_only": app.nur_lesen,
            "locked_by_this_window": app.sperre is not None, "ui_language": sprache.UI,
            "sheet_language": korn.blatt_sprache(p), "version": korn.__version__,
            "curves": [_kurz(k) for k in p.get("kurven") or []],
            "envelopes": [b.get("name") for b in p.get("baender") or []],
            "sources": [{"id": q["id"], "name": q.get("name"), "embedded": bool(q.get("sha256"))}
                        for q in p.get("quellen") or []]}


def open_project(app, path: str) -> dict:
    if not Path(path).exists():
        raise Befehlsfehler(T("cmd.file_not_found_path", path=path))
    if not app.aenderungen_sichern():
        return {"cancelled": True, "reason": T("cmd.user_kept_unsaved_changes")}
    if not app.load(Path(path)):
        return {"cancelled": True, "reason": T("cmd.not_opened")}
    app.ki_meldung(T("ui.ai.opened_datei", datei=Path(path).name))
    return info(app)


def new_project(app) -> dict:
    if not app.aenderungen_sichern():
        return {"cancelled": True}
    app.new()
    app.ki_meldung(T("ui.ai.new_project"))
    return info(app)


def save_project(app, path: str | None = None) -> dict:
    if path:
        p = Path(path)
        if p.suffix.lower() != korn.PROJEKT_EXT:
            p = p.with_suffix(korn.PROJEKT_EXT)
        try:
            s, _ = app._sperren(p, fragen=False)
        except Gesperrt as e:
            raise Befehlsfehler(T("cmd.datei_locked_by", datei=p.name, benutzer=e.inhaber.benutzer,
                                  rechner=e.inhaber.rechner)) from None
        app._sperre_setzen(s)
        app.path = p
    elif not app.path or app.nur_lesen:
        raise Befehlsfehler(T("cmd.no_writable_file"))
    if not app.save():
        raise Befehlsfehler(T("cmd.not_saved"))
    app.ki_meldung(T("ui.ai.saved_datei", datei=app.path.name))
    return info(app)


def export(app, path: str, format: str = "pdf", pdfa: str | None = None) -> dict:
    p = Path(path)
    project = app.collect()
    fmt = (format or p.suffix.lstrip(".") or "pdf").lower()
    if fmt == "pdf":
        korn.export_pdf(p.with_suffix(".pdf"), project, pdfa=pdfa)
        p = p.with_suffix(".pdf")
    elif fmt == "png":
        korn.export_png(p.with_suffix(".png"), project)
        p = p.with_suffix(".png")
    else:
        raise Befehlsfehler(T("cmd.format_pdf_or_png"))
    app.ki_meldung(T("ui.ai.exported_datei", datei=p.name))
    return {"path": str(p), "bytes": p.stat().st_size}


# ------------------------------------------------------------ Lesen
def get_project(app) -> dict:
    """Projekt wie in der .korn-Datei, Quelldokumente ohne Dateiinhalt."""
    return app.collect(daten=False)


def get_results(app) -> dict:
    project = app.collect(daten=False)
    with korn.use(korn.blatt_sprache(project)):
        results = korn.calc_all(project)
        daten = ergebnis_daten(project, results, dokument_info(project, results))
    warn = {k.get("id"): (list(r.warnings) if r else []) for k, r in zip(project.get("kurven") or [], results)}
    probleme = {}
    for k in project.get("kurven") or []:
        imp = k.get("import") or {}
        if imp:
            probleme[k.get("id")] = {"problems": [pruefung.Problem(p["slug"], p.get("werte") or {}).text()
                                                  for p in imp.get("probleme") or []],
                                     "confirmed": bool(imp.get("geprueft")),
                                     "provenance": quellen.notiz(next((q for q in project.get("quellen") or []
                                                                       if q["id"] == imp.get("quelle")), None), imp)}
    return {"results": daten, "warnings_by_curve_id": warn, "ai_imports_by_curve_id": probleme}


# ------------------------------------------------------------ Bearbeiten
def set_header(app, fields: dict) -> dict:
    erlaubt = set(app.collect(daten=False)["meta"])
    falsch = sorted(set(fields) - erlaubt)
    if falsch:
        raise Befehlsfehler(T("cmd.unknown_header_fields", falsch=", ".join(falsch),
                                erlaubt=", ".join(sorted(erlaubt))))
    _aendern(app, T("ui.ai.header_changed"), lambda p: _merge(p["meta"], fields),
             lambda a, p: a.nb.select(a.kopf))
    return {"header": app.collect(daten=False)["meta"]}


def update_curve(app, curve, patch: dict) -> dict:
    if "id" in patch or "import" in patch:
        raise Befehlsfehler(T("cmd.id_import_fixed"))
    cid = {}

    def fn(p):
        k = _kurve(p, curve)
        _merge(k, patch)
        cid["id"] = k["id"]
    _aendern(app, T("ui.ai.curve_changed_name", name=str(curve)), fn, lambda a, p: _kurvenreiter(cid["id"])(a, p))
    return _kurz(_kurve(app.collect(daten=False), cid["id"]))


def add_curve(app, data: dict) -> dict:
    data = _normalisieren(dict(data or {}))
    data.pop("import", None)
    data.pop("id", None)
    data.setdefault("aktiv", True)
    data.setdefault("name", T("ui.sample_n", n=len(app.curves) + 1))
    _aendern(app, T("ui.ai.curve_added_name", name=data["name"]),
             lambda p: p["kurven"].append(data), lambda a, p: a.nb.select(a.curves[-1]))
    return _kurz(app.collect(daten=False)["kurven"][-1])


def delete_curve(app, curve) -> dict:
    if len(app.curves) <= 1:
        raise Befehlsfehler(T("cmd.last_curve_cannot_be_deleted"))
    name = {}

    def fn(p):
        k = _kurve(p, curve)
        name["n"] = k.get("name")
        p["kurven"].remove(k)
    _aendern(app, T("ui.ai.curve_deleted_name", name=str(curve)), fn)
    return {"deleted": name["n"], "undo": T("cmd.undo_in_window")}


def set_envelope(app, name: str, points: list | None = None, fields: dict | None = None,
                 delete: bool = False) -> dict:
    """Körnungsband anlegen, ändern oder löschen (über den Namen)."""
    def fn(p):
        bs = p.setdefault("baender", [])
        b = next((x for x in bs if _norm(x.get("name")) == _norm(name)), None)
        if delete:
            if b is None:
                raise Befehlsfehler(T("cmd.no_envelope_name", name=name))
            bs.remove(b)
            return
        if b is None:
            b = {"name": name, "aktiv": True, "pruefen": True, "fuellung": True, "farbe": "", "punkte": []}
            bs.append(b)
        if fields:
            _merge(b, fields)
        if points is not None:
            b["punkte"] = _zeilen(points, 3)
    _aendern(app, T("ui.ai.envelope_changed_name", name=name), fn, lambda a, p: a.nb.select(a.baender))
    return {"envelopes": [b.get("name") for b in app.collect(daten=False).get("baender") or []],
            "problems": _pruefung_text(pruefung.pruefe_band(_zeilen(points, 3))) if points else []}


def patch_project(app, patch: dict) -> dict:
    erlaubt = {"meta", "araeometer", "logo"}
    falsch = sorted(set(patch) - erlaubt)
    if falsch:
        raise Befehlsfehler(T("cmd.keys_not_changeable_here", falsch=", ".join(falsch),
                                erlaubt=", ".join(sorted(erlaubt))))
    _aendern(app, T("ui.ai.project_changed"), lambda p: _merge(p, patch))
    return {"ok": True}


def fit_mixture(app, curve, envelope: str, components: list | None = None) -> dict:
    """Anteile einer Mischkurve an ein Körnungsband anpassen (wie „Anteile an Körnungsband anpassen…“)."""
    project = app.collect(daten=False)
    k = _kurve(project, curve)
    if k.get("art") != "mischung":
        raise Befehlsfehler(T("cmd.not_a_mixture_name", name=k.get("name")))
    band = next((b for b in project.get("baender") or [] if _norm(b.get("name")) == _norm(envelope)), None)
    if band is None or korn.band_points(band) is None:
        raise Befehlsfehler(T("cmd.no_usable_envelope_name", name=envelope))
    calc = korn.calc_quellen(project)
    ids = [(_kurve(project, c)["id"]) for c in components] if components else \
        [cid for cid, w in ((k.get("mischung") or {}).get("anteile") or {}).items() if (korn.num(w) or 0) > 0] or \
        [x["id"] for x in project["kurven"] if x is not k and x.get("art") != "mischung"][:korn.MAX_QUELLEN]
    res = [calc.get(cid, (None, None))[1] for cid in ids]
    if any(r is None for r in res):
        raise Befehlsfehler(T("cmd.source_curve_without_distribution"))
    fit = korn.fit_anteile(res, band, ergaenzen=(k.get("mischung") or {}).get("ergaenzen", True))
    shares = dict(zip(ids, fit.anteile))

    def fn(p):
        kk = _kurve(p, k["id"])
        kk.setdefault("mischung", {})["anteile"] = {cid: str(a) for cid, a in shares.items() if a > 0}
    _aendern(app, T("ui.ai.mixture_fitted_name", name=k.get("name") or ""), fn, _kurvenreiter(k["id"]))
    return {"shares_percent": {next(x.get("name") for x in project["kurven"] if x["id"] == c): a
                               for c, a in shares.items()}, "inside_envelope": fit.ok, "text": fit.text}


# ------------------------------------------------------------ Einstellungen
def library_list(app, kind: str) -> dict:
    if kind not in BIBLIOTHEKEN:
        raise Befehlsfehler(T("cmd.kind_one_of", erlaubt=", ".join(BIBLIOTHEKEN)))
    return einstellungen.library(kind)


def library_save(app, kind: str, name: str, value=None, delete: bool = False) -> dict:
    if kind not in BIBLIOTHEKEN:
        raise Befehlsfehler(T("cmd.kind_one_of", erlaubt=", ".join(BIBLIOTHEKEN)))
    einstellungen.library_store(kind, name, None if delete else _normalisieren(value))
    app.ki_meldung(T("ui.ai.library_changed_name", name=name))
    return einstellungen.library(kind)


def set_default_logo(app, from_current_project: bool = True, remove: bool = False) -> dict:
    st = einstellungen.load_settings()
    if remove:
        st.pop("standard_logo", None)
    else:
        logo = app.collect(daten=False).get("logo")
        if not logo:
            raise Befehlsfehler(T("cmd.project_has_no_logo"))
        st["standard_logo"] = logo
    einstellungen.save_settings(st)
    app.ki_meldung(T("ui.ai.default_logo_changed"))
    return {"default_logo": bool(st.get("standard_logo"))}


# ------------------------------------------------------------ Import
def _import_info(q, modell, client, probleme, alt: dict | None = None) -> dict:
    return {"quelle": q["id"] if q else (alt or {}).get("quelle"), "modell": modell or "", "client": client or "",
            "datum": quellen.jetzt(), "probleme": [{"slug": p.slug, "werte": p.werte} for p in probleme],
            "geprueft": None}


def _ueberschreiben(project, name, overwrite) -> dict | None:
    """Zu überschreibende Kurve: overwrite=true -> die mit demselben Namen, sonst id, Name oder Nummer."""
    if overwrite is None or overwrite is False or str(overwrite).strip().lower() in ("", "false", "no"):
        return None
    if overwrite is True or str(overwrite).strip().lower() in ("true", "yes"):
        treffer = [k for k in project.get("kurven") or [] if name and _norm(k.get("name")) == _norm(name)]
        if len(treffer) != 1:
            raise Befehlsfehler(T("cmd.curve_not_found_ref", ref=name,
                                  namen=", ".join(str(k.get("name")) for k in project.get("kurven") or [])))
        return treffer[0]
    return _kurve(project, overwrite)


def _konflikt(project, name, overwrite):
    if _ueberschreiben(project, name, overwrite) is not None:
        return None
    treffer = [k for k in project.get("kurven") or [] if name and _norm(k.get("name")) == _norm(name)]
    if not treffer:
        return None
    return {"conflict": True, "existing_curve": _kurz(treffer[0]),
            "next_step": "Ask the user whether to overwrite this curve. Call again with overwrite=<curve id> to "
                         "replace its data, or with another name to add a new curve."}


def import_sieve_curve(app, name: str, rows: list, input_mode: str = "masses", total_dry_mass=None, pan=None,
                       wet_sieving: bool = False, written_totals: dict | None = None, curve_fields: dict | None = None,
                       header: dict | None = None, source_path: str | None = None, source_description: str = "",
                       model: str = "", client: str = "", overwrite=None) -> dict:
    mode = EINGABEARTEN.get(input_mode)
    if mode is None:
        raise Befehlsfehler(T("cmd.input_mode_one_of", erlaubt=", ".join(sorted(EINGABEARTEN))))
    project = app.collect(daten=False)
    k = _konflikt(project, name, overwrite)
    if k:
        return k
    alt = _ueberschreiben(project, name, overwrite)
    siebung = {"eingabe": mode, "nass": bool(wet_sieving), "m_gesamt": _wert(total_dry_mass), "schale": _wert(pan),
               "siebe": _zeilen(rows, 2)}
    probleme = pruefung.pruefe_siebung(siebung, written_totals or {})
    if source_path and not Path(source_path).is_file():
        raise Befehlsfehler(T("cmd.source_file_not_found_path", path=source_path))
    meta_frei, meta_belegt = [], []
    erg = {}

    def fn(p):
        q = _quelle_anlegen(p, source_path, source_description, model, client)
        if alt is not None:
            kk = _kurve(p, alt["id"])
            kk["siebung"] = {**(kk.get("siebung") or {}), **siebung}
            kk["name"] = name or kk.get("name")
        else:
            kk = {"aktiv": True, "name": name or T("ui.sample_n", n=len(p["kurven"]) + 1), "siebung": siebung}
            # eine leere Startkurve ersetzen statt eine zweite anzulegen
            leer = [x for x in p["kurven"] if not _kurz(x)["sieves_filled"] and x.get("art") != "mischung"
                    and not (x.get("sedimentation") or {}).get("aktiv")]
            if len(p["kurven"]) == 1 and leer:
                kk = {**leer[0], **kk}
                p["kurven"][0] = kk
            else:
                p["kurven"].append(kk)
        _merge(kk, {f: v for f, v in (curve_fields or {}).items() if f not in ("id", "import", "siebung")})
        kk["import"] = _import_info(q, model, client, probleme)
        for f, v in (header or {}).items():
            if f in p["meta"] and not str(p["meta"].get(f) or "").strip():
                p["meta"][f] = _wert(v)
                meta_frei.append(f)
            elif f in p["meta"]:
                meta_belegt.append(f)
        erg.update(id=kk.get("id"), source_embedded=bool(q and q.get("sha256")))

    _aendern(app, T("ui.ai.curve_imported_name", name=name), fn,
             lambda a, p: a.nb.select(next(c for c in a.curves if c.v["name"].get() == name)))
    project = app.collect(daten=False)
    kk = next((x for x in project["kurven"] if _norm(x.get("name")) == _norm(name)), project["kurven"][-1])
    return {"curve": _kurz(kk), "problems": _pruefung_text(probleme),
            "calculation_warnings": _ergebnis_texte(project).get(kk.get("id"), []),
            "header_fields_set": meta_frei, "header_fields_kept_not_empty": meta_belegt,
            "source_embedded": erg.get("source_embedded", False),
            "note": "The curve is marked as an unchecked AI import until the user clicks 'Geprüft' ('Checked') in the window. "
                    "Report every problem to the user."}


def import_hydrometer(app, curve, readings: list, dry_mass=None, particle_density=None, volume=None,
                      reference_sieve_mm=None, r0=None, source_path: str | None = None,
                      source_description: str = "", model: str = "", client: str = "") -> dict:
    sed = {"aktiv": True, "ablesungen": _zeilen(readings, 3)}
    for key, val in (("m_d", dry_mass), ("rho_s", particle_density), ("volumen", volume),
                     ("bezug_mm", reference_sieve_mm), ("r0", r0)):
        if val is not None:
            sed[key] = _wert(val)
    probleme = pruefung.pruefe_ablesungen(sed)
    if source_path and not Path(source_path).is_file():
        raise Befehlsfehler(T("cmd.source_file_not_found_path", path=source_path))
    cid = {}

    def fn(p):
        k = _kurve(p, curve)
        q = _quelle_anlegen(p, source_path, source_description, model, client)
        k["sedimentation"] = {**(k.get("sedimentation") or {}), **sed}
        alt = k.get("import") or {}
        neu = _import_info(q, model, client, probleme, alt)
        neu["probleme"] = (alt.get("probleme") or []) + neu["probleme"]
        k["import"] = neu
        cid["id"] = k["id"]
    _aendern(app, T("ui.ai.hydrometer_imported_name", name=str(curve)), fn,
             lambda a, p: _kurvenreiter(cid["id"])(a, p))
    project = app.collect(daten=False)
    return {"curve": _kurz(_kurve(project, cid["id"])), "problems": _pruefung_text(probleme),
            "calculation_warnings": _ergebnis_texte(project).get(cid["id"], [])}


def import_envelope(app, name: str, points: list, source_path: str | None = None, source_description: str = "",
                    model: str = "", client: str = "", overwrite=False) -> dict:
    project = app.collect(daten=False)
    ziel = name
    if isinstance(overwrite, str) and overwrite.strip().lower() not in ("", "true", "yes", "false", "no"):
        ziel = overwrite                       # Name des zu ersetzenden Bandes
    ersetzen = overwrite is True or (isinstance(overwrite, str) and overwrite.strip().lower() not in ("", "false", "no"))
    if not ersetzen and any(_norm(b.get("name")) == _norm(name) for b in project.get("baender") or []):
        return {"conflict": True, "existing_envelope": name,
                "next_step": "Ask the user; call again with overwrite=true to replace it."}
    pts = _zeilen(points, 3)
    probleme = pruefung.pruefe_band(pts)
    if source_path and not Path(source_path).is_file():
        raise Befehlsfehler(T("cmd.source_file_not_found_path", path=source_path))

    def fn(p):
        q = _quelle_anlegen(p, source_path, source_description, model, client)
        bs = p.setdefault("baender", [])
        bs[:] = [b for b in bs if _norm(b.get("name")) not in (_norm(name), _norm(ziel))]
        bs.append({"name": name, "aktiv": True, "pruefen": True, "fuellung": True, "farbe": "", "punkte": pts,
                   "import": _import_info(q, model, client, probleme)})
        erg["quelle"] = q
    erg = {}
    _aendern(app, T("ui.ai.envelope_imported_name", name=name), fn, lambda a, p: a.nb.select(a.baender))
    return {"envelope": name, "problems": _pruefung_text(probleme), "source": _quelle_kurz(erg.get("quelle")),
            "note": "The envelope is marked as an unchecked AI import until the user clicks 'Geprüft' ('Checked') "
                    "in the envelopes tab."}


def attach_source(app, curve=None, path: str = "", model: str = "", client: str = "",
                  envelope: str | None = None) -> dict:
    """Quelldatei an eine importierte Kurve (curve) oder ein Körnungsband (envelope) hängen."""
    if not path or not Path(path).is_file():
        raise Befehlsfehler(T("cmd.file_not_found_path", path=path))
    erg = {}

    def fn(p):
        if envelope is not None:
            ziel = next((b for b in p.get("baender") or [] if _norm(b.get("name")) == _norm(envelope)), None)
            if ziel is None:
                raise Befehlsfehler(T("cmd.no_envelope_name", name=envelope))
        else:
            ziel = _kurve(p, curve)
        imp = ziel.get("import") or _import_info(None, model, client, [])
        alt = quellen.quelle_von(p, imp)
        q = _quelle_anlegen(p, path, "", model or imp.get("modell", ""), client or imp.get("client", ""),
                            vorlage=alt if alt and not alt.get("sha256") else None)
        ziel["import"] = {**imp, "quelle": q["id"]}
        erg.update(quelle=q, id=ziel.get("id"))
    name = envelope if envelope is not None else str(curve)
    auswahl = (lambda a, p: a.nb.select(a.baender)) if envelope is not None else \
        (lambda a, p: _kurvenreiter(erg["id"])(a, p))
    _aendern(app, T("ui.ai.source_attached_name", name=name), fn, auswahl)
    out = {"source": _quelle_kurz(erg["quelle"])}
    if envelope is None:
        out["curve"] = _kurz(_kurve(app.collect(daten=False), erg["id"]))
    else:
        out["envelope"] = envelope
    return out


BEFEHLE = {f.__name__: f for f in (
    info, open_project, new_project, save_project, export, get_project, get_results, set_header, update_curve,
    add_curve, delete_curve, set_envelope, patch_project, fit_mixture, library_list, library_save, set_default_logo,
    import_sieve_curve, import_hydrometer, import_envelope, attach_source)}


def ausfuehren(app, befehl: str, args: dict):
    f = BEFEHLE.get(befehl)
    if f is None:
        raise Befehlsfehler(T("cmd.unknown_command", befehl=befehl, bekannt=", ".join(sorted(BEFEHLE))))
    return f(app, **copy.deepcopy(args))
