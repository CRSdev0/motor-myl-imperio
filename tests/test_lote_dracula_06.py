"""Lote 5 de la edicion Dracula: dos Oros completados con primitivas vigentes.

* #1134 TETRAMORFO — ETB Roba una; una vez por turno Destierra una carta del
  Cementerio para silenciar una carta no Oro y todas sus copias hasta la Fase
  Final.
* #1197 DIADEMA CELESTIAL — ETB muestra un Aliado y un Talisman; los Aliados
  propios bloqueadores ganan 1 de Fuerza y los oponentes pierden Imbloqueable.

Interpretacion conservadora (texto literal), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, activar_dracula, colocar_dracula,
    def_de_dracula, neutralizar_dracula, partida_dracula, poner_oro_dracula,
    relleno_dracula, responder_dracula, uids,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_IMBLOQUEABLE  # noqa: E402

P0, P1 = 0, 1

ALIADO = 1149          # Sir Persival, Aliado normal (coste 3)
ALIADO2 = 1152         # Duque Godofredo (coste 2)
TALISMAN = 1164
ORO = 1129


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


class Tetramorfo1134(PlantillaDracula):
    def test_c1134_entrada_del_catalogo(self):
        e = self.assert_entrada(1134, completo_carta=True)
        self.assertEqual(e["programa"][0]["pasos"][0],
                         {"v": "robar", "params": {"n": 1}})
        act = e["activadas"][0]
        self.assertEqual(act["coste"]["accion"], "desterrar")
        self.assertEqual(act["coste"]["zona"], "cementerio")
        paso = act["programa"][0]
        self.assertEqual(paso["v"], "perder_habilidad")
        self.assertTrue(paso["params"]["copias"])

    def test_c1134_etb_roba_una(self):
        g = partida_dracula(113401)
        con_castillo(g, P0, 4, excluir=(1134,))
        oro = colocar_dracula(g, P0, 1134, Zone.MANO)
        poner_oro_dracula(g, oro)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)

    def test_c1134_desterrar_del_cementerio_silencia_y_copia(self):
        g = partida_dracula(113402)
        oro = colocar_dracula(g, P0, 1134, Zone.RESERVA_ORO)
        victima = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        copia = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        coste = relleno_dracula(g, P0, Zone.CEMENTERIO, 1, excluir=(1134,))
        activar_dracula(g, oro, 0, victima.uid, coste[0].uid)
        self.assertIs(coste[0].zona, Zone.DESTIERRO)
        self.assertTrue(C.silenciada(g, victima))
        self.assertTrue(C.silenciada(g, copia))

    def test_c1134_no_puede_elegir_un_oro(self):
        g = partida_dracula(113403)
        colocar_dracula(g, P0, 1134, Zone.RESERVA_ORO)
        poner(g, P1, ORO, Zone.RESERVA_ORO)
        # Sin candidata no Oro no se ofrece la activada.
        from plantilla_dracula import activaciones_dracula
        self.assertEqual(
            activaciones_dracula(g, colocar_dracula(
                g, P0, 1134, Zone.ORO_PAGADO)), [])


class DiademaCelestial1197(PlantillaDracula):
    def test_c1197_entrada_del_catalogo(self):
        e = self.assert_entrada(1197, completo_carta=True)
        tipos = [c["efectos"][0]["tipo"] for c in e["continuas"]]
        self.assertEqual(tipos, ["fuerza", "quita_keyword"])
        self.assertEqual(e["continuas"][0]["filtro"],
                         {"estado": "bloqueando"})
        self.assertEqual(e["continuas"][1]["ambito"], "aliados_oponentes")

    def test_c1197_etb_muestra_un_aliado_y_un_talisman(self):
        g = partida_dracula(119701)
        aliado = poner(g, P0, ALIADO, Zone.CASTILLO)
        talisman = poner(g, P0, TALISMAN, Zone.CASTILLO)
        con_castillo(g, P0, 3, excluir=(ALIADO, TALISMAN))
        oro = colocar_dracula(g, P0, 1197, Zone.MANO)
        poner_oro_dracula(g, oro)
        responder_dracula(g)
        mano = uids(g.state.jugadores[P0].mano)
        self.assertIn(aliado.uid, mano)
        self.assertIn(talisman.uid, mano)

    def test_c1197_bloqueador_gana_1_de_fuerza(self):
        g = partida_dracula(119702)
        colocar_dracula(g, P0, 1197, Zone.RESERVA_ORO)
        bloqueador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        atacante = poner(g, P1, ALIADO2, Zone.LINEA_ATAQUE)
        base = g.db.get(bloqueador.def_id).fuerza
        self.assertEqual(g.fuerza_efectiva(bloqueador), base)
        g.bloqueos[bloqueador.uid] = atacante.uid
        self.assertEqual(g.fuerza_efectiva(bloqueador), base + 1)

    def test_c1197_oponentes_pierden_imbloqueable(self):
        g = partida_dracula(119703)
        victima = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        victima.texto_flags |= KW_IMBLOQUEABLE
        self.assertTrue(
            C.keywords_con_auras(g, victima, registrar=False)
            & KW_IMBLOQUEABLE)
        colocar_dracula(g, P0, 1197, Zone.RESERVA_ORO)
        self.assertFalse(
            C.keywords_con_auras(g, victima, registrar=False)
            & KW_IMBLOQUEABLE)


if __name__ == "__main__":
    unittest.main()
