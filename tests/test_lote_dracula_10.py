"""Lote 9 de la edicion Dracula: aura de raza y busqueda de Dracu.

* #1152 DUQUE GODOFREDO — tus Aliados Caballero ganan 1 de Fuerza.
* #1190 DRACU — Furia; ETB busca un Oro o un Aliado que no sea Dracu en
  Castillo o Cementerio y lo pone en la mano; su dano de combate va al
  Destierro.

Interpretacion conservadora (texto literal), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula,
    jugar_dracula, neutralizar_dracula, partida_dracula, relleno_dracula,
    responder_dracula, uids,
)
from myl.engine import continuas as C  # noqa: E402

P0, P1 = 0, 1

CABALLERO = 1149       # Sir Persival (Caballero, coste 3)
DRAGON = 1155          # Draig Ifang (Dragon, coste 3)
ORO = 1129
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


class DuqueGodofredo1152(PlantillaDracula):
    def test_c1152_entrada_del_catalogo(self):
        e = self.assert_entrada(1152, completo_carta=True)
        cont = e["continuas"][0]
        self.assertEqual(cont["ambito"], "aliados_propios")
        self.assertEqual(cont["filtro"], {"raza": "caballero"})
        self.assertEqual(cont["efectos"], [{"tipo": "fuerza", "valor": 1}])

    def test_c1152_caballeros_ganan_1_incluido_el_duque(self):
        g = partida_dracula(115201)
        duque = colocar_dracula(g, P0, 1152, Zone.LINEA_DEFENSA)
        caballero = poner(g, P0, CABALLERO, Zone.LINEA_DEFENSA)
        base_duque = g.db.get(duque.def_id).fuerza
        base_cab = g.db.get(caballero.def_id).fuerza
        self.assertEqual(g.fuerza_efectiva(duque), base_duque + 1)
        self.assertEqual(g.fuerza_efectiva(caballero), base_cab + 1)

    def test_c1152_no_da_fuerza_a_otras_razas(self):
        g = partida_dracula(115202)
        colocar_dracula(g, P0, 1152, Zone.LINEA_DEFENSA)
        dragon = poner(g, P0, DRAGON, Zone.LINEA_DEFENSA)
        self.assertEqual(
            g.fuerza_efectiva(dragon), g.db.get(dragon.def_id).fuerza)


class Dracu1190(PlantillaDracula):
    def test_c1190_entrada_del_catalogo(self):
        e = self.assert_entrada(1190, completo_carta=True)
        (etb,) = e["programa"]
        modo = etb["pasos"][0]
        self.assertEqual(modo["op"], "elegir_entre")
        self.assertEqual([o["clave"] for o in modo["opciones"]],
                         ["oro", "aliado"])
        cont = e["continuas"][0]
        self.assertEqual(cont["efectos"],
                         [{"tipo": "dano_combate", "destino": "destierro"}])

    def test_c1190_etb_busca_un_oro(self):
        g = partida_dracula(119001)
        oro = poner(g, P0, ORO, Zone.CASTILLO)
        con_castillo(g, P0, 4, excluir=(ORO, 1190))
        c = colocar_dracula(g, P0, 1190, Zone.MANO)
        jugar_dracula(g, c)
        responder_dracula(g, opcion="oro", elegir=[oro.uid])
        self.assertIs(oro.zona, Zone.MANO)

    def test_c1190_etb_busca_un_aliado_que_no_sea_dracu(self):
        g = partida_dracula(119002)
        otro = poner(g, P0, CABALLERO, Zone.CASTILLO)
        copia_dracu = colocar_dracula(g, P0, 1190, Zone.CASTILLO)
        c = colocar_dracula(g, P0, 1190, Zone.MANO)
        jugar_dracula(g, c)
        responder_dracula(g, opcion="aliado", elegir=[otro.uid])
        self.assertIs(otro.zona, Zone.MANO)
        self.assertIs(copia_dracu.zona, Zone.CASTILLO)

    def test_c1190_dano_de_combate_al_destierro(self):
        g = partida_dracula(119003)
        c = colocar_dracula(g, P0, 1190, Zone.LINEA_DEFENSA)
        auras = [a for a in C.auras_que_afectan(g, c)
                 if a.destino_dano == "destierro"]
        self.assertTrue(auras)


if __name__ == "__main__":
    unittest.main()
