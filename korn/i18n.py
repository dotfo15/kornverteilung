"""Übersetzungen über Schlüssel (Slugs). Jeder Text hat einen englischen Slug „bereich.text“,
die Sprachen stehen gleichrangig in korn/sprachen/<code>.py (TEXTE: Slug -> Text).

    tr("common.curve_n", n=3)           -> "Kurve 3" / "Curve 3"   (aktuelle Sprache)
    tr("common.mixture", lang="en")     -> feste Sprache
    N_("curveform.linear_polyline")     -> markiert einen Slug, gibt ihn unverändert zurück (für Tabellen)
    with use("en"): ...                 -> Sprache für einen Block (z. B. Formblatt in der Sprache des Projekts)

Bereiche: Modul (mixture, sieve, sheet, report …), ui.<Reiter> für die Oberfläche, common für Texte,
die mehrere Module nutzen. Fehlt ein Slug in einer Sprache, gilt der deutsche Text, fehlt er ganz, der Slug.
tests/test_sprachen.py prüft, dass jeder mit tr/N_/T verwendete Slug in allen Sprachen steht, mit
denselben Platzhaltern.

Eine weitere Sprache: korn/sprachen/<code>.py mit allen Slugs anlegen, in SPRACHEN und katalog() eintragen.
"""
from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar

SPRACHEN = {"de": "Deutsch", "en": "English"}
STANDARD = "de"

_aktuell: ContextVar[str] = ContextVar("sprache", default=STANDARD)
_kataloge: dict[str, dict[str, str]] = {}


def sprache_ok(code) -> str:
    return code if code in SPRACHEN else STANDARD


def current() -> str:
    return _aktuell.get()


def set_lang(code: str) -> None:
    _aktuell.set(sprache_ok(code))


@contextmanager
def use(code: str | None):
    token = _aktuell.set(sprache_ok(code))
    try:
        yield
    finally:
        _aktuell.reset(token)


def katalog(code: str) -> dict[str, str]:
    """TEXTE aus korn/sprachen/<code>.py (beim ersten Gebrauch geladen)."""
    code = sprache_ok(code)
    if code not in _kataloge:
        # ausdrücklich importiert, damit PyInstaller die Kataloge mitnimmt
        if code == "en":
            from .sprachen.en import TEXTE
        else:
            from .sprachen.de import TEXTE
        _kataloge[code] = TEXTE
    return _kataloge[code]


def tr(slug: str, /, lang: str | None = None, **kw) -> str:
    code = sprache_ok(lang) if lang else current()
    out = katalog(code).get(slug)
    if out is None:
        out = katalog(STANDARD).get(slug, slug)
    return out.format(**kw) if kw else out


def N_(slug: str) -> str:
    return slug


def dezimal() -> str:
    """Dezimalzeichen der aktuellen Sprache."""
    return "," if current() == "de" else "."
