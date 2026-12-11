"""MCP-Server: Werkzeuge über stdio auflisten und ein echtes Fenster (Unterprozess) über den Server bedienen."""
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import anyio
import pytest

pytest.importorskip("mcp")
from mcp.client.client import Client  # noqa: E402
from mcp.client.stdio import StdioServerParameters  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def j(r):
    assert not r.is_error, r.content[0].text if r.content else r
    return r.structured_content if r.structured_content is not None else json.loads(r.content[0].text)


def test_stdio_werkzeuge_und_ressourcen():
    async def lauf():
        params = StdioServerParameters(command=sys.executable, args=["-m", "korn_mcp"], cwd=str(ROOT))
        async with Client(params) as c:
            # aus dem Quellcode: als Entwicklungsserver erkennbar (die installierte exe heißt „kornverteilung“)
            assert c.server_info.name == "kornverteilung-develop"
            assert c.server_info.title == "Kornverteilung MCP Develop" and c.server_info.version
            namen = {t.name for t in (await c.list_tools()).tools}
            assert {"list_windows", "import_sieve_curve", "get_results", "attach_source"} <= namen
            text = (await c.read_resource("kornverteilung://data-model")).contents[0].text
            assert "siebung" in text and "durchgang" in text
            prompts = {p.name for p in (await c.list_prompts()).prompts}
            assert "import_document" in prompts
    anyio.run(lauf)


@pytest.mark.skipif(sys.platform != "win32" and not os.environ.get("DISPLAY"),
                    reason="ohne Anzeige startet kein Fenster")
def test_mcp_steuert_fenster(tmp_path):
    from laborkern.gui import steuerung
    from korn_mcp.server import mcp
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
                pytest.skip("Fenster ließ sich nicht starten: " + kind.stderr.read().decode(errors="replace")[-300:])
            time.sleep(0.1)
        assert pid, "kein Steuerkanal gefunden"
        scan = tmp_path / "blatt.png"
        scan.write_bytes(b"\x89PNG\r\n\x1a\n" + b"0" * 100)

        async def lauf():
            async with Client(mcp) as c:
                fenster = j(await c.call_tool("list_windows", {}))
                fenster = fenster.get("result", fenster)
                assert any(f["pid"] == pid for f in fenster)
                r = j(await c.call_tool("import_sieve_curve", {
                    "window": str(pid), "name": "BB X01-1", "model": "Testmodell",
                    "rows": [[1, 77.91], [0.5, 192.67], [0.25, 131.3]], "total_dry_mass": 402,
                    "written_totals": {"summe": 400}, "source_path": str(scan)}))
                assert r["curve"]["ai_import"] and r["source_embedded"] and len(r["problems"]) == 1
                r = j(await c.call_tool("import_sieve_curve", {"window": str(pid), "name": "bb x01-1",
                                                               "model": "M", "rows": [[1, 1]]}))
                assert r["conflict"]
                res = j(await c.call_tool("get_results", {"window": str(pid)}))
                imp = next(iter(res["ai_imports_by_curve_id"].values()))
                assert "Testmodell" in imp["provenance"] and "blatt.png" in imp["provenance"]
                fehler = await c.call_tool("delete_curve", {"window": str(pid), "curve": "1"})
                assert fehler.is_error and "letzte Kurve" in fehler.content[0].text
                fehler = await c.call_tool("get_project", {"window": "gibtsnicht.korn"})
                assert fehler.is_error and "No unique window" in fehler.content[0].text   # Server-Prozess: englisch
        anyio.run(lauf)
    finally:
        if pid:
            try:
                os.kill(pid, signal.SIGTERM)
            except OSError:
                pass
        kind.kill()
