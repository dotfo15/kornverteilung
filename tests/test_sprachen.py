"""Übersetzungen: jeder markierte Text hat eine englische Fassung mit denselben Platzhaltern."""
from __future__ import annotations

import ast
import string
from pathlib import Path

import pytest

from korn import i18n
from korn.sprachen.en import TEXTE

ROOT = Path(__file__).resolve().parent.parent
MARKER = {"tr", "N_", "T"}


def markierte_texte():
    out = []
    for f in sorted([*ROOT.glob("korn/**/*.py"), *ROOT.glob("gui/**/*.py")]):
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


def test_alle_markierten_texte_uebersetzt():
    fehlt = [f"{wo}: {t!r}" for wo, t in markierte_texte() if t not in TEXTE]
    assert not fehlt, "ohne englische Übersetzung:\n" + "\n".join(fehlt)


@pytest.mark.parametrize("de,en", sorted(TEXTE.items()))
def test_platzhalter_gleich(de, en):
    assert platzhalter(de) == platzhalter(en)


def test_tr_und_use():
    assert i18n.tr("gibt es nicht") == "gibt es nicht"
    assert i18n.current() == "de"
    with i18n.use("en"):
        assert i18n.current() == "en" and i18n.dezimal() == "."
        with i18n.use("xx"):
            assert i18n.current() == "de"
    assert i18n.current() == "de" and i18n.dezimal() == ","
