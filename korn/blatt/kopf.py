"""Kopf des Formblatts: Logo, Angaben links, Titel Mitte, Entnahme rechts (laborkern.blatt.kopf)."""
from __future__ import annotations

from laborkern.blatt.kopf import META_LEFT, META_RIGHT, draw_header as _draw_header

from ..i18n import tr
from .layout import SEITE, X0, X1, Y0, YH

__all__ = ["META_LEFT", "META_RIGHT", "auto_title", "draw_header"]


def auto_title(project, results) -> str:
    t = project.get("meta", {}).get("titel")
    if t:
        return t
    if any(r and r.sed_rows for r in results):
        return tr("sheet.sieve_sedimentation_analysis")
    if any(k.get("siebung", {}).get("nass") for k in project.get("kurven", [])):
        return tr("sheet.wet_dry_sieving")
    return tr("common.dry_sieving")


def draw_header(fig, project: dict, results: list) -> None:
    _draw_header(fig, SEITE, project, tr("common.determination_of_particle_size_distribution"),
                 auto_title(project, results), tr("common.according_to_din_en_iso_17892"), X0, X1, Y0, YH)
