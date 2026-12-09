"""Baut das Setup:  uv run installer/build.py

1. PyInstaller bündelt die App nach dist/Kornverteilung/ (Python und alle Bibliotheken inklusive).
2. Inno Setup macht daraus dist/Kornverteilung-Setup-<Version>.exe
   (Startmenü, optional Desktop-Symbol, .korn-Verknüpfung, Deinstallation).
Die Version steht in korn/version.py (und muss in pyproject.toml gleich sein).
"""
import os
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HERE = ROOT / "installer"


def find_iscc() -> Path:
    found = shutil.which("iscc")
    candidates = [Path(found)] if found else []
    for base in (os.environ.get("LOCALAPPDATA", "") + r"\Programs", os.environ.get("ProgramFiles(x86)", ""),
                 os.environ.get("ProgramFiles", "")):
        candidates.append(Path(base) / "Inno Setup 6" / "ISCC.exe")
    for c in candidates:
        if c.is_file():
            return c
    sys.exit("Inno Setup 6 nicht gefunden. Installieren mit:  winget install JRSoftware.InnoSetup --scope user")


def main() -> None:
    sys.path.insert(0, str(ROOT))
    from korn.version import __version__ as version
    py_version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    if py_version != version:
        sys.exit(f"Version uneinheitlich: korn/version.py {version}, pyproject.toml {py_version}")
    iscc = find_iscc()
    print(f"== PyInstaller (Version {version})")
    subprocess.run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean",
                    "--distpath", str(ROOT / "dist"), "--workpath", str(ROOT / "build"),
                    str(HERE / "kornverteilung.spec")], cwd=ROOT, check=True)
    print("== Inno Setup")
    # Windows-Dateiversion nur aus Zahlen (Vorabversion 0.5.0b1 -> 0.5.0)
    file_version = re.match(r"\d+(?:\.\d+)*", version).group(0)
    subprocess.run([str(iscc), f"/DAppVersion={version}", f"/DAppFileVersion={file_version}", "/Q",
                    str(HERE / "kornverteilung.iss")],
                   cwd=HERE, check=True)
    print(f"\n-> {ROOT / 'dist' / f'Kornverteilung-Setup-{version}.exe'}")


if __name__ == "__main__":
    main()
