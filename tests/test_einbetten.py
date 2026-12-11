"""Eingebettete Daten in PDF/PNG, PDF/A-3-Angaben, Projekt aus einem Export wieder öffnen."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import re
from pathlib import Path

import pymupdf
import pytest

import korn
from korn.daten import DATEN_NAME, PUNKTE_NAME

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def projekt():
    p = korn.load_project(ROOT / "beispiel.korn")
    p["meta"]["sprache"] = "de"
    return p


def _ohne_kopf(p):
    return {k: v for k, v in p.items() if k not in ("format", "programmversion")}


def _anhaenge(doc):
    """Filespecs aus /AF des Katalogs: Name -> (Filespec-Objekt, Stream-xref)."""
    cat = doc.pdf_catalog()
    typ, af = doc.xref_get_key(cat, "AF")
    assert typ == "array"
    out = {}
    for x in map(int, re.findall(r"(\d+) 0 R", af)):
        obj = doc.xref_object(x, compressed=True)
        name = doc.xref_get_key(x, "UF")[1]
        out[name] = (obj, int(doc.xref_get_key(x, "EF/F")[1].split()[0]))
    return out


def _pruefsumme(params: str) -> bytes:
    """/CheckSum aus einem PDF-Objekt: MuPDF schreibt sie als Hex <...> oder, je nach Bytes, als Literal (...)."""
    m = re.search(r"/CheckSum\s*(<[0-9A-Fa-f\s]*>|\((?:\\.|[^\\)])*\))", params, re.S)
    assert m, params
    roh = m.group(1)
    if roh.startswith("<"):
        return bytes.fromhex(re.sub(r"\s", "", roh[1:-1]))
    out, i, t = bytearray(), 0, roh[1:-1]
    esc = {"n": 10, "r": 13, "t": 9, "b": 8, "f": 12}
    while i < len(t):
        c = t[i]
        if c != "\\":
            out.append(ord(c)); i += 1
            continue
        n = t[i + 1]
        if n in "01234567":
            j = i + 1
            while j < min(i + 4, len(t)) and t[j] in "01234567":
                j += 1
            out.append(int(t[i + 1:j], 8) & 0xFF); i = j
        else:
            out.append(esc.get(n, ord(n))); i += 2
    return bytes(out)


def test_pruefsumme_beide_schreibweisen():
    assert _pruefsumme("/CheckSum <0aFF>") == b"\x0a\xff"
    assert _pruefsumme(r"/CheckSum(\026b\(\\\)z)") == b"\x16b(\\)z"


def test_pdf_standard_mit_anhaengen(projekt, tmp_path):
    f = tmp_path / "Bericht.pdf"
    korn.export_pdf(f, projekt)
    doc = pymupdf.open(f)
    an = _anhaenge(doc)
    assert set(an) == {"Bericht.korn", DATEN_NAME, PUNKTE_NAME}
    assert "/AFRelationship/Source" in an["Bericht.korn"][0]
    assert "/AFRelationship/Data" in an[DATEN_NAME][0] and "/AFRelationship/Data" in an[PUNKTE_NAME][0]
    for name, (_, s) in an.items():
        data = doc.xref_stream(s)
        params = doc.xref_object(s, compressed=True)
        assert f"/Size {len(data)}" in params.replace("/Size", "/Size ").replace("  ", " ")
        assert _pruefsumme(params) == hashlib.md5(data).digest()
        assert "/Subtype/" + ("text#2Fcsv" if name.endswith(".csv") else "application#2Fjson") in params
    # ohne PDF/A keine Archivangaben
    assert doc.xref_get_key(doc.pdf_catalog(), "OutputIntents")[0] == "null"
    assert "pdfaid" not in doc.get_xml_metadata()


def test_projekt_aus_pdf_und_png(projekt, tmp_path):
    korn.export_pdf(tmp_path / "a.pdf", projekt)
    korn.export_png(tmp_path / "a.png", projekt, dpi=40)
    for f in ("a.pdf", "a.png"):
        assert _ohne_kopf(korn.load_project(tmp_path / f)) == _ohne_kopf(projekt)


def test_einbetten_abschaltbar(projekt, tmp_path):
    projekt["meta"]["daten_einbetten"] = False
    korn.export_pdf(tmp_path / "a.pdf", projekt)
    korn.export_png(tmp_path / "a.png", projekt, dpi=40)
    assert korn.eingebettete_dateien(tmp_path / "a.pdf") == {}
    assert korn.eingebettete_dateien(tmp_path / "a.png") == {}
    with pytest.raises(ValueError, match="kein eingebettetes Projekt"):
        korn.load_project(tmp_path / "a.pdf")
    # Metadaten bleiben
    assert pymupdf.open(tmp_path / "a.pdf").metadata["creator"].startswith("Kornverteilung")


def test_ergebnisse_und_messpunkte(projekt, tmp_path):
    korn.export_pdf(tmp_path / "a.pdf", projekt)
    files = korn.eingebettete_dateien(tmp_path / "a.pdf")
    daten = json.loads(files[DATEN_NAME])
    res = korn.calc_all(projekt)
    assert daten["format"] == "kornverteilung-results" and daten["format_version"] == 1
    assert daten["program"] == f"Kornverteilung {korn.__version__}" and daten["test_no"] == "2026-001"
    k2 = daten["curves"][1]
    assert k2["name"] == "Probe 2" and k2["soil_group_din18196"] == res[1].bodengruppe
    assert k2["characteristic_mm"]["d60"] == pytest.approx(res[1].char["d60"])
    assert [p["d_mm"] for p in k2["points"]] == pytest.approx(list(res[1].d))
    assert k2["kf_m_per_s"]["Beyer"]["value"] == pytest.approx(res[1].kf_alle["Beyer"][0])
    rows = list(csv.DictReader(io.StringIO(files[PUNKTE_NAME].decode("utf-8-sig")), delimiter=";"))
    assert len(rows) == sum(len(k["points"]) for k in daten["curves"])
    assert {r["source"] for r in rows} == {"sieve", "sedimentation"}
    assert float(rows[-1]["d_mm"]) == pytest.approx(k2["points"][-1]["d_mm"], rel=1e-5)


def test_mischung_in_daten(tmp_path):
    def m(cid, p):
        return {"id": cid, "name": cid, "siebung": {"eingabe": "durchgang", "siebe": [[63, 100], [2, p], [0.063, 0]]}}
    proj = {"kurven": [m("A", 20), m("B", 80), {"id": "M", "name": "Mix", "art": "mischung",
                                                 "mischung": {"anteile": {"A": "60", "B": "40"}}}]}
    korn.export_pdf(tmp_path / "m.pdf", proj)
    daten = json.loads(korn.eingebettete_dateien(tmp_path / "m.pdf")[DATEN_NAME])
    mix = daten["curves"][2]
    assert mix["type"] == "mixture" and mix["mixture"] == [{"component_id": "A", "share": 60.0},
                                                          {"component_id": "B", "share": 40.0}]


def test_pdfa3_angaben(projekt, tmp_path):
    projekt["meta"]["pdfa"] = True
    f = tmp_path / "a.pdf"
    korn.export_pdf(f, projekt)
    doc = pymupdf.open(f)
    cat = doc.pdf_catalog()
    xmp = doc.get_xml_metadata()
    assert "<pdfaid:part>3</pdfaid:part>" in xmp and "<pdfaid:conformance>B</pdfaid:conformance>" in xmp
    m = doc.metadata
    # Info-Verzeichnis und XMP gleichlautend
    assert f">{m['title']}</rdf:li>" in xmp and f"<xmp:CreatorTool>{m['creator']}</xmp:CreatorTool>" in xmp
    assert f"<pdf:Producer>{m['producer']}</pdf:Producer>" in xmp
    d = m["creationDate"]
    assert f"<xmp:CreateDate>{d[2:6]}-{d[6:8]}-{d[8:10]}T{d[10:12]}:{d[12:14]}:{d[14:16]}Z</xmp:CreateDate>" in xmp
    # Metadatenstrom unkomprimiert
    meta_x = int(doc.xref_get_key(cat, "Metadata")[1].split()[0])
    assert doc.xref_get_key(meta_x, "Filter")[0] == "null"
    # OutputIntent mit sRGB-Profil (3 Kanäle)
    oi = doc.xref_get_key(cat, "OutputIntents")[1]
    assert "/S/GTS_PDFA1" in oi.replace(" ", "")
    icc = int(re.search(r"/DestOutputProfile (\d+) 0 R", oi).group(1))
    assert doc.xref_get_key(icc, "N")[1] == "3" and doc.xref_stream(icc)[36:40] == b"acsp"
    assert doc.xref_get_key(-1, "ID")[0] == "array"
    assert doc.xref_get_key(cat, "Version")[1] == "/1.7"
    assert not doc.is_encrypted
    # alle Schriften eingebettet
    for page in doc:
        for font in page.get_fonts():
            assert font[1] not in ("n/a", ""), font
    assert set(_anhaenge(doc)) == {"a.korn", DATEN_NAME, PUNKTE_NAME}


def test_png_textfelder(projekt, tmp_path):
    from PIL import Image
    korn.export_png(tmp_path / "a.png", projekt, dpi=40)
    t = Image.open(tmp_path / "a.png").text
    assert json.loads(t["Kornverteilung-Ergebnisse"])["curves"][0]["name"] == "Probe 1"
    assert json.loads(t["Kornverteilung-Projekt"])["meta"]["pruefungs_nr"] == "2026-001"


def test_pdfa_stufe():
    assert [korn.pdfa_stufe(v) for v in (None, False, "", True, "3b", "4f", "PDF/A-4F", "2b")] == \
        ["", "", "", "3b", "3b", "4f", "4f", ""]
    assert korn.als_pdfa({"meta": {"pdfa": True}}) == "3b" and korn.als_pdfa({}) == ""


def test_pdfa4f_angaben(projekt, tmp_path):
    projekt["meta"]["pdfa"] = "4f"
    f = tmp_path / "a.pdf"
    korn.export_pdf(f, projekt)
    assert f.read_bytes()[:9] == b"%PDF-2.0\n"
    doc = pymupdf.open(f)
    cat = doc.pdf_catalog()
    xmp = doc.get_xml_metadata()
    assert "<pdfaid:part>4</pdfaid:part><pdfaid:rev>2020</pdfaid:rev><pdfaid:conformance>F</pdfaid:conformance>" in xmp
    # PDF 2.0: kein Info-Verzeichnis, Angaben nur im XMP
    assert doc.xref_get_key(-1, "Info")[0] == "null"
    assert "Kornverteilung" in xmp and "2026-001" in xmp
    assert doc.xref_get_key(cat, "Version")[1] == "/2.0"
    assert doc.xref_get_key(cat, "OutputIntents")[0] == "array"
    assert set(_anhaenge(doc)) == {"a.korn", DATEN_NAME, PUNKTE_NAME}
    assert _ohne_kopf(korn.load_project(f)) == _ohne_kopf(projekt)
