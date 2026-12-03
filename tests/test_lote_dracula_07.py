"""Lote 6 de la edicion Dracula: descartes, barajados y destierros.

* #1058 VOLVE NEGRE — Indestructible; Vigilia: descarta dos para que el
  oponente descarte una; los Aliados bloqueados no hacen dano de combate.
* #1096 POETA DEL UPIR — ETB baraja una carta de coste 2 o menos del Cementerio
  (y otra mas, robando, con dos o mas Totems); se Destierra desde Mano o
  Cementerio para subir un Totem.
* #1121 GUSANO VAMPIRO — Destierra dos del fondo o del tope del Castillo
  oponente; desde el Cementerio, -1 a los Aliados de coste 1 o menos con Furia.
* #1182 CAZADOR ZUNGARO — Indestructible; al entrar o atacar Destruye una carta
  oponente no Oro; en la Fase Final baraja, destierra y roba.

Interpretacion conservadora (texto literal), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, activar_dracula, colocar_dracula,
    def_de_dracula, eventos_dracula, jugar_dracula, neutralizar_dracula,
    partida_dracula, poner_oro_dracula, relleno_dracula,
    responder_dracula, uids,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402

P0, P1 = 0, 1

FURIA1 = 1090          # Sir Peter Hawkins, coste 1, Furia
FURIA2 = 1110          # Patrulla Nocturna, coste 2, Furia
ALIADO = 1152          # Duque Godofredo, coste 2
ORO = 1129
TOTEM = 1211
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


class VolveNegre1058(PlantillaDracula):
    def test_c1058_entrada_del_catalogo(self):
        e = self.assert_entrada(1058, completo_carta=True)
        (act,) = e["activadas"]
        self.assertEqual(act["coste"],
                         {"tipo": "accion", "accion": "descartar", "n": 2})
        (cont,) = e["continuas"]
        self.assertEqual(cont["efectos"], [{
            "tipo": "dano_combate", "modo": "anula",
            "solo_bloqueados": True}])

    def test_c1058_descarta_dos_para_que_el_oponente_descarte_una(self):
        g = partida_dracula(105801)
        volve = colocar_dracula(g, P0, 1058, Zone.LINEA_DEFENSA)
        for _ in range(2):
            poner(g, P0, RELLENO, Zone.MANO)
        poner(g, P1, RELLENO, Zone.MANO)
        poner(g, P1, RELLENO, Zone.MANO)
        activar_dracula(g, volve, 0)
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)
        self.assertEqual(len(g.state.jugadores[P1].mano), 1)

    def test_c1058_los_bloqueados_no_hacen_dano(self):
        g = partida_dracula(105802)
        colocar_dracula(g, P0, 1058, Zone.LINEA_DEFENSA)
        atacante = poner(g, P1, ALIADO, Zone.LINEA_ATAQUE)
        self.assertEqual(
            C.modos_dano_combate(g, atacante, bloqueado=True), {"anula"})
        self.assertEqual(
            C.modos_dano_combate(g, atacante, bloqueado=False), set())


class PoetaDelUpir1096(PlantillaDracula):
    def test_c1096_entrada_del_catalogo(self):
        e = self.assert_entrada(1096, completo_carta=True)
        etb = e["programa"][0]
        self.assertEqual(etb["pasos"][0]["params"]["filtro"],
                         "coste_2_o_menos")
        cond = etb["pasos"][1]["condicion"]
        self.assertEqual(cond, {"tipo": "controlas_al_menos",
                                "de": "totem", "n": 2})
        (act,) = e["activadas"]
        self.assertEqual(act["zona"], ["mano", "cementerio"])

    def test_c1096_etb_baraja_una_carta_de_coste_2_o_menos(self):
        g = partida_dracula(109601)
        con_castillo(g, P0, 4, excluir=(1096,))
        barajable = poner(g, P0, ALIADO, Zone.CEMENTERIO)
        caro = poner(g, P0, 1149, Zone.CEMENTERIO)     # coste 3
        poeta = colocar_dracula(g, P0, 1096, Zone.MANO)
        jugar_dracula(g, poeta)
        responder_dracula(g, elegir=[barajable.uid])
        self.assertIn(barajable.uid,
                      uids(g.state.jugadores[P0].castillo))
        self.assertIs(caro.zona, Zone.CEMENTERIO)

    def test_c1096_con_dos_totems_baraja_otra_y_roba(self):
        g = partida_dracula(109602)
        con_castillo(g, P0, 6, excluir=(1096,))
        colocar_dracula(g, P0, TOTEM, Zone.LINEA_APOYO)
        colocar_dracula(g, P0, TOTEM, Zone.LINEA_APOYO)
        a = poner(g, P0, ALIADO, Zone.CEMENTERIO)
        b = poner(g, P0, ALIADO, Zone.CEMENTERIO)
        poeta = colocar_dracula(g, P0, 1096, Zone.MANO)
        jugar_dracula(g, poeta)
        responder_dracula(g, elegir=[a.uid, b.uid])
        castillo = uids(g.state.jugadores[P0].castillo)
        self.assertIn(a.uid, castillo)
        self.assertIn(b.uid, castillo)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)

    def test_c1096_se_destierra_para_subir_un_totem(self):
        g = partida_dracula(109603)
        poeta = colocar_dracula(g, P0, 1096, Zone.MANO)
        totem = poner(g, P0, TOTEM, Zone.CEMENTERIO)
        activar_dracula(g, poeta, 0, totem.uid)
        self.assertIs(poeta.zona, Zone.DESTIERRO)
        self.assertIs(totem.zona, Zone.MANO)


class GusanoVampiro1121(PlantillaDracula):
    def test_c1121_entrada_del_catalogo(self):
        e = self.assert_entrada(1121, completo_carta=True)
        res = e["resolucion_talisman"]
        self.assertEqual([m["id"] for m in res["modos_declaracion"]],
                         ["tope", "fondo"])
        self.assertEqual(res["elige"], 1)
        cont = e["continuas"][0]
        self.assertEqual(cont["zona"], "cementerio")
        self.assertEqual(cont["ambito"], "aliados_todos")
        self.assertEqual(cont["filtro"],
                         {"tipo": "con_furia", "coste_max": 1})
        self.assertEqual(cont["efectos"], [{"tipo": "fuerza", "valor": -1}])

    def test_c1121_destierra_dos_del_tope_del_castillo_rival(self):
        g = partida_dracula(112101)
        castillo = con_castillo(g, P1, 5)
        t = colocar_dracula(g, P0, 1121, Zone.MANO)
        jugar_dracula(g, t)
        responder_dracula(g, opcion="tope")
        self.assertEqual(len(g.state.jugadores[1].castillo), 3)
        self.assertEqual(len(g.state.jugadores[1].destierro), 2)

    def test_c1121_destierra_dos_del_fondo_del_castillo_rival(self):
        g = partida_dracula(112102)
        castillo = con_castillo(g, P1, 5)
        t = colocar_dracula(g, P0, 1121, Zone.MANO)
        jugar_dracula(g, t)
        responder_dracula(g, opcion="fondo")
        self.assertEqual(len(g.state.jugadores[1].destierro), 2)

class CazadorZungaro1182(PlantillaDracula):
    def test_c1182_entrada_del_catalogo(self):
        e = self.assert_entrada(1182, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "ataque", "fase_final"])
        self.assertEqual(e["continuas"][0]["efectos"],
                         [{"tipo": "keyword", "keyword": "indestructible"}])

    def test_c1182_etb_destruye_carta_oponente_no_oro(self):
        g = partida_dracula(118201)
        victima = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        c = colocar_dracula(g, P0, 1182, Zone.MANO)
        jugar_dracula(g, c)
        responder_dracula(g, elegir=[victima.uid])
        self.assertIs(victima.zona, Zone.CEMENTERIO)

    def test_c1182_no_destruye_oros(self):
        g = partida_dracula(118202)
        oro = poner(g, P1, ORO, Zone.RESERVA_ORO)
        c = colocar_dracula(g, P0, 1182, Zone.MANO)
        jugar_dracula(g, c)
        responder_dracula(g)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)

    def test_c1182_al_atacar_destruye_carta_oponente_no_oro(self):
        g = partida_dracula(118203)
        victima = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        c = colocar_dracula(g, P0, 1182, Zone.LINEA_DEFENSA)
        c.turno_entrada_juego = g.state.turno - 1
        g.state.tp = TP.DECLARAR_ATAQUE
        g.registrar_habilidades_de(c)
        g._declarar_ataque([c.uid])
        responder_dracula(g, elegir=[victima.uid])
        self.assertIs(victima.zona, Zone.CEMENTERIO)

    def test_c1182_fase_final_baraja_destierra_y_roba(self):
        g = partida_dracula(118204)
        con_castillo(g, P0, 6, excluir=(1182,))
        propios = relleno_dracula(
            g, P0, Zone.CEMENTERIO, 3, excluir=(1182,))
        rivales = relleno_dracula(
            g, P1, Zone.CEMENTERIO, 3, excluir=(1182,))
        c = colocar_dracula(g, P0, 1182, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(c)
        g.state.tp = TP.FASE_FINAL_LIBRE
        g._disparar_ventana("fase_final")
        responder_dracula(g, elegir=uids(propios[:2]) + uids(rivales[:2]))
        self.assertEqual(len(g.state.jugadores[0].cementerio), 1)
        self.assertEqual(len(g.state.jugadores[1].cementerio), 1)
        self.assertEqual(len(g.state.jugadores[1].destierro), 2)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)
        self.assertTrue(any(c.uid in uids(g.state.jugadores[0].castillo)
                            for c in propios[:2]))


class RifleWinchester1082(PlantillaDracula):
    def test_c1082_entrada_del_catalogo(self):
        e = self.assert_entrada(1082, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "ataque", "salida"])
        cont = e["continuas"][0]
        self.assertEqual(cont["ambito"], "portador")
        self.assertEqual([ef["tipo"] for ef in cont["efectos"]],
                         ["fuerza", "keyword"])

    def test_c1082_portador_gana_2_e_indestructible(self):
        g = partida_dracula(108201)
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        base = g.db.get(portador.def_id).fuerza
        arma = colocar_dracula(g, P0, 1082, Zone.MANO)
        jugar_dracula(g, arma, portador.uid)
        responder_dracula(g)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertEqual(g.fuerza_efectiva(portador), base + 2)
        self.assertTrue(g.es_indestructible(portador))

    def test_c1082_etb_busca_un_aliado(self):
        g = partida_dracula(108202)
        aliado = poner(g, P0, ALIADO, Zone.CASTILLO)
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = colocar_dracula(g, P0, 1082, Zone.MANO)
        jugar_dracula(g, arma, portador.uid)
        responder_dracula(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.MANO)

    def test_c1082_al_atacar_busca_un_aliado(self):
        g = partida_dracula(108203)
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = colocar_dracula(g, P0, 1082, Zone.MANO)
        jugar_dracula(g, arma, portador.uid)
        responder_dracula(g)
        aliado = poner(g, P0, ALIADO, Zone.CASTILLO)
        portador.turno_entrada_juego = g.state.turno - 1
        g.registrar_habilidades_de(arma)
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([portador.uid])
        responder_dracula(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.MANO)

    def test_c1082_al_salir_el_oponente_bota_tres(self):
        g = partida_dracula(108204)
        con_castillo(g, P1, 6)
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = colocar_dracula(g, P0, 1082, Zone.MANO)
        jugar_dracula(g, arma, portador.uid)
        responder_dracula(g)
        from myl.engine import efectos as E
        E.destruir(g, P0, 1, carta=arma.uid, a="propio")
        responder_dracula(g)
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[1].castillo), 3)


class AguaSagrada1107(PlantillaDracula):
    def test_c1107_entrada_del_catalogo(self):
        e = self.assert_entrada(1107, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "salida"])
        (act,) = e["activadas"]
        self.assertEqual(act["coste"], {"tipo": "oro", "n": 1})

    def test_c1107_al_entrar_baraja_hasta_tres_de_los_cementerios(self):
        g = partida_dracula(110701)
        con_castillo(g, P0, 4, excluir=(1107,))
        propios = relleno_dracula(g, P0, Zone.CEMENTERIO, 2, excluir=(1107,))
        rivales = relleno_dracula(g, P1, Zone.CEMENTERIO, 2, excluir=(1107,))
        agua = colocar_dracula(g, P0, 1107, Zone.MANO)
        poner_oro_dracula(g, agua)
        responder_dracula(g, elegir=uids(propios) + uids(rivales[:1]))
        self.assertEqual(len(g.state.jugadores[0].cementerio), 0)
        self.assertEqual(len(g.state.jugadores[1].cementerio), 1)

    def test_c1107_al_salir_baraja_hasta_tres(self):
        g = partida_dracula(110702)
        con_castillo(g, P0, 4, excluir=(1107,))
        propios = relleno_dracula(g, P0, Zone.CEMENTERIO, 2, excluir=(1107,))
        agua = colocar_dracula(g, P0, 1107, Zone.RESERVA_ORO)
        from myl.engine import efectos as E
        g.registrar_habilidades_de(agua)
        E.destruir(g, P0, 1, carta=agua.uid, a="propio")
        responder_dracula(g, elegir=uids(propios))
        self.assertLessEqual(len(g.state.jugadores[0].cementerio), 1)

    def test_c1107_paga_un_oro_y_busca_oro_arma_o_totem(self):
        g = partida_dracula(110703)
        agua = colocar_dracula(g, P0, 1107, Zone.RESERVA_ORO)
        oro = poner(g, P0, ORO, Zone.CASTILLO)
        aliado = poner(g, P0, ALIADO, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        activar_dracula(g, agua, 0, oro.uid)
        self.assertIs(oro.zona, Zone.MANO)
        self.assertIs(aliado.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[0].oro_pagado), 1)


class BayouStJohn1188(PlantillaDracula):
    def test_c1188_entrada_del_catalogo(self):
        e = self.assert_entrada(1188, completo_carta=True)
        self.assertEqual(e["programa"][0]["pasos"][0],
                         {"v": "robar", "params": {"n": 2}})
        self.assertEqual(len(e["activadas"]), 2)
        self.assertEqual([o["id"] for o in e["activadas"][0]["opciones"]],
                         ["descarta", "destruye"])

    def test_c1188_etb_roba_dos(self):
        g = partida_dracula(118801)
        con_castillo(g, P0, 4, excluir=(1188,))
        was = colocar_dracula(g, P0, 1188, Zone.MANO)
        jugar_dracula(g, was)
        self.assertIs(was.zona, Zone.LINEA_APOYO)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    def test_c1188_descarta_para_dar_mas1_y_furia(self):
        g = partida_dracula(118802)
        bayou = colocar_dracula(g, P0, 1188, Zone.LINEA_APOYO)
        coste = poner(g, P0, RELLENO, Zone.MANO)
        a = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        b = poner(g, P0, FURIA2, Zone.LINEA_DEFENSA)   # coste 2
        base_a = g.db.get(a.def_id).fuerza
        base_b = g.db.get(b.def_id).fuerza
        activar_dracula(g, bayou, 0, a.uid, b.uid, coste.uid)
        self.assertEqual(g.fuerza_efectiva(a), base_a + 1)
        self.assertEqual(g.fuerza_efectiva(b), base_b + 1)
        self.assertTrue(
            C.keywords_con_auras(g, a, registrar=False) & KW_FURIA)

    def test_c1188_fase_final_destierra_tres_del_cementerio_rival(self):
        g = partida_dracula(118803)
        bayou = colocar_dracula(g, P0, 1188, Zone.LINEA_APOYO)
        rivales = relleno_dracula(g, P1, Zone.CEMENTERIO, 4, excluir=(1188,))
        activar_dracula(g, bayou, 2, *uids(rivales[:3]))
        self.assertEqual(len(g.state.jugadores[1].cementerio), 1)
        self.assertEqual(len(g.state.jugadores[1].destierro), 3)


if __name__ == "__main__":
    unittest.main()
