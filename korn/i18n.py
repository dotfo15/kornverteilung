"""Übersetzungen über Schlüssel (Slugs), siehe laborkern.i18n. Die Texte von Kornverteilung stehen in
korn/sprachen/<code>.py (TEXTE: Slug -> Text) und ergänzen die Texte von laborkern.

    tr("common.curve_n", n=3)           -> "Kurve 3" / "Curve 3"   (aktuelle Sprache)
    tr("common.mixture", lang="en")     -> feste Sprache
    N_("curveform.linear_polyline")     -> markiert einen Slug, gibt ihn unverändert zurück (für Tabellen)
    with use("en"): ...                 -> Sprache für einen Block (z. B. Formblatt in der Sprache des Projekts)

Bereiche: Modul (mixture, sieve, sheet, report …), ui.<Reiter> für die Oberfläche, common für Texte,
die mehrere Module nutzen. tests/test_sprachen.py prüft, dass jeder mit tr/N_/T verwendete Slug in allen
Sprachen steht, mit denselben Platzhaltern.
"""
from __future__ import annotations

from laborkern.i18n import (SPRACHEN, STANDARD, N_, current, dezimal, katalog, kataloge_anmelden, set_lang,
                            sprache_ok, tr, use)


def eigener_katalog(code: str) -> dict[str, str]:
    """Nur die Texte von Kornverteilung (ausdrücklich importiert, damit PyInstaller die Kataloge mitnimmt)."""
    if code == "en":
        from .sprachen.en import TEXTE
    else:
        from .sprachen.de import TEXTE
    return TEXTE


kataloge_anmelden(eigener_katalog)

__all__ = ["SPRACHEN", "STANDARD", "N_", "current", "dezimal", "eigener_katalog", "katalog", "set_lang",
           "sprache_ok", "tr", "use"]
