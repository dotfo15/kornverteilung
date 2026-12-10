"""MCP-Werkzeuge für Kornverteilung (Texte für die KI auf Englisch, die Oberfläche bleibt in ihrer Sprache)."""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Literal

import anyio
from mcp.server.mcpserver import Context, MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from gui import steuerung

from . import fenster

ANLEITUNG = """\
Kornverteilung computes particle size distributions (sieving and hydrometer analysis, DIN EN ISO 17892-4) in a \
desktop app. These tools act LIVE on the user's open app window: every change appears at once, is one undo step \
(Ctrl+Z in the window) and is named in the window's status bar. Nothing is saved to disk unless you call \
save_project or the user saves.

Rules:
- Several windows: pick the one whose project the user means (list_windows); if unclear, ask the user.
- Reading documents (scans, photos, PDFs of lab sheets, supplier data sheets, lab reports): YOU read the values \
yourself, then call import_sieve_curve / import_hydrometer / import_envelope. Pass source_path when the document is \
a file on disk so the scan is embedded in the project and attached to exported PDFs; otherwise pass \
source_description. Always pass model = your exact model name.
- Transcribe exactly what is written. Do not correct values; empty fields ("—", "-", blank) are null. Put written \
sums and losses into written_totals: the app checks them and reports mismatches.
- Report every returned problem to the user. Imported curves and envelopes stay flagged "unchecked AI import" until the user \
clicks "Geprüft" (English UI: "Checked") in the window; you cannot confirm them.
- On conflict (a curve or envelope with that name exists) ask the user, then call again with overwrite=true, overwrite=<curve id> or a new name.
- Numbers may be sent as JSON numbers; the app stores them like typed input (German decimal comma in the UI).
See resource kornverteilung://data-model for the project format and kornverteilung://reading-guide for lab sheets.
"""

DATENMODELL = """\
# Kornverteilung project (.korn, JSON) – as returned by get_project

Values are strings as typed in the UI (decimal comma), booleans are booleans.

- meta: header fields (all strings): pruefungs_nr (test no.), bauvorhaben (project/site), ausgefuehrt_durch \
(tested by), am (date of test, dd.mm.yyyy), bemerkung (remark), entnahmestelle (sampling point), station, \
entnahmetiefe (depth), bodenart (soil type), art_entnahme (sampling method), entnahme_am (sampled on), \
entnahme_durch (sampled by), bemerkungen, visuelle_beschreibung (visual description), kf_verfahren \
(permeability method), titel, band_legende, sprache (sheet language de/en), pdfa ("", "3b", "4f").
- araeometer: hydrometer calibration.
- baender: grading envelopes [{name, aktiv, pruefen, fuellung, farbe, punkte: [[d_mm, min_pct, max_pct], …]}]. \
Empty min means 0 %, empty max 100 %.
- kurven: curves [{id, name, aktiv (shown), art ("" measured | "mischung" mixture), …,
    siebung: {nass (wet sieving), m_gesamt (total dry mass g), schale (pan g),
              eingabe: "masse" retained masses g | "summe" cumulative retained g | "prozent" retained % |
                       "durchgang" passing %,
              siebe: [[d_mm, value], …]},
    sedimentation: {aktiv, m_d (dry mass g), rho_s (particle density g/cm³), volumen (cm³), bezug_mm (reference \
sieve), r0, ablesungen: [[t_min, R, T_°C], …]},
    mischung: {anteile: {curve_id: percent}, ergaenzen},
    import: {quelle, modell, client, datum, probleme, geprueft}  (read only; set by the import tools)}]
- quellen: embedded source documents (metadata only in get_project).

update_curve takes a JSON merge patch on one curve (null deletes a key); patch_project only meta, araeometer, logo.
"""

LESEHILFE = """\
# Reading lab sheets

## Institute form "Bestimmung der Korngrößenverteilung durch Siebung" (sieving, retained masses)
- Header: Projekt -> header.bauvorhaben; Probe/Bezeichnung -> curve name (e.g. "BB X01-1"); Datum -> header.am \
(write dd.mm.yyyy); Bearbeiter -> header.ausgefuehrt_durch.
- Trockenmasse gesamt / Einwaage -> total_dry_mass.
- Table rows: sieve size in mm and retained mass in g ("Rückstand"). input_mode = "masses". Hand-added sieves \
(e.g. 0,4 mm written between printed rows) are normal rows. "—", "-", blank -> null.
- "< 0,063" or "Schale" row -> pan (not a sieve row).
- "Summe" -> written_totals.summe (with pan) or summe_ohne_schale; "Verlust" -> written_totals.verlust_g \
(or verlust_prozent). Loss above about 1 % of the total mass is suspicious; the app checks it.
- Watch for missing decimal separators ("1313" where 131,3 fits the sum): transcribe what is written AND tell \
the user, or ask. Never silently fix.

## Supplier data sheets (grading of a product)
- Typical values as a passing curve -> import_sieve_curve with input_mode "passing".
- Tolerance limits (min/max passing per sieve) -> import_envelope.

## External lab reports
- Usually passing % per sieve, sometimes hydrometer readings (time, reading, temperature) -> import_hydrometer.
- Copy header fields (project, sample, depth, sampling date) into header; only empty fields are filled.
"""

# Installiert (Kornverteilung-MCP.exe) oder aus dem Quellcode (uv run python -m korn_mcp): beide lassen sich
# nebeneinander registrieren und sind an Name und Titel zu unterscheiden.
ENTWICKLUNG = not getattr(sys, "frozen", False)


def _version() -> str:
    # korn/version.py direkt lesen: „import korn“ lüde matplotlib
    ns: dict = {}
    try:
        exec((Path(__file__).resolve().parent.parent / "korn" / "version.py").read_text(encoding="utf-8"), ns)
    except OSError:
        pass
    return ns.get("__version__", "")


HINWEIS_ENTWICKLUNG = """
This is the DEVELOPMENT server: it runs from the source repository, and open_app starts the app from source. \
Prefer the installed server "Kornverteilung MCP" for normal work unless the user asks for the development version.
"""

mcp = MCPServer("kornverteilung-develop" if ENTWICKLUNG else "kornverteilung",
                title="Kornverteilung MCP Develop" if ENTWICKLUNG else "Kornverteilung MCP",
                version=_version(), instructions=ANLEITUNG + (HINWEIS_ENTWICKLUNG if ENTWICKLUNG else ""))


def _client(ctx: Context | None) -> str:
    try:
        info = ctx.session.client_params.client_info
        return f"{info.name} {info.version}".strip()
    except Exception:  # noqa: BLE001 – ältere Clients ohne Angaben
        return ""


async def _im_thread(fn, *args):
    """Blockierende Pipe-Aufrufe im Thread; erwartete Fehler als ToolError, damit die KI die Meldung sieht."""
    try:
        return await anyio.to_thread.run_sync(fn, *args)
    except (fenster.Fensterfehler, RuntimeError, TimeoutError, OSError, EOFError) as e:
        raise ToolError(str(e) or type(e).__name__) from e


async def _senden(window, befehl: str, **args) -> Any:
    def lauf():
        pid = fenster.waehlen(window)
        return steuerung.senden(pid, befehl, {k: v for k, v in args.items() if v is not None})
    return await _im_thread(lauf)


# ------------------------------------------------------------ Fenster
@mcp.tool()
async def list_windows() -> list[dict]:
    """List open Kornverteilung windows (pid, project path, curves, unsaved changes). Does not start the app."""
    return await _im_thread(fenster.fenster)


@mcp.tool()
async def open_app(project_path: str | None = None) -> dict:
    """Start a new Kornverteilung window, optionally opening a .korn project or a PDF/PNG exported by the app."""
    return await _im_thread(fenster.starten, project_path)


@mcp.tool()
async def open_project(path: str, window: str | None = None) -> dict:
    """Open a .korn project (or a PDF/PNG exported by the app) in a window. The user is asked about unsaved
    changes in the window first."""
    return await _senden(window, "open_project", path=path)


@mcp.tool()
async def new_project(window: str | None = None) -> dict:
    """Start an empty project in a window (the user is asked about unsaved changes)."""
    return await _senden(window, "new_project")


@mcp.tool()
async def save_project(path: str | None = None, window: str | None = None) -> dict:
    """Save the project; path = new .korn file (save as), omitted = the current file."""
    return await _senden(window, "save_project", path=path)


@mcp.tool()
async def export(path: str, format: Literal["pdf", "png"] = "pdf", pdfa: Literal["", "3b", "4f"] | None = None,
                 window: str | None = None) -> dict:
    """Export the sheet as PDF (project data and source scans attached) or PNG. pdfa: PDF/A level, omitted = the
    project's setting."""
    return await _senden(window, "export", path=path, format=format, pdfa=pdfa)


# ------------------------------------------------------------ Lesen
@mcp.tool()
async def get_project(window: str | None = None) -> dict:
    """The window's project as JSON (format: resource kornverteilung://data-model), source files without content.
    Includes unsaved changes."""
    return await _senden(window, "get_project")


@mcp.tool()
async def get_results(window: str | None = None) -> dict:
    """Computed results per curve: points (d, passing %), characteristic diameters, Cu, Cc, fractions, soil group,
    calculation warnings, AI import problems and provenance."""
    return await _senden(window, "get_results")


# ------------------------------------------------------------ Bearbeiten
@mcp.tool()
async def set_header(fields: dict[str, Any], window: str | None = None) -> dict:
    """Set header fields (keys of meta, see data model), e.g. {"bauvorhaben": "…", "am": "08.12.2026"}."""
    return await _senden(window, "set_header", fields=fields)


@mcp.tool()
async def update_curve(curve: str, patch: dict[str, Any], window: str | None = None) -> dict:
    """Change one curve with a JSON merge patch (null deletes a key). curve = id, name or number (1, 2, …).
    Lists (e.g. siebung.siebe) are replaced as a whole."""
    return await _senden(window, "update_curve", curve=curve, patch=patch)


@mcp.tool()
async def add_curve(data: dict[str, Any], window: str | None = None) -> dict:
    """Add a curve (fields as in the data model), e.g. a mixture {"name": "Mix", "art": "mischung"}.
    For values read from a document use import_sieve_curve instead."""
    return await _senden(window, "add_curve", data=data)


@mcp.tool()
async def delete_curve(curve: str, window: str | None = None) -> dict:
    """Delete a curve (undoable in the window). Ask the user first."""
    return await _senden(window, "delete_curve", curve=curve)


@mcp.tool()
async def set_envelope(name: str, points: list[list[float | None]] | None = None,
                       fields: dict[str, Any] | None = None, delete: bool = False,
                       window: str | None = None) -> dict:
    """Create, change or delete a grading envelope by name. points: [[d_mm, min_pct, max_pct], …];
    fields: aktiv, pruefen (check curves against it), fuellung, farbe (#rrggbb)."""
    return await _senden(window, "set_envelope", name=name, points=points, fields=fields, delete=delete)


@mcp.tool()
async def patch_project(patch: dict[str, Any], window: str | None = None) -> dict:
    """JSON merge patch on meta, araeometer or logo (for everything without its own tool)."""
    return await _senden(window, "patch_project", patch=patch)


@mcp.tool()
async def fit_mixture(curve: str, envelope: str, components: list[str] | None = None,
                      window: str | None = None) -> dict:
    """Fit the shares of a mixture curve so it lies inside a grading envelope. components: curve ids/names to mix
    (default: the mixture's current components)."""
    return await _senden(window, "fit_mixture", curve=curve, envelope=envelope, components=components)


# ------------------------------------------------------------ Einstellungen
@mcp.tool()
async def library_list(kind: Literal["siebsaetze", "araeometer", "baender"], window: str | None = None) -> dict:
    """Saved lists from the settings: sieve sets, hydrometers or grading envelopes."""
    return await _senden(window, "library_list", kind=kind)


@mcp.tool()
async def library_save(kind: Literal["siebsaetze", "araeometer", "baender"], name: str, value: Any = None,
                       delete: bool = False, window: str | None = None) -> dict:
    """Save (or delete) an entry in the settings' saved lists. Ask the user before deleting."""
    return await _senden(window, "library_save", kind=kind, name=name, value=value, delete=delete)


@mcp.tool()
async def set_default_logo(remove: bool = False, window: str | None = None) -> dict:
    """Make the window project's logo the default logo for new projects (remove=true clears it)."""
    return await _senden(window, "set_default_logo", remove=remove)


# ------------------------------------------------------------ Import
@mcp.tool()
async def import_sieve_curve(
        name: str, rows: list[list[float | str | None]], model: str,
        input_mode: Literal["masses", "cumulative_masses", "percent_retained", "passing"] = "masses",
        total_dry_mass: float | None = None, pan: float | None = None, wet_sieving: bool = False,
        written_totals: dict[str, float] | None = None, curve_fields: dict[str, Any] | None = None,
        header: dict[str, Any] | None = None, source_path: str | None = None, source_description: str = "",
        overwrite: str | bool | None = None, window: str | None = None, ctx: Context | None = None) -> dict:
    """Import a sieve analysis read from a document as a new curve (one curve per sheet/sample).

    rows: [[sieve_mm, value], …] exactly as written; null for empty fields. input_mode says what value is.
    pan: mass in the pan (< 0.063 mm). written_totals: what the sheet states, keys summe, summe_ohne_schale,
    verlust_g, verlust_prozent – the app checks them against the values. header: header fields; only empty ones
    are filled. curve_fields: other curve fields (e.g. geol_bezeichnung). source_path: the scan/PDF on disk (embedded
    in the project); else source_description. model: your exact model name.
    Returns problems to tell the user, or conflict=true when a curve with this name exists (ask the user, then
    call again with overwrite=true, or overwrite=<curve id> to replace another curve). The same file is embedded
    only once per project."""
    return await _senden(window, "import_sieve_curve", name=name, rows=rows, input_mode=input_mode,
                         total_dry_mass=total_dry_mass, pan=pan, wet_sieving=wet_sieving,
                         written_totals=written_totals, curve_fields=curve_fields, header=header,
                         source_path=source_path, source_description=source_description, model=model,
                         client=_client(ctx), overwrite=overwrite)


@mcp.tool()
async def import_hydrometer(curve: str, readings: list[list[float | str | None]], model: str,
                            dry_mass: float | None = None, particle_density: float | None = None,
                            volume: float | None = None, reference_sieve_mm: float | None = None,
                            r0: float | None = None, source_path: str | None = None, source_description: str = "",
                            window: str | None = None, ctx: Context | None = None) -> dict:
    """Add hydrometer readings read from a document to an existing curve. readings: [[t_min, R, T_°C], …]."""
    return await _senden(window, "import_hydrometer", curve=curve, readings=readings, dry_mass=dry_mass,
                         particle_density=particle_density, volume=volume, reference_sieve_mm=reference_sieve_mm,
                         r0=r0, source_path=source_path, source_description=source_description, model=model,
                         client=_client(ctx))


@mcp.tool()
async def import_envelope(name: str, points: list[list[float | None]], model: str, source_path: str | None = None,
                          source_description: str = "", overwrite: str | bool = False, window: str | None = None,
                          ctx: Context | None = None) -> dict:
    """Import a grading envelope (e.g. supplier tolerance limits) read from a document.
    points: [[d_mm, min_passing_pct, max_passing_pct], …]. Returns problems and the source. On conflict (an
    envelope with this name exists) ask the user, then call again with overwrite=true (or the name of the envelope
    to replace). The envelope stays flagged as an unchecked AI import until the user confirms it."""
    return await _senden(window, "import_envelope", name=name, points=points, source_path=source_path,
                         source_description=source_description, model=model, client=_client(ctx),
                         overwrite=overwrite)


@mcp.tool()
async def attach_source(path: str, curve: str | None = None, envelope: str | None = None, model: str = "",
                        window: str | None = None,
                        ctx: Context | None = None) -> dict:
    """Embed the source document (scan/PDF on disk) of an already imported curve or envelope (give one of
    curve / envelope), e.g. after an import from a pasted image. Replaces a source that had no file. Returns the
    source (id, name, embedded) and the curve or envelope."""
    return await _senden(window, "attach_source", curve=curve, envelope=envelope, path=path, model=model,
                         client=_client(ctx))


# ------------------------------------------------------------ Ressourcen und Prompts
@mcp.resource("kornverteilung://data-model", mime_type="text/markdown")
def data_model() -> str:
    """Project format (curves, sieving, hydrometer, envelopes, header fields)."""
    return DATENMODELL


@mcp.resource("kornverteilung://reading-guide", mime_type="text/markdown")
def reading_guide() -> str:
    """How to read the institute sieve form, supplier data sheets and lab reports."""
    return LESEHILFE


@mcp.prompt()
def import_document(path: str) -> str:
    """Read a lab sheet, data sheet or report and import it into Kornverteilung."""
    return (f"Read the document {path} and import its grain size data into Kornverteilung. Follow the reading guide "
            "(resource kornverteilung://reading-guide). Use list_windows first and ask me which project if several "
            "are open. Transcribe exactly, pass source_path and your model name, then list every problem the app "
            "reports and every value you were unsure about.")


def main() -> None:
    mcp.run("stdio")
