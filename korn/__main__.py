"""Kommandozeile:  uv run python -m korn projekt.korn [ausgabe.pdf]"""
import sys
from pathlib import Path

from .berechnung import calc_all
from .export import export_pdf
from .projekt import load_project
from .protokoll import report_lines


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2:
        sys.exit("Aufruf: uv run python -m korn projekt.korn [ausgabe.pdf]")
    src = Path(sys.argv[1])
    proj = load_project(src)
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else src.with_suffix(".pdf")
    export_pdf(out, proj)
    print("\n".join(report_lines(proj, calc_all(proj))))
    print(f"\n-> {out}")


if __name__ == "__main__":
    main()
