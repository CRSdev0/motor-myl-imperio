"""F4 lote I / D.MOSTRAR + D.COMBATE + D.KWTEMP: #053 Noé.

Un test por cláusula:

* «Indestructible» es palabra clave impresa (no necesita programa);
* «Cuando entra en juego o bloquee, muestra cartas del tope de tu Castillo
  hasta mostrar dos Aliados y ponlos en tu mano»: mismo programa en los dos
  eventos;
* «Si tenían costes distintos, puedes jugar uno reduciendo su coste en un Oro,
  hasta un mínimo de 1»: solo entre las copias mostradas, solo con costes
  distintos, opcional y con el suelo del mínimo;
* «Una vez por turno, un Aliado gana Furia».

La interpretación de los casos ambiguos está en AMB-163.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, TP, Zone, colocar, definicion_libre,
    eventos, partida, relleno,
)
from myl.engine.cards import keywords_efectivas  # noqa: E402
from myl.engine.keywords import KW_FURIA, KW_INDESTRUCTIBLE  # noqa: E402

P0, P1 = 0, 1
NOE = 53
CLAVE = "activada:noe_un_aliado_gana_furia"


def aliado_de_coste(g, coste, excluir=()):
    """Aliado de fixture sin caja de texto (su entrada no dispara nada)."""
    return definicion_libre(g, CardType.ALIADO, coste=coste, excluir=excluir)


def montar(seed, costes=(1, 3), extra_mano=None):
    """Noé en juego y dos Aliados de ``costes`` justo en el tope del Castillo."""
    g = partida(seed)
    noe = colocar(g, P0, NOE, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(noe)
    d1 = aliado_de_coste(g, costes[0])
    d2 = aliado_de_coste(g, costes[1], excluir={d1.id})
    a1 = colocar(g, P0, d1.numero, Zone.CASTILLO)
    a2 = colocar(g, P0, d2.numero, Zone.CASTILLO)
    relleno(g, P0, Zone.CASTILLO, 12, permitir_conectadas=True)
    extra = None
    if extra_mano is not None:
        extra = colocar(g, P0, extra_mano, Zone.MANO)
    return g, noe, a1, a2, extra


def elegir(g, uids):
    g.aplicar(Action.elegir_cartas(tuple(uids)))


class Noe053(PlantillaCartas):
    def test_c053_entrada_del_catalogo(self):
        e = self.assert_entrada(NOE, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]], ["etb", "bloqueo"])
        juego = e["programa"][0]["pasos"][1]
        self.assertEqual(juego["v"], "jugar_mostradas")
        self.assertTrue(juego["params"]["requiere_costes_distintos"])
        self.assertEqual(juego["params"]["reduccion_coste"],
                         {"cantidad": 1, "minimo": 1})
        self.assertEqual(e["activadas"][0]["clave"], CLAVE)
        self.assertTrue(e["activadas"][0]["una_vez_por_turno"])

    def test_c053_indestructible_impresa(self):
        g = partida(1)
        noe = colocar(g, P0, NOE, Zone.LINEA_DEFENSA)
        self.assertTrue(keywords_efectivas(noe) & KW_INDESTRUCTIBLE)

    def test_c053_etb_muestra_dos_aliados_y_los_pone_en_la_mano(self):
        g, noe, a1, a2, _ = montar(2)
        g._registrar_y_disparar_etb(noe)
        self.assertIs(a1.zona, Zone.MANO)
        self.assertIs(a2.zona, Zone.MANO)
        self.assertEqual(len(eventos(g, "mostrar_resuelto")), 1)

    def test_c053_etb_salta_las_cartas_que_no_son_aliado(self):
        g = partida(3)
        noe = colocar(g, P0, NOE, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(noe)
        d1 = aliado_de_coste(g, 1)
        d2 = aliado_de_coste(g, 2, excluir={d1.id})
        a1 = colocar(g, P0, d1.numero, Zone.CASTILLO)
        talisman = colocar(g, P0, 24, Zone.CASTILLO)
        a2 = colocar(g, P0, d2.numero, Zone.CASTILLO)
        relleno(g, P0, Zone.CASTILLO, 12, permitir_conectadas=True)
        g._registrar_y_disparar_etb(noe)
        self.assertIs(a1.zona, Zone.MANO)
        self.assertIs(a2.zona, Zone.MANO)
        self.assertIs(talisman.zona, Zone.CASTILLO)
        # Revela: Aliado, Talismán y Aliado; el Talismán no se mueve.
        self.assertEqual(len(eventos(g, "mostrar_carta")), 3)

    def test_c053_puede_jugar_uno_si_los_costes_son_distintos(self):
        g, noe, a1, a2, _ = montar(4, costes=(1, 3))
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        g._registrar_y_disparar_etb(noe)
        self.assertEqual(len(g.elecciones), 1)
        self.assertEqual(set(g.elecciones[0].candidatos), {a1.uid, a2.uid})
        elegir(g, (a2.uid,))
        self.assertIs(a2.zona, Zone.LINEA_DEFENSA)
        # 3 Oros impresos, -1 = 2 pagados; el mínimo 1 no interviene.
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 2)

    def test_c053_la_reduccion_respeta_el_minimo_de_1(self):
        g, noe, a1, _a2, _ = montar(5, costes=(1, 2))
        g.state.oro_de_prueba(P0)
        g._registrar_y_disparar_etb(noe)
        elegir(g, (a1.uid,))
        self.assertIs(a1.zona, Zone.LINEA_DEFENSA)
        # Coste 1 - 1 = 0, pero el texto impone el mínimo 1.
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 1)

    def test_c053_si_los_costes_son_iguales_no_ofrece_jugar(self):
        g, noe, a1, a2, _ = montar(6, costes=(2, 2))
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        g._registrar_y_disparar_etb(noe)
        self.assertEqual(g.elecciones, [])
        self.assertIs(a1.zona, Zone.MANO)
        self.assertIs(a2.zona, Zone.MANO)

    def test_c053_jugar_uno_es_opcional(self):
        g, noe, a1, a2, _ = montar(7, costes=(1, 2))
        g.state.oro_de_prueba(P0)
        g._registrar_y_disparar_etb(noe)
        self.assertEqual((g.elecciones[0].minimo, g.elecciones[0].maximo), (0, 1))
        elegir(g, ())
        self.assertIs(a1.zona, Zone.MANO)
        self.assertIs(a2.zona, Zone.MANO)
        self.assertEqual(g.state.jugadores[P0].oro_pagado, [])

    def test_c053_solo_ofrece_las_cartas_mostradas(self):
        g, noe, a1, a2, extra = montar(8, costes=(1, 2), extra_mano=0)
        g.state.oro_de_prueba(P0)
        g._registrar_y_disparar_etb(noe)
        self.assertNotIn(extra.uid, g.elecciones[0].candidatos)
        self.assertEqual(set(g.elecciones[0].candidatos), {a1.uid, a2.uid})

    def test_c053_sin_oro_para_la_jugada_no_ofrece(self):
        g, noe, _a1, _a2, _ = montar(9, costes=(1, 3))
        g._registrar_y_disparar_etb(noe)
        # Sin Oros no hay ninguna copia pagable: no se abre la elección.
        self.assertEqual(g.elecciones, [])

    def test_c053_el_mismo_mostrar_dispara_al_bloquear(self):
        g = partida(10)
        noe = colocar(g, P0, NOE, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(noe)
        noe.turno_entrada_juego = g.state.turno - 1
        atacante = colocar(g, P1, 0, Zone.LINEA_DEFENSA)
        atacante.turno_entrada_juego = g.state.turno - 1
        d1 = aliado_de_coste(g, 1)
        d2 = aliado_de_coste(g, 2, excluir={d1.id})
        a1 = colocar(g, P0, d1.numero, Zone.CASTILLO)
        a2 = colocar(g, P0, d2.numero, Zone.CASTILLO)
        relleno(g, P0, Zone.CASTILLO, 12, permitir_conectadas=True)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([atacante.uid])
        g.state.tp = TP.DECLARAR_BLOQUEO
        g._declarar_bloqueo([(noe.uid, atacante.uid)])
        self.assertIs(a1.zona, Zone.MANO)
        self.assertIs(a2.zona, Zone.MANO)

    def test_c053_un_aliado_gana_furia(self):
        g, noe, _, _, _ = montar(11)
        objetivo = colocar(g, P0, aliado_de_coste(g, 1).numero,
                           Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(objetivo)
        g.state.tp = TP.VIGILIA_LIBRE
        ok, motivo = g.puede_activar_habilidad(noe, CLAVE)
        self.assertTrue(ok, motivo)
        acc = [a for a in g.acciones_legales(P0)
               if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == noe.uid]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        elegir(g, (objetivo.uid,))
        self.assertTrue(keywords_efectivas(objetivo) & KW_FURIA)

    def test_c053_la_furia_es_indefinida(self):
        g, noe, _, _, _ = montar(12)
        objetivo = colocar(g, P0, aliado_de_coste(g, 1).numero,
                           Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(objetivo)
        g.state.tp = TP.VIGILIA_LIBRE
        acc = [a for a in g.acciones_legales(P0)
               if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == noe.uid]
        g.aplicar(acc[0])
        elegir(g, (objetivo.uid,))
        g.state.expirar_efectos_fin_turno()
        g.state.expirar_efectos_comienzo_turno(P0)
        # DAR 07:79-81 / CP-098: sin duracion expresa, la palabra clave no
        # caduca al cerrar el turno.
        self.assertTrue(keywords_efectivas(objetivo) & KW_FURIA)

    def test_c053_una_vez_por_turno(self):
        g, noe, _, _, _ = montar(13)
        objetivo = colocar(g, P0, aliado_de_coste(g, 1).numero,
                           Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(objetivo)
        g.state.tp = TP.VIGILIA_LIBRE
        acc = [a for a in g.acciones_legales(P0)
               if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == noe.uid]
        g.aplicar(acc[0])
        elegir(g, (objetivo.uid,))
        ok, motivo = g.puede_activar_habilidad(noe, CLAVE)
        self.assertFalse(ok, motivo)


if __name__ == "__main__":
    unittest.main()
