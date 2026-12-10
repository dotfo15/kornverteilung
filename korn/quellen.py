"""Quelldokumente importierter Werte (Scan, PDF, Foto) und ihre Herkunft.

Im Projekt:
    quellen: [{id, name, mime, sha256, groesse, daten (Base64, fehlt ohne eingebettete Datei),
               beschreibung, gelesen_von: {modell, client}, datum}]
    kurven[i].import: {quelle (id oder None), modell, client, datum, probleme: [{slug, werte}],
                       geprueft: None | {von, am}}
Projekte mit Quellen oder KI-Import-Angaben werden als Format 2 gespeichert, damit ältere Versionen sie nicht
öffnen und dabei Scans und Prüfvermerke stillschweigend verlieren (korn/projekt.py).

Im PDF-Export liegt jede eingebettete Quelle als eigener Anhang; das angehängte Projekt verweist nur darauf
(anhang), statt den Scan ein zweites Mal zu enthalten. Beim Öffnen aus dem Export wird er wieder eingesetzt.
"""
from __future__ import annotations

import base64
import datetime as dt
import hashlib
import mimetypes
import uuid
from pathlib import Path

from .i18n import tr

MAX_GROESSE = 50 * 1024 * 1024


def jetzt() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def neue_quelle(path=None, beschreibung: str = "", modell: str = "", client: str = "") -> dict:
    """Quelle aus einer Datei (wird eingebettet) oder nur beschrieben (z. B. Bild aus einem Chat)."""
    q = {"id": uuid.uuid4().hex[:8], "name": "", "mime": "", "beschreibung": beschreibung,
         "gelesen_von": {"modell": modell, "client": client}, "datum": jetzt()}
    if path:
        path = Path(path)
        data = path.read_bytes()
        if len(data) > MAX_GROESSE:
            raise ValueError(tr("source.file_too_large", datei=path.name, mb=MAX_GROESSE // (1024 * 1024)))
        q.update(name=path.name, mime=mimetypes.guess_type(path.name)[0] or "application/octet-stream",
                 sha256=hashlib.sha256(data).hexdigest(), groesse=len(data),
                 daten=base64.b64encode(data).decode("ascii"))
    return q


def daten(q: dict) -> bytes | None:
    return base64.b64decode(q["daten"]) if q.get("daten") else None


def eingebettet(q: dict) -> bool:
    return bool(q.get("daten"))


def datum_text(iso: str) -> str:
    try:
        return dt.datetime.fromisoformat(iso).strftime("%d.%m.%Y %H:%M")
    except (TypeError, ValueError):
        return iso or "?"


def leser(info: dict) -> str:
    """„Claude Opus 5.5 (Claude Desktop 1.2)“ aus {modell, client}."""
    m, c = (info or {}).get("modell") or "", (info or {}).get("client") or ""
    return f"{m} ({c})" if m and c else (m or c or tr("source.unknown_ai"))


def notiz(q: dict | None, imp: dict | None = None) -> str:
    """„gelesen von <Modell> aus <Datei> am <Datum>“ (bzw. ohne eingebettete Datei)."""
    info = (q or {}).get("gelesen_von") or {k: (imp or {}).get(k) for k in ("modell", "client")}
    datum = datum_text((imp or {}).get("datum") or (q or {}).get("datum") or "")
    if q and q.get("name"):
        return tr("source.read_by_from_file_on", leser=leser(info), datei=q["name"], datum=datum)
    beschr = (q or {}).get("beschreibung") or tr("source.not_embedded")
    return tr("source.read_by_from_description_on", leser=leser(info), quelle=beschr, datum=datum)


def anhang_name(q: dict) -> str:
    return f"quelle-{q['id']}-{q.get('name') or 'dokument'}"


def hat_ki_angaben(project: dict) -> bool:
    return bool(project.get("quellen")) or any((k or {}).get("import") for k in project.get("kurven") or [])


def fuer_export(project: dict) -> tuple[dict, list[dict]]:
    """(Projekt ohne Scan-Daten, aber mit Verweis „anhang“; Anhänge der eingebetteten Quellen)."""
    if not project.get("quellen"):
        return project, []
    anh, qs = [], []
    for q in project["quellen"]:
        q2 = {k: v for k, v in q.items() if k != "daten"}
        if eingebettet(q):
            q2["anhang"] = anhang_name(q)
            kurven = [k.get("name") or "?" for k in project.get("kurven") or []
                      if ((k or {}).get("import") or {}).get("quelle") == q["id"]]
            gv = q.get("gelesen_von") or {}
            anh.append({"name": q2["anhang"], "data": daten(q), "mime": q.get("mime") or "application/octet-stream",
                        "desc": f"Source document of curve(s) {', '.join(kurven) or '-'}; read by "
                                f"{gv.get('modell') or 'AI'} ({gv.get('client') or '-'}) on {q.get('datum', '')}",
                        "rel": "Source"})
        qs.append(q2)
    return {**project, "quellen": qs}, anh


def aus_export(project: dict, dateien: dict[str, bytes]) -> dict:
    """Scan-Daten aus den Anhängen eines Exports wieder ins Projekt einsetzen."""
    for q in project.get("quellen") or []:
        name = q.pop("anhang", None)
        if name and name in dateien and not q.get("daten"):
            q["daten"] = base64.b64encode(dateien[name]).decode("ascii")
    return project


# ------------------------------------------------------------ KI-Import einer Kurve (Schlüssel „import“)
def quelle_von(project: dict, imp: dict | None) -> dict | None:
    qid = (imp or {}).get("quelle")
    return next((q for q in project.get("quellen") or [] if q.get("id") == qid), None) if qid else None


def ungeprueft(kurve: dict | None) -> bool:
    """Kurve aus einem KI-Import, die noch niemand mit „Geprüft“ bestätigt hat."""
    imp = (kurve or {}).get("import")
    return bool(imp) and not imp.get("geprueft")


def pruef_status(imp: dict) -> str:
    g = imp.get("geprueft")
    if not g:
        return tr("source.unchecked_ai_import")
    return tr("source.checked_by_on", von=g.get("von") or "?", datum=datum_text(g.get("am") or ""))


def probleme(imp: dict) -> list[str]:
    from .pruefung import Problem
    return [Problem(p.get("slug", ""), p.get("werte") or {}).text() for p in imp.get("probleme") or []]


def import_zeilen(project: dict, kurve: dict) -> list[str]:
    """Zeilen für das Protokoll: Herkunft, Prüfstatus, Auffälligkeiten."""
    imp = kurve.get("import")
    if not imp:
        return []
    out = [tr("source.report_ai_import", notiz=notiz(quelle_von(project, imp), imp), status=pruef_status(imp))]
    out += [tr("source.report_flagged", text=t) for t in probleme(imp)]
    return out


# ------------------------------------------------------------ Quellen im Projekt: wiederverwenden, aufräumen
def anlegen(liste: list, path=None, beschreibung: str = "", modell: str = "", client: str = "",
            vorlage: dict | None = None) -> dict:
    """Quelle in liste eintragen und zurückgeben. Dieselbe Datei (SHA-256) wird nicht ein zweites Mal eingebettet,
    sondern die vorhandene Quelle zurückgegeben. vorlage: bisherige Quelle ohne Datei (nur beschrieben), deren
    Beschreibung und Leser die neue Quelle übernimmt."""
    q = neue_quelle(path, beschreibung=beschreibung or (vorlage or {}).get("beschreibung", ""),
                    modell=modell or ((vorlage or {}).get("gelesen_von") or {}).get("modell", ""),
                    client=client or ((vorlage or {}).get("gelesen_von") or {}).get("client", ""))
    if q.get("sha256"):
        gleich = next((x for x in liste if x.get("sha256") == q["sha256"]), None)
        if gleich is not None:
            return gleich
    liste.append(q)
    return q


def benutzte_ids(project: dict) -> set[str]:
    """Quellen, auf die eine Kurve oder ein Körnungsband (Schlüssel „import“) verweist."""
    out = set()
    for x in (project.get("kurven") or []) + (project.get("baender") or []):
        qid = (x.get("import") or {}).get("quelle")
        if qid:
            out.add(qid)
    return out


def aufraeumen(project: dict) -> dict:
    """Quellen ohne Verweis entfernen (nach Überschreiben, Löschen, Ersetzen); ändert project und gibt es zurück."""
    if "quellen" in project:
        ids = benutzte_ids(project)
        project["quellen"] = [q for q in project["quellen"] if q.get("id") in ids]
        if not project["quellen"]:
            del project["quellen"]
    return project
