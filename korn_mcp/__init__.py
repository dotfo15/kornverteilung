"""MCP-Server für Kornverteilung: eine KI (Claude Desktop, Claude Code, VS Code Copilot) bedient das laufende
Programm über den Steuerkanal (gui/steuerung.py, Befehle in gui/befehle.py).

Start:  uv run python -m korn_mcp        (installiert: Kornverteilung-MCP.exe neben Kornverteilung.exe)
Module:
    server   Werkzeuge, Ressourcen und Prompts (MCPServer aus dem offiziellen mcp-SDK, stdio)
    fenster  Fenster finden, auswählen und bei Bedarf das Programm starten
"""
