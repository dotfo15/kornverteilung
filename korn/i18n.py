"""Übersetzungen. Quelltext ist Deutsch; der deutsche Text ist zugleich der Schlüssel.

    tr("Kurve {n}", n=3)        -> "Kurve 3" / "Curve 3"   (aktuelle Sprache)
    tr("Kurve", lang="en")      -> feste Sprache
    N_("linear (Polygonzug)")   -> markiert einen Text für die Übersetzung, gibt ihn unverändert zurück
    with use("en"): ...         -> Sprache für einen Block (z. B. Formblatt in der Sprache des Projekts)

Fehlt eine Übersetzung, erscheint der deutsche Text. tests/test_sprachen.py prüft, dass jeder mit
tr/N_/T markierte Text im englischen Katalog steht.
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
    if code not in _kataloge:
        if code == "en":
            from .sprachen.en import TEXTE
            _kataloge[code] = TEXTE
        else:
            _kataloge[code] = {}
    return _kataloge[code]


def tr(text: str, /, lang: str | None = None, **kw) -> str:
    code = sprache_ok(lang) if lang else current()
    out = text if code == STANDARD else katalog(code).get(text, text)
    return out.format(**kw) if kw else out


def N_(text: str) -> str:
    return text


def dezimal() -> str:
    """Dezimalzeichen der aktuellen Sprache."""
    return "," if current() == "de" else "."
