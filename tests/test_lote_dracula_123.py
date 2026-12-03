"""Lote 123 de la edicion Dracula: #1237 ESCUDO DE VLAD III.

Clausulas (texto impreso):
1. «Cuando entra en juego, muestra cartas del tope de tu Castillo hasta mostrar
   un Aliado y un Oro. Pon uno en tu mano y Baraja el resto.»
2. «Una vez por turno, cuando una carta sea puesta en un Cementerio, puedes
   Desterrarla.»
3. «Los Aliados en juego pierden 1 de Fuerza.»

(1) es data con `mostrar` + `requisitos` + `modos_declaracion` (mismo patron que
#1128 Nocturlabio). (3) es una continua `aliados_todos` (mismo patron que el
Craneo). (2) exige el evento global `carta_a_cementerio`, capturado en el unico
callback de movimientos y despachado al cerrar la accion.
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


def montar_etb(seed, cartas, relleno=2):
    """Escudo en la Mano y un Castillo cuyo tope es ``cartas``."""
    g = base(seed)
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
        self.assertEqual([m["id"] for m in etb["modos_declaracion"]],
                         ["aliado", "oro"])
        mostrar = etb["modos_declaracion"][0]["pasos"][0]["params"]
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
        responder_dracula(g, opcion="aliado")
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertIs(oro.zona, Zone.CASTILLO)
        resuelto = eventos_dracula(g, "mostrar_resuelto")[-1]
        self.assertEqual(resuelto.datos["n_reveladas"], 2)
        self.assertTrue(resuelto.datos["barajado"])

    def test_c1237_muestra_hasta_aliado_y_oro_y_elige_oro(self):
        g, esc, (oro, aliado) = montar_etb(1237002, (ORO, ALIADO))
        responder_dracula(g, opcion="oro")
        self.assertIs(oro.zona, Zone.MANO)
        self.assertIs(aliado.zona, Zone.CASTILLO)

    def test_c1237_baraja_el_resto(self):
        g, esc, (oro, aliado) = montar_etb(1237003, (ORO, ALIADO), relleno=4)
        inicial = g._castillo_inicial
        responder_dracula(g, opcion="aliado")
        self.assertEqual(len(g.state.jugadores[P0].castillo), inicial - 1)
        self.assertTrue(eventos_dracula(g, "barajar_castillo"))
        self.assertTrue(eventos_dracula(g, "mostrar_resuelto")[-1]
                        .datos["barajado"])

    def test_c1237_si_falta_el_oro_no_pone_nada_en_la_mano(self):
        g, esc, (aliado, totem) = montar_etb(
            1237004, (ALIADO, TOTEM), relleno=0)
        responder_dracula(g, opcion="oro")
        self.assertEqual(g.state.jugadores[P0].mano, [])
        self.assertIs(aliado.zona, Zone.CASTILLO)
        self.assertIs(totem.zona, Zone.CASTILLO)

    def test_c1237_si_falta_el_aliado_no_pone_nada_en_la_mano(self):
        g, esc, (oro, totem) = montar_etb(
            1237005, (ORO, TOTEM), relleno=0)
        responder_dracula(g, opcion="aliado")
        self.assertEqual(g.state.jugadores[P0].mano, [])
        self.assertIs(oro.zona, Zone.CASTILLO)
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
        responder_dracula(g, opcion="aliado")
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertIs(totem.zona, Zone.CASTILLO)
        self.assertIs(oro.zona, Zone.CASTILLO)
        resuelto = eventos_dracula(g, "mostrar_resuelto")[-1]
        self.assertEqual(resuelto.datos["n_reveladas"], 3)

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
        g = base(1237023)
        con_escudo(g)
        primera, segunda = descartar_por_limite(g, P0, 2)
        self.assertEqual(len(g.elecciones[0].candidatos), 2)
        responder_dracula(g)
        destierro = g.state.jugadores[P0].zona(Zone.DESTIERRO)
        cementerio = g.state.jugadores[P0].zona(Zone.CEMENTERIO)
        self.assertEqual(len(destierro), 1)
        self.assertEqual(len(cementerio), 1)
        self.assertEqual(
            {primera.zona, segunda.zona}, {Zone.DESTIERRO, Zone.CEMENTERIO})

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
