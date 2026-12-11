"""MCP-Server für Kornverteilung: eine KI (Claude Desktop, Claude Code, VS Code Copilot) bedient das laufende
Programm über den Steuerkanal (laborkern.gui.steuerung, Befehle in gui/befehle.py).

Start:  uv run python -m korn_mcp        (installiert: Kornverteilung-MCP.exe neben Kornverteilung.exe)
Module:
    server   Werkzeuge, Ressourcen und Prompts (MCPServer aus dem offiziellen mcp-SDK, stdio)
    fenster  Fenster finden, auswählen und bei Bedarf das Programm starten
"""

from pathlib import Path as _Path

_ROOT = _Path(__file__).resolve().parent.parent


def _programm_einrichten() -> str:
    """Programmangaben für laborkern (korn/version.py) setzen und die Version liefern. Die Datei wird gelesen,
    nicht importiert: „import korn“ lüde matplotlib, das Kornverteilung-MCP.exe nicht enthält."""
    datei = _ROOT / "korn" / "version.py"
    ns: dict = {"__file__": str(datei), "__name__": "korn_version"}
    try:
        exec(datei.read_text(encoding="utf-8"), ns)
    except OSError:
        pass
    from laborkern.gui import steuerung
    steuerung.en_katalog_anmelden(_ROOT / "korn" / "sprachen" / "en.py")
    return ns.get("__version__", "")


VERSION = _programm_einrichten()
