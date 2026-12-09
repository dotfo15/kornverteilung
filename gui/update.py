"""Update-Prüfung über GitHub-Releases.

Beim Start (höchstens einmal am Tag, abschaltbar) und über „Nach Updates suchen…“ fragt die App
das neueste Release ab. Ist es neuer, bietet sie an: automatisch aktualisieren (Setup laden, Prüfsumme
prüfen, still installieren, App neu starten), die Release-Seite öffnen, später, oder diese Version
überspringen. Ohne Netz oder ohne Zugriff (privates Repository) passiert beim automatischen Prüfen nichts.

Optional ein GitHub-Token (nötig, solange das Repository privat ist; Leserecht „Contents“ genügt):
    Umgebungsvariable  KORNVERTEILUNG_GITHUB_TOKEN
    oder eine Zeile    KORNVERTEILUNG_GITHUB_TOKEN=...   in einer .env-Datei:
        %APPDATA%\\Kornverteilung\\.env    (installierte App und Entwicklung)
        <Projektordner>\\.env              (nur beim Start aus dem Quellcode)
Der Token geht nur an https://api.github.com, nie an andere Server, und wird nirgends gespeichert.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import tkinter as tk
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path
from tkinter import messagebox, ttk

import korn

from . import einstellungen
from .einstellungen import load_settings, save_settings
from .sprache import T

REPO = "dotfo15/kornverteilung"
API_PREFIX = "https://api.github.com/"
LATEST_URL = f"https://api.github.com/repos/{REPO}/releases/latest"
DOWNLOAD_PREFIX = f"https://github.com/{REPO}/releases/download/"          # öffentlich: Browser-Links
ASSET_API_PREFIX = f"https://api.github.com/repos/{REPO}/releases/assets/"  # mit Token: API-Links
SETUP_NAME = "Kornverteilung-Setup-{version}.exe"
TOKEN_ENV = "KORNVERTEILUNG_GITHUB_TOKEN"
TIMEOUT = 10
CHECK_EVERY = dt.timedelta(days=1)
USER_AGENT = f"Kornverteilung/{korn.__version__}"


# ------------------------------------------------------------ Token
def env_files() -> list[Path]:
    files = [einstellungen.SETTINGS.parent / ".env"]
    if not getattr(sys, "frozen", False):
        files.append(Path(__file__).resolve().parent.parent / ".env")
    return files


def _read_env_file(path: Path, key: str) -> str | None:
    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except OSError:
        return None
    for line in lines:
        line = line.strip()
        if line.startswith("export "):
            line = line[7:].strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        if k.strip() == key:
            return v.strip().strip("'\"") or None
    return None


def github_token() -> str | None:
    """Token aus der Umgebungsvariablen oder der ersten .env-Datei, die ihn enthält; sonst None."""
    tok = os.environ.get(TOKEN_ENV, "").strip()
    if tok:
        return tok
    for f in env_files():
        tok = _read_env_file(f, TOKEN_ENV)
        if tok:
            return tok
    return None


class _NoAuthOnOtherHosts(urllib.request.HTTPRedirectHandler):
    """Bei Weiterleitung auf einen anderen Server (z. B. den Dateispeicher) den Token nicht mitschicken."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        new = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new is not None and urllib.parse.urlsplit(newurl).netloc != urllib.parse.urlsplit(req.full_url).netloc:
            new.remove_header("Authorization")
        return new


_OPENER = urllib.request.build_opener(_NoAuthOnOtherHosts)


def _open(url: str, accept: str):
    headers = {"User-Agent": USER_AGENT, "Accept": accept}
    tok = github_token()
    if tok and url.startswith(API_PREFIX):
        headers["Authorization"] = f"Bearer {tok}"
    return _OPENER.open(urllib.request.Request(url, headers=headers), timeout=TIMEOUT)


def _get(url: str, accept: str = "application/vnd.github+json") -> bytes:
    with _open(url, accept) as r:
        return r.read()


# ------------------------------------------------------------ ohne GUI
def parse_version(text: str) -> tuple[int, ...] | None:
    """'v0.2.0' oder '0.2.0' -> (0, 2, 0); None, wenn es keine Versionsnummer ist."""
    m = re.fullmatch(r"v?(\d+(?:\.\d+)*)", (text or "").strip())
    return tuple(int(x) for x in m.group(1).split(".")) if m else None


def is_newer(remote: str, local: str = korn.__version__) -> bool:
    r, l_ = parse_version(remote), parse_version(local)
    if r is None or l_ is None:
        return False
    n = max(len(r), len(l_))
    return r + (0,) * (n - len(r)) > l_ + (0,) * (n - len(l_))


class NoRelease(Exception):
    """Kein Release gefunden oder kein Zugriff (privates Repository ohne gültigen Token)."""


def latest_release() -> dict:
    """Neuestes Release: version, tag, notes, page, setup_url, sha_url (setup_url/sha_url ggf. None).
    Wirft NoRelease (401/403/404) oder OSError (kein Netz, Zeitüberschreitung)."""
    try:
        data = json.loads(_get(LATEST_URL))
    except urllib.error.HTTPError as e:
        if e.code in (401, 403, 404):
            hint = "" if github_token() else " " + T("ui.update.without_token_only_public_releases_are")
            raise NoRelease(T("ui.update.no_release_found_or_no_access", code=e.code) + hint) from e
        raise
    tag = data.get("tag_name", "")
    version = ".".join(map(str, parse_version(tag) or ())) or tag
    # mit Token über die API laden (geht auch bei privatem Repository), sonst über die öffentlichen Links;
    # in beiden Fällen nur Dateien aus den Releases des eigenen Repositorys
    use_api = bool(github_token())
    prefix = ASSET_API_PREFIX if use_api else DOWNLOAD_PREFIX
    assets = {a.get("name"): a.get("url" if use_api else "browser_download_url") for a in data.get("assets", [])}
    setup = SETUP_NAME.format(version=version)

    def own(url):
        return url if isinstance(url, str) and url.startswith(prefix) else None

    return {"version": version, "tag": tag, "notes": data.get("body") or "",
            "page": data.get("html_url") or f"https://github.com/{REPO}/releases/latest",
            "setup_url": own(assets.get(setup)), "sha_url": own(assets.get(setup + ".sha256"))}


class Abgebrochen(Exception):
    """Download vom Benutzer abgebrochen."""


def download_setup(rel: dict, progress=None, abbruch: threading.Event | None = None) -> Path:
    """Setup laden und mit der veröffentlichten SHA-256-Prüfsumme vergleichen.
    progress(geladen, gesamt) nach jedem Block; abbruch gesetzt: Abgebrochen, angefangene Datei gelöscht."""
    if not rel.get("setup_url") or not rel.get("sha_url"):
        raise ValueError(T("ui.update.release_contains_no_setup_with_checksum"))
    expected = _get(rel["sha_url"], "application/octet-stream").decode("ascii", "replace").split()[0].lower()
    if not re.fullmatch(r"[0-9a-f]{64}", expected):
        raise ValueError(T("ui.update.checksum_file_is_invalid"))
    target = Path(tempfile.mkdtemp(prefix="kornverteilung-update-")) / SETUP_NAME.format(version=rel["version"])
    h = hashlib.sha256()
    with _open(rel["setup_url"], "application/octet-stream") as r, open(target, "wb") as f:
        total = int(r.headers.get("Content-Length") or 0)
        done = 0
        while chunk := r.read(1 << 16):
            if abbruch is not None and abbruch.is_set():
                break
            f.write(chunk)
            h.update(chunk)
            done += len(chunk)
            if progress:
                progress(done, total)
    if abbruch is not None and abbruch.is_set():
        target.unlink(missing_ok=True)
        raise Abgebrochen()
    if h.hexdigest() != expected:
        target.unlink(missing_ok=True)
        raise ValueError(T("ui.update.checksum_of_downloaded_setup_does_not"))
    return target


def can_self_update() -> bool:
    """Nur die installierte App kann sich selbst aktualisieren (nicht beim Start aus dem Quellcode)."""
    return bool(getattr(sys, "frozen", False)) and sys.platform == "win32"


def setup_command(setup: Path, exe: Path | None = None) -> list[str]:
    """Befehl für die stille Installation über die vorhandene Version.
    Installiert für denselben Bereich (eigener Benutzer / alle) wie die laufende App."""
    exe = Path(exe or sys.executable)
    per_user = str(exe).lower().startswith(str(Path.home()).lower())
    return [str(setup), "/SILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/CLOSEAPPLICATIONS", "/UPDATE=1",
            "/CURRENTUSER" if per_user else "/ALLUSERS"]


# ------------------------------------------------------------ Einstellungen
def _state() -> dict:
    return load_settings().get("update", {})


def _store(**kw) -> None:
    st = load_settings()
    st.setdefault("update", {}).update(kw)
    try:
        save_settings(st)
    except OSError:
        pass


def auto_check_enabled() -> bool:
    return _state().get("automatisch", True)


def set_auto_check(on: bool) -> None:
    _store(automatisch=bool(on))


def _due() -> bool:
    last = _state().get("zuletzt_geprueft")
    try:
        return not last or dt.datetime.now() - dt.datetime.fromisoformat(last) >= CHECK_EVERY
    except ValueError:
        return True


# ------------------------------------------------------------ GUI
class Updater:
    """Hängt sich an das Hauptfenster: Prüfung im Hintergrund, Dialog, Installation."""

    def __init__(self, app):
        self.app = app
        self._busy = False
        self.laeuft = False          # Update wird geladen/installiert: Hauptfenster nicht schließen

    def check_on_startup(self):
        if auto_check_enabled() and _due():
            self.app.after(3000, lambda: self.check(manual=False))

    def check(self, manual=True):
        if self._busy:
            return
        self._busy = True
        result = {}

        def work():
            try:
                result["rel"] = latest_release()
            except Exception as e:  # noqa: BLE001 – Netzfehler dürfen die App nie stören
                result["err"] = e

        t = threading.Thread(target=work, daemon=True)
        t.start()
        self._wait(t, lambda: self._checked(result, manual))

    def _wait(self, thread, then):
        if thread.is_alive():
            self.app.after(200, lambda: self._wait(thread, then))
        else:
            then()

    def _checked(self, result, manual):
        self._busy = False
        if "err" in result:
            if manual:
                e = result["err"]
                msg = (str(e) + "\n\n" + T("ui.update.while_repository_is_private_updates_only")) if isinstance(e, NoRelease) \
                    else T("ui.update.no_connection_to_github_fehler", fehler=e)
                messagebox.showinfo(T("ui.update.updates"), msg, parent=self.app)
            return
        _store(zuletzt_geprueft=dt.datetime.now().isoformat(timespec="seconds"))
        rel = result["rel"]
        if not is_newer(rel["version"]):
            if manual:
                messagebox.showinfo(T("ui.update.updates"), T("ui.update.kornverteilung_version_is_up_to_date", version=korn.__version__),
                                    parent=self.app)
            return
        if not manual and _state().get("ueberspringen") == rel["version"]:
            return
        UpdateDialog(self.app, rel, self)

    def install(self, rel):
        if not can_self_update():
            messagebox.showinfo(T("ui.update.updates"), T("ui.update.this_kornverteilung_runs_from_source_code"), parent=self.app)
            webbrowser.open(rel["page"])
            return
        if self.app.geaendert():           # nur bei ungespeicherten Änderungen fragen
            ans = messagebox.askyesnocancel(
                T("ui.update.install_update"), T("ui.update.app_will_close_for_update_and"), parent=self.app)
            if ans is None:
                return
            if ans and not self.app.save():    # „Speichern unter“ abgebrochen oder Fehler
                return
        result = {}
        abbruch = threading.Event()
        fenster = UpdateFortschritt(self.app, rel["version"], abbruch.set)
        self.laeuft = True

        def progress(done, total):
            result["p"] = (done, total)

        def work():
            try:
                result["file"] = download_setup(rel, progress, abbruch)
            except Exception as e:  # noqa: BLE001
                result["err"] = e

        def show():
            if "p" in result:
                fenster.fortschritt(*result["p"])
            if th.is_alive():
                self.app.after(150, show)
            else:
                done()

        def done():
            if "err" in result:
                self.laeuft = False
            if isinstance(result.get("err"), Abgebrochen):
                fenster.destroy()
                self.app.status.set(T("ui.update.update_cancelled"))
                return
            if "err" in result:
                fenster.destroy()
                messagebox.showerror(T("ui.update.update"), T("ui.update.update_could_not_be_downloaded_fehler", fehler=result["err"]),
                                     parent=self.app)
                webbrowser.open(rel["page"])
                return
            fenster.installieren()
            try:
                subprocess.Popen(setup_command(result["file"]), close_fds=True)
            except OSError as e:
                self.laeuft = False
                fenster.destroy()
                messagebox.showerror(T("ui.update.update"), T("ui.update.update_could_not_be_downloaded_fehler", fehler=e),
                                     parent=self.app)
                return
            self.app.after(SCHLIESSEN_MS, self.app.destroy)     # Hinweis kurz stehen lassen

        th = threading.Thread(target=work, daemon=True)
        th.start()
        show()


SCHLIESSEN_MS = 1500


def _mb(n: int) -> str:
    from . import sprache
    t = f"{n / 1_000_000:.1f}"
    return t.replace(".", ",") if sprache.UI == "de" else t


class UpdateFortschritt(tk.Toplevel):
    """Fortschritt von der Update-Bestätigung bis zum Schließen der App: Download mit Balken und Abbrechen,
    dann der Hinweis, dass die App für die Installation schließt. Modal, damit keine Eingaben verloren gehen."""

    def __init__(self, app, version: str, abbrechen):
        super().__init__(app)
        self.title(T("ui.update.installing_update"))
        self.transient(app)
        self.resizable(False, False)
        self._abbrechen = abbrechen
        self._unbestimmt = False
        f = ttk.Frame(self, padding=16)
        f.pack(fill="both", expand=True)
        self.text = ttk.Label(f, text=T("ui.update.downloading_update_version_dialog", version=version),
                              font=("Segoe UI", 10, "bold"))
        self.text.pack(anchor="w")
        self.balken = ttk.Progressbar(f, length=380, mode="determinate", maximum=100)
        self.balken.pack(fill="x", pady=(10, 4))
        self.detail = ttk.Label(f, text=T("ui.update.connecting"))
        self.detail.pack(anchor="w")
        self.hinweis = ttk.Label(f, text=T("ui.update.app_closes_after_download"), wraplength=380, justify="left",
                                 foreground="#555")
        self.hinweis.pack(anchor="w", pady=(8, 10))
        self.knopf = ttk.Button(f, text=T("ui.update.cancel_download"), command=self._abbruch)
        self.knopf.pack(anchor="e")
        self.protocol("WM_DELETE_WINDOW", self._abbruch)
        self.update_idletasks()
        x = app.winfo_rootx() + (app.winfo_width() - self.winfo_reqwidth()) // 2
        y = app.winfo_rooty() + (app.winfo_height() - self.winfo_reqheight()) // 3
        self.geometry(f"+{max(x, 0)}+{max(y, 0)}")
        self.grab_set()
        self.focus_set()

    def fortschritt(self, geladen: int, gesamt: int):
        if gesamt:
            self.balken["value"] = min(100.0, geladen * 100 / gesamt)
            self.detail.configure(text=T("ui.update.downloaded_of_total", geladen=_mb(geladen), gesamt=_mb(gesamt),
                                         prozent=geladen * 100 // gesamt))
        else:                                   # Größe unbekannt: laufender Balken
            if not self._unbestimmt:
                self._unbestimmt = True
                self.balken.configure(mode="indeterminate")
                self.balken.start(15)
            self.detail.configure(text=T("ui.update.downloaded_mb", geladen=_mb(geladen)))

    def _abbruch(self):
        if str(self.knopf["state"]) == "disabled":
            return                              # Installation läuft: nicht mehr abbrechbar
        self.knopf.state(["disabled"])
        self.detail.configure(text=T("ui.update.cancelling"))
        self._abbrechen()

    def installieren(self):
        """Download fertig und geprüft: App schließt gleich für die Installation."""
        self.text.configure(text=T("ui.update.starting_installation"))
        self.balken.stop()
        self.balken.configure(mode="determinate", value=100)
        self.detail.configure(text=T("ui.update.download_verified"))
        self.hinweis.configure(text=T("ui.update.app_closes_now"))
        self.knopf.state(["disabled"])
        self.update_idletasks()


class UpdateDialog(tk.Toplevel):
    def __init__(self, app, rel, updater: Updater):
        super().__init__(app)
        self.title(T("ui.update.update_available"))
        self.transient(app)
        self.resizable(False, False)
        f = ttk.Frame(self, padding=12)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text=T("ui.update.kornverteilung_version_is_available_installed_installiert",
                            version=rel["version"], installiert=korn.__version__),
                  font=("Segoe UI", 10, "bold")).pack(anchor="w")
        if rel["notes"].strip():
            ttk.Label(f, text=T("ui.update.changes")).pack(anchor="w", pady=(8, 2))
            t = tk.Text(f, width=72, height=12, wrap="word", font=("Segoe UI", 9), relief="solid", borderwidth=1)
            t.insert("1.0", rel["notes"].strip())
            t.configure(state="disabled")
            t.pack(fill="both")
        auto = tk.BooleanVar(value=auto_check_enabled())
        ttk.Checkbutton(f, text=T("ui.update.check_for_updates_automatically_at_startup"), variable=auto,
                        command=lambda: set_auto_check(auto.get())).pack(anchor="w", pady=(8, 0))
        bb = ttk.Frame(f)
        bb.pack(fill="x", pady=(10, 0))
        can_auto = bool(rel.get("setup_url") and rel.get("sha_url"))
        b_now = ttk.Button(bb, text=T("ui.update.update_now"), command=lambda: (self.destroy(), updater.install(rel)))
        b_now.pack(side="left")
        if not can_auto:
            b_now.state(["disabled"])
        ttk.Button(bb, text=T("ui.update.open_release_page"), command=lambda: webbrowser.open(rel["page"])).pack(
            side="left", padx=6)
        ttk.Button(bb, text=T("ui.update.skip_this_version"),
                   command=lambda: (_store(ueberspringen=rel["version"]), self.destroy())).pack(side="right")
        ttk.Button(bb, text=T("ui.update.later"), command=self.destroy).pack(side="right", padx=6)
        self.bind("<Escape>", lambda e: self.destroy())
        self.grab_set()
