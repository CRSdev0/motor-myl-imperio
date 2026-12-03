"""Lote 111 de la edicion Dracula: #1189 VUKODLAK.

Clausulas:
1. Al entrar en juego y al comienzo de cada turno, elige un efecto que no
   hayas elegido en el turno anterior (memoria por copia y turno ordinal).
2. Efecto Furia: +2 de Fuerza, Furia e Imbloqueable por el turno y Descarta
   una carta de tu mano.
3. Efecto Defensa: -1 de Fuerza e Indestructible e Indesterrable por el turno.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula,
    jugar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.game import GameError  # noqa: E402
from myl.engine.keywords import (  # noqa: E402
    KW_FURIA, KW_IMBLOQUEABLE, KW_INDESTRUCTIBLE, KW_INDESTERRABLE,
)

P0, P1 = 0, 1
VUK = 1189


def montar(seed=118901, *, mano=3, turno=5):
    g = partida_dracula(seed)
    g.state.turno = turno
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    if mano:
        relleno_dracula(g, P0, Zone.MANO, mano, excluir=(VUK,))
    v = colocar_dracula(g, P0, VUK, Zone.MANO)
    g.registrar_habilidades_de(v)
    return g, v


def montar_en_juego(seed=118951, *, turno=5):
    g = partida_dracula(seed)
    g.state.turno = turno
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    v = colocar_dracula(g, P0, VUK, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(v)
    return g, v


def entrar(g, v, opcion):
    jugar_dracula(g, v)
    responder_dracula(g, opcion=opcion)


def flags(g, inst):
    return C.keywords_con_auras(g, inst, registrar=False)


def opciones(g):
    if not g.elecciones:
        return ()
    e = g.elecciones[0]
    return tuple(e.opciones) if e.tipo.value == "opcion" else ()


class Vukodlak1189(PlantillaDracula):
    # ------------------------------------------------------------------
    # Catalogo
    # ------------------------------------------------------------------
    def test_c1189_entrada_del_catalogo(self):
        e = self.assert_entrada(VUK, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "comienzo_turno"])
        self.assertEqual(e["programa"][1]["turno"], "ambos")
        for p in e["programa"]:
            self.assertEqual(p["op"], "elegir_entre")
            self.assertEqual(p["registrar"], "vukodlak_efecto")
            self.assertEqual([o["clave"] for o in p["opciones"]],
                             ["furia", "defensa"])
            for o in p["opciones"]:
                self.assertEqual(o["condicion"]["tipo"], "opcion_elegida")
                self.assertTrue(o["condicion"]["negar"])
                self.assertEqual(o["condicion"]["turno"], "anterior")

    # ------------------------------------------------------------------
    # Clausula 1: eleccion con memoria
    # ------------------------------------------------------------------
    def test_c1189_etb_ofrece_los_dos_efectos(self):
        g, v = montar()
        jugar_dracula(g, v)
        self.assertEqual(opciones(g), ("furia", "defensa"))

    def test_c1189_no_ofrece_la_elegida_en_el_turno_anterior(self):
        g, v = montar()
        entrar(g, v, "furia")
        g.state.turno += 1
        g._disparar_ventana("comienzo_turno")
        self.assertEqual(opciones(g), ("defensa",))
        with self.assertRaises(GameError):
            g.aplicar(Action.elegir_opcion("furia"))

    def test_c1189_alterna_y_vuelve_a_ofrecer_la_del_primer_turno(self):
        g, v = montar()
        entrar(g, v, "furia")
        g.state.turno += 1
        g._disparar_ventana("comienzo_turno")
        self.assertEqual(opciones(g), ("defensa",))
        responder_dracula(g, opcion="defensa")
        g.state.turno += 1
        g._disparar_ventana("comienzo_turno")
        self.assertEqual(opciones(g), ("furia",))

    def test_c1189_una_copia_nueva_no_recuerda_la_opcion(self):
        g, v = montar()
        entrar(g, v, "furia")
        g.state.mover(v, Zone.MANO, razon="test")
        g.state.mover(v, Zone.LINEA_DEFENSA, razon="test")
        g.state.turno += 1
        g._disparar_ventana("comienzo_turno")
        self.assertEqual(opciones(g), ("furia", "defensa"))

    def test_c1189_la_memoria_vive_en_la_copia(self):
        g, v = montar()
        entrar(g, v, "furia")
        recuerdos = [e for e in v.efectos_temporales
                     if getattr(e, "clave", "") == "opcion_elegida"]
        self.assertEqual(len(recuerdos), 1)
        self.assertEqual(recuerdos[0].datos,
                         {"registro": "vukodlak_efecto", "opcion": "furia",
                          "turno": g.state.turno})

    # ------------------------------------------------------------------
    # Clausula 2: efecto Furia
    # ------------------------------------------------------------------
    def test_c1189_furia_da_dos_fuerza_dos_keywords_y_descarta(self):
        g, v = montar(mano=3)
        antes = len(g.state.jugadores[P0].mano)
        entrar(g, v, "furia")
        self.assertEqual(g.fuerza_efectiva(v), 4)
        f = flags(g, v)
        self.assertTrue(f & KW_FURIA)
        self.assertTrue(f & KW_IMBLOQUEABLE)
        self.assertFalse(f & KW_INDESTRUCTIBLE)
        # Jugada -1 y Descarta -1.
        self.assertEqual(len(g.state.jugadores[P0].mano), antes - 2)

    def test_c1189_furia_sin_mano_no_rompe_el_resto(self):
        g, v = montar(mano=0)
        entrar(g, v, "furia")
        self.assertEqual(g.fuerza_efectiva(v), 4)
        self.assertTrue(flags(g, v) & KW_IMBLOQUEABLE)

    # ------------------------------------------------------------------
    # Clausula 3: efecto Defensa
    # ------------------------------------------------------------------
    def test_c1189_defensa_da_menos_uno_e_indestructibles(self):
        g, v = montar()
        entrar(g, v, "defensa")
        self.assertEqual(g.fuerza_efectiva(v), 1)
        f = flags(g, v)
        self.assertTrue(f & KW_INDESTRUCTIBLE)
        self.assertTrue(f & KW_INDESTERRABLE)
        self.assertFalse(f & KW_FURIA)

    def test_c1189_defensa_indestructible_impide_destruirlo(self):
        g, v = montar()
        entrar(g, v, "defensa")
        g.destruir_varias([v], razon="test")
        self.assertIs(v.zona, Zone.LINEA_DEFENSA)

    # ------------------------------------------------------------------
    # Limites de disparo y caducidad
    # ------------------------------------------------------------------
    def test_c1189_no_dispara_dos_veces_en_el_mismo_turno(self):
        g, v = montar_en_juego()
        g._disparar_ventana("comienzo_turno")
        self.assertEqual(opciones(g), ("furia", "defensa"))
        responder_dracula(g, opcion="furia")
        g._disparar_ventana("comienzo_turno")
        self.assertEqual(opciones(g), ())

    def test_c1189_dispara_en_el_turno_del_rival(self):
        g, v = montar_en_juego()
        g.state.turno += 1
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g._disparar_ventana("comienzo_turno")
        self.assertEqual(opciones(g), ("furia", "defensa"))

    def test_c1189_los_efectos_duran_solo_el_turno(self):
        g, v = montar()
        entrar(g, v, "furia")
        self.assertEqual(g.fuerza_efectiva(v), 4)
        g.state.expirar_efectos_fin_turno()
        self.assertEqual(g.fuerza_efectiva(v), 2)
        f = flags(g, v)
        self.assertFalse(f & KW_FURIA)
        self.assertFalse(f & KW_IMBLOQUEABLE)


if __name__ == "__main__":
    unittest.main()
