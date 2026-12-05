"""Ventanas de ``permite_jugar`` (D.MOMENTOS).

La continua ``permite_jugar`` habilita una ventana extra para JUGAR cartas de
un tipo desde la Mano. ``vigilia_oponente`` es la ventana que se abre al
comienzo de la Vigilia del rival del controlador de la fuente; el motor ya la
reconoce como momento de carta (``MOMENTOS_DE_VENTANA_RIVAL``), y este modulo
fija la aceptacion (valido), el rechazo de ventanas desconocidas (invalido) y
el borde de un tipo no jugable por esta via.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.engine.continuas import Aura, _aplicar_efecto  # noqa: E402


def _aura() -> Aura:
    return Aura(clave="test", fuente_uid=1, jugador=0, texto="")


class PermiteJugarVentanas(unittest.TestCase):
    def test_acepta_vigilia_oponente(self):
        aura = _aura()
        _aplicar_efecto(aura, {
            "tipo": "permite_jugar",
            "carta_tipo": "arma",
            "ventana": "vigilia_oponente",
        })
        self.assertEqual(aura.permite_jugar,
                         [{"tipo": "arma", "ventana": "vigilia_oponente"}])

    def test_rechaza_ventana_desconocida(self):
        aura = _aura()
        _aplicar_efecto(aura, {
            "tipo": "permite_jugar",
            "carta_tipo": "arma",
            "ventana": "ventana_inventada",
        })
        self.assertEqual(aura.permite_jugar, [])

    def test_rechaza_tipo_no_jugable_por_esta_via(self):
        aura = _aura()
        _aplicar_efecto(aura, {
            "tipo": "permite_jugar",
            "carta_tipo": "oro",
            "ventana": "vigilia_oponente",
        })
        self.assertEqual(aura.permite_jugar, [])


if __name__ == "__main__":
    unittest.main()
