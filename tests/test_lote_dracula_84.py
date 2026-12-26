"""Lote 84 de la edicion Dracula: #1005/#1024 MUMA PADURII.

Clausulas:
1. Una vez por turno, juega un Aliado de coste 1 de tu mano o Cementerio sin
   pagar su coste.
2. En la Fase Final puedes subirlo (un Aliado de coste 1) a tu mano.
3. Una vez por turno, Roba hasta dos cartas y no puedes ser afectado por
   efectos oponentes hasta tu proximo turno.
4. Los Aliados oponentes pierden 2 de Fuerza.

#1024 es reimpresion con texto identico: comparte programa y pruebas.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, Zone, activaciones_dracula, colocar_dracula,
    def_de_dracula, neutralizar_dracula, partida_dracula, relleno_dracula,
    responder_dracula,
)

P0, P1 = 0, 1
MUMA = 1005
MUMA_REIMPRESION = 1024
ALIADO_1 = 1050        # Aliado de coste 1 (fixture inerte)
ALIADO_2 = 1152        # Aliado de coste 2 (fixture inerte)


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def con_muma(seed, numero=MUMA):
    g = partida_dracula(seed)
    muma = colocar_dracula(g, P0, numero, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(muma)
    return g, muma


def activacion(g, muma, indice):
    clave = ("activada:muma_juega_aliado_coste_1" if indice==0
             else "activada:muma_roba_dos_proteccion")
    return next(a for a in activaciones_dracula(g,muma)
                if g._activadas_de(muma)[a.objetivo]["clave"]==clave)


class MumaPadurii1005(PlantillaDracula):
    def test_c1005_entrada_del_catalogo(self):
        e = self.assert_entrada(MUMA, completo_carta=True)
        auto = e["activadas"][0]
        self.assertTrue(auto["una_vez_por_turno"])
        h,cem=auto["opciones"]
        self.assertEqual([h["id"],cem["id"]],["mano","cementerio"])
        self.assertEqual(h["programa"],[{"v":"jugar","params":{
            "origen":"mano","filtro":"aliado_coste_1","sin_coste":True}}])
        self.assertEqual(h["condiciones"][0]["tipo"],"carta_en_mano_jugable")
        (ranura,)=cem["objetivos_declaracion"]
        self.assertEqual(ranura["zonas"],["cementerio"])
        self.assertEqual(ranura["filtro"],"aliado_coste_1")
        self.assertEqual((ranura["n"],ranura["minimo"]),(1,1))
        self.assertTrue(cem["programa"][0]["params"]["sin_coste"])
        # El retorno ahora lo arma la jugada anidada efectiva, no un
        # disparador que retoma cualquier aliado del historial del jugador.
        self.assertFalse(e.get("programa"))
        segunda = e["activadas"][1]
        self.assertTrue(segunda["una_vez_por_turno"])
        self.assertEqual([p["v"] for p in segunda["programa"]],
                         ["robar", "proteger_jugador"])
        self.assertEqual(segunda["programa"][0]["params"], {"n": 2, "hasta": True})
        self.assertEqual(segunda["programa"][1]["params"]["duracion"],
                         "proximo_turno")
        (aura,) = e["continuas"]
        self.assertEqual(aura["ambito"], "aliados_oponentes")
        self.assertEqual(aura["efectos"], [{"tipo": "fuerza", "valor": -2}])

    def test_c1024_reimpresion_comparte_programa(self):
        base = self.assert_entrada(MUMA, completo_carta=True)
        copia = self.assert_entrada(MUMA_REIMPRESION, completo_carta=True)
        self.assertEqual(base["activadas"], copia["activadas"])
        self.assertEqual(base.get("programa"), copia.get("programa"))
        self.assertEqual(base["continuas"], copia["continuas"])

    def test_c1024_juega_gratis_un_aliado_de_coste_1(self):
        g, muma = con_muma(1024001, MUMA_REIMPRESION)
        aliado = poner(g, P0, ALIADO_1, Zone.MANO)
        g.aplicar(activacion(g, muma, 0))
        responder_dracula(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 0)

    def test_c1024_fase_final_sube_un_aliado_de_coste_1(self):
        g, muma = con_muma(1024002, MUMA_REIMPRESION)
        aliado = poner(g, P0, ALIADO_1, Zone.MANO)
        g.aplicar(activacion(g, muma, 0))
        responder_dracula(g, elegir=[aliado.uid])
        g.state.tp = TP.FASE_FINAL_LIBRE
        g._disparar_ventana("fase_final")
        responder_dracula(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.MANO)

    def test_c1024_los_aliados_oponentes_pierden_dos(self):
        g, muma = con_muma(1024003, MUMA_REIMPRESION)
        rival = poner(g, P1, ALIADO_1, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(rival),
                         g.db.get(rival.def_id).fuerza - 2)

    def test_c1005_juega_aliado_de_coste_1_de_la_mano_sin_pagar(self):
        g, muma = con_muma(1005001)
        aliado = poner(g, P0, ALIADO_1, Zone.MANO)
        g.aplicar(activacion(g, muma, 0))
        responder_dracula(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 0)

    def test_c1005_juega_aliado_de_coste_1_del_cementerio_sin_pagar(self):
        g, muma = con_muma(1005002)
        aliado = poner(g, P0, ALIADO_1, Zone.CEMENTERIO)
        g.aplicar(activacion(g, muma, 0))
        responder_dracula(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 0)
        # Jugar desde el Cementerio por esta via no es Exhumar: no se destierra.
        self.assertEqual(g.state.jugadores[P0].destierro, [])

    def test_c1005_el_aliado_jugado_dispara_su_etb(self):
        g, muma = con_muma(1005012)
        bandidos = colocar_dracula(g, P0, 1094, Zone.MANO)  # ETB: rival Bota 3
        g.registrar_habilidades_de(bandidos)
        relleno_dracula(g, P1, Zone.CASTILLO, 6)
        g.aplicar(activacion(g, muma, 0))
        responder_dracula(g, elegir=[bandidos.uid])
        self.assertIs(bandidos.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 3)

    def test_c1005_los_dos_contadores_son_independientes(self):
        g, muma = con_muma(1005013)
        aliado = poner(g, P0, ALIADO_1, Zone.MANO)
        g.aplicar(activacion(g, muma, 0))
        responder_dracula(g, elegir=[aliado.uid])
        self.assertNotIn(0, [a.objetivo for a in activaciones_dracula(g, muma)])
        self.assertIn(2, [a.objetivo for a in activaciones_dracula(g, muma)])
        relleno_dracula(g, P0, Zone.CASTILLO, 2)
        g.aplicar(activacion(g, muma, 1))
        responder_dracula(g)
        self.assertNotIn(0, [a.objetivo for a in activaciones_dracula(g, muma)])
        self.assertNotIn(2, [a.objetivo for a in activaciones_dracula(g, muma)])

    def test_c1005_no_ofrece_la_jugada_sin_aliado_de_coste_1(self):
        g, muma = con_muma(1005003)
        poner(g, P0, ALIADO_2, Zone.MANO)
        poner(g, P0, ALIADO_2, Zone.CEMENTERIO)
        ofrecidas = [a.objetivo for a in activaciones_dracula(g, muma)]
        self.assertNotIn(0, ofrecidas)
        self.assertNotIn(1, ofrecidas)
        self.assertIn(2, ofrecidas)

    def test_c1005_no_repite_la_jugada_gratis_en_el_turno(self):
        g, muma = con_muma(1005004)
        primero = poner(g, P0, ALIADO_1, Zone.MANO)
        g.aplicar(activacion(g, muma, 0))
        responder_dracula(g, elegir=[primero.uid])
        poner(g, P0, ALIADO_1, Zone.MANO)
        poner(g, P0, ALIADO_1, Zone.CEMENTERIO)
        ofrecidas = [a.objetivo for a in activaciones_dracula(g, muma)]
        self.assertNotIn(0, ofrecidas)
        self.assertNotIn(1, ofrecidas)

    def test_c1005_fase_final_sube_un_aliado_de_coste_1(self):
        g, muma = con_muma(1005005)
        aliado = poner(g, P0, ALIADO_1, Zone.MANO)
        g.aplicar(activacion(g, muma, 0))
        responder_dracula(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        g.state.tp = TP.FASE_FINAL_LIBRE
        g._disparar_ventana("fase_final")
        responder_dracula(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.MANO)

    def test_c1005_fase_final_no_sube_aliados_de_coste_2(self):
        g, muma = con_muma(1005006)
        aliado = poner(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        g.state.tp = TP.FASE_FINAL_LIBRE
        g._disparar_ventana("fase_final")
        responder_dracula(g, vaciar=True)
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)

    def test_c1005_fase_final_sin_jugada_de_coste_1_no_ofrece(self):
        g, muma = con_muma(1005010)
        aliado = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        g.state.tp = TP.FASE_FINAL_LIBRE
        g._disparar_ventana("fase_final")
        self.assertEqual(g.elecciones, [])
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)

    def test_c1005_no_retorna_despues_del_turno_de_activacion(self):
        g, muma = con_muma(1005011)
        aliado = poner(g, P0, ALIADO_1, Zone.MANO)
        g.aplicar(activacion(g, muma, 0))
        responder_dracula(g, elegir=[aliado.uid])
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.turno += 1
        g.state.tp = TP.FASE_FINAL_LIBRE
        g._disparar_ventana("fase_final")
        self.assertEqual(g.elecciones, [])
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)

    def test_c1005_retorna_en_la_final_del_mismo_turno_rival_si_hizo_la_jugada(self):
        g, muma = con_muma(1005014)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.prioridad = P0
        g.state.tp = TP.GUERRA_TALISMANES
        aliado = poner(g, P0, ALIADO_1, Zone.MANO)
        homonimo = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        g.aplicar(activacion(g, muma, 0))
        responder_dracula(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        g.state.tp=TP.FASE_FINAL_LIBRE
        g._disparar_ventana("fase_final")
        responder_dracula(g, elegir=[homonimo.uid])
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertIs(homonimo.zona, Zone.LINEA_DEFENSA)

    def test_c1005_roba_dos_y_protege_hasta_el_proximo_turno(self):
        g, muma = con_muma(1005007)
        relleno_dracula(g, P0, Zone.CASTILLO, 3)
        g.aplicar(activacion(g, muma, 1))
        responder_dracula(g, opcion='2')
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 1)
        (proteccion,) = g.state.protecciones_jugador
        self.assertEqual(proteccion["jugador"], P0)
        self.assertEqual(proteccion["hasta_turno"], g.state.turno + 2)

    def test_c1005_roba_hasta_dos_si_hay_menos_en_el_castillo(self):
        g, muma = con_muma(1005008)
        relleno_dracula(g, P0, Zone.CASTILLO, 1)
        g.aplicar(activacion(g, muma, 1))
        responder_dracula(g, opcion='1')
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 0)

    def test_c1005_los_aliados_oponentes_pierden_dos(self):
        g, muma = con_muma(1005009)
        rival = poner(g, P1, ALIADO_1, Zone.LINEA_DEFENSA)
        propio = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        base_rival = g.db.get(rival.def_id).fuerza
        base_propio = g.db.get(propio.def_id).fuerza
        self.assertEqual(g.fuerza_efectiva(rival), base_rival - 2)
        self.assertEqual(g.fuerza_efectiva(propio), base_propio)


if __name__ == "__main__":
    unittest.main()
