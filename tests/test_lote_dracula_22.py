"""Lote 21 de la edicion Dracula: Gusano Vampiro y Cementerio Maldito.

* #1121 GUSANO VAMPIRO: Talisman que Destierra dos cartas del tope o del fondo
  del Castillo oponente (a eleccion). En tu Cementerio, los Aliados de coste 1
  o menos con Furia pierden 1 de Fuerza.
* #1017 CEMENTERIO MALDITO: Totem con Exhumar. Una activada para Barajar y/o
  Desterrar hasta cuatro cartas de los Cementerios; otra para elegir un tipo y
  dar Exhumar por el turno a sus cartas de coste 1 o mas en tu Cementerio.

Interpretacion conservadora, no ruling oficial.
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
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_EXHUMAR  # noqa: E402

P0, P1 = 0, 1
TOTEM = 1211
ARMA = 1082
FURIA1 = 1094        # Aliado de coste 1 con Furia (texto literal)
SIN_FURIA1 = 1053    # Aliado de coste 1 sin Furia
FURIA2 = 1064        # Aliado de coste 2 con Furia
RELLENO = 1155
TALISMAN = 1169


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


def resolver_reparto(g, elegir):
    """Confirma los blancos de cada verbo antes de abrir D."""
    vistos = set()
    for _ in range(10):
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            assert vistos == set(elegir)
            marco = g._marco_por_id(e.marco)
            assert {c["uid"] for c in marco.objetivos} == {
                u for us in elegir.values() for u in us}
            responder_dracula(g)
            return
        assert e.clave.endswith(("_barajar","_desterrar")), e.clave
        verbo = e.clave.rsplit("_", 1)[-1]
        vistos.add(verbo)
        quiero = tuple(elegir.get(verbo, ()))
        g.aplicar(Action.elegir_cartas(quiero))
        if (g.elecciones and g.elecciones[0].clave == e.clave
                and tuple(g.elecciones[0].eleccion_uids) == quiero):
            g.aplicar(Action.elegir_cartas(quiero))
    raise AssertionError("No abrio D despues de los blancos")


class GusanoVampiro1121(PlantillaDracula):
    def test_c1121_entrada_del_catalogo(self):
        e = self.assert_entrada(1121, completo_carta=True)
        res = e["resolucion_talisman"]
        self.assertEqual(res["elige"], 1)
        opciones = res["modos_declaracion"]
        self.assertEqual([o["id"] for o in opciones], ["tope", "fondo"])
        for opcion in opciones:
            paso = opcion["programa"][0]
            self.assertEqual(paso["v"], "desterrar")
            self.assertEqual(paso["params"]["n"], 2)
            self.assertEqual(paso["params"]["a"], "rival")
        cont = e["continuas"][0]
        self.assertEqual(cont["zona"], "cementerio")
        self.assertEqual(cont["ambito"], "aliados_todos")
        self.assertEqual(cont["filtro"],
                         {"tipo": "con_furia", "coste_max": 1})
        self.assertEqual(cont["efectos"], [{"tipo": "fuerza", "valor": -1}])

    def test_c1121_destierra_dos_del_tope(self):
        g = partida_dracula(112101)
        con_castillo(g, P0, 5, excluir=(1121,))
        castillo = con_castillo(g, P1, 5)
        tope = [c.uid for c in list(g.state.jugadores[1].castillo)[:2]]
        t = colocar_dracula(g, P0, 1121, Zone.MANO)
        jugar_dracula(g, t)
        responder_dracula(g, opcion="tope")
        self.assertIs(t.zona, Zone.CEMENTERIO)
        desterradas = [c.uid for c in g.state.jugadores[1].destierro]
        self.assertEqual(desterradas, tope)
        self.assertEqual(len(g.state.jugadores[1].castillo),
                         len(castillo) - 2)

    def test_c1121_destierra_dos_del_fondo(self):
        g = partida_dracula(112102)
        con_castillo(g, P0, 5, excluir=(1121,))
        con_castillo(g, P1, 5)
        fondo = [c.uid for c in list(g.state.jugadores[1].castillo)[-2:]]
        t = colocar_dracula(g, P0, 1121, Zone.MANO)
        jugar_dracula(g, t)
        responder_dracula(g, opcion="fondo")
        desterradas = [c.uid for c in g.state.jugadores[1].destierro]
        self.assertEqual(desterradas, fondo)

    def test_c1121_aura_solo_a_debiles_con_furia(self):
        g = partida_dracula(112103)
        colocar_dracula(g, P0, 1121, Zone.CEMENTERIO)
        furia1 = poner(g, P0, FURIA1, Zone.LINEA_DEFENSA)
        sin_furia = poner(g, P0, SIN_FURIA1, Zone.LINEA_DEFENSA)
        furia2 = poner(g, P0, FURIA2, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(furia1),
                         g.db.get(furia1.def_id).fuerza - 1)
        self.assertEqual(g.fuerza_efectiva(sin_furia),
                         g.db.get(sin_furia.def_id).fuerza)
        self.assertEqual(g.fuerza_efectiva(furia2),
                         g.db.get(furia2.def_id).fuerza)

    def test_c1121_aura_inactiva_fuera_del_cementerio(self):
        g = partida_dracula(112104)
        colocar_dracula(g, P0, 1121, Zone.MANO)
        furia1 = poner(g, P0, FURIA1, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(furia1),
                         g.db.get(furia1.def_id).fuerza)


class CementerioMaldito1017(PlantillaDracula):
    def test_c1017_entrada_del_catalogo(self):
        e = self.assert_entrada(1017, completo_carta=True)
        act = e["activadas"]
        self.assertEqual(len(act), 2)
        ramas = act[0]["objetivos_declaracion"]
        self.assertEqual(len(ramas), 2)
        for r in ramas:
            self.assertEqual((r["zonas"],r["minimo"],r["n"]),(["cementerio"],0,4))
        self.assertEqual(ramas[0]["presupuesto"], ramas[1]["presupuesto"])
        self.assertEqual(ramas[0]["presupuesto"]["max"],4)
        self.assertEqual(ramas[1]["distinta_de"],[ramas[0]["clave"]])
        pasos = act[0]["programa"]
        self.assertEqual([v["v"] for v in pasos],["barajar","desterrar"])
        self.assertEqual([v["params"]["carta"]["ref"] for v in pasos],
                         [r["clave"] for r in ramas])
        opciones = act[1]["programa"][0]["opciones"]
        self.assertEqual([o["clave"] for o in opciones],
                         ["aliado", "arma", "totem"])
        for opcion in opciones:
            paso = opcion["pasos"][0]
            self.assertEqual(paso["v"], "conceder_keyword")
            self.assertEqual(paso["params"]["keyword"], "exhumar")
            self.assertEqual(paso["params"]["zona"], "cementerio")
            self.assertTrue(paso["params"]["todas"])
            self.assertEqual(paso["params"]["duracion"], "turno")

    def test_c1017_baraja_y_desterra_hasta_cuatro(self):
        g = partida_dracula(101701)
        g.modo_ventana_respuesta = "siempre"
        cementerio_maldito = colocar_dracula(g, P0, 1017, Zone.LINEA_APOYO)
        propios = relleno_dracula(g, P0, Zone.CEMENTERIO, 3, excluir=(1017,))
        rivales = relleno_dracula(g, P1, Zone.CEMENTERIO, 3)
        acc = [a for a in activaciones_dracula(g, cementerio_maldito, P0)
               if a.objetivo == 0 or a.objetivo is None]
        g.aplicar(acc[0])
        resolver_reparto(g, {"barajar": uids(propios[:2]),
                             "desterrar": uids(rivales[:2])})
        self.assertEqual(len(g.state.jugadores[0].cementerio), 1)
        self.assertEqual(len(g.state.jugadores[1].cementerio), 1)
        self.assertEqual(len(g.state.jugadores[1].destierro), 2)
        self.assertEqual(len(g.state.jugadores[0].castillo), 2)

    def test_c1017_exhumar_solo_al_tipo_y_coste_elegidos(self):
        g = partida_dracula(101702)
        cementerio_maldito = colocar_dracula(g, P0, 1017, Zone.LINEA_APOYO)
        aliado = poner(g, P0, SIN_FURIA1, Zone.CEMENTERIO)
        arma = poner(g, P0, ARMA, Zone.CEMENTERIO)
        totem = poner(g, P0, TOTEM, Zone.CEMENTERIO)
        talisman = poner(g, P0, TALISMAN, Zone.CEMENTERIO)
        activar_dracula(g, cementerio_maldito, 1, opcion="aliado")
        self.assertTrue(
            C.keywords_con_auras(g, aliado, registrar=False) & KW_EXHUMAR)
        self.assertFalse(
            C.keywords_con_auras(g, arma, registrar=False) & KW_EXHUMAR)
        self.assertFalse(
            C.keywords_con_auras(g, totem, registrar=False) & KW_EXHUMAR)
        self.assertFalse(
            C.keywords_con_auras(g, talisman, registrar=False) & KW_EXHUMAR)

    def test_c1017_eligiendo_arma_solo_el_arma(self):
        g = partida_dracula(101703)
        cementerio_maldito = colocar_dracula(g, P0, 1017, Zone.LINEA_APOYO)
        aliado = poner(g, P0, SIN_FURIA1, Zone.CEMENTERIO)
        arma = poner(g, P0, ARMA, Zone.CEMENTERIO)
        activar_dracula(g, cementerio_maldito, 1, opcion="arma")
        self.assertTrue(
            C.keywords_con_auras(g, arma, registrar=False) & KW_EXHUMAR)
        self.assertFalse(
            C.keywords_con_auras(g, aliado, registrar=False) & KW_EXHUMAR)


if __name__ == "__main__":
    unittest.main()
