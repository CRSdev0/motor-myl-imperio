"""Lote 108 de la edicion Dracula: #1068 MINA MURRAY.

Clausulas:
1. No puedes controlar mas copias (limite de ENTRADA).
2. Al entrar o salir, un Aliado o Totem propio gana Indestructible o
   Indesterrable mientras siga en juego.
3. El dano directo de tus Totems aumenta en 2 (aura continua).
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, activaciones_dracula,
    activar_dracula, colocar_dracula, def_de_dracula, eventos_dracula,
    jugar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.keywords import KW_INDESTERRABLE, KW_INDESTRUCTIBLE  # noqa: E402

P0, P1 = 0, 1
MINA = 1068
TOTEM = 1105
ALIADO = 1152


def montar(seed):
    g = partida_dracula(seed)
    mina = colocar_dracula(g, P0, MINA, Zone.MANO)
    g.registrar_habilidades_de(mina)
    relleno_dracula(g, P0, Zone.CASTILLO, 6)
    relleno_dracula(g, P1, Zone.CASTILLO, 6)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    return g, mina


def jugar_mina(g, mina, modo="indestructible", objetivo=None):
    jugar_dracula(g, mina)
    if objetivo is not None:
        responder_dracula(g, opcion=modo, elegir=[objetivo.uid])
    else:
        responder_dracula(g, opcion=modo)


class MinaMurray1068(PlantillaDracula):
    def test_c1068_entrada_del_catalogo(self):
        e = self.assert_entrada(MINA, completo_carta=True)
        self.assertEqual(e["limites"], [{"tipo": "controlar_copias"}])
        etb, salida = e["programa"]
        self.assertEqual((etb["evento"], salida["evento"]), ("etb", "salida"))
        for paso in (etb, salida):
            self.assertEqual([m["id"] for m in paso["modos_declaracion"]],
                             ["indestructible", "indesterrable"])
            for modo in paso["modos_declaracion"]:
                (ranura,) = modo["objetivos_declaracion"]
                self.assertEqual(ranura["de"], "propio")
                self.assertEqual(ranura["filtro"], "aliado_o_totem")
                self.assertEqual(modo["pasos"][0]["v"], "conceder_keyword")
                self.assertEqual(
                    modo["pasos"][0]["params"]["duracion"], "permanente")
        (cont,) = e["continuas"]
        self.assertEqual(cont["ambito"], "cartas_propias")
        self.assertEqual(cont["filtro"], {"tipo": "totem"})
        self.assertEqual(cont["efectos"],
                         [{"tipo": "bonus_dano_directo", "valor": 2}])

    def test_c1068_limite_copias(self):
        g = partida_dracula(1081001)
        colocar_dracula(g, P0, MINA, Zone.LINEA_DEFENSA)
        segunda = colocar_dracula(g, P0, MINA, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertFalse(g.puede_entrar_en_juego(segunda, P0, via="jugar")[0])
        self.assertNotIn(Action.jugar(segunda.uid), g.acciones_legales(P0))

    def test_c1068_etb_indestructible_a_un_totem(self):
        g, mina = montar(1081002)
        totem = colocar_dracula(g, P0, TOTEM, Zone.LINEA_APOYO)
        jugar_mina(g, mina, "indestructible", totem)
        self.assertTrue(
            C.keywords_con_auras(g, totem) & KW_INDESTRUCTIBLE)

    def test_c1068_etb_indesterrable_a_un_aliado(self):
        g, mina = montar(1081003)
        aliado = colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        jugar_mina(g, mina, "indesterrable", aliado)
        self.assertTrue(
            C.keywords_con_auras(g, aliado) & KW_INDESTERRABLE)

    def test_c1068_keyword_cesa_al_cambiar_de_zona(self):
        g, mina = montar(1081004)
        totem = colocar_dracula(g, P0, TOTEM, Zone.LINEA_APOYO)
        jugar_mina(g, mina, "indestructible", totem)
        self.assertTrue(
            C.keywords_con_auras(g, totem) & KW_INDESTRUCTIBLE)
        E.barajar(g, P0, carta=totem.uid)
        self.assertFalse(
            C.keywords_con_auras(g, totem) & KW_INDESTRUCTIBLE)

    def test_c1068_salida_concede_la_keyword(self):
        g, mina = montar(1081005)
        aliado = colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        jugar_mina(g, mina, "indestructible", aliado)
        E.destruir(g, P1, carta=mina.uid)
        responder_dracula(g, opcion="indesterrable", elegir=[aliado.uid])
        self.assertTrue(
            C.keywords_con_auras(g, aliado) & KW_INDESTERRABLE)

    def test_c1068_aura_aumenta_el_dano_de_tus_totems(self):
        g, mina = montar(1081006)
        totem = colocar_dracula(g, P0, TOTEM, Zone.LINEA_APOYO)
        jugar_mina(g, mina, "indestructible", totem)
        self.assertEqual(g.bonus_dano_fuente(totem), 2)

    def test_c1068_aura_no_alcanza_a_aliados_ni_rivales(self):
        g, mina = montar(1081007)
        totem = colocar_dracula(g, P0, TOTEM, Zone.LINEA_APOYO)
        aliado = colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        rival = colocar_dracula(g, P1, TOTEM, Zone.LINEA_APOYO)
        jugar_mina(g, mina, "indestructible", totem)
        self.assertEqual(g.bonus_dano_fuente(totem), 2)
        self.assertEqual(g.bonus_dano_fuente(aliado), 0)
        self.assertEqual(g.bonus_dano_fuente(rival), 0)

    def test_c1068_aura_cesa_al_salir_mina(self):
        g, mina = montar(1081008)
        totem = colocar_dracula(g, P0, TOTEM, Zone.LINEA_APOYO)
        jugar_mina(g, mina, "indestructible", totem)
        self.assertEqual(g.bonus_dano_fuente(totem), 2)
        E.destruir(g, P1, carta=mina.uid)
        responder_dracula(g)
        self.assertEqual(g.bonus_dano_fuente(totem), 0)

    def test_c1068_el_botar_de_un_totem_hace_tres(self):
        g, mina = montar(1081009)
        d = def_de_dracula(TOTEM)
        g.habilidades[d.id] = {"activadas": [{
            "clave": "t:botar", "texto": "prueba",
            "una_vez_por_turno": True,
            "programa": [{"v": "botar", "params": {"n": 1, "a": "rival"}}],
        }]}
        totem = colocar_dracula(g, P0, TOTEM, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(totem)
        relleno_dracula(g, P1, Zone.CASTILLO, 10)
        antes = len(g.state.jugadores[P1].castillo)
        jugar_mina(g, mina, "indestructible", totem)
        activar_dracula(g, totem)
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes - 3)


if __name__ == "__main__":
    unittest.main()
