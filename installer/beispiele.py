"""Beispiel-Formblatt neu erzeugen oder prüfen: beispiel.pdf und beispiel.png aus beispiel.korn.

    uv run installer/beispiele.py            # neu erzeugen
    uv run installer/beispiele.py --pruefen  # nur prüfen (Exitcode 1, wenn veraltet)

Die Tests (tests/test_beispiele.py) prüfen dasselbe; da der Release-Workflow vorher alle Tests laufen lässt,
kommt kein Release mit veralteten Beispielen zustande. Veraltet heißt: mit einer anderen Programmversion erzeugt
oder mit anderen Daten als beispiel.korn.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import korn  # noqa: E402
from korn.einbetten import projekt_aus_export  # noqa: E402

QUELLE = ROOT / "beispiel.korn"
AUSGABEN = (ROOT / "beispiel.pdf", ROOT / "beispiel.png")
_OHNE = ("programmversion", "format")


def _daten(p: dict) -> dict:
    return {k: v for k, v in p.items() if k not in _OHNE}


def veraltet() -> list[str]:
    """Gründe, warum die Beispiele neu erzeugt werden müssen (leer: aktuell)."""
    soll = _daten(korn.load_project(QUELLE))
    gruende = []
    for f in AUSGABEN:
        if not f.exists():
            gruende.append(f"{f.name} fehlt")
            continue
        p = projekt_aus_export(f)
        if p is None:
            gruende.append(f"{f.name} enthält kein Projekt")
        elif p.get("programmversion") != korn.__version__:
            gruende.append(f"{f.name} stammt von Version {p.get('programmversion')}, aktuell {korn.__version__}")
        elif _daten(p) != soll:
            gruende.append(f"{f.name} passt nicht zu {QUELLE.name}")
    return gruende


def erzeugen() -> None:
    proj = korn.load_project(QUELLE)
    korn.export_pdf(AUSGABEN[0], proj)
    korn.export_png(AUSGABEN[1], proj)


def main() -> int:
    if "--pruefen" in sys.argv[1:]:
        gruende = veraltet()
        for g in gruende:
            print(g)
        if gruende:
            print("-> uv run installer/beispiele.py")
        return 1 if gruende else 0
    erzeugen()
    print("\n".join(f"-> {f.name}" for f in AUSGABEN))
    return 0


if __name__ == "__main__":
    sys.exit(main())
