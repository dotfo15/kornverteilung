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
            hint = "" if github_token() else " " + T("Ohne Token sind nur öffentliche Releases sichtbar.")
            raise NoRelease(T("Kein Release gefunden oder kein Zugriff (HTTP {code}).", code=e.code) + hint) from e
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


def download_setup(rel: dict, progress=None) -> Path:
    """Setup laden und mit der veröffentlichten SHA-256-Prüfsumme vergleichen."""
    if not rel.get("setup_url") or not rel.get("sha_url"):
        raise ValueError(T("Das Release enthält kein Setup mit Prüfsumme."))
    expected = _get(rel["sha_url"], "application/octet-stream").decode("ascii", "replace").split()[0].lower()
    if not re.fullmatch(r"[0-9a-f]{64}", expected):
        raise ValueError(T("Die Prüfsummendatei ist ungültig."))
    target = Path(tempfile.mkdtemp(prefix="kornverteilung-update-")) / SETUP_NAME.format(version=rel["version"])
    h = hashlib.sha256()
    with _open(rel["setup_url"], "application/octet-stream") as r, open(target, "wb") as f:
        total = int(r.headers.get("Content-Length") or 0)
        done = 0
        while chunk := r.read(1 << 16):
            f.write(chunk)
            h.update(chunk)
            done += len(chunk)
            if progress:
                progress(done, total)
    if h.hexdigest() != expected:
        target.unlink(missing_ok=True)
        raise ValueError(T("Die Prüfsumme des geladenen Setups stimmt nicht. Das Update wurde nicht installiert."))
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
                msg = (str(e) + "\n\n" + T("Ist das Repository noch privat, sind Updates erst nach der "
                                            "Veröffentlichung sichtbar.")) if isinstance(e, NoRelease) \
                    else T("Keine Verbindung zu GitHub:\n{fehler}", fehler=e)
                messagebox.showinfo(T("Updates"), msg, parent=self.app)
            return
        _store(zuletzt_geprueft=dt.datetime.now().isoformat(timespec="seconds"))
        rel = result["rel"]
        if not is_newer(rel["version"]):
            if manual:
                messagebox.showinfo(T("Updates"), T("Kornverteilung {version} ist aktuell.", version=korn.__version__),
                                    parent=self.app)
            return
        if not manual and _state().get("ueberspringen") == rel["version"]:
            return
        UpdateDialog(self.app, rel, self)

    def install(self, rel):
        if not can_self_update():
            messagebox.showinfo(T("Updates"), T("Diese Kornverteilung läuft aus dem Quellcode und kann sich nicht "
                                                "selbst aktualisieren. Die Release-Seite wird geöffnet."), parent=self.app)
            webbrowser.open(rel["page"])
            return
        ans = messagebox.askyesnocancel(
            T("Update installieren"), T("Die App wird für das Update geschlossen und danach neu gestartet.\n\n"
                                        "Vorher das aktuelle Projekt speichern?"), parent=self.app)
        if ans is None:
            return
        if ans:
            self.app.save()
            if self.app.path is None:      # „Speichern unter“ abgebrochen
                return
        status = self.app.status
        result = {}

        def progress(done, total):
            result["p"] = (done, total)

        def work():
            try:
                result["file"] = download_setup(rel, progress)
            except Exception as e:  # noqa: BLE001
                result["err"] = e

        def show():
            if "p" in result:
                d, t = result["p"]
                status.set(T("Update {version} wird geladen …", version=rel["version"])
                           + f" {d * 100 // t if t else d // 1_000_000} {'%' if t else 'MB'}")
            if th.is_alive():
                self.app.after(300, show)
            else:
                done()

        def done():
            if "err" in result:
                status.set("")
                messagebox.showerror(T("Update"), T("Das Update konnte nicht geladen werden:\n{fehler}\n\n"
                                                    "Die Release-Seite wird geöffnet.", fehler=result["err"]),
                                     parent=self.app)
                webbrowser.open(rel["page"])
                return
            status.set(T("Update {version} wird installiert …", version=rel["version"]))
            subprocess.Popen(setup_command(result["file"]), close_fds=True)
            self.app.after(500, self.app.destroy)

        th = threading.Thread(target=work, daemon=True)
        th.start()
        show()


class UpdateDialog(tk.Toplevel):
    def __init__(self, app, rel, updater: Updater):
        super().__init__(app)
        self.title(T("Update verfügbar"))
        self.transient(app)
        self.resizable(False, False)
        f = ttk.Frame(self, padding=12)
        f.pack(fill="both", expand=True)
        ttk.Label(f, text=T("Kornverteilung {version} ist verfügbar (installiert: {installiert}).",
                            version=rel["version"], installiert=korn.__version__),
                  font=("Segoe UI", 10, "bold")).pack(anchor="w")
        if rel["notes"].strip():
            ttk.Label(f, text=T("Änderungen:")).pack(anchor="w", pady=(8, 2))
            t = tk.Text(f, width=72, height=12, wrap="word", font=("Segoe UI", 9), relief="solid", borderwidth=1)
            t.insert("1.0", rel["notes"].strip())
            t.configure(state="disabled")
            t.pack(fill="both")
        auto = tk.BooleanVar(value=auto_check_enabled())
        ttk.Checkbutton(f, text=T("Beim Start automatisch nach Updates suchen"), variable=auto,
                        command=lambda: set_auto_check(auto.get())).pack(anchor="w", pady=(8, 0))
        bb = ttk.Frame(f)
        bb.pack(fill="x", pady=(10, 0))
        can_auto = bool(rel.get("setup_url") and rel.get("sha_url"))
        b_now = ttk.Button(bb, text=T("Jetzt aktualisieren"), command=lambda: (self.destroy(), updater.install(rel)))
        b_now.pack(side="left")
        if not can_auto:
            b_now.state(["disabled"])
        ttk.Button(bb, text=T("Release-Seite öffnen"), command=lambda: webbrowser.open(rel["page"])).pack(
            side="left", padx=6)
        ttk.Button(bb, text=T("Diese Version überspringen"),
                   command=lambda: (_store(ueberspringen=rel["version"]), self.destroy())).pack(side="right")
        ttk.Button(bb, text=T("Später"), command=self.destroy).pack(side="right", padx=6)
        self.bind("<Escape>", lambda e: self.destroy())
        self.grab_set()
