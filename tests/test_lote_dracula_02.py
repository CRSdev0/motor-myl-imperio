"""Lote 1 de la edicion Dracula: reimpresiones con texto identico a AyD.

Las ocho cartas de este lote tienen el MISMO texto impreso que una carta de
Angeles y Demonios ya implementada y probada. Se copia su declaracion completa
(programa, activadas, continuas, restricciones, limites y modificadores de
coste) y se vuelve a probar cada clausula sobre ``myl_dracula.sqlite`` y
``datos/programas_dracula/``.

Cartas:

* #1130 CAMINO DEL INCA — limite de copias y recargo por jugar sin pagar.
* #1136 CARRO DE SOL — concede Furia/Indestructible/Imbloqueable; desde la
  Reserva se Destierra para Desterrar una carta de coste 2 o menos.
* #1138 LEGION DE HONOR — +1 a tus Aliados en Reserva; pagarlo mueve un Oro
  oponente a su Oro Pagado.
* #1140 GUITARRA MORISCA — Destruirlo suprime todo el dano del turno;
  Desterrarlo del Cementerio baraja hasta tres.
* #1146 ABU SIMBEL — +1 a tus Aliados; ETB devuelve el control a los duenos;
  restricciones de perder habilidad y ganar control ajeno.
* #1148 HIDROMIEL — ETB baraja hasta tres de un Cementerio y roba dos.
* #1174 HACHA DANESA — portador +2; Vigilia: baraja un Aliado oponente de
  coste 2 o menos y roba.
* #1211 EL ABISMO — mirar mano rival y barajar; destierro por Totem; los
  Totems no pierden su habilidad.

Interpretacion conservadora (texto literal + reimpresion), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, Zone, activaciones_dracula,
    activar_dracula, colocar_dracula,
    def_de_dracula, eventos_dracula, jugar_dracula, neutralizar_dracula,
    partida_dracula, poner_oro_dracula, relleno_dracula, responder_dracula,
    uids,
)
from myl.engine import Deck, GameError  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.efectos import aplicar_programa  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402

P0, P1 = 0, 1

ALIADO = 1152          # Duque Godofredo (coste 2, Fuerza 2): fixture inerte
CABALLERO = 1149       # Sir Persival (Caballero, Fuerza 2): fixture inerte
ORO = 1129             # Huitzilin: Oro fixture
TOTEM = 1211           # El Abismo: Totem de coste 2


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


class CaminoDelInca1130(PlantillaDracula):
    def test_c1130_entrada_del_catalogo(self):
        e = self.assert_entrada(1130, completo_carta=True)
        self.assertEqual(e["limites"], [{"tipo": "controlar_copias"}])
        self.assertEqual(len(e["modificadores_coste"]), 1)

    def test_c1130_solo_una_copia(self):
        g = partida_dracula(113001)
        colocar_dracula(g, P0, 1130, Zone.RESERVA_ORO)
        segunda = colocar_dracula(g, P0, 1130, Zone.MANO)
        self.assertFalse(g.puede_entrar_en_juego(segunda, P0)[0])
        ajena = colocar_dracula(g, P1, 1130, Zone.MANO)
        self.assertTrue(g.puede_entrar_en_juego(ajena, P1)[0])

    def test_c1130_jugar_sin_pagar_cuesta_un_oro_adicional(self):
        g = partida_dracula(113002)
        colocar_dracula(g, P1, 1130, Zone.RESERVA_ORO)
        a = poner(g, P0, ALIADO, Zone.CEMENTERIO)
        self.assertEqual(g.coste_adicional_total(a, P0, sin_pagar_coste=True), 1)
        self.assertEqual(g.coste_adicional_total(a, P1, sin_pagar_coste=True), 1)
        self.assertEqual(g.coste_adicional_total(a, P0), 0)

    def test_c1130_solo_mientras_esta_en_la_reserva(self):
        g = partida_dracula(113003)
        a = poner(g, P0, ALIADO, Zone.CEMENTERIO)
        inca = colocar_dracula(g, P1, 1130, Zone.RESERVA_ORO)
        self.assertEqual(g.coste_adicional_total(a, P0, sin_pagar_coste=True), 1)
        g.state.mover(inca, Zone.ORO_PAGADO, razon="prueba")
        self.assertEqual(g.coste_adicional_total(a, P0, sin_pagar_coste=True), 0)


class CarroDeSol1136(PlantillaDracula):
    def test_c1136_entrada_del_catalogo(self):
        e = self.assert_entrada(1136, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 2)
        ids = [o["id"] for o in e["activadas"][0]["opciones"]]
        self.assertEqual(ids, ["furia", "indestructible", "imbloqueable"])

    def test_c1136_concede_furia_por_el_turno(self):
        g = partida_dracula(113601)
        carro = colocar_dracula(g, P0, 1136, Zone.RESERVA_ORO)
        victima = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        activar_dracula(g, carro, 0, victima.uid, opcion="furia")
        self.assertTrue(
            C.keywords_con_auras(g, victima, registrar=False) & KW_FURIA)
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(
            C.keywords_con_auras(g, victima, registrar=False) & KW_FURIA)

    def test_c1136_concede_indestructible(self):
        g = partida_dracula(113602)
        carro = colocar_dracula(g, P0, 1136, Zone.RESERVA_ORO)
        victima = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        activar_dracula(g, carro, 1, victima.uid)
        self.assertTrue(g.es_indestructible(victima))

    def test_c1136_no_ofrece_aliados_de_coste_3(self):
        g = partida_dracula(113603)
        carro = colocar_dracula(g, P0, 1136, Zone.RESERVA_ORO)
        caro = poner(g, P0, CABALLERO, Zone.LINEA_DEFENSA)   # coste 3
        self.assertEqual(activaciones_dracula(g, carro), [])
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)

    def test_c1136_desterrarlo_de_la_reserva_destierra_coste_2_o_menos(self):
        g = partida_dracula(113604)
        carro = colocar_dracula(g, P0, 1136, Zone.RESERVA_ORO)
        victima = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        activar_dracula(g, carro, 3, victima.uid)
        self.assertIs(carro.zona, Zone.DESTIERRO)
        self.assertIs(victima.zona, Zone.DESTIERRO)


class LegionDeHonor1138(PlantillaDracula):
    def test_c1138_entrada_del_catalogo(self):
        e = self.assert_entrada(1138, completo_carta=True)
        self.assertEqual(e["continuas"][0]["condiciones"],
                         [{"tipo": "en_zona", "zonas": ["Reserva de Oro"]}])
        self.assertEqual(len(e["activadas"]), 1)

    def test_c1138_en_reserva_aliados_ganan_1(self):
        g = partida_dracula(113801)
        colocar_dracula(g, P0, 1138, Zone.RESERVA_ORO)
        propio = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        rival = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        base = g.db.get(propio.def_id).fuerza
        self.assertEqual(g.fuerza_efectiva(propio), base + 1)
        self.assertEqual(g.fuerza_efectiva(rival), base)

    def test_c1138_fuera_de_la_reserva_no_da_fuerza(self):
        g = partida_dracula(113802)
        colocar_dracula(g, P0, 1138, Zone.ORO_PAGADO)
        propio = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        self.assertEqual(
            g.fuerza_efectiva(propio), g.db.get(propio.def_id).fuerza)

    def test_c1138_pagarlo_mueve_un_oro_oponente_a_su_oro_pagado(self):
        g = partida_dracula(113803)
        legion = colocar_dracula(g, P0, 1138, Zone.RESERVA_ORO)
        oro_rival = poner(g, P1, ORO, Zone.RESERVA_ORO)
        activar_dracula(g, legion, 0)
        self.assertIs(legion.zona, Zone.ORO_PAGADO)
        self.assertIs(oro_rival.zona, Zone.ORO_PAGADO)
        self.assertEqual(oro_rival.owner, P1)


class GuitarraMorisca1140(PlantillaDracula):
    def test_c1140_entrada_del_catalogo(self):
        e = self.assert_entrada(1140, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 2)

    def test_c1140_destruirla_suprime_todo_el_dano_del_turno(self):
        g = partida_dracula(114001)
        oro = colocar_dracula(g, P0, 1140, Zone.RESERVA_ORO)
        activar_dracula(g, oro, 0)
        self.assertIs(oro.zona, Zone.CEMENTERIO)
        self.assertEqual(g.dano_recibido(P0, 5, via="combate"), 0)
        self.assertEqual(g.dano_recibido(P0, 5, via="directo"), 0)
        g.state.expirar_efectos_fin_turno()
        self.assertEqual(g.dano_recibido(P0, 5, via="combate"), 5)

    def test_c1140_desterrarla_del_cementerio_baraja_hasta_tres(self):
        g = partida_dracula(114002)
        oro = colocar_dracula(g, P0, 1140, Zone.CEMENTERIO)
        cementerio = relleno_dracula(
            g, P0, Zone.CEMENTERIO, 4, excluir=(1140,))
        antes = len(g.state.jugadores[P0].cementerio)
        activar_dracula(g, oro, 1, *uids(cementerio[:3]))
        self.assertIs(oro.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].cementerio), antes - 4)


class AbuSimbel1146(PlantillaDracula):
    def test_c1146_entrada_del_catalogo(self):
        e = self.assert_entrada(1146, completo_carta=True)
        self.assertEqual(e["continuas"][0]["efectos"],
                         [{"tipo": "fuerza", "valor": 1}])
        self.assertEqual(
            [r["prohibe"] for r in e["restricciones"]],
            ["perder_habilidad", "ganar_control"])

    def test_c1146_aliados_propios_ganan_1(self):
        g = partida_dracula(114601)
        colocar_dracula(g, P0, 1146, Zone.RESERVA_ORO)
        propio = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        rival = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        base = g.db.get(propio.def_id).fuerza
        self.assertEqual(g.fuerza_efectiva(propio), base + 1)
        self.assertEqual(g.fuerza_efectiva(rival), base)

    def test_c1146_etb_devuelve_el_control_a_los_duenos(self):
        g = partida_dracula(114602)
        propia = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA, controlador=P1)
        ajena = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA, controlador=P0)
        oro = colocar_dracula(g, P0, 1146, Zone.MANO)
        poner_oro_dracula(g, oro)
        responder_dracula(g)
        self.assertEqual(propia.jugador_de_juego, P0)
        self.assertEqual(ajena.jugador_de_juego, P1)

    def test_c1146_tus_aliados_no_pierden_habilidad_y_no_se_roba(self):
        g = partida_dracula(114603)
        colocar_dracula(g, P0, 1146, Zone.RESERVA_ORO)
        propio = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        ajeno = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        self.assertTrue(g.prohibe_perder_habilidad(propio)[0])
        self.assertFalse(g.prohibe_perder_habilidad(ajeno)[0])
        self.assertTrue(g.prohibe_ganar_control(ajeno, P0)[0])
        self.assertFalse(g.prohibe_ganar_control(propio, P0)[0])


class SantaDiestra1133(PlantillaDracula):
    def test_c1133_entrada_del_catalogo(self):
        e = self.assert_entrada(1133, completo_carta=True)
        (act,) = e["activadas"]
        self.assertEqual(act["coste"],
                         {"tipo": "accion", "accion": "desterrar",
                          "fuente": True})
        self.assertEqual(act["respuesta"],
                         {"categoria": "anular", "sin_pagar_coste": True})

    def test_c1133_anula_una_carta_jugada_sin_pagar_su_coste(self):
        g = partida_dracula(113301)
        santa = colocar_dracula(g, P1, 1133, Zone.RESERVA_ORO)
        a = poner(g, P0, ALIADO, Zone.MANO)
        aplicar_programa(g, [{
            "v": "jugar",
            "params": {"origen": "mano", "sin_coste": True,
                       "filtro": "aliado"},
        }], P0)
        # La jugada queda pendiente de respuesta (Paso D).
        self.assertTrue(any(e.jugador == P1 for e in g.elecciones))
        acc = [x for x in g.acciones_legales(P1)
               if x.tipo.name == "ACTIVAR_HABILIDAD" and x.uid == santa.uid]
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        responder_dracula(g)
        self.assertEqual(len(eventos_dracula(g, "jugada_anulada")), 1)
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertIs(santa.zona, Zone.DESTIERRO)


class Hidromiel1148(PlantillaDracula):
    def _elegir_cementerio(self, g, lado):
        e = g.elecciones[0]
        self.assertEqual(e.tipo.value, "opcion")
        self.assertEqual(set(e.opciones), {"cementerio_propio", "cementerio_rival"})
        g.aplicar(Action.elegir_opcion("cementerio_" + lado))
        return g.elecciones[0]

    def _cerrar_blancos_en_a(self, g, elegidas):
        e = g.elecciones[0]
        self.assertEqual(e.tipo.value, "cartas")
        g.aplicar(Action.elegir_cartas(tuple(elegidas)))
        if g.elecciones and g.elecciones[0] is e:
            self.assertEqual(set(e.eleccion_uids), set(elegidas))
            g.aplicar(Action.elegir_cartas(tuple(elegidas)))
        d = g.elecciones[0]
        self.assertEqual(d.tipo.value, "respuesta")
        m = g._marco_por_id(d.marco)
        self.assertEqual(m.clave, "etb:hidromiel_baraja_tres_roba_dos")
        self.assertEqual({o["uid"] for o in m.objetivos}, set(elegidas))
        return m

    def test_c1148_entrada_del_catalogo(self):
        e = self.assert_entrada(1148, completo_carta=True)
        modos = e["programa"][0]["modos_declaracion"]
        self.assertEqual({m["id"] for m in modos}, {"cementerio_propio", "cementerio_rival"})
        for m in modos:
            (ranura,) = m["objetivos_declaracion"]
            self.assertEqual(ranura["de"], m["id"].removeprefix("cementerio_"))
            self.assertEqual(ranura["zonas"], ["cementerio"])
            self.assertEqual((ranura["minimo"], ranura["n"]), (0, 3))
            self.assertEqual(ranura["movimiento_cementerio"], "barajar")
            self.assertEqual(m["pasos"][0], {"v": "barajar", "params": {"carta": {"ref": ranura["clave"]}}})
            self.assertEqual(m["pasos"][1], {"v": "robar", "params": {"n": 2}})

    def test_c1148_baraja_de_un_cementerio_y_roba_dos(self):
        g = partida_dracula(114801)
        g.modo_ventana_respuesta = "siempre"
        con_castillo(g, P0, 6)
        propio = relleno_dracula(g, P0, Zone.CEMENTERIO, 3)
        rival = relleno_dracula(g, P1, Zone.CEMENTERIO, 3)
        h = colocar_dracula(g, P0, 1148, Zone.MANO)
        poner_oro_dracula(g, h)
        e = self._elegir_cementerio(g, "rival")
        self.assertEqual((e.minimo, e.maximo), (0, 3))
        self.assertEqual(set(e.candidatos), set(uids(rival)))
        with self.assertRaises(GameError):
            g.aplicar(Action.elegir_cartas((propio[0].uid, rival[0].uid)))
        elegidas = uids(rival[:2])
        self._cerrar_blancos_en_a(g, elegidas)
        self.assertEqual(len(g.state.jugadores[0].mano), 0)
        self.assertEqual(len(g.state.jugadores[1].cementerio), 3)
        self.assertEqual(len(g.state.jugadores[0].cementerio), 3)
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[1].cementerio), 1)
        self.assertEqual(len(g.state.jugadores[0].cementerio), 3)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)
        for uid in elegidas:
            self.assertIn(uid, uids(g.state.jugadores[1].castillo))

    def test_c1148_puede_elegir_cero_y_solo_roba(self):
        g = partida_dracula(114802)
        g.modo_ventana_respuesta = "siempre"
        con_castillo(g, P0, 6)
        relleno_dracula(g, P0, Zone.CEMENTERIO, 3)
        h = colocar_dracula(g, P0, 1148, Zone.MANO)
        poner_oro_dracula(g, h)
        self._elegir_cementerio(g, "propio")
        self._cerrar_blancos_en_a(g, ())
        self.assertEqual(len(g.state.jugadores[0].mano), 0)
        self.assertEqual(len(g.state.jugadores[0].cementerio), 3)
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[0].cementerio), 3)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)


class HachaDanesa1174(PlantillaDracula):
    def test_c1174_entrada_del_catalogo(self):
        e = self.assert_entrada(1174, completo_carta=True)
        self.assertEqual(e["continuas"][0]["efectos"],
                         [{"tipo": "fuerza", "valor": 2}])
        self.assertEqual(len(e["activadas"]), 1)

    def test_c1174_portador_gana_2_de_fuerza(self):
        g = partida_dracula(117401)
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = colocar_dracula(g, P0, 1174, Zone.MANO)
        jugar_dracula(g, arma, portador.uid)
        responder_dracula(g)
        self.assertEqual(
            g.fuerza_efectiva(portador),
            g.db.get(portador.def_id).fuerza + 2)

    def test_c1174_vigilia_baraja_aliado_oponente_de_coste_2_y_roba(self):
        g = partida_dracula(117402)
        con_castillo(g, P0, 6)
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = colocar_dracula(g, P0, 1174, Zone.MANO)
        jugar_dracula(g, arma, portador.uid)
        responder_dracula(g)
        victima = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)    # coste 2
        mano_antes = len(g.state.jugadores[P0].mano)
        activar_dracula(g, arma, 0, victima.uid)
        self.assertIs(victima.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 1)

    def test_c1174_no_ofrece_aliados_de_coste_3(self):
        g = partida_dracula(117403)
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = colocar_dracula(g, P0, 1174, Zone.MANO)
        jugar_dracula(g, arma, portador.uid)
        responder_dracula(g)
        caro = poner(g, P1, CABALLERO, Zone.LINEA_DEFENSA)   # coste 3
        self.assertEqual(activaciones_dracula(g, arma), [])
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)


class ElAbismo1211(PlantillaDracula):
    def test_c1211_entrada_del_catalogo(self):
        e = self.assert_entrada(1211, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 2)
        self.assertEqual(e["restricciones"][0]["prohibe"],
                         "perder_habilidad")

    def test_c1211_mira_la_mano_rival_y_baraja_una_carta_valida(self):
        g = partida_dracula(121101)
        abismo = colocar_dracula(g, P0, TOTEM, Zone.LINEA_APOYO)
        valida = poner(g, P1, 1164, Zone.MANO)   # Talisman de coste 1
        aliado = poner(g, P1, ALIADO, Zone.MANO)
        cara = poner(g, P1, CABALLERO, Zone.MANO)      # coste 3
        activar_dracula(g, abismo, 0, valida.uid)
        self.assertIs(valida.zona, Zone.CASTILLO)
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertIs(cara.zona, Zone.MANO)

    def test_c1211_destierra_por_totem_y_roba_dos(self):
        g = partida_dracula(121102)
        abismo = colocar_dracula(g, P0, TOTEM, Zone.LINEA_APOYO)
        colocar_dracula(g, P0, TOTEM, Zone.LINEA_APOYO)
        con_castillo(g, P0, 6)
        castillo_rival = con_castillo(g, P1, 6)
        mano_antes = len(g.state.jugadores[P0].mano)
        activar_dracula(g, abismo, 1)
        self.assertEqual(len(g.state.jugadores[1].castillo), 4)
        self.assertEqual(len(g.state.jugadores[0].mano), mano_antes + 2)
        # las dos desterradas salen del Castillo rival
        self.assertEqual(len(g.state.jugadores[1].destierro), 2)
        self.assertEqual(
            len(castillo_rival), len(g.state.jugadores[1].castillo) + 2)


if __name__ == "__main__":
    unittest.main()
