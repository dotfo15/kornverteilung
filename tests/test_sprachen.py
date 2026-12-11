"""Übersetzungen: jeder verwendete Slug steht in allen Sprachen (Kornverteilung oder laborkern), mit denselben
Platzhaltern; die eigenen Kataloge enthalten nur genutzte Slugs."""
from __future__ import annotations

import ast
import re
import string
from pathlib import Path

import pytest

from korn import i18n

ROOT = Path(__file__).resolve().parent.parent
MARKER = {"tr", "N_", "T"}
SLUG = re.compile(r"^[a-z][a-z0-9_]*(\.[a-z0-9_]+)+$")
KATALOGE = {code: i18n.katalog(code) for code in i18n.SPRACHEN}          # mit den Texten von laborkern
EIGENE = {code: i18n.eigener_katalog(code) for code in i18n.SPRACHEN}


def markierte_slugs():
    out = []
    for f in sorted([*ROOT.glob("korn/**/*.py"), *ROOT.glob("gui/**/*.py"), *ROOT.glob("korn_mcp/**/*.py")]):
        tree = ast.parse(f.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if (isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant)
                    and isinstance(node.args[0].value, str)):
                name = node.func.id if isinstance(node.func, ast.Name) else getattr(node.func, "attr", None)
                if name in MARKER:
                    out.append((f"{f.relative_to(ROOT)}:{node.lineno}", node.args[0].value))
    return out


def platzhalter(s):
    return sorted(name for _, name, _, _ in string.Formatter().parse(s) if name)


def test_markierte_texte_sind_slugs():
    falsch = [f"{wo}: {s!r}" for wo, s in markierte_slugs() if not SLUG.match(s)]
    assert not falsch, "kein Slug (bereich.text):\n" + "\n".join(falsch)


@pytest.mark.parametrize("code", sorted(i18n.SPRACHEN))
def test_alle_slugs_im_katalog(code):
    fehlt = [f"{wo}: {s}" for wo, s in markierte_slugs() if s not in KATALOGE[code]]
    assert not fehlt, f"fehlt in korn/sprachen/{code}.py (oder laborkern):\n" + "\n".join(fehlt)


def test_kataloge_haben_dieselben_slugs():
    basis = set(EIGENE[i18n.STANDARD])
    for code, kat in EIGENE.items():
        assert set(kat) == basis, (code, sorted(set(kat) ^ basis)[:20])
    assert all(SLUG.match(s) for s in basis)


def test_keine_ungenutzten_slugs():
    genutzt = {s for _, s in markierte_slugs()}
    assert not sorted(set(EIGENE[i18n.STANDARD]) - genutzt)


@pytest.mark.parametrize("slug", sorted(KATALOGE[i18n.STANDARD]))
def test_platzhalter_gleich(slug):
    erwartet = platzhalter(KATALOGE[i18n.STANDARD][slug])
    for code, kat in KATALOGE.items():
        assert platzhalter(kat[slug]) == erwartet, code


def test_tr_und_use():
    assert i18n.tr("gibt.es_nicht") == "gibt.es_nicht"
    assert i18n.tr("common.curve_n", n=3) == "Kurve 3"
    assert i18n.tr("common.curve_n", lang="en", n=3) == "Curve 3"
    assert i18n.current() == "de"
    with i18n.use("en"):
        assert i18n.current() == "en" and i18n.dezimal() == "."
        assert i18n.tr("common.mixture") == "Mixture"
        with i18n.use("xx"):
            assert i18n.current() == "de"
    assert i18n.current() == "de" and i18n.dezimal() == ","


def test_keine_doppelten_texte_mit_laborkern():
    """Texte von laborkern stehen nicht noch einmal in den eigenen Katalogen (sie würden sie verdecken)."""
    from laborkern.sprachen import de
    assert not sorted(set(EIGENE[i18n.STANDARD]) & set(de.TEXTE))
