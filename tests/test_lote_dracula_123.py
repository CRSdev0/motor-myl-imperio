"""Lote 123 de la edicion Dracula: #1237 ESCUDO DE VLAD III.

Clausulas (texto impreso):
1. «Cuando entra en juego, muestra cartas del tope de tu Castillo hasta mostrar
   un Aliado y un Oro. Pon uno en tu mano y Baraja el resto.»
2. «Una vez por turno, cuando una carta sea puesta en un Cementerio, puedes
   Desterrarla.»
3. «Los Aliados en juego pierden 1 de Fuerza.»

(1) revela en E y elige entre las cartas que efectivamente encontró.
(2) usa carta_a_cementerio, capturada al cerrar la acción; (3) es una continua.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, eventos_dracula,
    partida_dracula, poner_oro_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import Action  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
ESCUDO = 1237
ORO = 1129          # Huitzilin, Oro
ALIADO = 1152       # Aliado
TOTEM = 1048        # Totem (ni Aliado ni Oro)


def base(seed):
    g = partida_dracula(seed)
    for j in (P0, P1):
        for z in Zone:
            g.state.jugadores[j].zona(z).clear()
    g.state.turno = 5
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    return g


def con_escudo(g, jugador=P0):
    esc = colocar_dracula(g, jugador, ESCUDO, Zone.RESERVA_ORO)
    g.registrar_habilidades_de(esc)
    return esc


def al_tope(g, jugador, cartas):
    """Deja ``cartas`` en el tope del Castillo, en el orden dado."""
    castillo = g.state.jugadores[jugador].castillo
    for carta in reversed(cartas):
        castillo.remove(carta)
        castillo.appendleft(carta)


def montar_etb(seed, cartas, relleno=2, *, siempre=False):
    """Escudo en la Mano y un Castillo cuyo tope es ``cartas``."""
    g = base(seed)
    if siempre:
        g.modo_ventana_respuesta = "siempre"
    relleno_dracula(g, P0, Zone.CASTILLO, relleno)
    puestas = [colocar_dracula(g, P0, n, Zone.CASTILLO) for n in cartas]
    al_tope(g, P0, puestas)
    esc = colocar_dracula(g, P0, ESCUDO, Zone.MANO)
    g.registrar_habilidades_de(esc)
    g._castillo_inicial = len(g.state.jugadores[P0].castillo)
    poner_oro_dracula(g, esc)
    return g, esc, puestas


def descartar_por_limite(g, jugador, cuantas=1):
    """Accion real de limite de Mano: deja ``cuantas`` cartas en Cementerio."""
    g.state.jugadores[jugador].mano.clear()
    mano = relleno_dracula(g, jugador, Zone.MANO, 8 + cuantas)
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.DESCARTE_POR_LIMITE
    elegidas = [c.uid for c in mano[:cuantas]]
    g.aplicar(Action.descartar(elegidas))
    return mano[:cuantas]


class EscudoDeVladIII1237(PlantillaDracula):
    # --- catalogo -----------------------------------------------------
    def test_c1237_entrada_del_catalogo(self):
        e = self.assert_entrada(ESCUDO, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "carta_a_cementerio"])
        etb = e["programa"][0]
        self.assertNotIn("modos_declaracion", etb)
        mostrar = etb["pasos"][0]["params"]
        self.assertTrue(mostrar["escoger_una_de_grupos"])
        self.assertEqual(mostrar["objetivo"], "castillo")
        self.assertEqual([r["filtro"] for r in mostrar["requisitos"]],
                         ["oro", "aliado"])
        self.assertTrue(mostrar["barajar_resto"])
        desterrar = e["programa"][1]["pasos"][0]
        self.assertEqual(desterrar["v"], "desterrar")
        self.assertEqual(desterrar["params"]["carta"], "evento")
        self.assertEqual(desterrar["params"]["zonas"], ["cementerio"])
        self.assertTrue(e["programa"][1]["una_vez_por_turno"])
        self.assertTrue(e["programa"][1]["opcional"])
        continua = e["continuas"][0]
        self.assertEqual(continua["ambito"], "aliados_todos")
        self.assertEqual(continua["efectos"],
                         [{"tipo": "fuerza", "valor": -1}])

    # --- clausula 1: muestra hasta Aliado y Oro -----------------------
    def test_c1237_muestra_hasta_aliado_y_oro_y_elige_aliado(self):
        g, esc, (oro, aliado) = montar_etb(1237001, (ORO, ALIADO))
        responder_dracula(g, elegir=(aliado.uid,))
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertIs(oro.zona, Zone.CASTILLO)
        resuelto = eventos_dracula(g, "mostrar_resuelto")[-1]
        self.assertEqual(resuelto.datos["n_reveladas"], 2)
        self.assertTrue(resuelto.datos["barajado"])

    def test_c1237_muestra_hasta_aliado_y_oro_y_elige_oro(self):
        g, esc, (oro, aliado) = montar_etb(1237002, (ORO, ALIADO))
        responder_dracula(g, elegir=(oro.uid,))
        self.assertIs(oro.zona, Zone.MANO)
        self.assertIs(aliado.zona, Zone.CASTILLO)

    def test_c1237_baraja_el_resto(self):
        g, esc, (oro, aliado) = montar_etb(1237003, (ORO, ALIADO), relleno=4)
        inicial = g._castillo_inicial
        responder_dracula(g, elegir=(aliado.uid,))
        self.assertEqual(len(g.state.jugadores[P0].castillo), inicial - 1)
        self.assertTrue(eventos_dracula(g, "barajar_castillo"))
        self.assertTrue(eventos_dracula(g, "mostrar_resuelto")[-1]
                        .datos["barajado"])

    def test_c1237_si_falta_el_oro_pone_el_tipo_encontrado(self):
        g, esc, (aliado, totem) = montar_etb(
            1237004, (ALIADO, TOTEM), relleno=0)
        responder_dracula(g)
        self.assertEqual(g.state.jugadores[P0].mano, [aliado])
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertIs(totem.zona, Zone.CASTILLO)

    def test_c1237_si_falta_el_aliado_pone_el_tipo_encontrado(self):
        g, esc, (oro, totem) = montar_etb(
            1237005, (ORO, TOTEM), relleno=0)
        responder_dracula(g)
        self.assertEqual(g.state.jugadores[P0].mano, [oro])
        self.assertIs(oro.zona, Zone.MANO)
        self.assertIs(totem.zona, Zone.CASTILLO)

    def test_c1237_castillo_agotado_no_rompe(self):
        # Solo Totems: ninguno de los dos tipos aparece y el Castillo se agota.
        g, esc, (totem,) = montar_etb(1237006, (TOTEM,), relleno=0)
        responder_dracula(g, opcion="aliado")
        self.assertEqual(g.state.jugadores[P0].mano, [])
        self.assertIs(totem.zona, Zone.CASTILLO)

    def test_c1237_revela_hasta_el_segundo_tipo(self):
        g, esc, (aliado, totem, oro) = montar_etb(
            1237007, (ALIADO, TOTEM, ORO), relleno=0)
        responder_dracula(g, elegir=(aliado.uid,))
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertIs(totem.zona, Zone.CASTILLO)
        self.assertIs(oro.zona, Zone.CASTILLO)
        resuelto = eventos_dracula(g, "mostrar_resuelto")[-1]
        self.assertEqual(resuelto.datos["n_reveladas"], 3)

    def test_c1237_mostrar_sucede_antes_de_ofrecer_carta_no_antes_de_respuesta(self):
        g, esc, (oro, distractor, aliado, cola) = montar_etb(
            1237008, (ORO, TOTEM, ALIADO, TOTEM), siempre=True)
        self.assertFalse(eventos_dracula(g, "mostrar_carta"))
        while g.elecciones and g.elecciones[0].tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        self.assertEqual([e.datos["uid"] for e in eventos_dracula(g, "mostrar_carta")],
                         [oro.uid, distractor.uid, aliado.uid])
        self.assertEqual(set(g.elecciones[0].candidatos), {oro.uid, aliado.uid})
        self.assertEqual((g.elecciones[0].minimo, g.elecciones[0].maximo), (1, 1))
        self.assertNotIn(Action.elegir_cartas([cola.uid]), g.acciones_legales())
        responder_dracula(g, elegir=(oro.uid,))
        self.assertIs(oro.zona, Zone.MANO)
        self.assertIs(aliado.zona, Zone.CASTILLO)
        self.assertEqual(len(eventos_dracula(g, "mostrar_resuelto")), 1)

    # --- clausula 3: Aliados en juego pierden 1 -----------------------
    def test_c1237_los_aliados_en_juego_pierden_uno(self):
        g = base(1237010)
        propio = colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        rival = colocar_dracula(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        antes_propio = g.fuerza_efectiva(propio)
        antes_rival = g.fuerza_efectiva(rival)
        esc = con_escudo(g)
        self.assertEqual(g.fuerza_efectiva(propio), antes_propio - 1)
        self.assertEqual(g.fuerza_efectiva(rival), antes_rival - 1)
        self.assertIs(esc.zona, Zone.RESERVA_ORO)
        # Un Aliado que entra DESPUÉS también nace con el -1.
        tarde = relleno_dracula(g, P0, Zone.LINEA_APOYO, 1)[0]
        self.assertEqual(g.fuerza_efectiva(tarde),
                         g.db.get(tarde.def_id).fuerza - 1)

    def test_c1237_el_malos_termina_al_salir_el_escudo(self):
        g = base(1237011)
        aliado = colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        antes = g.fuerza_efectiva(aliado)
        esc = con_escudo(g)
        self.assertEqual(g.fuerza_efectiva(aliado), antes - 1)
        g.state.mover(esc, Zone.CEMENTERIO, razon="destruida")
        self.assertEqual(g.fuerza_efectiva(aliado), antes)

    # --- clausula 2: Cementerio ---------------------------------------
    def test_c1237_desterrar_la_carta_descartada(self):
        g = base(1237020)
        con_escudo(g)
        (carta,) = descartar_por_limite(g, P0, 1)
        self.assertEqual([e.parametro for e in g.elecciones],
                         ["declaracion_disparadores"])
        responder_dracula(g)
        self.assertIs(carta.zona, Zone.DESTIERRO)

    def test_c1237_puede_declinar(self):
        g = base(1237021)
        con_escudo(g)
        (carta,) = descartar_por_limite(g, P0, 1)
        responder_dracula(g, aceptar=False)
        self.assertIs(carta.zona, Zone.CEMENTERIO)

    def test_c1237_una_vez_por_turno(self):
        g = base(1237022)
        con_escudo(g)
        (primera,) = descartar_por_limite(g, P0, 1)
        responder_dracula(g)
        self.assertIs(primera.zona, Zone.DESTIERRO)
        (segunda,) = descartar_por_limite(g, P0, 1)
        self.assertEqual(g.elecciones, [])
        self.assertIs(segunda.zona, Zone.CEMENTERIO)
        g.state.turno += 1
        (tercera,) = descartar_por_limite(g, P0, 1)
        self.assertEqual([e.parametro for e in g.elecciones],
                         ["declaracion_disparadores"])
        responder_dracula(g)
        self.assertIs(tercera.zona, Zone.DESTIERRO)

    def test_c1237_dos_cartas_en_el_mismo_movimiento_solo_una(self):
        from myl.engine import GameError
        import re
        for preferencia in (0, 1):
            with self.subTest(preferencia=preferencia):
                g = base(1237023)
                escudo = con_escudo(g)
                primera, segunda = descartar_por_limite(g, P0, 2)
                p = g.elecciones[0]
                self.assertEqual(len(p.candidatos), 2)
                self.assertEqual((p.minimo, p.maximo), (0, 1))
                # Both captured public arrivals remain genuine alternatives.
                # Identify by public event witness, never by token/UID order.
                mapa = {}
                for token in p.candidatos:
                    etiqueta = p.candidatos_etiquetas[token]
                    m = re.search(r"entrada (\d+)$", etiqueta)
                    self.assertIsNotNone(m)
                    mapa[int(m.group(1))] = token
                self.assertEqual(set(mapa), {primera.uid, segunda.uid})
                tokens = tuple(p.candidatos)
                legales = g.acciones_legales(P0)
                self.assertIn(Action.elegir_cartas(()), legales)
                for token in tokens:
                    self.assertIn(Action.elegir_cartas((token,)), legales)
                doble = Action.elegir_cartas(tokens)
                self.assertNotIn(doble, legales)

                def huella():
                    return (g.state.turno, g.state.tp, g.quien_decide(),
                            tuple((j, z, tuple(c.uid for c in g.state.jugadores[j].zona(z)))
                                  for j in (P0, P1) for z in Zone),
                            tuple((c.uid, c.identidad_copia) for c in (escudo, primera, segunda)),
                            tuple((e.clave, e.jugador, tuple(e.candidatos), tuple(e.eleccion_uids))
                                  for e in g.elecciones),
                            tuple(escudo.habilidades_usadas.items()),
                            g.rng.getstate(), tuple(repr(e) for e in g.log.events))

                antes = huella()
                with self.assertRaises(GameError):
                    g.aplicar(doble)
                self.assertEqual(huella(), antes)
                elegida, otra = (primera, segunda) if preferencia == 0 else (segunda, primera)
                accion = Action.elegir_cartas((mapa[elegida.uid],))
                g.aplicar(accion)
                if g.elecciones and g.elecciones[0] is p:
                    self.assertEqual(tuple(p.eleccion_uids), (mapa[elegida.uid],))
                    self.assertIn(accion, g.acciones_legales(P0))
                    g.aplicar(accion)
                responder_dracula(g)
                destierro = g.state.jugadores[P0].zona(Zone.DESTIERRO)
                cementerio = g.state.jugadores[P0].zona(Zone.CEMENTERIO)
                self.assertEqual(len(destierro), 1)
                self.assertEqual(len(cementerio), 1)
                self.assertEqual({primera.zona, segunda.zona},
                                 {Zone.DESTIERRO, Zone.CEMENTERIO})
                self.assertEqual(destierro, [elegida])
                self.assertEqual(cementerio, [otra])
                self.assertIs(elegida.zona, Zone.DESTIERRO)
                self.assertIs(otra.zona, Zone.CEMENTERIO)

    def test_c1237_tambien_desterra_del_cementerio_rival(self):
        g = base(1237024)
        con_escudo(g, P0)
        (carta,) = descartar_por_limite(g, P1, 1)
        self.assertEqual([e.parametro for e in g.elecciones],
                         ["declaracion_disparadores"])
        responder_dracula(g)
        self.assertIs(carta.zona, Zone.DESTIERRO)
        self.assertEqual(g.state.jugadores[P1].zona(Zone.DESTIERRO), [carta])

    def test_c1237_dispara_al_botar_del_castillo(self):
        g = base(1237025)
        con_escudo(g)
        relleno_dracula(g, P0, Zone.CASTILLO, 1)
        victima = colocar_dracula(g, P0, ALIADO, Zone.CASTILLO)
        al_tope(g, P0, [victima])
        g.state.botar_castillo(P0, 1, es_dano=False)
        self.assertEqual(len(g._cementerio_pendientes), 1)
        g.despachar_cementerio_pendientes()
        responder_dracula(g)
        self.assertIs(victima.zona, Zone.DESTIERRO)

    def test_c1237_dispara_al_destruir_un_aliado(self):
        g = base(1237029)
        con_escudo(g)
        victima = colocar_dracula(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        g.state.mover(victima, Zone.CEMENTERIO, razon="destruida")
        self.assertEqual(len(g._cementerio_pendientes), 1)
        g.despachar_cementerio_pendientes()
        responder_dracula(g)
        self.assertIs(victima.zona, Zone.DESTIERRO)

    def test_c1237_el_destierro_no_dispara(self):
        g = base(1237026)
        con_escudo(g)
        victima = colocar_dracula(g, P0, ALIADO, Zone.CASTILLO)
        g.state.mover(victima, Zone.DESTIERRO, razon="desterrada")
        self.assertEqual(g._cementerio_pendientes, [])

    def test_c1237_sin_el_escudo_en_juego_no_dispara(self):
        g = base(1237027)
        victima = colocar_dracula(g, P0, ALIADO, Zone.CASTILLO)
        g.state.mover(victima, Zone.CEMENTERIO, razon="botada")
        self.assertEqual(g._cementerio_pendientes, [])

    def test_c1237_el_escudo_no_se_dispara_a_si_mismo(self):
        g = base(1237028)
        esc = con_escudo(g)
        g.state.mover(esc, Zone.CEMENTERIO, razon="destruida")
        self.assertEqual(g._cementerio_pendientes, [])


if __name__ == "__main__":
    unittest.main()
