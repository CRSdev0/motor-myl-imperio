"""Lote 91 de la edicion Dracula: #1045 ANIQUILAR A LA BESTIA.

Clausulas:
1. Hasta tres cartas cuyos costes sumen 4 o menos pierden su habilidad y son
   Destruidas.
2. Si esta en tu Cementerio, los Aliados pierden 1 de Fuerza.
3. Para Desterrarla del Cementerio, el oponente debe Barajar una carta de su
   mano.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula, jugar_dracula,
    neutralizar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402

P0, P1 = 0, 1
BESTIA = 1045
COSTE_2 = 1152
COSTE_1 = 1050
COSTE_3 = 1001
INDESTRUCTIBLE = 1215


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def montar(seed):
    g = partida_dracula(seed)
    bestia = colocar_dracula(g, P0, BESTIA, Zone.MANO)
    g.registrar_habilidades_de(bestia)
    return g, bestia


class AniquilarALaBestia1045(PlantillaDracula):
    def test_c1045_entrada_del_catalogo(self):
        e = self.assert_entrada(BESTIA, completo_carta=True)
        res = e["resolucion_talisman"]
        (ranura,) = res["objetivos_declaracion"]
        self.assertEqual(ranura["n"], 3)
        self.assertEqual(ranura["minimo"], 0)
        self.assertEqual(ranura["suma_coste_max"], 4)
        self.assertEqual([p["v"] for p in res["programa"]],
                         ["perder_habilidad", "destruir"])
        (aura,) = e["continuas"]
        self.assertEqual(aura["zona"], "cementerio")
        self.assertEqual(aura["ambito"], "aliados_todos")
        self.assertEqual(aura["efectos"], [{"tipo": "fuerza", "valor": -1}])
        (restr,) = e["restricciones"]
        self.assertEqual(restr["prohibe"], "ser_desterrado")
        self.assertEqual(restr["zona"], "cementerio")
        self.assertEqual(restr["objetivo_zona"], "cementerio")
        self.assertEqual(restr["escape"],
                         {"accion": "barajar", "desde": "mano", "n": 1})

    def test_c1045_destruye_cartas_cuya_suma_no_pasa_de_4(self):
        g, bestia = montar(1045001)
        dos = poner(g, P1, COSTE_2, Zone.LINEA_DEFENSA)
        uno = poner(g, P1, COSTE_1, Zone.LINEA_DEFENSA)
        jugar_dracula(g, bestia)
        responder_dracula(g, elegir=[dos.uid, uno.uid])
        self.assertIs(dos.zona, Zone.CEMENTERIO)
        self.assertIs(uno.zona, Zone.CEMENTERIO)
        # Pierden la habilidad ANTES de ser destruidas (el silencio se purga
        # al salir del juego, asi que se comprueba el orden de los eventos).
        eventos = [e.tipo for e in g.st.log.events]
        silencio = eventos.index("perder_habilidad")
        destruccion = next(i for i, e in enumerate(g.st.log.events)
                           if e.tipo == "mover"
                           and e.datos.get("razon") == "destruida")
        self.assertLess(silencio, destruccion)

    def test_c1045_no_admite_suma_mayor_que_4(self):
        g, bestia = montar(1045002)
        a = poner(g, P1, COSTE_2, Zone.LINEA_DEFENSA)
        b = poner(g, P1, COSTE_2, Zone.LINEA_DEFENSA)
        c = poner(g, P1, COSTE_1, Zone.LINEA_DEFENSA)
        jugar_dracula(g, bestia)
        with self.assertRaises(Exception):
            responder_dracula(g, elegir=[a.uid, b.uid, c.uid])
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertIs(b.zona, Zone.LINEA_DEFENSA)
        self.assertIs(c.zona, Zone.LINEA_DEFENSA)

    def test_c1045_indestructible_impreso_tambien_se_destruye(self):
        # DAR 7.1: perder la habilidad quita la caja de texto (incluido
        # Indestructible impreso); por eso el orden perder -> destruir lo
        # alcanza. 1004 Angel Jeremiel lleva Indestructible impreso.
        g, bestia = montar(1045003)
        inmune = poner(g, P1, 1004, Zone.LINEA_DEFENSA)
        self.assertTrue(g.es_indestructible(inmune))
        jugar_dracula(g, bestia)
        responder_dracula(g, elegir=[inmune.uid])
        self.assertIs(inmune.zona, Zone.CEMENTERIO)

    def test_c1045_en_el_cementerio_los_aliados_pierden_1(self):
        g = partida_dracula(1045004)
        bestia = colocar_dracula(g, P0, BESTIA, Zone.CEMENTERIO)
        g.registrar_habilidades_de(bestia)
        propio = poner(g, P0, COSTE_2, Zone.LINEA_DEFENSA)
        rival = poner(g, P1, COSTE_2, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(propio), 1)
        self.assertEqual(g.fuerza_efectiva(rival), 1)
        g.state.mover(bestia, Zone.MANO, razon="prueba")
        self.assertEqual(g.fuerza_efectiva(propio), 2)
        self.assertEqual(g.fuerza_efectiva(rival), 2)

    def test_c1045_el_oponente_paga_barajando_para_desterrarla(self):
        g = partida_dracula(1045005)
        bestia = colocar_dracula(g, P0, BESTIA, Zone.CEMENTERIO)
        g.registrar_habilidades_de(bestia)
        en_mano = poner(g, P1, COSTE_1, Zone.MANO)
        E.desterrar(g, P1, n=1, zonas=("cementerio",), a="rival")
        responder_dracula(g, elegir=[bestia.uid])
        self.assertIs(bestia.zona, Zone.DESTIERRO)
        self.assertIs(en_mano.zona, Zone.CASTILLO)

    def test_c1045_otra_carta_del_cementerio_no_esta_protegida(self):
        g = partida_dracula(1045006)
        bestia = colocar_dracula(g, P0, BESTIA, Zone.CEMENTERIO)
        g.registrar_habilidades_de(bestia)
        otra = poner(g, P0, COSTE_1, Zone.CEMENTERIO)
        en_mano = poner(g, P1, COSTE_1, Zone.MANO)
        E.desterrar(g, P1, n=1, zonas=("cementerio",), a="rival",
                    carta=otra.uid)
        self.assertIs(otra.zona, Zone.DESTIERRO)
        self.assertIs(bestia.zona, Zone.CEMENTERIO)
        self.assertIs(en_mano.zona, Zone.MANO)

    def test_c1045_el_dueno_la_desterra_sin_pagar(self):
        g = partida_dracula(1045007)
        bestia = colocar_dracula(g, P0, BESTIA, Zone.CEMENTERIO)
        g.registrar_habilidades_de(bestia)
        en_mano = poner(g, P0, COSTE_1, Zone.MANO)
        E.desterrar(g, P0, n=1, zonas=("cementerio",), a="propio")
        responder_dracula(g, elegir=[bestia.uid])
        self.assertIs(bestia.zona, Zone.DESTIERRO)
        self.assertIs(en_mano.zona, Zone.MANO)

    def test_c1045_sin_cartas_el_oponente_no_la_desterra(self):
        g = partida_dracula(1045008)
        bestia = colocar_dracula(g, P0, BESTIA, Zone.CEMENTERIO)
        g.registrar_habilidades_de(bestia)
        self.assertFalse(g.puede_desterrar(bestia, controlador=P1))
        self.assertEqual(
            E.desterrar(g, P1, n=1, zonas=("cementerio",), a="rival"), [])
        self.assertIs(bestia.zona, Zone.CEMENTERIO)

    def test_c1045_puede_desterrar_conoce_al_actor(self):
        g = partida_dracula(1045009)
        bestia = colocar_dracula(g, P0, BESTIA, Zone.CEMENTERIO)
        g.registrar_habilidades_de(bestia)
        self.assertTrue(g.puede_desterrar(bestia, controlador=P0))
        self.assertFalse(g.puede_desterrar(bestia, controlador=P1))
        poner(g, P1, COSTE_1, Zone.MANO)
        self.assertTrue(g.puede_desterrar(bestia, controlador=P1))

    def test_c1045_se_puede_no_destruir_ninguna(self):
        g, bestia = montar(1045010)
        victima = poner(g, P1, COSTE_1, Zone.LINEA_DEFENSA)
        jugar_dracula(g, bestia)
        responder_dracula(g, vaciar=True)
        self.assertIs(victima.zona, Zone.LINEA_DEFENSA)
        self.assertIs(bestia.zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
