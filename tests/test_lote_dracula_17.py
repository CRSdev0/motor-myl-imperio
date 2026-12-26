"""Lote 16 de la edicion Dracula: parciales exactos.

* #1120 EFIGIE — Destierra un Aliado oponente de coste 2 o menos; un Aliado
  propio de coste 1 o más copia exactamente su habilidad (referencia de
  objetivo en `de` de `copiar_habilidad`).
* #1116 MONJAS DE BUDAPEST - COMPLETA: ETB que juega hasta dos Totems de tu Cementerio con suma de costes 3 o menos sin pagar, y activada de Vigilia que Baraja y/o Destierra hasta tres de los Cementerios.
* #1226 FORTALEZA HOSHI - COMPLETA: ETB que muestra hasta dos Totems de
  coste 2 o menos de distinto nombre y los juega sin pagar, y activada que
  Destierra del tope de un Castillo tantas cartas como Totems controles.

Interpretacion conservadora (texto literal), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, Zone, activaciones_dracula, activar_dracula,
    colocar_dracula, def_de_dracula, jugar_dracula, neutralizar_dracula,
    partida_dracula, relleno_dracula, responder_dracula, uids,
)

P0, P1 = 0, 1

ALIADO = 1152
COSTE1 = 1090
TOTEM = 1211
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


class Efigie1120(PlantillaDracula):
    def test_c1120_entrada_del_catalogo(self):
        e = self.assert_entrada(1120, completo_carta=True)
        res = e["resolucion_talisman"]
        self.assertEqual([r["clave"] for r in res["objetivos_declaracion"]],
                         ["enemigo", "propio"])
        self.assertEqual(res["programa"][0]["params"]["de"],
                         {"ref": "enemigo"})

    def test_c1120_destierra_enemigo_y_copia_habilidad(self):
        g = partida_dracula(112001)
        enemigo = poner(g, P1, COSTE1, Zone.LINEA_DEFENSA)
        propio = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        t = colocar_dracula(g, P0, 1120, Zone.MANO)
        jugar_dracula(g, t)
        responder_dracula(g, elegir=[enemigo.uid, propio.uid])
        self.assertIs(enemigo.zona, Zone.DESTIERRO)
        from myl.engine import continuas as C
        from myl.engine.keywords import KW_FURIA
        self.assertTrue(g.entrada_concedida(propio))
        self.assertTrue(
            C.keywords_con_auras(g, propio, registrar=False) & KW_FURIA)


class MonjasDeBudapest1116(PlantillaDracula):
    def test_c1116_entrada_del_catalogo(self):
        e = self.assert_entrada(1116, completo_carta=True)
        etb = e["programa"][0]
        (ranura,) = etb["objetivos_declaracion"]
        self.assertEqual((ranura["zonas"],ranura["de"],ranura["filtro"]),
                         (["cementerio"], "propio", "totem_coste_3_o_menos"))
        self.assertEqual((ranura["n"],ranura["minimo"],ranura["suma_coste_max"]),(2,0,3))
        self.assertEqual(ranura["jugable"],{"sin_coste":True})
        self.assertEqual(etb["pasos"],[{"v":"jugar","params":{"carta":{"ref":ranura["clave"]},
                                                                   "sin_coste":True}}])
        (act,) = e["activadas"]
        self.assertEqual(act["momentos"], ["vigilia_propia"])
        self.assertTrue(act["una_vez_por_turno"])
        barajar, desterrar = act["objetivos_declaracion"]
        self.assertEqual(act["programa"], [
            {"v":"barajar","params":{"carta":{"ref":barajar["clave"]}}},
            {"v":"desterrar","params":{"carta":{"ref":desterrar["clave"]}}},
        ])
        for slot, verbo in ((barajar, "barajar"), (desterrar, "desterrar")):
            self.assertEqual((slot["zonas"],slot["de"],slot["n"],slot["minimo"]),
                             (["cementerio"],"cualquiera",3,0))
            self.assertEqual(slot["movimiento_cementerio"],verbo)
            self.assertEqual(slot["presupuesto"],{"grupo":"reparto_cementerios_1116","max":3})
        self.assertEqual(desterrar["distinta_de"],[barajar["clave"]])

    def test_c1116_activada_se_ofrece_en_vigilia(self):
        g = partida_dracula(111601)
        monjas = colocar_dracula(g, P0, 1116, Zone.LINEA_DEFENSA)
        self.assertTrue(activaciones_dracula(g, monjas))


class FortalezaHoshi1226(PlantillaDracula):
    def test_c1226_entrada_del_catalogo(self):
        e = self.assert_entrada(1226, completo_carta=True)
        etb = e["programa"][0]
        mostrar = etb["pasos"][0]
        self.assertEqual(mostrar["v"], "mostrar")
        self.assertEqual(mostrar["params"]["requisitos"][0]["distinto"],
                         "nombre")
        jugar = etb["pasos"][1]
        self.assertEqual(jugar["v"], "jugar_mostradas")
        self.assertEqual(jugar["params"]["origen"], "castillo")
        self.assertTrue(jugar["params"]["sin_coste"])
        self.assertTrue(jugar["params"]["todas"])
        (act,) = e["activadas"]
        modo = act["programa"][0]
        self.assertEqual(modo["op"], "elegir_entre")
        self.assertEqual([o["clave"] for o in modo["opciones"]],
                         ["propio", "rival"])

    def test_c1226_destierra_del_tope_tantas_como_totems(self):
        g = partida_dracula(122601)
        fortaleza = colocar_dracula(g, P0, 1226, Zone.LINEA_APOYO)
        colocar_dracula(g, P0, TOTEM, Zone.LINEA_APOYO)
        con_castillo(g, P0, 5, excluir=(1226, TOTEM))
        activar_dracula(g, fortaleza, 0, opcion="propio")
        self.assertEqual(len(g.state.jugadores[0].castillo), 3)
        self.assertEqual(len(g.state.jugadores[0].destierro), 2)


if __name__ == "__main__":
    unittest.main()
