"""F4 D.COSTE/D.FUERZA/D.DANO: #183 Heracles.

Un test por clausula:

* solo puedes controlar una copia;
* al entrar, hasta dos Heroes ganan 2 de Fuerza hasta la Fase Final;
* los Talismanes y habilidades oponentes que hagan objetivo a un Heroe que
  controles cuestan un Oro adicional;
* los Heroes que controles hacen doble dano de combate.

Interpretacion de IA (EDE), no ruling oficial. AMB-112.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, Zone, candidatas_fixture, colocar,
    jugar_desde_mano, neutralizar, partida, relleno,
)
from tests.test_juicio_vigilantes import talisman_que_afecta_aliado  # noqa: E402
from myl.engine import continuas as C  # noqa: E402

P0, P1 = 0, 1
HERACLES = 183
HEROE = 87          # Abel (Heroe, coste 1)
OTHER_HEROE = 160   # Martires (Heroe, coste 2)


def no_heroe(g, jugador=P0, zona=Zone.LINEA_DEFENSA):
    """Aliado de fixture que NO es Heroe (Heracles no lo alcanza)."""
    usadas = {c.def_id for j in g.state.jugadores for z in Zone
              for c in j.zona(z)}
    for d in candidatas_fixture(CardType.ALIADO, g=g, excluir=usadas):
        if d.texto_flags or (d.raza or "").strip() == "Héroe":
            continue
        neutralizar(g, d)
        return colocar(g, jugador, d.numero, zona)
    raise AssertionError("sin Aliado no-Heroe para el fixture")


def montar(seed):
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 2
    relleno(g, P0, Zone.CASTILLO, 14, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 14, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def resolver(g, limite=12):
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
            continue
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
            continue
        # Fixture: se eligen todas las ranuras disponibles ("hasta dos").
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.maximo])))


def jugar_heracles(g):
    h = colocar(g, P0, HERACLES, Zone.MANO)
    jugar_desde_mano(g, h)
    resolver(g)
    return h


class Heracles183(PlantillaCartas):
    def test_c183_entrada_del_catalogo(self):
        e = self.assert_entrada(HERACLES, completo_carta=True)
        self.assertEqual(e["limites"], [{"tipo": "controlar_copias"}])
        etb = e["programa"][0]
        self.assertEqual(etb["evento"], "etb")
        self.assertEqual(etb["objetivos_declaracion"][0]["filtro"], "hero")
        self.assertEqual(etb["objetivos_declaracion"][0]["n"], 2)
        self.assertEqual(etb["pasos"][0]["params"]["duracion"],
                         "fin_de_turno")
        tipos = {c["clave"]: c for c in e["continuas"]}
        self.assertIn("cont:heracles_recargo_heroes", tipos)
        self.assertIn("cont:heracles_heroes_doble_dano", tipos)

    def test_c183_solo_una_copia(self):
        g = montar(318301)
        colocar(g, P0, HERACLES, Zone.LINEA_DEFENSA)
        copia = colocar(g, P0, HERACLES, Zone.MANO)
        for _ in range(4):
            g.state.oro_de_prueba(P0)
        self.assertNotIn(Action.jugar(copia.uid), g.acciones_legales(P0))

    def test_c183_etb_alcanza_heroes_del_oponente(self):
        # Regresión (auditoría 4b7af04): el texto dice «hasta dos Héroes», sin
        # «que controles» (la tercera cláusula sí lo dice); un Héroe del
        # oponente debe ser candidato.
        g = montar(318303)
        rival = colocar(g, P1, HEROE, Zone.LINEA_DEFENSA)
        base = g.fuerza_efectiva(rival)
        h = colocar(g, P0, HERACLES, Zone.MANO)
        jugar_desde_mano(g, h)
        e = g.elecciones[0]
        self.assertIn(rival.uid, e.candidatos)
        g.aplicar(Action.elegir_cartas((rival.uid,)))
        resolver(g)
        self.assertEqual(g.fuerza_efectiva(rival), base + 2)

    def test_c183_etb_hasta_dos_heroes_ganan_2_hasta_la_fase_final(self):
        g = montar(318302)
        h1 = colocar(g, P0, HEROE, Zone.LINEA_DEFENSA)
        h2 = colocar(g, P0, OTHER_HEROE, Zone.LINEA_DEFENSA)
        otro = relleno(g, P0, Zone.LINEA_DEFENSA, 1)[0]
        base1 = g.fuerza_efectiva(h1)
        base2 = g.fuerza_efectiva(h2)
        base_otro = g.fuerza_efectiva(otro)
        jugar_heracles(g)
        self.assertEqual(g.fuerza_efectiva(h1), base1 + 2)
        self.assertEqual(g.fuerza_efectiva(h2), base2 + 2)
        self.assertEqual(g.fuerza_efectiva(otro), base_otro)
        g.state.expirar_efectos_fin_turno()
        self.assertEqual(g.fuerza_efectiva(h1), base1)
        self.assertEqual(g.fuerza_efectiva(h2), base2)

    def test_c183_los_heroes_hacen_doble_dano_de_combate(self):
        g = montar(318303)
        heroe = colocar(g, P0, HEROE, Zone.LINEA_ATAQUE)
        otro = no_heroe(g, P0, Zone.LINEA_ATAQUE)
        jugar_heracles(g)
        self.assertEqual(C.modos_dano_combate(g, heroe, bloqueado=False),
                         {"doble"})
        self.assertEqual(C.modos_dano_combate(g, otro, bloqueado=False), set())

    def test_c183_el_rival_paga_un_oro_extra_por_afectar_a_tu_heroe(self):
        g = montar(318304)
        heroe = colocar(g, P0, HEROE, Zone.LINEA_DEFENSA)
        jugar_heracles(g)
        t = talisman_que_afecta_aliado(g, P1)
        self.assertEqual(g.recargo_afectar_max(P1), 1)
        self.assertEqual(
            g.coste_efectivo(t, jugador=P1, objetivos=(heroe.uid,)), 3)

    def test_c183_el_recargo_solo_se_cobra_si_el_objetivo_es_un_heroe(self):
        g = montar(318305)
        aliado = no_heroe(g, P0, Zone.LINEA_DEFENSA)
        jugar_heracles(g)
        t = talisman_que_afecta_aliado(g, P1)
        # Al ofrecer se cobra el tope (controlas un Heroe: Heracles mismo),
        # pero al pagar con un objetivo que NO es Heroe no hay recargo.
        self.assertEqual(g.recargo_afectar_max(P1), 1)
        self.assertEqual(
            g.coste_efectivo(t, jugador=P1, objetivos=(aliado.uid,)), 2)

    def test_c183_sin_heracles_no_hay_recargo_ni_doble_dano(self):
        g = montar(318306)
        heroe = colocar(g, P0, HEROE, Zone.LINEA_DEFENSA)
        t = talisman_que_afecta_aliado(g, P1)
        self.assertEqual(g.recargo_afectar_max(P1), 0)
        self.assertEqual(
            g.coste_efectivo(t, jugador=P1, objetivos=(heroe.uid,)), 2)
        self.assertEqual(C.modos_dano_combate(g, heroe, bloqueado=False),
                         set())


if __name__ == "__main__":
    unittest.main()
