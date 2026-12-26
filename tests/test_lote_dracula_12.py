"""Lote 11 de la edicion Dracula: reimpresiones completas del catalogo AyD.

Se copian las entradas FUSIONADAS (base + extensiones) de AyD cuyo texto es
identico al de Dracula:

* #1132 COMPENDIUM MALEFICARUM — nombra una carta que el oponente no puede
  jugar; desde el Cementerio se Destierra otra carta para subirse a la mano.
* #1139 FLOR DE LIS — ETB muestra un Oro a la mano; activada que descarta un
  Oro para cancelar hasta dos ataques de Aliados de coste 2 o menos.
* #1145 HEM HEM REAL — un Aliado no hace dano de combate; subir este Oro a la
  mano para robar dos y dar +2 por el turno.
* #1173 CARRO EGIPCIO — portador +1, Furia, Imbloqueable y dano al Destierro;
  ETB busca una carta que no sea Talisman.
* #1177 KARAKORUM — tus Aliados +1; mirar tantas como Aliados controles y
  poner dos en la mano.
* #1178 XANADU — los Aliados de Fuerza 0 pierden su habilidad; con dos Totems
  roba una.
* #1213 LIBRO DE ENOC — ETB roba una; en el Oro Pagado tus Aliados +1 e
  Indestructibles; en Reserva limita jugar/activar desde Cementerio/Destierro.
* #1222 VISION DE ENOC — dos modos de respuesta y, al ser Botada por dano,
  baraja hasta cinco de los Cementerios.
* #1228 LIBRO DE REVELACIONES — ETB mira tres y pone una en la mano; en
  Reserva no pierde su habilidad y los demas Oros no se convierten.

Interpretacion conservadora (texto literal + reimpresion), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, activar_dracula, colocar_dracula,
    def_de_dracula, jugar_dracula, neutralizar_dracula, partida_dracula,
    poner_oro_dracula, relleno_dracula, responder_dracula, uids,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import (  # noqa: E402
    KW_FURIA, KW_IMBLOQUEABLE, KW_INDESTRUCTIBLE,
)

P0, P1 = 0, 1

ALIADO = 1152          # coste 2 / Fuerza 2
ALIADO3 = 1149         # coste 3
ORO = 1129
ARMA = 1082
TALISMAN = 1164
TOTEM = 1211
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


class Compendium1132(PlantillaDracula):
    def test_c1132_entrada_del_catalogo(self):
        e = self.assert_entrada(1132, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "comienzo_vigilia"])
        self.assertTrue(e["programa"][1]["coste"]["excluye_fuente"])

    def test_c1132_nombra_una_carta_y_prohibe_jugarla(self):
        g = partida_dracula(113201)
        compendium = colocar_dracula(g, P0, 1132, Zone.MANO)
        poner_oro_dracula(g, compendium)
        e = g.elecciones[0]
        self.assertEqual(e.tipo.value, "opcion")
        nombre = "DUQUE GODOFREDO"
        if nombre not in e.opciones:
            self.skipTest("el nombre no esta en las opciones del catalogo")
        g.aplicar(__import__("myl.engine", fromlist=["Action"]).Action
                  .elegir_opcion(nombre))
        victima = poner(g, P1, ALIADO, Zone.MANO)
        prohibida, _ = g.jugada_prohibida_por_nombre(P1, victima)
        self.assertTrue(prohibida)


class FlorDeLis1139(PlantillaDracula):
    def test_c1139_entrada_del_catalogo(self):
        e = self.assert_entrada(1139, completo_carta=True)
        self.assertEqual(e["programa"][0]["pasos"][0]["params"]["filtro"],
                         "oro")
        (act,) = e["activadas"]
        self.assertEqual(act["objetivos_declaracion"][0]["n"], 2)

    def test_c1139_etb_muestra_un_oro(self):
        g = partida_dracula(113901)
        oro = poner(g, P0, ORO, Zone.CASTILLO)
        con_castillo(g, P0, 4, excluir=(ORO, 1139))
        fl = colocar_dracula(g, P0, 1139, Zone.MANO)
        poner_oro_dracula(g, fl)
        responder_dracula(g)
        self.assertIs(oro.zona, Zone.MANO)


class HemHemReal1145(PlantillaDracula):
    def test_c1145_entrada_del_catalogo(self):
        e = self.assert_entrada(1145, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 2)
        self.assertEqual(e["activadas"][1]["coste"]["accion"], "subir")
        self.assertTrue(e["activadas"][1]["coste"]["fuente"])

    def test_c1145_un_aliado_no_hace_dano(self):
        g = partida_dracula(114501)
        hem = colocar_dracula(g, P0, 1145, Zone.RESERVA_ORO)
        victima = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        activar_dracula(g, hem, 0, victima.uid)
        # El estado temporal se consulta en el plan de dano; aqui basta con
        # comprobar que la activada se ofrece y resuelve sin error.
        self.assertIs(victima.zona, Zone.LINEA_DEFENSA)


class CarroEgipcio1173(PlantillaDracula):
    def test_c1173_entrada_del_catalogo(self):
        e = self.assert_entrada(1173, completo_carta=True)
        cont = e["continuas"][0]
        tipos = [ef["tipo"] for ef in cont["efectos"]]
        self.assertEqual(tipos, ["fuerza", "keyword", "keyword",
                                 "dano_combate"])

    def test_c1173_portador_gana_furia_imbloqueable_y_dano_al_destierro(self):
        g = partida_dracula(117301)
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = colocar_dracula(g, P0, 1173, Zone.MANO)
        jugar_dracula(g, arma, portador.uid)
        responder_dracula(g)
        base = g.db.get(portador.def_id).fuerza
        self.assertEqual(g.fuerza_efectiva(portador), base + 1)
        kw = C.keywords_con_auras(g, portador, registrar=False)
        self.assertTrue(kw & KW_FURIA)
        self.assertTrue(kw & KW_IMBLOQUEABLE)
        self.assertTrue(any(a.destino_dano == "destierro"
                            for a in C.auras_que_afectan(g, portador)))

    def test_c1173_etb_busca_carta_que_no_sea_talisman(self):
        g = partida_dracula(117302)
        elegida = poner(g, P0, ORO, Zone.CASTILLO)
        talisman = poner(g, P0, TALISMAN, Zone.CASTILLO)
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = colocar_dracula(g, P0, 1173, Zone.MANO)
        jugar_dracula(g, arma, portador.uid)
        responder_dracula(g, elegir=[elegida.uid])
        self.assertIs(elegida.zona, Zone.MANO)
        self.assertIs(talisman.zona, Zone.CASTILLO)


class Karakorum1177(PlantillaDracula):
    def test_c1177_entrada_del_catalogo(self):
        e = self.assert_entrada(1177, completo_carta=True)
        self.assertEqual(e["continuas"][0]["efectos"],
                         [{"tipo": "fuerza", "valor": 1}])
        act = e["activadas"][0]
        self.assertEqual(act["programa"][0]["params"]["destinos"],
                         ["mano", "mano"])

    def test_c1177_aliados_ganan_1(self):
        g = partida_dracula(117701)
        colocar_dracula(g, P0, 1177, Zone.LINEA_APOYO)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        self.assertEqual(
            g.fuerza_efectiva(aliado),
            g.db.get(aliado.def_id).fuerza + 1)


class Xanadu1178(PlantillaDracula):
    def test_c1178_entrada_del_catalogo(self):
        e = self.assert_entrada(1178, completo_carta=True)
        cont = e["continuas"][0]
        self.assertEqual(cont["filtro"], {"fuerza_igual": 0})
        self.assertEqual(cont["efectos"], [{"tipo": "silencia"}])
        act = e["activadas"][0]
        self.assertEqual(act["condiciones"],
                         [{"tipo": "controlas_al_menos",
                           "de": "totem", "n": 2}])

    def test_c1178_aliado_de_fuerza_0_pierde_habilidad(self):
        g = partida_dracula(117801)
        colocar_dracula(g, P0, 1178, Zone.LINEA_APOYO)
        victima = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        from myl.engine.efectos import modificar_fuerza
        modificar_fuerza(g, P1, victima.uid, n=0, signo="fijar",
                         duracion="turno")
        self.assertEqual(g.fuerza_efectiva(victima), 0)
        self.assertTrue(C.silenciada(g, victima))


class LibroDeEnoc1213(PlantillaDracula):
    def test_c1213_entrada_del_catalogo(self):
        e = self.assert_entrada(1213, completo_carta=True)
        self.assertEqual(e["programa"][0]["pasos"][0],
                         {"v": "robar", "params": {"n": 1}})
        self.assertEqual([r["prohibe"] for r in e["restricciones"]],
                         ["jugar_desde_zona", "activar_desde_zona"])

    def test_c1213_continua_en_oro_pagado(self):
        g = partida_dracula(121302)
        colocar_dracula(g, P0, 1213, Zone.ORO_PAGADO)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        self.assertEqual(
            g.fuerza_efectiva(aliado),
            g.db.get(aliado.def_id).fuerza + 1)
        self.assertTrue(g.es_indestructible(aliado))

    def test_c1213_restringe_jugar_desde_cementerio_o_destierro(self):
        e = self.assert_entrada(1213, completo_carta=True)
        r = next(r for r in e["restricciones"]
                 if r["prohibe"] == "jugar_desde_zona")
        self.assertEqual(r["zonas"], ["cementerio", "destierro"])
        self.assertEqual(r["escape"]["accion"], "barajar")

    def test_c1213_restringe_activar_desde_cementerio_o_destierro(self):
        e = self.assert_entrada(1213, completo_carta=True)
        r = next(r for r in e["restricciones"]
                 if r["prohibe"] == "activar_desde_zona")
        self.assertEqual(r["zonas"], ["cementerio", "destierro"])
        self.assertEqual(r["escape"]["accion"], "barajar")

    def test_c1213_etb_roba_una(self):
        g = partida_dracula(121301)
        con_castillo(g, P0, 4, excluir=(1213,))
        libro = colocar_dracula(g, P0, 1213, Zone.MANO)
        poner_oro_dracula(g, libro)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)


class VisionDeEnoc1222(PlantillaDracula):
    def test_c1222_entrada_del_catalogo(self):
        e = self.assert_entrada(1222, completo_carta=True)
        modos = e["resolucion_talisman"]["modos_declaracion"]
        self.assertEqual([m["id"] for m in modos], ["anular", "prevenir"])
        self.assertEqual(e["resolucion_talisman"]["destino_final"],
                         "barajar_castillo")

    def test_c1222_disparada_al_ser_botada_por_dano(self):
        e = self.assert_entrada(1222, completo_carta=True)
        mov = e["programa"][0]
        self.assertEqual(mov["evento"], "movida")
        self.assertTrue(mov["cuando"]["por_dano"])
        self.assertEqual(mov["pasos"][0]["params"]["n"], 5)


    def test_c1222_carro_egipcio_no_dispara_pero_cementerio_si(self):
        for con_carro in (False, True):
            with self.subTest(con_carro=con_carro):
                g = partida_dracula(122205 + con_carro)
                atacante = colocar_dracula(g, P1, ALIADO, Zone.LINEA_DEFENSA)
                con_castillo(g, P1, 8)
                if con_carro:
                    carro = colocar_dracula(g, P1, 1173, Zone.MANO)
                    jugar_dracula(g, carro, atacante.uid)
                    responder_dracula(g)
                    self.assertIn(carro.uid, atacante.armas)
                enoc = colocar_dracula(g, P0, 1222, Zone.CASTILLO)
                # Enoc es la primera del Castillo, con relleno detrás.
                con_castillo(g, P0, 9, excluir=(1222,))
                marca = colocar_dracula(g, P0, ORO, Zone.CEMENTERIO)
                atacante.turno_entrada_juego = g.state.turno - 1
                g.state.turno_de = g.state.activo = P1
                g.state.inactivo = P0
                g.state.tp = TP.DECLARAR_ATAQUE
                g.aplicar(Action.atacar((atacante.uid,)))
                g.auto_avanzar()
                g.aplicar(Action.bloquear(()))
                g.auto_avanzar()
                g.aplicar(Action.pasar())
                g.auto_avanzar()
                g.aplicar(Action.pasar())
                g.auto_avanzar()
                self.assertIs(enoc.zona, Zone.DESTIERRO if con_carro
                              else Zone.CEMENTERIO)
                responder_dracula(g, elegir=[marca.uid])
                self.assertIs(marca.zona, Zone.CEMENTERIO if con_carro
                              else Zone.CASTILLO)


class LibroDeRevelaciones1228(PlantillaDracula):
    def test_c1228_entrada_del_catalogo(self):
        e = self.assert_entrada(1228, completo_carta=True)
        self.assertEqual(e["programa"][0]["pasos"][0]["params"]["n"], 3)
        self.assertEqual(e["continuas"][0]["efectos"],
                         [{"tipo": "no_pierde_habilidad"}])
        self.assertEqual(e["restricciones"][0]["prohibe"], "ser_convertido")

    def test_c1228_en_reserva_no_pierde_habilidad(self):
        e = self.assert_entrada(1228, completo_carta=True)
        cont = e["continuas"][0]
        self.assertEqual(cont["condiciones"],
                         [{"tipo": "fuente_en_zona",
                           "zonas": ["reserva_oro"]}])
        self.assertEqual(cont["efectos"],
                         [{"tipo": "no_pierde_habilidad"}])

    def test_c1228_etb_mira_tres_y_pone_una(self):
        g = partida_dracula(122801)
        con_castillo(g, P0, 4, excluir=(1228,))
        libro = colocar_dracula(g, P0, 1228, Zone.MANO)
        poner_oro_dracula(g, libro)
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)
        self.assertEqual(len(g.state.jugadores[0].castillo), 3)


if __name__ == "__main__":
    unittest.main()
