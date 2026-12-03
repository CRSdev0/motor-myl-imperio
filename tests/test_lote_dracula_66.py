"""Lote 66 de la edicion Dracula: #1050 LOBOS DE LOS CARPATOS.

Clausulas:
1. Al entrar, puedes Descartar o Destruir una carta que controles para Robar
   dos cartas y este Aliado gana 1 de Fuerza permanentemente.
2. Los jugadores solo pueden Barajar hasta tres cartas de los Cementerios por
   turno.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula,
    neutralizar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402

P0, P1 = 0, 1
LOBOS = 1050
ALIADO = 1152           # Duque Godofredo


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def con_lobos(g, seed):
    g = partida_dracula(seed)
    lobos = colocar_dracula(g, P0, LOBOS, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(lobos)
    return g, lobos


class LobosCarpatos1050(PlantillaDracula):
    def test_c1050_entrada_del_catalogo(self):
        e = self.assert_entrada(LOBOS, completo_carta=True)
        (etb,) = e["programa"]
        self.assertTrue(etb["opcional"])
        modos = etb["modos_declaracion"]
        self.assertEqual([m["id"] for m in modos], ["descarta", "destruye"])
        self.assertEqual(modos[0]["coste"],
                         {"tipo": "accion", "accion": "descartar", "n": 1})
        self.assertEqual(modos[1]["coste"],
                         {"tipo": "accion", "accion": "destruir", "n": 1,
                          "excluye_fuente": True})
        for modo in modos:
            self.assertEqual([p["v"] for p in modo["pasos"]],
                             ["robar", "modificar_fuerza"])
            fuerza = modo["pasos"][1]["params"]
            self.assertEqual(fuerza["carta"], "fuente")
            self.assertEqual(fuerza["duracion"], "permanente")
        (restr,) = e["restricciones"]
        self.assertEqual(restr["prohibe"], "limite_barajadas_cementerio")
        self.assertEqual(restr["n"], 3)
        self.assertEqual(restr["alcance"], "ambos")

    def test_c1050_etb_destruye_carta_propia(self):
        g, lobos = con_lobos(partida_dracula(1050001), 1050001)
        victima = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        relleno_dracula(g, P0, Zone.CASTILLO, 8)
        fuerza = g.fuerza_efectiva(lobos)
        g._registrar_y_disparar_etb(lobos)
        responder_dracula(g, opcion="destruye")
        self.assertIs(victima.zona, Zone.CEMENTERIO)
        self.assertIs(lobos.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(lobos), fuerza + 1)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)

    def test_c1050_etb_descarta_carta_de_la_mano(self):
        g, lobos = con_lobos(partida_dracula(1050002), 1050002)
        descartada = poner(g, P0, ALIADO, Zone.MANO)
        relleno_dracula(g, P0, Zone.CASTILLO, 8)
        fuerza = g.fuerza_efectiva(lobos)
        g._registrar_y_disparar_etb(lobos)
        responder_dracula(g, opcion="descarta")
        self.assertIs(descartada.zona, Zone.CEMENTERIO)
        self.assertIs(lobos.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(lobos), fuerza + 1)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)

    def test_c1050_barajar_cinco_recorta_a_tres(self):
        g, _ = con_lobos(partida_dracula(1050003), 1050003)
        for _ in range(5):
            poner(g, P0, ALIADO, Zone.CEMENTERIO)
        movidas = E.barajar(g, P0, n=5, objetivo="cementerio",
                            de="propio", al_azar=True)
        self.assertEqual(len(movidas), 3)
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 2)
        self.assertEqual(
            g.state.jugadores[P0].barajadas_cementerio_este_turno, 3)

    def test_c1050_cuarto_barajar_individual_se_bloquea(self):
        g, _ = con_lobos(partida_dracula(1050004), 1050004)
        for _ in range(5):
            poner(g, P0, ALIADO, Zone.CEMENTERIO)
        for _ in range(3):
            self.assertEqual(
                len(E.barajar(g, P0, n=1, objetivo="cementerio",
                              de="propio", al_azar=True)), 1)
        self.assertEqual(
            E.barajar(g, P0, n=1, objetivo="cementerio",
                      de="propio", al_azar=True), [])
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 2)

    def test_c1050_el_limite_alcanza_a_ambos_jugadores(self):
        g, _ = con_lobos(partida_dracula(1050005), 1050005)
        for _ in range(5):
            poner(g, P1, ALIADO, Zone.CEMENTERIO)
        movidas = E.barajar(g, P1, n=5, objetivo="cementerio",
                            de="propio", al_azar=True)
        self.assertEqual(len(movidas), 3)
        self.assertEqual(C.limite_barajadas_cementerio(g, P1), 3)

    def test_c1050_el_limite_caduca_al_comenzar_su_turno(self):
        g, _ = con_lobos(partida_dracula(1050006), 1050006)
        for _ in range(5):
            poner(g, P0, ALIADO, Zone.CEMENTERIO)
        self.assertEqual(
            len(E.barajar(g, P0, n=3, objetivo="cementerio",
                          de="propio", al_azar=True)), 3)
        self.assertEqual(
            g.state.jugadores[P0].barajadas_cementerio_este_turno, 3)
        g._avanzar_turno()
        g._avanzar_turno()
        self.assertEqual(
            g.state.jugadores[P0].barajadas_cementerio_este_turno, 0)
        self.assertEqual(
            len(E.barajar(g, P0, n=2, objetivo="cementerio",
                          de="propio", al_azar=True)), 2)

    def test_c1050_sin_lobos_no_hay_limite(self):
        g = partida_dracula(1050007)
        for _ in range(5):
            poner(g, P0, ALIADO, Zone.CEMENTERIO)
        self.assertIsNone(C.limite_barajadas_cementerio(g, P0))
        self.assertEqual(
            len(E.barajar(g, P0, n=5, objetivo="cementerio",
                          de="propio", al_azar=True)), 5)

    def test_c1050_barajar_desde_destierro_no_cuenta(self):
        g, _ = con_lobos(partida_dracula(1050008), 1050008)
        for _ in range(4):
            poner(g, P0, ALIADO, Zone.DESTIERRO)
        self.assertEqual(
            len(E.barajar(g, P0, n=4, objetivo="destierro",
                          al_azar=True)), 4)
        self.assertEqual(
            g.state.jugadores[P0].barajadas_cementerio_este_turno, 0)


if __name__ == "__main__":
    unittest.main()
