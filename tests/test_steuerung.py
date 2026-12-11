"""Steuerkanal und Befehle: KI-Aktionen am lebenden Fenster (ein Rückgängig-Schritt, Prüfung, Quelle, Konflikt)."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCAN_ZEILEN = [[4, None], [2, None], [1, 77.91], [0.5, 192.67], [0.4, 59.39], [0.25, 131.3], [0.125, 41.24],
               [0.063, 1.6]]


@pytest.fixture
def app(hauptfenster, monkeypatch):
    """Fenster auf ein leeres, ungeändertes Projekt zurücksetzen."""
    from gui import fenster
    monkeypatch.setattr(fenster.messagebox, "askyesnocancel", lambda *a, **k: False)   # Änderungen verwerfen
    a = hauptfenster
    a._sperre_setzen(None)
    a.path = None
    a.apply({"kurven": [{"aktiv": True, "name": "Probe 1"}]})
    a._ausgangszustand()
    a.ki_status.set("")
    a.ki_verlauf.clear()
    a.update()
    return a


@pytest.fixture
def scan(tmp_path):
    f = tmp_path / "Siebblatt.pdf"
    f.write_bytes(b"%PDF-1.4\n" + b"x" * 5000)
    return f


def befehl(app, _befehl, **args):
    from gui.befehle import ausfuehren
    return json.loads(json.dumps(ausfuehren(app, _befehl, args), default=str))


def importieren(app, scan=None, **extra):
    return befehl(app, "import_sieve_curve", name="BB X01-1", rows=SCAN_ZEILEN, total_dry_mass=505.0, pan=0.0,
                  written_totals={"summe": 504.06, "verlust_g": 0.94}, header={"bauvorhaben": "Sand neu"},
                  source_path=str(scan) if scan else None, model="Claude Opus 5.5", client="pytest", **extra)


def test_import_ein_schritt_mit_pruefung_und_quelle(app, scan):
    vorher = app.collect(daten=False)
    r = importieren(app, scan)
    assert r["curve"]["name"] == "BB X01-1" and r["curve"]["ai_import"] and r["curve"]["confirmed"] is False
    assert len(r["problems"]) == 2 and "504,11" in r["problems"][0]
    assert r["source_embedded"] and r["header_fields_set"] == ["bauvorhaben"]
    assert len(app.curves) == 1                                  # leere Startkurve ersetzt
    p = app.collect()
    assert p["quellen"][0]["daten"] and p["kurven"][0]["import"]["quelle"] == p["quellen"][0]["id"]
    assert '"daten":' not in app.verlauf.aktuell and "Siebblatt.pdf" in app.verlauf.aktuell   # ohne Scan-Inhalt
    assert app.ki_status.get().startswith("KI: Kurve „BB X01-1“ importiert")
    assert app.geaendert()
    app.rueckgaengig()                                           # genau ein Schritt
    assert app.collect(daten=False) == vorher
    app.wiederholen()
    assert app.collect()["quellen"][0]["daten"] == p["quellen"][0]["daten"]


def test_konflikt_und_ueberschreiben(app):
    importieren(app)
    r = importieren(app)
    assert r["conflict"] and r["existing_curve"]["name"] == "BB X01-1"
    assert len(app.curves) == 1
    cid = r["existing_curve"]["id"]
    r = befehl(app, "import_sieve_curve", name="BB X01-1", rows=[[1, 10], [0.5, 90]], input_mode="passing",
               overwrite=cid, model="M")
    assert r["curve"]["id"] == cid and r["curve"]["input_mode"] == "durchgang" and len(app.curves) == 1


def test_kopfdaten_nur_leere_felder(app):
    befehl(app, "set_header", fields={"bauvorhaben": "Schon da"})
    r = importieren(app)
    assert r["header_fields_kept_not_empty"] == ["bauvorhaben"]
    assert app.collect()["meta"]["bauvorhaben"] == "Schon da"
    with pytest.raises(Exception, match="Unbekannte Kopfdaten"):
        befehl(app, "set_header", fields={"gibtsnicht": 1})


def test_zahlen_wie_getippt_und_merge(app):
    importieren(app)
    r = befehl(app, "update_curve", curve="BB X01-1", patch={"siebung": {"m_gesamt": 505.5}, "w_l": None,
                                                            "geol_bezeichnung": "Quarzsand"})
    k = app.collect()["kurven"][0]
    assert k["siebung"]["m_gesamt"] == "505,5" and k["geol_bezeichnung"] == "Quarzsand" and r["sieves_filled"] == 6
    assert k["siebung"]["siebe"][2] == ["1", "77,91"]
    with pytest.raises(Exception, match="nicht ändern"):
        befehl(app, "update_curve", curve=1, patch={"import": None})


def test_kurven_baender_projekt(app):
    r = befehl(app, "add_curve", data={"name": "Mischung", "art": "mischung"})
    assert r["type"] == "mixture" and len(app.curves) == 2
    r = befehl(app, "set_envelope", name="Band A", points=[[0.063, 0, 5], [1, 60, 40]])
    assert r["envelopes"] == ["Band A"] and len(r["problems"]) == 1
    befehl(app, "set_envelope", name="band a", delete=True)
    assert befehl(app, "info")["envelopes"] == []
    with pytest.raises(Exception, match="nicht änderbar"):
        befehl(app, "patch_project", patch={"kurven": []})
    befehl(app, "patch_project", patch={"meta": {"pdfa": "3b"}})
    assert app.collect()["meta"]["pdfa"] == "3b"
    befehl(app, "delete_curve", curve="Mischung")
    assert len(app.curves) == 1
    with pytest.raises(Exception, match="letzte Kurve"):
        befehl(app, "delete_curve", curve=1)


def test_speichern_exportieren_oeffnen(app, scan, tmp_path):
    importieren(app, scan)
    r = befehl(app, "save_project", path=str(tmp_path / "neu"))
    assert r["path"].endswith("neu.korn") and not r["unsaved_changes"]
    assert json.loads((tmp_path / "neu.korn").read_text(encoding="utf-8"))["format"] == 2
    e = befehl(app, "export", path=str(tmp_path / "bericht.pdf"))
    from korn.einbetten import eingebettete_dateien
    assert any(n.startswith("quelle-") for n in eingebettete_dateien(e["path"]))
    befehl(app, "new_project")
    r = befehl(app, "open_project", path=str(tmp_path / "neu.korn"))
    assert r["curves"][0]["ai_import"] and r["sources"][0]["embedded"]
    assert app.collect()["quellen"][0]["daten"]


def test_ergebnisse(app):
    importieren(app)
    r = befehl(app, "get_results")
    k = r["results"]["curves"][0]
    assert k["name"] == "BB X01-1" and k["points"]
    imp = next(iter(r["ai_imports_by_curve_id"].values()))
    assert not imp["confirmed"] and imp["provenance"].startswith("gelesen von Claude Opus 5.5 (pytest)")


def test_unbekannter_befehl(app):
    with pytest.raises(Exception, match="Unbekannter Befehl"):
        befehl(app, "rm_rf")


def test_fehler_in_der_sprache_der_oberflaeche(app, monkeypatch):
    """Meldungen an die KI folgen der Oberflächensprache des Fensters."""
    from laborkern.gui import sprache
    from gui.befehle import Befehlsfehler
    with pytest.raises(Befehlsfehler, match="^Die letzte Kurve lässt sich nicht löschen"):
        befehl(app, "delete_curve", curve="1")
    monkeypatch.setattr(sprache, "UI", "en")
    with pytest.raises(Befehlsfehler, match="^The last curve cannot be deleted"):
        befehl(app, "delete_curve", curve="1")
    with pytest.raises(Befehlsfehler, match="^Unknown command “rm_rf”. Known: .*import_sieve_curve"):
        befehl(app, "rm_rf")
    with pytest.raises(Befehlsfehler, match="^Curve “gibtsnicht” not found or not unique. Available: 1: Probe 1"):
        befehl(app, "update_curve", curve="gibtsnicht", patch={"name": "x"})
    with pytest.raises(Befehlsfehler, match="^Unknown header fields: falsch. Allowed: .*bauvorhaben"):
        befehl(app, "set_header", fields={"falsch": 1})
    with pytest.raises(Befehlsfehler, match="^Source file not found: "):
        befehl(app, "import_sieve_curve", name="X", rows=[[1, 1]], source_path=str(Path("gibt/es/nicht.pdf")),
               model="M")


def test_ki_verlauf_in_der_statuszeile(app, scan, monkeypatch):
    """Jede KI-Aktion landet mit Uhrzeit im Verlauf; ein Klick auf die Statuszeile zeigt ihn, neueste zuerst."""
    import datetime as dt
    from laborkern.gui import fenster
    app.ki_verlauf_zeigen(0, 0)                                  # leer: kein Menü
    importieren(app, scan)
    befehl(app, "set_header", fields={"bemerkung": "x"})
    assert [t for _, t in app.ki_verlauf] == ["Kurve „BB X01-1“ importiert", "Kopfdaten geändert"]
    zeilen = app.ki_verlauf_eintraege()
    assert zeilen[0].endswith("Kopfdaten geändert") and zeilen[1].endswith("Kurve „BB X01-1“ importiert")
    assert zeilen[0][:8] == app.ki_verlauf[-1][0].strftime("%H:%M:%S")
    app.ki_verlauf.insert(0, (dt.datetime(2026, 1, 2, 3, 4, 5), "alt"))
    assert app.ki_verlauf_eintraege()[-1] == "02.01.2026 03:04:05  alt"   # nicht von heute: mit Datum
    gezeigt = []
    monkeypatch.setattr(fenster.tk.Menu, "tk_popup", lambda self, x, y, entry="": gezeigt.append(
        [self.entrycget(i, "label") for i in range(self.index("end") + 1) if self.type(i) == "command"]))
    app._ki_label.event_generate("<Button-1>", x=2, y=2)
    assert gezeigt and gezeigt[0][0] == "KI-Aktionen in diesem Fenster (3)"
    assert gezeigt[0][1:] == app.ki_verlauf_eintraege()


def test_mcp_meldungen_englisch(monkeypatch):
    """Der MCP-Server-Prozess hat keine Oberflächensprache: seine eigenen Meldungen sind englisch."""
    from laborkern.gui import steuerung
    from korn_mcp import fenster
    assert steuerung.tr("control.unknown_error") == "unknown error"
    assert steuerung.tr("gibt.es_nicht") == "gibt.es_nicht"
    monkeypatch.setattr(steuerung, "fenster_pids", lambda: [])
    with pytest.raises(fenster.Fensterfehler, match="^No Kornverteilung window open"):
        fenster.waehlen(None, starten_wenn_keins=False)
    alle = [{"pid": 1, "path": None, "curves": [{}, {}], "unsaved_changes": True},
            {"pid": 2, "path": "C:/a.korn", "curves": []}]
    assert fenster.kurzliste(alle) == "pid 1: unsaved project (2 curves, unsaved); pid 2: C:/a.korn (0 curves)"
    from laborkern.mcp import fenster as lk_fenster
    monkeypatch.setattr(lk_fenster, "fenster", lambda: alle)
    monkeypatch.setattr(steuerung, "fenster_pids", lambda: [1, 2])
    with pytest.raises(fenster.Fensterfehler, match="^Several windows open; .*Open: pid 1"):
        fenster.waehlen(None)
    with pytest.raises(fenster.Fensterfehler, match="^No unique window for “x.korn”"):
        fenster.waehlen("x.korn")


@pytest.mark.skipif(sys.platform != "win32" and not os.environ.get("DISPLAY"),
                    reason="ohne Anzeige startet kein Fenster")
def test_kanal_mit_fenster_im_unterprozess(tmp_path):
    """Ein echtes Fenster in einem eigenen Prozess über die benannte Pipe bzw. den Unix-Socket bedienen."""
    from laborkern.gui import steuerung
    code = (f"import sys; sys.path.insert(0, {str(ROOT)!r})\n"
            "from pathlib import Path\n"
            "import korn.version\nfrom laborkern.gui import einstellungen, update\n"
            f"einstellungen.SETTINGS = Path({str(tmp_path)!r}) / 'e.json'\n"
            "update.Updater.check_on_startup = lambda self: None\n"
            "import gui; gui.run(None)\n")
    vorher = set(steuerung.fenster_pids())
    kind = subprocess.Popen([sys.executable, "-c", code], stderr=subprocess.PIPE)
    pid = None
    try:
        for _ in range(200):
            neu = set(steuerung.fenster_pids()) - vorher
            if neu:
                pid = neu.pop()
                break
            if kind.poll() is not None:
                pytest.skip("Fenster ließ sich nicht starten (keine Anzeige?): "
                            + kind.stderr.read().decode(errors="replace")[-300:])
            time.sleep(0.1)
        assert pid, "kein Steuerkanal gefunden"
        info = steuerung.senden(pid, "info")
        assert info["pid"] == pid and info["curves"][0]["name"] == "Probe 1"
        r = steuerung.senden(pid, "import_sieve_curve", {"name": "X", "rows": [[1, 50], [0.5, 50]], "model": "M"})
        assert r["curve"]["sieves_filled"] == 2
        with pytest.raises(RuntimeError, match="Unbekannter Befehl"):
            steuerung.senden(pid, "gibtsnicht")
    finally:
        if pid:
            import os
            import signal
            try:
                os.kill(pid, signal.SIGTERM)
            except OSError:
                pass
        kind.kill()


def test_ki_bereich_geprueft_rueckgaengig(app, scan):
    importieren(app, scan)
    ct = app.curves[0]
    app.update()
    assert ct.ki.winfo_manager() == "pack"
    texte = [w.cget("text") for w in ct.ki.winfo_children() if isinstance(w, __import__("tkinter").ttk.Label)]
    assert any("Claude Opus 5.5" in t and "Siebblatt.pdf" in t for t in texte)
    assert any("504,11" in t for t in texte)
    ct.ki._pruefen(True)
    app._merken()
    g = app.collect()["kurven"][0]["import"]["geprueft"]
    assert g and g["von"] and g["am"]
    app.rueckgaengig()
    assert app.collect()["kurven"][0]["import"]["geprueft"] is None
    assert ct.ki.info["geprueft"] is None and ct.ki.winfo_manager() == "pack"
    app.apply({"kurven": [{"name": "ohne"}]})
    assert app.curves[0].ki.winfo_manager() == ""


def test_formblatt_und_protokoll_markieren(app, scan):
    import korn
    from korn.protokoll import report_lines
    importieren(app, scan)
    p = app.collect()
    with korn.use("de"):
        results = korn.calc_all(p)
        zeilen = report_lines(p, results)
        fig = korn.new_sheet_figure()
        korn.draw_sheet(fig, p, results)
    text = "\n".join(zeilen)
    assert "KI-Import: gelesen von Claude Opus 5.5" in text and "ungeprüfter KI-Import" in text
    assert "Auffällig: Notierte Summe 504,06 g" in text
    if fig is not None:
        alle = [t.get_text() for t in fig.texts]
        assert "BB X01-1 *" in alle and any("Ungeprüfter KI-Import: BB X01-1" in t for t in alle)
    p["kurven"][0]["import"]["geprueft"] = {"von": "fj", "am": "2026-12-09T10:00:00+01:00"}
    with korn.use("de"):
        assert "geprüft von fj am 09.12.2026 10:00" in "\n".join(report_lines(p, korn.calc_all(p)))


# ------------------------------------------------------------ Testbericht Phase 1: D1–D4, S2, S3
BAND = [[0.063, 0, 2], [0.25, 0, 10], [1.25, 95, 100]]


def test_dieselbe_datei_nur_einmal_eingebettet(app, scan):
    """D1: zweiter Import aus demselben Scan verweist auf dieselbe Quelle."""
    importieren(app, scan)
    befehl(app, "import_sieve_curve", name="Zweite", rows=SCAN_ZEILEN, source_path=str(scan), model="m")
    befehl(app, "import_envelope", name="Band", points=BAND, source_path=str(scan), model="m")
    p = app.collect()
    assert len(p["quellen"]) == 1
    qid = p["quellen"][0]["id"]
    assert [k["import"]["quelle"] for k in p["kurven"]] == [qid, qid]
    assert p["baender"][0]["import"]["quelle"] == qid


def test_ueberschreiben_entfernt_unbenutzte_quelle(app, scan, tmp_path):
    """D2: nach dem Überschreiben mit einem anderen Scan bleibt nur der benutzte."""
    importieren(app, scan)
    neu = tmp_path / "neu.pdf"
    neu.write_bytes(b"%PDF-1.4\n" + b"y" * 3000)
    cid = app.collect()["kurven"][0]["id"]
    befehl(app, "import_sieve_curve", name="BB X01-1", rows=SCAN_ZEILEN, source_path=str(neu), model="m",
           overwrite=cid)
    p = app.collect()
    assert [q["name"] for q in p["quellen"]] == ["neu.pdf"]
    assert p["kurven"][0]["import"]["quelle"] == p["quellen"][0]["id"]


def test_quelle_anhaengen_ersetzt_platzhalter(app, scan):
    """D4 und S3: die beschriebene Quelle wird ersetzt, die Antwort nennt die neue Quelle."""
    befehl(app, "import_sieve_curve", name="Bild", rows=SCAN_ZEILEN, source_description="Foto im Chat", model="m")
    assert len(app.collect()["quellen"]) == 1
    r = befehl(app, "attach_source", curve="Bild", path=str(scan))
    p = app.collect()
    assert len(p["quellen"]) == 1
    q = p["quellen"][0]
    assert q["name"] == "Siebblatt.pdf" and q["beschreibung"] == "Foto im Chat" and q["daten"]
    assert r["source"] == {"id": q["id"], "name": "Siebblatt.pdf", "embedded": True, "description": "Foto im Chat"}
    assert r["curve"]["name"] == "Bild"


def test_band_import_markiert_und_pruefbar(app, scan):
    """D3: importiertes Band zeigt den Abschnitt KI-Import, „Geprüft“ hebt die Markierung auf."""
    from korn import quellen
    from korn.protokoll import report_lines
    r = befehl(app, "import_envelope", name="Datenblatt", points=[[0.063, 5, 2], [1.25, 95, 100]],
               source_path=str(scan), model="m")
    assert r["problems"] and r["source"]["embedded"]
    app.update()
    bf = app.baender.bands[0]
    assert bf.ki.winfo_manager() == "grid"
    p = app.collect()
    assert quellen.ungeprueft(p["baender"][0])
    assert any("Siebblatt.pdf" in z for z in report_lines(p, __import__("korn").calc_all(p)))
    bf.ki._pruefen(True)
    assert not quellen.ungeprueft(app.collect()["baender"][0])
    # gespeichertes Band übernehmen: Herkunft gilt nicht mehr
    bf._apply_saved({"name": "Hand", "punkte": BAND})
    assert "import" not in app.collect()["baender"][0] and bf.ki.winfo_manager() == ""


def test_band_attach_source(app, scan):
    befehl(app, "import_envelope", name="Band", points=BAND, source_description="diktiert", model="m")
    r = befehl(app, "attach_source", envelope="Band", path=str(scan))
    p = app.collect()
    assert len(p["quellen"]) == 1 and r["source"]["embedded"] and r["envelope"] == "Band"
    assert p["baender"][0]["import"]["quelle"] == p["quellen"][0]["id"]


def test_overwrite_true_einheitlich(app, scan):
    """S2: overwrite=true ersetzt bei Kurven und Bändern den Eintrag mit demselben Namen."""
    importieren(app, scan)
    cid = app.collect()["kurven"][0]["id"]
    r = befehl(app, "import_sieve_curve", name="BB X01-1", rows=SCAN_ZEILEN, model="m", overwrite=True)
    assert "conflict" not in r
    assert [k["id"] for k in app.collect()["kurven"]] == [cid]
    befehl(app, "import_envelope", name="Band", points=BAND, model="m")
    assert befehl(app, "import_envelope", name="Band", points=BAND, model="m")["conflict"]
    befehl(app, "import_envelope", name="Band", points=BAND, model="m", overwrite=True)
    assert len(app.collect()["baender"]) == 1
