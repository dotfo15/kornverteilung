# PyInstaller: bündelt app.py mit Python und allen Bibliotheken nach dist/Kornverteilung/,
# dazu den MCP-Server als Konsolenprogramm Kornverteilung-MCP.exe (stdio; die App-exe hat keine Konsole).
# Wird von installer/build.py aufgerufen (Arbeitsordner = Projektordner).
from pathlib import Path

from PyInstaller.utils.win32.versioninfo import (FixedFileInfo, StringFileInfo, StringStruct, StringTable,
                                                 VarFileInfo, VarStruct, VSVersionInfo)

ROOT = Path(SPECPATH).parent
VERSION = {}
VERSION["__file__"] = str(ROOT / "korn" / "version.py")
exec((ROOT / "korn" / "version.py").read_text(encoding="utf-8"), VERSION)
VERSION = VERSION["__version__"]
# Dateiversion nur aus Zahlen: 0.5.0b1 (Vorabversion) -> 0.5.0.0
import re as _re
_zahlen = _re.match(r"\d+(?:\.\d+)*", VERSION).group(0).split(".")
_v = tuple(int(x) for x in _zahlen) + (0,) * (4 - len(_zahlen))
VERSION_INFO = VSVersionInfo(
    ffi=FixedFileInfo(filevers=_v, prodvers=_v),
    kids=[StringFileInfo([StringTable("040704B0", [
        StringStruct("FileDescription", "Kornverteilung nach DIN EN ISO 17892-4"),
        StringStruct("ProductName", "Kornverteilung"),
        StringStruct("FileVersion", VERSION),
        StringStruct("ProductVersion", VERSION),
        StringStruct("OriginalFilename", "Kornverteilung.exe"),
    ])]), VarFileInfo([VarStruct("Translation", [0x0407, 1200])])],
)

a = Analysis(
    [str(ROOT / "app.py")],
    pathex=[str(ROOT)],
    datas=[(str(ROOT / "assets" / "icon.ico"), "assets"), (str(ROOT / "assets" / "icon.png"), "assets")],
    hiddenimports=["pymupdf"],
    excludes=["matplotlib.backends.backend_qtagg", "matplotlib.backends.backend_qt", "PyQt5", "PyQt6",
              "PySide2", "PySide6", "IPython", "pytest"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="Kornverteilung",
    console=False,
    icon=str(ROOT / "assets" / "icon.ico"),
    version=VERSION_INFO,
    upx=False,
)

# MCP-Server: eigene Analyse (mcp, pydantic, anyio …), gleiche Bibliotheken im selben Ordner
m = Analysis(
    [str(ROOT / "korn_mcp" / "__main__.py")],
    pathex=[str(ROOT)],
    # Version für die Serverangaben, englischer Katalog für die Meldungen (beides ohne „import korn“)
    datas=[(str(ROOT / "korn" / "version.py"), "korn"), (str(ROOT / "korn" / "sprachen" / "en.py"), "korn/sprachen")],
    hiddenimports=["korn_mcp.server"],
    excludes=["tkinter", "matplotlib", "PyQt5", "PyQt6", "PySide2", "PySide6", "IPython", "pytest"],
    noarchive=False,
)
mcp_exe = EXE(
    PYZ(m.pure),
    m.scripts,
    [],
    exclude_binaries=True,
    name="Kornverteilung-MCP",
    console=True,
    icon=str(ROOT / "assets" / "icon.ico"),
    version=VERSION_INFO,
    upx=False,
)
coll = COLLECT(exe, a.binaries, a.datas, mcp_exe, m.binaries, m.datas, name="Kornverteilung", upx=False)
