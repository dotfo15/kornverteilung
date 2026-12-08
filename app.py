"""Korngrößenverteilung mit Live-Vorschau.   Start:  uv run app.py [projekt.korn]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

if sys.platform == "win32":
    # eigene App-ID, damit Windows in der Taskleiste unser Symbol statt des Python-Symbols zeigt
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Kornverteilung.DIN-EN-ISO-17892-4")
    except Exception:  # noqa: BLE001
        pass

from gui import App  # noqa: E402

if __name__ == "__main__":
    App(Path(sys.argv[1]) if len(sys.argv) > 1 else None).mainloop()
