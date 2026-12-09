"""Update-Hilfen ohne Netz: Versionen, Token-Quellen, Installationsbefehl, Prüfsumme."""
from __future__ import annotations

import hashlib
import io
from pathlib import Path

import pytest

from gui import update


@pytest.mark.parametrize("text, erwartet", [("v0.2.0", (0, 2, 0)), ("0.10", (0, 10)), ("x1", None), ("", None)])
def test_parse_version(text, erwartet):
    assert update.parse_version(text) == erwartet


@pytest.mark.parametrize("remote, local, neuer", [
    ("v0.2.1", "0.2.0", True), ("0.10.0", "0.9.9", True), ("0.2", "0.2.0", False),
    ("0.2.0", "0.2.0", False), ("0.1.9", "0.2.0", False), ("unsinn", "0.2.0", False),
])
def test_is_newer(remote, local, neuer):
    assert update.is_newer(remote, local) is neuer


def test_token_aus_umgebung_vor_env_datei(monkeypatch, tmp_path):
    env = update.einstellungen.SETTINGS.parent / ".env"
    env.parent.mkdir(parents=True)
    env.write_text("# Kommentar\nexport KORNVERTEILUNG_GITHUB_TOKEN='aus-datei'\n", encoding="utf-8")
    monkeypatch.setattr(update, "env_files", lambda: [env])
    assert update.github_token() == "aus-datei"
    monkeypatch.setenv("KORNVERTEILUNG_GITHUB_TOKEN", "aus-umgebung")
    assert update.github_token() == "aus-umgebung"


def test_kein_token(monkeypatch, tmp_path):
    monkeypatch.setattr(update, "env_files", lambda: [tmp_path / "fehlt.env"])
    assert update.github_token() is None


def test_token_nur_an_api(monkeypatch):
    monkeypatch.setenv("KORNVERTEILUNG_GITHUB_TOKEN", "geheim")
    seen = []
    monkeypatch.setattr(update._OPENER, "open", lambda req, timeout=None: seen.append(req))
    update._open(update.LATEST_URL, "x")
    update._open("https://example.com/datei", "x")
    assert seen[0].get_header("Authorization") == "Bearer geheim"
    assert seen[1].get_header("Authorization") is None


def test_setup_befehl():
    cmd = update.setup_command(Path("setup.exe"), Path.home() / "AppData" / "Kornverteilung.exe")
    assert "/UPDATE=1" in cmd and "/CURRENTUSER" in cmd and "/SILENT" in cmd
    assert update.setup_command(Path("setup.exe"), Path("C:/Program Files/K/K.exe"))[-1] == "/ALLUSERS"


class _Resp(io.BytesIO):
    headers = {}

    def __enter__(self):
        return self

    def __exit__(self, *a):
        pass


def _fake_net(monkeypatch, files):
    monkeypatch.setattr(update, "_get", lambda url, accept="": files[url])
    monkeypatch.setattr(update, "_open", lambda url, accept: _Resp(files[url]))


def test_download_prueft_sha256(monkeypatch):
    data = b"setup-bytes"
    rel = {"version": "9.9.9", "setup_url": "s", "sha_url": "h"}
    _fake_net(monkeypatch, {"s": data, "h": (hashlib.sha256(data).hexdigest() + "  setup.exe").encode()})
    path = update.download_setup(rel)
    assert path.read_bytes() == data
    path.unlink()


def test_download_falsche_pruefsumme(monkeypatch):
    rel = {"version": "9.9.9", "setup_url": "s", "sha_url": "h"}
    _fake_net(monkeypatch, {"s": b"manipuliert", "h": hashlib.sha256(b"original").hexdigest().encode()})
    with pytest.raises(ValueError, match="Prüfsumme"):
        update.download_setup(rel)


def test_fremde_download_links_verworfen(monkeypatch):
    import json
    body = {"tag_name": "v9.9.9", "assets": [
        {"name": "Kornverteilung-Setup-9.9.9.exe", "browser_download_url": "https://evil.example/setup.exe"},
        {"name": "Kornverteilung-Setup-9.9.9.exe.sha256",
         "browser_download_url": update.DOWNLOAD_PREFIX + "v9.9.9/Kornverteilung-Setup-9.9.9.exe.sha256"}]}
    monkeypatch.setattr(update, "_get", lambda url, accept="": json.dumps(body).encode())
    rel = update.latest_release()
    assert rel["version"] == "9.9.9" and rel["setup_url"] is None and rel["sha_url"]


def test_einstellungen_im_tmp():
    """Sicherheitsnetz: die Tests schreiben nicht in die echte Einstellungsdatei."""
    update.set_auto_check(False)
    assert not update.auto_check_enabled()
    assert "pytest" in str(update.einstellungen.SETTINGS).lower() or "tmp" in str(update.einstellungen.SETTINGS).lower()


def test_download_abbrechen(monkeypatch):
    """Abbrechen während des Downloads: Abgebrochen, keine halbe Datei bleibt liegen."""
    import threading
    data = b"x" * (1 << 18)
    rel = {"version": "9.9.9", "setup_url": "s", "sha_url": "h"}
    _fake_net(monkeypatch, {"s": data, "h": hashlib.sha256(data).hexdigest().encode()})
    abbruch = threading.Event()
    stand = []

    def progress(done, total):
        stand.append(done)
        abbruch.set()                          # nach dem ersten Block abbrechen

    angelegt = []
    real = update.tempfile.mkdtemp
    monkeypatch.setattr(update.tempfile, "mkdtemp", lambda **kw: angelegt.append(real(**kw)) or angelegt[-1])
    with pytest.raises(update.Abgebrochen):
        update.download_setup(rel, progress, abbruch)
    assert stand == [1 << 16]
    assert not list(Path(angelegt[0]).iterdir())


def test_download_meldet_fortschritt(monkeypatch):
    data = b"y" * 200_000
    rel = {"version": "9.9.9", "setup_url": "s", "sha_url": "h"}
    _fake_net(monkeypatch, {"s": data, "h": hashlib.sha256(data).hexdigest().encode()})
    stand = []
    path = update.download_setup(rel, lambda d, t: stand.append((d, t)))
    assert stand[-1][0] == len(data) and all(b > a for (a, _), (b, _) in zip(stand, stand[1:]))
    path.unlink()
