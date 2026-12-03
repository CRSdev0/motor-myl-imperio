"""Lote 114 de la edicion Dracula: #1022 BALAUR.

Clausulas (texto impreso):
1. Al atacar, entrar o salir del juego, pon un Oro de tu Mano o Cementerio en
   tu Oro Pagado (un trigger por ventana).
2. El oponente paga un Oro adicional para jugar cartas de coste 0.
3. El oponente paga un Oro adicional para utilizar habilidades de cartas
   fuera del juego o de coste 0.
4. Su dano de combate va al Destierro.

#1003 BALAUR es la MISMA carta (texto identico): el lote 113 reutilizo este
JSON cambiando solo ``codigo_coleccion`` y ``numero_archivo``.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    CardType, PlantillaDracula, TP, Zone, colocar_dracula,
    partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402

P0, P1 = 0, 1
BALAUR = 1022
BALAUR_U = 1003          # misma carta, otra rareza (lote 113)
TALISMAN_COSTE_0 = 1016  # Transformacion de Lucy: coste impreso 0
ALIADO_COSTE_1 = 1189    # Vukodlak: Aliado de coste 1


def montar(seed=113001, *, activo=P0, con_balaur=True):
    """Partida con BALAUR de P0 en juego (salvo ``con_balaur=False``)."""
    g = partida_dracula(seed)
    g.state.turno = 5
    g.state.turno_de = g.state.activo = activo
    g.state.inactivo = 1 - activo
    g.state.tp = TP.VIGILIA_LIBRE
    b = None
    if con_balaur:
        b = colocar_dracula(g, P0, BALAUR, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(b)
    relleno_dracula(g, P0, Zone.CASTILLO, 10, excluir=(BALAUR, BALAUR_U))
    relleno_dracula(g, P1, Zone.CASTILLO, 10, excluir=(BALAUR, BALAUR_U))
    return g, b


def oro(g, jugador, zona):
    return relleno_dracula(
        g, jugador, zona, 1, tipo=CardType.ORO,
        excluir=(BALAUR, BALAUR_U))[0]


def activadas(g, jugador, uid):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == uid]


def fixture_activada(g, inst, *, zona=None):
    decl = {
        "clave": "act:fixture_113",
        "texto": "habilidad de prueba del lote 113",
        "programa": [{"v": "robar", "params": {"n": 1}}],
    }
    if zona is not None:
        decl["zona"] = zona
    g.habilidades[inst.def_id] = {
        "nombre": "Fixture 113", "activadas": [decl]}
    g.registrar_habilidades_de(inst)


def texto_de(numero):
    from plantilla_dracula import entrada_de_dracula

    return entrada_de_dracula(numero)["texto"]


class Balaur1003(PlantillaDracula):
    def test_c1022_entrada_del_catalogo(self):
        e = self.assert_entrada(1022, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "ataque", "salida"])
        (cont,) = e["continuas"]
        self.assertEqual(cont["ambito"], "solo_fuente")
        self.assertEqual(cont["efectos"][0],
                         {"tipo": "dano_combate", "destino": "destierro"})
        costes = {d["aplica"]: d for d in e["modificadores_coste"]}
        self.assertEqual(costes["jugar"]["objetivo"],
                         {"quien": "oponentes", "filtro": "coste_0"})
        self.assertEqual(
            costes["habilidades"]["objetivo"],
            {"quien": "oponentes", "filtro": "fuera_del_juego_o_coste_0"})

    def test_c1022_es_la_misma_carta_que_1003(self):
        # El lote 113 implemento la misma carta: solo cambian codigo y archivo.
        self.assertEqual(texto_de(1022), texto_de(1003))

    # --- clausula 1: Oro al entrar, atacar o salir ------------------------
    def test_c1022_etb_pone_un_oro_de_la_mano_en_oro_pagado(self):
        g, b = montar()
        o = oro(g, P0, Zone.MANO)
        g._registrar_y_disparar_etb(b)
        responder_dracula(g, elegir=[o.uid])
        self.assertIs(o.zona, Zone.ORO_PAGADO)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 1)

    def test_c1022_etb_pone_un_oro_del_cementerio(self):
        g, b = montar(113002)
        o = oro(g, P0, Zone.CEMENTERIO)
        g._registrar_y_disparar_etb(b)
        responder_dracula(g, elegir=[o.uid])
        self.assertIs(o.zona, Zone.ORO_PAGADO)

    def test_c1022_al_atacar_pone_un_oro(self):
        g, b = montar(113003)
        o = oro(g, P0, Zone.CEMENTERIO)
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([b.uid])
        responder_dracula(g, elegir=[o.uid])
        self.assertIs(o.zona, Zone.ORO_PAGADO)

    def test_c1022_al_salir_pone_un_oro(self):
        g, b = montar(113004)
        o = oro(g, P0, Zone.CEMENTERIO)
        g.state.mover(b, Zone.CEMENTERIO, razon="prueba")
        g.disparar_salidas_lote(
            [{"inst": b, "razon": "prueba", "controlador_previo": P0}])
        responder_dracula(g, elegir=[o.uid])
        self.assertIs(b.zona, Zone.CEMENTERIO)
        self.assertIs(o.zona, Zone.ORO_PAGADO)

    def test_c1022_sin_oros_no_hace_nada(self):
        g, b = montar(113005)
        g._registrar_y_disparar_etb(b)
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 0)

    # --- clausula 4: dano de combate al Destierro ------------------------
    def test_c1022_dano_de_combate_al_destierro(self):
        g, b = montar(113006)
        self.assertEqual(C.destino_dano_combate(g, b), "destierro")

    # --- clausula 2: jugar cartas de coste 0 -----------------------------
    def test_c1022_jugar_coste_0_cuesta_un_oro_mas(self):
        g, _b = montar(113007, activo=P1)
        carta = colocar_dracula(g, P1, TALISMAN_COSTE_0, Zone.MANO)
        g.habilidades[carta.def_id] = {
            "nombre": g.db.get(carta.def_id).nombre,
            "resolucion_talisman": {
                "objetivos_declaracion": [],
                "programa": [{"v": "robar", "params": {"n": 1}}],
            },
        }
        self.assertEqual(g.coste_adicional_total(carta, jugador=P1), 1)
        self.assertEqual(g.coste_adicional_total(carta, jugador=P0), 0)

        def ofertas():
            return [a for a in g.acciones_legales(P1)
                    if a.tipo.name == "JUGAR_CARTA" and a.uid == carta.uid]

        self.assertEqual(ofertas(), [])
        g.state.oro_de_prueba(P1)
        self.assertEqual(len(ofertas()), 1)
        g.aplicar(ofertas()[0])
        responder_dracula(g)
        self.assertEqual(g.state.jugadores[P1].reserva_oro, [])

    def test_c1022_jugar_coste_1_no_se_grava(self):
        g, _b = montar(113008, activo=P1)
        carta = colocar_dracula(g, P1, ALIADO_COSTE_1, Zone.MANO)
        self.assertEqual(g.coste_adicional_total(carta, jugador=P1), 0)
        # Con UN solo Oro puede jugarse: no se exige el Oro adicional.
        g.state.oro_de_prueba(P1)
        self.assertEqual(len([
            a for a in g.acciones_legales(P1)
            if a.tipo.name == "JUGAR_CARTA" and a.uid == carta.uid]), 1)

    # --- clausula 3: habilidades fuera del juego o de coste 0 ------------
    def test_c1022_habilidad_fuera_del_juego_cuesta_un_oro_mas(self):
        g, _b = montar(113009, activo=P1)
        c = relleno_dracula(g, P1, Zone.CEMENTERIO, 1, excluir=(BALAUR,))[0]
        fixture_activada(g, c, zona="cementerio")
        self.assertEqual(activadas(g, P1, c.uid), [])
        g.state.oro_de_prueba(P1)
        acc = activadas(g, P1, c.uid)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        self.assertEqual(g.state.jugadores[P1].reserva_oro, [])

    def test_c1022_habilidad_de_coste_0_en_juego_cuesta_un_oro_mas(self):
        g, _b = montar(113010, activo=P1)
        a = colocar_dracula(g, P1, 1013, Zone.LINEA_APOYO)  # Arma coste 0
        fixture_activada(g, a)
        self.assertEqual(activadas(g, P1, a.uid), [])
        g.state.oro_de_prueba(P1)
        self.assertEqual(len(activadas(g, P1, a.uid)), 1)

    def test_c1022_habilidad_de_coste_3_no_se_grava(self):
        g, _b = montar(113011, activo=P1)
        candidatos = relleno_dracula(
            g, P1, Zone.LINEA_DEFENSA, 6, excluir=(BALAUR,))
        c3 = next(c for c in candidatos
                  if g.db.get(c.def_id).coste_oro == 3)
        fixture_activada(g, c3)
        self.assertEqual(len(activadas(g, P1, c3.uid)), 1)

    def test_c1022_el_controlador_no_paga(self):
        g, _b = montar(113012, activo=P0)
        a = colocar_dracula(g, P0, 1013, Zone.LINEA_APOYO)
        fixture_activada(g, a)
        self.assertEqual(len(activadas(g, P0, a.uid)), 1)

    def test_c1022_sin_balaur_no_hay_recargo(self):
        g, _b = montar(113013, activo=P1, con_balaur=False)
        a = colocar_dracula(g, P1, 1013, Zone.LINEA_APOYO)
        fixture_activada(g, a)
        self.assertEqual(len(activadas(g, P1, a.uid)), 1)


if __name__ == "__main__":
    unittest.main()
