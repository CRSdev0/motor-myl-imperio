"""F4 D.COMPUESTA / D.RESP / D.FASE: #088 Matusalén.

Texto (BD, ``CardDb``):

«Cuando entra en juego, elige Barajar todos los Aliados oponentes de coste 1
o menos o Barajarlos al comienzo del siguiente turno. Puedes Desterrar esta y
otra carta de tu mano para prevenir el daño de hasta dos Aliados.»

Un test por cláusula:

* entrada del catálogo con el texto impreso y las dos cláusulas conectadas;
* ETB modal (``modos_declaracion``): barajar YA los Aliados oponentes de coste
  1 o menos (y dejar intactos los de coste 2 o más);
* ETB modal: barajarlos al comienzo del siguiente turno (``retardar``), y que
  el efecto retardado se resuelva aunque Matusalén ya no esté en juego;
* activada de respuesta DESDE LA MANO: «Desterrar esta y otra carta de tu mano»
  es un coste COMPUESTO (la fuente + otra carta de la Mano, ambas al Destierro,
  `myl/engine/costes.py`, `Coste.otra`), y ``prevenir`` cubre hasta dos Aliados
  atacantes (evento ``dano_combate``, CP-079);
* sin la segunda carta el coste no es pagable y la habilidad no se ofrece;
* con varias cartas elegibles el pago exige la UID de la «otra carta» (nunca
  elige sola ni usa azar);
* la fuente (Matusalén) no puede pagarse dos veces: no es candidata a «otra».

Interpretación de IA (EDE), no ruling oficial. Las decisiones conservadoras
están registradas en `AMBIGUEDADES_Y_DEFAULTS.md` (AMB-119 y AMB-123).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, TP, Zone, colocar, def_de, eventos,
    jugar_desde_mano,
)
from test_jugar_verbo import aliado, montar, quitar_oro_de_prueba  # noqa: E402
from myl.engine import GameError  # noqa: E402

P0, P1 = 0, 1
MATUSALEN = 88
ALIADO = 77            # Aliado sin programa (fixture inocuo)


def montar_mesa(seed):
    """Partida con Castillos llenos y turno de P0."""
    g = montar(seed)
    quitar_oro_de_prueba(g)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def jugar_matusalen(g):
    """Juega #088 desde la Mano de P0 (paga su coste con Oro de prueba)."""
    m = colocar(g, P0, MATUSALEN, Zone.MANO)
    for _ in range(def_de(MATUSALEN).coste_oro or 0):
        g.state.oro_de_prueba(P0)
    jugar_desde_mano(g, m)
    return m


def elegir_modo(g, modo):
    e = g.elecciones[0]
    assert e.tipo.value == "opcion", e
    g.aplicar(Action.elegir_opcion(modo))


def atacantes_con_dano(g, n):
    """P0 ataca con ``n`` Aliados de Fuerza 3."""
    ats = []
    for _ in range(n):
        a = aliado(g, P0, 1, Zone.LINEA_DEFENSA)
        a.turno_entrada_juego = 0
        a.fuerza_mod = 3 - g.db.get(a.def_id).fuerza
        ats.append(a)
    return ats


def abrir_ventana_dano(g, ats):
    """Declara el ataque, no bloquea y llega a la ventana de daño de combate."""
    g.state.tp = TP.DECLARAR_ATAQUE
    g.aplicar(Action.atacar([a.uid for a in ats]))
    g.auto_avanzar()
    bloqueos = [a for a in g.acciones_legales(P1)
                if a.tipo.name == "DECLARAR_BLOQUEO"]
    if bloqueos:
        g.aplicar(next((a for a in bloqueos if not getattr(a, "pares", ())),
                       bloqueos[0]))
        g.auto_avanzar()
    for _ in range(6):
        if g.state.tp is not TP.GUERRA_TALISMANES:
            break
        g.aplicar(Action.pasar())
        g.auto_avanzar()


def activaciones(g, jugador, fuente):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid]


def cerrar(g, limite=20):
    """Cierra ventanas de respuesta restantes (la eligió otro jugador)."""
    for _ in range(limite):
        if not g.elecciones or g.elecciones[0].tipo.value != "respuesta":
            return
        g.aplicar(Action.no_responder())
    raise AssertionError("ventana de respuesta sin cerrar")


def prevenidas(g):
    return [e.datos["objeto"] for e in eventos(g, "accion_prevenida")]


class Matusalen088(PlantillaCartas):
    # ------------------------------------------------------------------
    # Catálogo
    # ------------------------------------------------------------------
    def test_c088_entrada_del_catalogo(self):
        # Pendiente de decision del usuario: el modo diferido reevalua el filtro.
        e = self.assert_entrada(MATUSALEN, completo_carta=True)
        self.assertEqual(e["texto"], def_de(MATUSALEN).habilidad)
        (etb,) = e["programa"]
        self.assertEqual(etb["evento"], "etb")
        modos = etb["modos_declaracion"]
        self.assertEqual([m["id"] for m in modos],
                         ["ahora", "al_comienzo_del_siguiente_turno"])
        barrido = modos[0]["pasos"][0]
        self.assertEqual(barrido["v"], "barajar")
        self.assertEqual(barrido["params"]["objetivo"], "en_juego")
        self.assertEqual(barrido["params"]["controlador"], "oponente")
        self.assertEqual(barrido["params"]["filtro"], "aliado_coste_1_o_menos")
        self.assertTrue(barrido["params"]["todas"])
        self.assertTrue(barrido["params"]["prever_salida"])
        diferido = modos[1]["pasos"][0]
        self.assertEqual(diferido["v"], "retardar")
        self.assertEqual(diferido["params"]["evento"], "comienzo_turno")
        self.assertEqual(diferido["params"]["cuando"], "siguiente_turno")
        self.assertEqual(diferido["params"]["fijar"],
                         {"controlador": "oponente",
                          "filtro": "aliado_coste_1_o_menos"})
        self.assertEqual(diferido["params"]["programa"],
                         [{"v": "barajar", "params": {"carta": "fuente",
                                                     "prever_salida": True}}])
        (act,) = e["activadas"]
        self.assertEqual(act["zona"], "mano")
        self.assertEqual(act["respuesta"],
                         {"categoria": "prevenir", "evento": "dano_combate"})
        self.assertEqual(act["coste"],
                         {"tipo": "accion", "accion": "desterrar",
                          "fuente": True, "otra": {"n": 1, "zona": "mano"}})
        (ranura,) = act["objetivos_declaracion"]
        self.assertEqual(ranura["clase"], "accion_prevenible")
        self.assertEqual(ranura["evento"], "dano_combate")
        self.assertEqual(ranura["filtro"], "aliado")
        self.assertEqual(ranura["n"], 2)
        self.assertEqual(ranura["minimo"], 1)

    # ------------------------------------------------------------------
    # Cláusula 1, modo «ahora»
    # ------------------------------------------------------------------
    def test_c088_etb_ahora_baraja_los_aliados_oponentes_de_coste_1_o_menos(self):
        g = montar_mesa(8801)
        baratos = [aliado(g, P1, 1, Zone.LINEA_DEFENSA),
                   aliado(g, P1, 0, Zone.LINEA_ATAQUE)]
        costoso = aliado(g, P1, 3, Zone.LINEA_DEFENSA)
        castillo_antes = len(g.state.jugadores[P1].castillo)
        jugar_matusalen(g)
        elegir_modo(g, "ahora")
        for c in baratos:
            self.assertIs(c.zona, Zone.CASTILLO)
        self.assertIs(costoso.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P1].castillo), castillo_antes + 2)

    def test_c088_etb_ahora_no_alcanza_a_los_aliados_propios(self):
        g = montar_mesa(8802)
        propio = aliado(g, P0, 1, Zone.LINEA_DEFENSA)
        jugar_matusalen(g)
        elegir_modo(g, "ahora")
        self.assertIs(propio.zona, Zone.LINEA_DEFENSA)

    def test_c088_etb_ahora_sin_candidatas_no_baraja_nada(self):
        # El texto elige entre dos modos, no es opcional: con el Aliado caro
        # en la mesa, «ahora» no alcanza a nadie y no altera el estado.
        g = montar_mesa(8803)
        costoso = aliado(g, P1, 3, Zone.LINEA_DEFENSA)
        castillo_antes = len(g.state.jugadores[P1].castillo)
        jugar_matusalen(g)
        self.assertIn("ahora", g.elecciones[0].opciones)
        elegir_modo(g, "ahora")
        self.assertIs(costoso.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P1].castillo), castillo_antes)

    # ------------------------------------------------------------------
    # Cláusula 1, modo «al comienzo del siguiente turno»
    # ------------------------------------------------------------------
    def test_c088_etb_difiere_el_barrido_al_comienzo_del_siguiente_turno(self):
        g = montar_mesa(8804)
        barato = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        jugar_matusalen(g)
        elegir_modo(g, "al_comienzo_del_siguiente_turno")
        # No se baraja nada todavía: queda programado.
        self.assertIs(barato.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.retardados), 1)
        r = g.retardados[0]
        self.assertEqual(r["evento"], "comienzo_turno")
        self.assertEqual(r["cuando"], "siguiente_turno")
        self.assertEqual(r["controlador"], P0)
        # Al comenzar el turno siguiente (J1), sí.
        g.state.tp = TP.INICIO_FASE_FINAL
        g.auto_avanzar()
        self.assertEqual(g.state.turno, 3)
        self.assertEqual(g.state.turno_de, P1)
        self.assertIs(barato.zona, Zone.CASTILLO)
        self.assertEqual(g.retardados, [])
        # Una sola vez: no se reprograma (la carta sigue fuera del juego; en el
        # turno siguiente puede haber sido robada del Castillo a la Mano).
        g.state.tp = TP.INICIO_FASE_FINAL
        g.auto_avanzar()
        self.assertEqual(g.retardados, [])
        self.assertFalse(barato.zona.en_juego)

    def test_c088_etb_diferido_no_barre_a_los_que_entran_despues(self):
        # E.MATUSALEN: el conjunto queda fijado al resolver; un Aliado que
        # entre despues NO esta en ?ellos? y no se baraja.
        g = montar_mesa(8805)
        jugar_matusalen(g)
        elegir_modo(g, "al_comienzo_del_siguiente_turno")
        tardio = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        g.state.tp = TP.INICIO_FASE_FINAL
        g.auto_avanzar()
        self.assertIs(tardio.zona, Zone.LINEA_DEFENSA)

    def test_c088_etb_diferido_revalida_las_cartas_capturadas(self):
        # Si una carta capturada sale del juego antes del efecto, no se baraja.
        g = montar_mesa(8807)
        barato = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        jugar_matusalen(g)
        elegir_modo(g, "al_comienzo_del_siguiente_turno")
        g.state.mover(barato, Zone.CEMENTERIO, razon="test")
        g.state.tp = TP.INICIO_FASE_FINAL
        g.auto_avanzar()
        self.assertIs(barato.zona, Zone.CEMENTERIO)

    def test_c088_etb_diferido_sobrevive_a_que_la_fuente_salga_de_juego(self):
        g = montar_mesa(8806)
        barato = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        m = jugar_matusalen(g)
        elegir_modo(g, "al_comienzo_del_siguiente_turno")
        g.state.mover(m, Zone.CEMENTERIO, razon="test")
        g.state.tp = TP.INICIO_FASE_FINAL
        g.auto_avanzar()
        self.assertIs(barato.zona, Zone.CASTILLO)

    # ------------------------------------------------------------------
    # Cláusula 2: activada de respuesta desde la Mano
    # ------------------------------------------------------------------
    def _preparar_respuesta(self, seed, *, atacantes=2, otras=2):
        g = montar_mesa(seed)
        ats = atacantes_con_dano(g, atacantes)
        m = colocar(g, P1, MATUSALEN, Zone.MANO)
        mano = [aliado(g, P1, 1, Zone.MANO) for _ in range(otras)]
        abrir_ventana_dano(g, ats)
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
        self.assertEqual(g.elecciones[0].jugador, P1)      # defensor primero
        return g, m, mano, ats

    def test_c088_respuesta_desterrar_esta_y_otra_previene_el_dano_de_dos_aliados(self):
        g, m, mano, ats = self._preparar_respuesta(8810)
        castillo_antes = len(g.state.jugadores[P1].castillo)
        acc = activaciones(g, P1, m)
        self.assertEqual(len(acc), 2)             # una por «otra carta» posible
        self.assertEqual({a.uids for a in acc},
                         {(mano[0].uid,), (mano[1].uid,)})
        g.aplicar(next(a for a in acc if a.uids == (mano[0].uid,)))
        # Paso A de la respuesta: hasta dos Aliados.
        e = g.elecciones[0]
        self.assertEqual((e.minimo, e.maximo), (1, 2))
        self.assertEqual(sorted(e.candidatos), sorted(a.uid for a in ats))
        g.aplicar(Action.elegir_cartas(tuple(a.uid for a in ats)))
        cerrar(g)
        # Coste: la fuente y la otra carta, ambas al Destierro.
        self.assertIs(m.zona, Zone.DESTIERRO)
        self.assertIs(mano[0].zona, Zone.DESTIERRO)
        self.assertIs(mano[1].zona, Zone.MANO)
        # Efecto: el daño de los dos Aliados queda prevenido.
        self.assertEqual(sorted(prevenidas(g)), sorted(a.uid for a in ats))
        self.assertEqual(len(g.state.jugadores[P1].castillo), castillo_antes)
        evs = [e.datos["evento"] for e in eventos(g, "accion_prevenida")]
        self.assertEqual(evs, ["dano_combate", "dano_combate"])

    def test_c088_respuesta_sin_otra_carta_en_la_mano_no_se_ofrece(self):
        g = montar_mesa(8811)
        # Ventana forzada: sin segunda carta, la respuesta no es aplicable.
        g.modo_ventana_respuesta = "siempre"
        ats = atacantes_con_dano(g, 1)
        m = colocar(g, P1, MATUSALEN, Zone.MANO)
        abrir_ventana_dano(g, ats)
        self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
        self.assertEqual(activaciones(g, P1, m), [])
        self.assertIs(m.zona, Zone.MANO)

    def test_c088_respuesta_exige_elegir_la_otra_carta_y_no_usa_azar(self):
        g, m, mano, ats = self._preparar_respuesta(8812, atacantes=1, otras=2)
        acc = activaciones(g, P1, m)
        self.assertEqual(len(acc), 2)
        # Una activación sin selección explícita no es legal: hay alternativas.
        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(m.uid))
        self.assertIs(m.zona, Zone.MANO)
        self.assertIs(mano[0].zona, Zone.MANO)
        self.assertIs(mano[1].zona, Zone.MANO)
        g.aplicar(next(a for a in acc if a.uids == (mano[1].uid,)))
        for _ in range(3):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            if e.tipo.value == "cartas":
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:1])))
            elif e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            else:
                break
        self.assertIs(mano[1].zona, Zone.DESTIERRO)
        self.assertIs(mano[0].zona, Zone.MANO)

    def test_c088_respuesta_no_permite_pagar_dos_veces_la_fuente(self):
        # La «otra carta» nunca es Matusalén: su elección ya es el autocoste.
        g, m, mano, ats = self._preparar_respuesta(8813, atacantes=1, otras=1)
        acc = activaciones(g, P1, m)
        self.assertEqual(len(acc), 1)
        self.assertNotIn(m.uid, acc[0].uids)
        g.aplicar(acc[0])
        for _ in range(3):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            if e.tipo.value == "cartas":
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:1])))
            elif e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            else:
                break
        self.assertIs(m.zona, Zone.DESTIERRO)
        self.assertIs(mano[0].zona, Zone.DESTIERRO)

    def test_c088_respuesta_solo_hasta_dos_aliados(self):
        g, m, mano, ats = self._preparar_respuesta(8814, atacantes=3, otras=1)
        castillo_antes = len(g.state.jugadores[P1].castillo)
        acc = activaciones(g, P1, m)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        e = g.elecciones[0]
        self.assertEqual((e.minimo, e.maximo), (1, 2))
        g.aplicar(Action.elegir_cartas(tuple(a.uid for a in ats[:2])))
        cerrar(g)
        self.assertEqual(len(prevenidas(g)), 2)
        # El tercer atacante sigue aportando daño: el Castillo Bota cartas.
        self.assertLess(len(g.state.jugadores[P1].castillo), castillo_antes)

    def test_c088_respuesta_no_se_ofrece_en_juego(self):
        # La cláusula está impresa como habilidad de la Mano («esta»).
        g = montar_mesa(8815)
        ats = atacantes_con_dano(g, 1)
        m = colocar(g, P1, MATUSALEN, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(m)
        aliado(g, P1, 1, Zone.MANO)
        abrir_ventana_dano(g, ats)
        self.assertEqual(activaciones(g, P1, m), [])

    def test_c088_respuesta_consulta_es_pura(self):
        g, m, mano, ats = self._preparar_respuesta(8816, atacantes=1, otras=2)
        antes = (len(g.state.log.events), len(g.elecciones), g.rng.getstate()
                 if hasattr(g.rng, "getstate") else None)
        for _ in range(3):
            activaciones(g, P1, m)
        self.assertEqual(antes, (len(g.state.log.events), len(g.elecciones),
                                 antes[2]))
        self.assertIs(m.zona, Zone.MANO)


class CosteCompuestoGenerico(unittest.TestCase):
    """El coste «esta Y otra carta» es genérico, no un caso de #088."""

    def test_coste_compuesto_declara_y_valida_su_forma(self):
        from myl.engine.costes import (
            CosteNoPagable, OtraCarta, coste_activacion_declarado,
        )

        c = coste_activacion_declarado({
            "tipo": "accion", "accion": "desterrar", "fuente": True,
            "otra": {"n": 1, "zona": "mano"}})
        self.assertTrue(c.fuente_propia)
        self.assertEqual(c.otra, OtraCarta(n=1, zona=Zone.MANO))
        self.assertEqual(c.n, 1)          # la fuente sigue siendo 1 carta
        for mala in (
            {"tipo": "accion", "accion": "desterrar",
             "otra": {"n": 1}},                        # sin fuente
            {"tipo": "accion", "accion": "desterrar", "fuente": True,
             "otra": {"n": 0}},                        # cantidad vacía
            {"tipo": "accion", "accion": "desterrar", "fuente": True,
             "otra": {"n": 1, "zona": "destierro"}},   # zona no legal aquí
            {"tipo": "accion", "accion": "desterrar", "fuente": True,
             "otra": {"n": 1, "sorpresa": True}},      # clave desconocida
        ):
            with self.assertRaises(CosteNoPagable):
                coste_activacion_declarado(mala)

    def test_coste_compuesto_sin_candidatas_no_es_pagable(self):
        from myl.engine.costes import (
            coste_activacion_declarado, puede_pagar_accion,
        )

        g = montar_mesa(8817)
        m = colocar(g, P1, MATUSALEN, Zone.MANO)
        c = coste_activacion_declarado({
            "tipo": "accion", "accion": "desterrar", "fuente": True,
            "otra": {"n": 1, "zona": "mano"}})
        self.assertFalse(puede_pagar_accion(g, P1, c, fuente=m)[0])
        aliado(g, P1, 1, Zone.MANO)
        self.assertTrue(puede_pagar_accion(g, P1, c, fuente=m)[0])


if __name__ == "__main__":
    unittest.main()
