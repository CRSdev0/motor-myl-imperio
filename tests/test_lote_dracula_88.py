"""Lote 88 de la edicion Dracula: #1029 HIJOS DE LA NOCHE.

Clausulas:
1. Busca hasta una carta de cada tipo en el Castillo oponente y las Destierra.
2. Si Desterraste tres o menos de esta forma, puedes poner un Oro de ahi en tu
   Oro Pagado y Robar dos cartas, o jugar una carta que no sea Talisman del
   Destierro oponente reduciendo su coste en un Oro, hasta un minimo de 0.

La eleccion del bonus se declara al jugar (modos), porque el motor no admite
`elegir_entre` dentro de un Talisman (CP-081). Ver `DRACULA_DECISIONES.md`.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula, eventos_dracula,
    jugar_dracula, neutralizar_dracula, partida_dracula, relleno_dracula,
    responder_dracula,
)
from myl.engine import efectos as E  # noqa: E402

P0, P1 = 0, 1
HIJOS = 1029
ALIADO = 1001       # El Lobo, Aliado de coste 3
ARMA = 1013         # Carruaje Infernal, Arma
TOTEM = 1017        # Totem
TALISMAN = 1012     # Talisman
ORO = 1014          # Sarcofago, Oro


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def montar(seed, tipos):
    g = partida_dracula(seed)
    hijos = colocar_dracula(g, P0, HIJOS, Zone.MANO)
    g.registrar_habilidades_de(hijos)
    relleno_dracula(g, P0, Zone.CASTILLO, 5)
    cartas = [poner(g, P1, numero, Zone.CASTILLO) for numero in tipos]
    return g, hijos, cartas


def resolver(g, modo, elegir=()):
    jugar_dracula(g, g.state.jugadores[P0].mano[0])
    responder_dracula(g, opcion=modo, elegir=list(elegir))


class HijosDeLaNoche1029(PlantillaDracula):
    def test_c1029_entrada_del_catalogo(self):
        e = self.assert_entrada(HIJOS, completo_carta=True)
        resolucion = e["resolucion_talisman"]
        self.assertEqual(resolucion["objetivos_declaracion"], [])
        self.assertNotIn("modos_declaracion", resolucion)
        abrir, buscar, cerrar, condicion = resolucion["programa"]
        self.assertEqual(abrir["op"], "registro_pasos")
        self.assertEqual(cerrar["accion"], "cerrar")
        self.assertEqual(buscar["v"], "buscar")
        self.assertEqual(buscar["params"]["castillo"], "rival")
        self.assertEqual(buscar["params"]["destino"], "destierro")
        self.assertEqual(buscar["params"]["n"], 5)
        self.assertTrue(buscar["params"]["hasta"])
        self.assertEqual(buscar["params"]["filtro"], "distinto_tipo_entre_ellas")
        self.assertEqual(condicion["condicion"], {
            "tipo": "resultado_paso", "clave": "hijos_busqueda",
            "cmp": "<=", "n": 3, "sin_movimientos": 0})
        eleccion, = condicion["entonces"]
        self.assertIs(eleccion["durante_resolucion"], True)
        modos = {o["clave"]: o["pasos"] for o in eleccion["opciones"]}
        self.assertEqual(set(modos), {"solo_buscar", "oro_y_robar", "jugar"})
        self.assertEqual(modos["solo_buscar"], [])
        oro = modos["oro_y_robar"][0]["params"]
        self.assertEqual(oro["desde"], "destierro_rival")
        self.assertEqual(oro["filtro"], "oro")
        self.assertNotIn("carta", oro)
        self.assertEqual(modos["oro_y_robar"][1]["params"]["n"], 2)
        jugar = modos["jugar"][0]["params"]
        self.assertEqual(jugar["destino"], "jugar")
        self.assertEqual(jugar["filtro"], "no_talisman")
        self.assertEqual(jugar["reduccion_coste"],
                         {"cantidad": 1, "minimo": 0})
        self.assertTrue(jugar["autorizar_jugar_desde_origen"])

    def test_c1029_destierra_una_carta_de_cada_tipo(self):
        g, hijos, cartas = montar(
            1029001, [ALIADO, ARMA, TOTEM, TALISMAN, ORO, 1005, 1006])
        resolver(g, "solo_buscar", [c.uid for c in cartas[:5]])
        self.assertEqual(len(g.state.jugadores[P1].destierro), 5)
        tipos = {g.db.get(c.def_id).tipo.value
                 for c in g.state.jugadores[P1].destierro}
        self.assertEqual(tipos, {"Aliado", "Arma", "Tótem", "Talismán", "Oro"})

    def test_c1029_con_mas_de_tres_no_hay_bonus(self):
        g, hijos, cartas = montar(
            1029002, [ALIADO, ARMA, TOTEM, TALISMAN, ORO, 1005, 1006])
        resolver(g, "oro_y_robar", [c.uid for c in cartas[:5]])
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)
        self.assertEqual(
            [c.uid for c in g.state.jugadores[P0].oro_pagado
             if c.def_id >= 0], [])
        self.assertEqual(len(g.state.jugadores[P1].destierro), 5)

    def test_c1029_con_tres_pone_el_oro_y_roba_dos(self):
        g, hijos, cartas = montar(1029003, [ALIADO, ARMA, ORO, 1005, 1006])
        oro = cartas[2]
        resolver(g, "oro_y_robar", [c.uid for c in cartas[:3]])
        # El Oro desterrado sale del Destierro rival hacia el Oro Pagado propio.
        self.assertEqual(len(g.state.jugadores[P1].destierro), 2)
        self.assertIn(oro.uid,
                      [c.uid for c in g.state.jugadores[P0].oro_pagado])
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)

    def test_c1029_sin_oro_desterrado_roba_dos(self):
        g, hijos, cartas = montar(1029004, [ALIADO, ARMA, 1005, 1006])
        resolver(g, "oro_y_robar", [c.uid for c in cartas[:2]])
        self.assertEqual(len(g.state.jugadores[P1].destierro), 2)
        self.assertEqual(
            [c.uid for c in g.state.jugadores[P0].oro_pagado
             if c.def_id >= 0], [])
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)

    def test_c1029_puede_elegir_oro_previo_aunque_destierre_un_oro_nuevo(self):
        g, hijos, cartas = montar(1029005, [ALIADO, ORO, 1005, 1006])
        oro_nuevo = cartas[1]
        oro_previo = poner(g, P1, 1019, Zone.DESTIERRO)
        # El Oro previo no aparece en Buscar y tiene prioridad en el selector posterior.
        resolver(g, "oro_y_robar", [oro_previo.uid, cartas[0].uid, oro_nuevo.uid])
        self.assertIs(cartas[0].zona, Zone.DESTIERRO)
        self.assertIs(oro_previo.zona, Zone.ORO_PAGADO)
        self.assertEqual(oro_previo.controller, P0)
        self.assertIs(oro_nuevo.zona, Zone.DESTIERRO)

    def test_c1029_puede_tomar_oro_previo_sin_desterrar_ninguna_carta(self):
        g, hijos, cartas = montar(1029009, [ALIADO, ARMA, 1005, 1006])
        oro_previo = poner(g, P1, 1019, Zone.DESTIERRO)
        # No hay selección aplicable en Buscar; esta UID se usa solo después.
        resolver(g, "oro_y_robar", [oro_previo.uid])
        self.assertIs(oro_previo.zona, Zone.ORO_PAGADO)
        self.assertTrue(all(c.zona is Zone.CASTILLO for c in cartas))
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)

    def test_c1029_bonus_juega_carta_no_talisman_con_descuento(self):
        g, hijos, cartas = montar(1029006, [ALIADO, 1005, 1006])
        lobo = cartas[0]
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        resolver(g, "jugar", [lobo.uid])
        self.assertIs(lobo.zona, Zone.LINEA_DEFENSA)
        pagos = [e for e in eventos_dracula(g, "coste_pagado")
                 if e.datos.get("carta") == lobo.uid]
        self.assertEqual([e.datos["coste"] for e in pagos], [2])

    def test_c1029_modo_solo_buscar_no_da_bonus(self):
        g, hijos, cartas = montar(1029007, [ALIADO, ARMA, ORO, 1005, 1006])
        resolver(g, "solo_buscar", [c.uid for c in cartas[:3]])
        self.assertEqual(len(g.state.jugadores[P1].destierro), 3)
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)

    def test_c1029_vaciar_el_castillo_rival_termina_la_partida(self):
        g, hijos, cartas = montar(
            1029008, [ALIADO, ARMA, TOTEM, TALISMAN, ORO])
        resolver(g, "oro_y_robar", [c.uid for c in cartas])
        self.assertEqual(g.state.ganador, P0)
        # La resolucion se corta al declarar la derrota: el Talisman sigue
        # jugandose en la Mano y no se roba nada.
        mano = g.state.jugadores[P0].mano
        self.assertEqual([c.uid for c in mano], [hijos.uid])


if __name__ == "__main__":
    unittest.main()
