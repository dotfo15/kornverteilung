"""Englisch. Zusammengesetzt aus dem Katalog für Formblatt/Protokoll/Meldungen und dem für die Oberfläche."""
from .en_ausgabe import TEXTE as _AUSGABE
from .en_oberflaeche import TEXTE as _OBERFLAECHE

TEXTE = {**_AUSGABE, **_OBERFLAECHE}
