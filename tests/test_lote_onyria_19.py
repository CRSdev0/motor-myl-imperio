"""Lote 19 de Onyria (F2): nivel medio.

* 3275 Mama Uqllu (parcial).
* 3280 Ritual de Sombras.
* 3319 Manzana Envenenada (parcial).
* 3320 Espejo Magico (parcial).
* 3330 E.A. Poe.
* 3347 Flechero.
* 3355 Dolor de Rocinante (parcial).
* 3376 Bestia de Gevaudan (parcial).
* 3167 Alicia (variante de 3007).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, GameError, Zone  # noqa: E402
from myl.engine.cards import CardType  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activaciones_onyria, activar_onyria, colocar_onyria, def_de_onyria,
    entrada_de_onyria,
    jugar_onyria, neutralizar_onyria, partida_onyria, poner_oro_onyria,
    relleno_onyria, responder_onyria,
)

P0, P1 = 0, 1
RITUAL = 3280
ALIADO = 3052
ALIADO_1 = 3128
ALIADO_2 = 3005


def _oro(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def _jugar(g, jugador, uid, objetivo=None):
    return next(a for a in g.acciones_legales(jugador)
                if a.tipo.name == "JUGAR_CARTA" and a.uid == uid)


def _activo(g, jugador=0, tp=TP.VIGILIA_LIBRE):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = tp
    g.primer_turno = False


class LoteOnyria19(unittest.TestCase):
    # ------------------------------------------------------------ 3280
    def test_c3280_en_cementerio_vuelve_a_mano_pagando_un_oro(self):
        g = partida_onyria(1)
        ritual = colocar_onyria(g, P0, RITUAL, Zone.CEMENTERIO)
        g.registrar_habilidades_de(ritual)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        g.primer_turno = False
        _oro(g, P0, 1)
        g._disparar_ventana("comienzo_vigilia")
        responder_onyria(g, aceptar=True)
        self.assertIs(ritual.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.ORO_PAGADO)), 1)

    def test_c3280_al_jugarlo_reparte_dos_y_roba_una(self):
        g = partida_onyria(1)
        ritual = colocar_onyria(g, P0, RITUAL, Zone.MANO)
        cem = [colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
               for _ in range(3)]
        for _ in range(3):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        from myl.engine.marcos import MarcoJugada
        g.modo_ventana_respuesta = "siempre"
        jugar_onyria(g, ritual)
        # Selecciones A públicas distintas bajo el mismo presupuesto 2.
        e = g.elecciones[0]
        self.assertTrue(e.clave.endswith(":ritual_barajar"))
        self.assertFalse(e.privada)
        self.assertEqual((e.minimo, e.maximo), (0, 2))
        self.assertEqual(set(e.candidatos), {c.uid for c in cem})
        g.aplicar(Action.elegir_cartas((cem[0].uid,)))
        if g.elecciones and g.elecciones[0] is e:
            g.aplicar(Action.elegir_cartas((cem[0].uid,)))
        e = g.elecciones[0]
        self.assertTrue(e.clave.endswith(":ritual_desterrar"))
        self.assertFalse(e.privada)
        self.assertEqual((e.minimo, e.maximo), (0, 1))
        self.assertNotIn(cem[0].uid, e.candidatos)
        self.assertIn(cem[1].uid, e.candidatos)
        g.aplicar(Action.elegir_cartas((cem[1].uid,)))
        if g.elecciones and g.elecciones[0] is e:
            g.aplicar(Action.elegir_cartas((cem[1].uid,)))
        # Los dos objetivos fueron fijados antes de respuesta, no en E.
        e = g.elecciones[0]
        self.assertEqual(e.tipo.value, "respuesta")
        marco = g._marco_por_id(e.marco)
        self.assertIsInstance(marco, MarcoJugada)
        self.assertEqual(marco.uid, ritual.uid)
        self.assertEqual({(x["ref"], x["uid"]) for x in marco.objetivos},
                         {("ritual_barajar", cem[0].uid),
                          ("ritual_desterrar", cem[1].uid)})
        self.assertEqual(marco.coste_pagado, 1)
        self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in cem))
        # Después de D no debe reabrir un selector de esos objetivos públicos.
        marca = len(g.state.log.events)
        while g.elecciones:
            self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
            g.aplicar(Action.no_responder())
        eventos = g.state.log.events[marca:]
        # Barajar antes de Robar permite legítimamente volver a robar esa
        # misma carta. Probar la secuencia y el UID exactos, no solo zona final.
        barajadas = [(i,ev) for i,ev in enumerate(eventos) if ev.tipo == "mover"
                     and ev.datos.get("carta") == cem[0].uid
                     and ev.datos.get("de") == Zone.CEMENTERIO.value
                     and ev.datos.get("a") == Zone.CASTILLO.value]
        desterradas = [(i,ev) for i,ev in enumerate(eventos) if ev.tipo == "mover"
                       and ev.datos.get("carta") == cem[1].uid
                       and ev.datos.get("de") == Zone.CEMENTERIO.value
                       and ev.datos.get("a") == Zone.DESTIERRO.value]
        robos = [(i,ev) for i,ev in enumerate(eventos) if ev.tipo == "robar"
                 and ev.jugador == P0]
        self.assertEqual(len(barajadas), 1)
        self.assertEqual(len(desterradas), 1)
        self.assertEqual(len(robos), 1)
        self.assertEqual(robos[0][1].datos["n"], 1)
        self.assertLess(barajadas[0][0], robos[0][0])
        self.assertLess(desterradas[0][0], robos[0][0])
        robada = robos[0][1].datos["cartas"]
        self.assertEqual(len(robada), 1)
        self.assertEqual([c.uid for c in g.state.jugadores[P0].mano], robada)
        self.assertIs(cem[0].zona, Zone.MANO if cem[0].uid in robada else Zone.CASTILLO)
        self.assertIs(cem[1].zona, Zone.DESTIERRO)
        self.assertIs(cem[2].zona, Zone.CEMENTERIO)
        self.assertIs(ritual.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 2)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)), 3)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    # ------------------------------------------------------------ 3275
    def test_c3275_reduce_con_tres_tipos_en_destierro(self):
        g = partida_onyria(1)
        mama = colocar_onyria(g, P0, 3275, Zone.MANO)
        base = def_de_onyria(3275).coste_oro
        for num, zona in ((3052, Zone.DESTIERRO), (3012, Zone.DESTIERRO),
                          (3155, Zone.DESTIERRO)):
            colocar_onyria(g, P0, num, zona)
        self.assertEqual(g.coste_efectivo(mama, jugador=P0), base - 1)

    def test_c3275_etb_baraja_bajos_y_purifica_cuatro(self):
        g = partida_onyria(1)
        mama = colocar_onyria(g, P0, 3275, Zone.MANO)
        bajo = colocar_onyria(g, P1, 3128, Zone.LINEA_DEFENSA)
        cem = [colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
               for _ in range(6)]
        jugar_onyria(g, mama)
        responder_onyria(g, elegir=[c.uid for c in cem[:4]])
        self.assertIs(bajo.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 2)

    # ------------------------------------------------------------ 3319
    def test_c3319_anulada_se_convierte_en_oro_pagado(self):
        g = partida_onyria(1)
        manzana = colocar_onyria(g, P0, 3319, Zone.MANO)
        ciempies = colocar_onyria(g, P1, 3384, Zone.MANO)
        victima = colocar_onyria(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        _oro(g, P0, 1)
        _oro(g, P1, 1)
        _activo(g, P0)
        g.aplicar(_jugar(g, P0, manzana.uid, victima.uid))
        g.aplicar(_jugar(g, P1, ciempies.uid))
        responder_onyria(g)
        self.assertIs(manzana.zona, Zone.ORO_PAGADO)
        self.assertIs(g.state.tipo_efectivo(manzana), CardType.ORO)
        self.assertTrue(C.silenciada(g, manzana))

    def test_c3319_al_resolver_destierra_carta_barata(self):
        g = partida_onyria(1)
        manzana = colocar_onyria(g, P0, 3319, Zone.MANO)
        victima = colocar_onyria(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        _oro(g, P0, 1)
        _activo(g, P0)
        jugar_onyria(g, manzana, objetivo=victima.uid)
        responder_onyria(g)
        self.assertIs(victima.zona, Zone.DESTIERRO)

    def test_c3319_en_cementerio_turno_rival_desterrarse_y_tope(self):
        from myl.engine import efectos as E
        g = partida_onyria(1)
        manzana = colocar_onyria(g, P0, 3319, Zone.MANO)
        for _ in range(4):
            colocar_onyria(g, P1, ALIADO, Zone.CASTILLO)
        _activo(g, P1)
        E.descartar(g, P0, n=1, solo_carta=manzana.uid)
        g.despachar_cementerio_pendientes()
        responder_onyria(g, aceptar=True)
        self.assertIs(manzana.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.DESTIERRO)), 2)

    # ------------------------------------------------------------ 3355
    def test_c3355_convierte_en_totem_y_roba_dos(self):
        g = partida_onyria(1)
        rocinante = colocar_onyria(g, P0, 3355, Zone.MANO)
        objetivo = colocar_onyria(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _oro(g, P0, 1)
        jugar_onyria(g, rocinante, objetivo=objetivo.uid)
        responder_onyria(g)
        self.assertEqual(g.state.tipo_efectivo(objetivo).value, "Tótem")
        self.assertTrue(C.silenciada(g, objetivo))
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    def test_c3355_en_cementerio_fase_final_oponente_destierra_tope(self):
        g = partida_onyria(1)
        from myl.engine import efectos as E
        rocinante = colocar_onyria(g, P0, 3355, Zone.CEMENTERIO)
        g.registrar_habilidades_de(rocinante)
        for _ in range(2):
            nulo = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
            E.convertir(g, P1, carta=nulo.uid, a="mismo_tipo",
                        sin_habilidad=True)
        for _ in range(5):
            colocar_onyria(g, P1, ALIADO, Zone.CASTILLO)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.FASE_FINAL_LIBRE
        g.primer_turno = False
        g._disparar_ventana("fase_final")
        responder_onyria(g, aceptar=True)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 3)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.DESTIERRO)), 2)

    # ------------------------------------------------- parciales del lote
    def test_c3275_sigue_completa(self):
        self.assertTrue(entrada_de_onyria(3275)["completo_carta"])

    # ------------------------------------------------------------ 3320
    def test_c3320_etb_revela_mano_rival_y_roba_una(self):
        e = entrada_de_onyria(3320)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        espejo = colocar_onyria(g, P0, 3320, Zone.MANO)
        colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        mano_antes = len(g.state.jugadores[P0].zona(Zone.MANO))
        poner_oro_onyria(g, espejo)
        self.assertTrue(g.mano_publica_de(P1))
        self.assertFalse(g.mano_publica_de(P0))
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)),
                         mano_antes - 1 + 1)
        g.state.turno += 1
        self.assertFalse(g.mano_publica_de(P1))

    def test_c3320_activada_paga_oro_y_busca_no_talisman(self):
        g = partida_onyria(1)
        espejo = colocar_onyria(g, P0, 3320, Zone.RESERVA_ORO)
        buscada = colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        _oro(g, P0, 1)
        _activo(g)
        oro_antes = g.state.jugadores[P0].n_oro_total("")
        activar_onyria(g, espejo, 0, buscada.uid)
        self.assertIs(buscada.zona, Zone.MANO)
        self.assertEqual(g.state.jugadores[P0].n_oro_total(""), oro_antes - 1)

    def _declarar_poe_en_A_B_D(self, g, poe, oros):
        from myl.engine.marcos import MarcoJugada
        j, r = poe.owner, 1 - poe.owner
        p = g.state.jugadores[j]
        antes = tuple(x.uid for x in g.state.jugadores[r].castillo)
        pagado = len(p.oro_pagado)
        reserva = len(p.reserva_oro)
        g.modo_ventana_respuesta = "siempre"
        jugar_onyria(g, poe)
        if reserva:
            e = g.elecciones[0]
            self.assertEqual(e.tipo.value, "opcion")
            self.assertEqual(e.parametro, "_modo_talisman")
            self.assertEqual(tuple(e.opciones), tuple(str(n) for n in range(reserva + 1)))
            self.assertEqual(len(p.oro_pagado), pagado)  # A sin cobro parcial.
            g.aplicar(Action.elegir_opcion(str(oros)))
        else:
            self.assertEqual(oros, 0)
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            e = g.elecciones[0]
            self.assertEqual(e.parametro, "_oro_fisico_elegido")
            self.assertEqual(e.minimo, oros)
            self.assertEqual(e.maximo, oros)
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:oros])))
            # La selección múltiple puede exigir confirmar el conjunto.
            if g.elecciones and g.elecciones[0] is e:
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:oros])))
        self.assertTrue(g.elecciones)
        e = g.elecciones[0]
        self.assertEqual(e.tipo.value, "respuesta")
        self.assertEqual(e.jugador, r)
        marco = g._marco_por_id(e.marco)
        self.assertIsInstance(marco, MarcoJugada)
        self.assertEqual(marco.uid, poe.uid)
        self.assertEqual(marco.coste_b1, 0)
        self.assertEqual(marco.coste_pagado, oros)
        self.assertEqual(len(p.oro_pagado), pagado + oros)
        self.assertEqual(tuple(x.uid for x in g.state.jugadores[r].castillo), antes)
        return marco

    def _jugar_poe(self, num, oros):
        g = partida_onyria(1)
        poe = colocar_onyria(g, P0, num, Zone.MANO)
        _oro(g, P0, oros)
        _activo(g, P0)
        self._declarar_poe_en_A_B_D(g, poe, oros)
        responder_onyria(g)
        return g, poe

    def _tope(self, g, jugador, cartas):
        castillo = g.state.jugadores[jugador].castillo
        for c in reversed(cartas):
            if c in castillo:
                castillo.remove(c)
            castillo.appendleft(c)
        return cartas

    def test_c3330_paga_cero_y_destierra_dos(self):
        g = partida_onyria(1)
        poe = colocar_onyria(g, P0, 3330, Zone.MANO)
        cartas = [colocar_onyria(g, P1, ALIADO, Zone.CASTILLO)
                  for _ in range(4)]
        self._tope(g, P1, cartas)
        _activo(g, P0)
        mano = len(g.state.jugadores[P0].zona(Zone.MANO)) - 1  # Poe sale
        self._declarar_poe_en_A_B_D(g, poe, 0)
        responder_onyria(g)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.DESTIERRO)), 2)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), mano)

    def test_c3330_paga_uno_destierra_tres_y_roba_por_talisman_o_totem(self):
        g = partida_onyria(1)
        poe = colocar_onyria(g, P0, 3330, Zone.MANO)
        _oro(g, P0, 1)
        talisman = colocar_onyria(g, P1, 3322, Zone.CASTILLO)
        totem = colocar_onyria(g, P1, 3013, Zone.CASTILLO)
        aliado = colocar_onyria(g, P1, ALIADO, Zone.CASTILLO)
        for _ in range(3):
            colocar_onyria(g, P1, ALIADO, Zone.CASTILLO)
        self._tope(g, P1, [talisman, totem, aliado])
        for _ in range(3):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _activo(g, P0)
        mano = len(g.state.jugadores[P0].zona(Zone.MANO)) - 1  # Poe sale
        self._declarar_poe_en_A_B_D(g, poe, 1)
        responder_onyria(g)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.DESTIERRO)), 3)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), mano + 2)

    def test_c3330_paga_todos_los_oros(self):
        g = partida_onyria(1)
        poe = colocar_onyria(g, P0, 3330, Zone.MANO)
        _oro(g, P0, 3)
        cartas = [colocar_onyria(g, P1, ALIADO, Zone.CASTILLO)
                  for _ in range(6)]
        self._tope(g, P1, cartas)
        _activo(g, P0)
        self._declarar_poe_en_A_B_D(g, poe, 3)
        responder_onyria(g)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.DESTIERRO)), 5)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 0)

    def test_c3330_pago4_anulable_por_coste_b1_y_no_reembolsado(self):
        for j in (P0, P1):
            with self.subTest(asiento=j):
                r = 1 - j
                g = partida_onyria(1)
                poe = colocar_onyria(g, j, 3330, Zone.MANO)
                ciempies = colocar_onyria(g, r, 3384, Zone.MANO)
                _oro(g, j, 4)
                _oro(g, r, def_de_onyria(3384).coste_oro or 0)
                cartas = [colocar_onyria(g, r, ALIADO, Zone.CASTILLO)
                          for _ in range(7)]
                self._tope(g, r, cartas)
                _activo(g, j)
                mano = len(g.state.jugadores[j].mano) - 1
                self._declarar_poe_en_A_B_D(g, poe, 4)
                # Ciempiés SP anula cartas de coste<=3. N=4 no cambia B1=0.
                aa = [a for a in g.acciones_legales(r)
                      if a.tipo.name == "JUGAR_CARTA" and a.uid == ciempies.uid]
                self.assertTrue(aa)
                g.aplicar(aa[0])
                responder_onyria(g, elegir=(poe.uid,))
                self.assertEqual(len(g.state.jugadores[j].oro_pagado), 4)
                self.assertEqual(len(g.state.jugadores[j].mano), mano)
                self.assertTrue(all(x.zona is Zone.CASTILLO for x in cartas))
                self.assertIs(poe.zona, Zone.CEMENTERIO)
                self.assertIs(ciempies.zona, Zone.CEMENTERIO)

    # ------------------------------------------------------------ 3347
    def _jugar_flechero(self, g, flechero, modo):
        jugar_onyria(g, flechero)
        e = g.elecciones[0]
        self.assertEqual(e.parametro, "_modo_talisman")
        g.aplicar(Action.elegir_opcion(modo))

    def test_c3347_sin_efecto_anula_siguiente_talisman_rival(self):
        e = entrada_de_onyria(3347)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        flechero = colocar_onyria(g, P0, 3347, Zone.MANO)
        talisman = colocar_onyria(g, P1, 29, Zone.MANO)  # Nautilus
        aliados = relleno_onyria(g, P1, Zone.LINEA_DEFENSA, 2)
        self._jugar_flechero(g, flechero, "sin_efecto")
        responder_onyria(g)
        bono = g.state.bonos_proximo_talisman[-1]
        self.assertEqual(bono["jugador"], P1)
        self.assertTrue(bono["sin_efecto"])
        jugar_onyria(g, talisman)
        responder_onyria(g)
        self.assertEqual(g.state.bonos_proximo_talisman, [])
        for carta in aliados:
            self.assertIs(carta.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(
            [ev for ev in g.state.log.events if "barajar" in ev.tipo], [])

    def test_c3347_nombra_carta_y_genera_oro(self):
        for j in (P0, P1):
            with self.subTest(asiento=j):
                r = 1 - j
                g = partida_onyria(1)
                flechero = colocar_onyria(g, j, 3347, Zone.MANO)
                conocida = colocar_onyria(g, r, 29, Zone.MANO)  # Nautilus
                # Nautilus requiere carta propia en juego. Control de oferta
                # no confundir falta de objetivos u Oro con prohibición nominal.
                colocar_onyria(g, r, ALIADO, Zone.LINEA_DEFENSA)
                colocar_onyria(g, j, ALIADO, Zone.LINEA_DEFENSA)
                _oro(g, r, def_de_onyria(29).coste_oro or 0)
                for k in (j, r):
                    for _ in range(4):
                        colocar_onyria(g, k, ALIADO, Zone.CASTILLO)
                self._jugar_flechero(g, flechero, "nombrar")
                nombres = g.elecciones[0]
                self.assertEqual(nombres.parametro, "nombre")
                self.assertIn("Nautilus", nombres.opciones)
                g.aplicar(Action.elegir_opcion("Nautilus"))
                responder_onyria(g)
                self.assertEqual(g.state.jugadores[j].oro_virtual, 1)
                # Texto impreso: "en su próximo turno", no el actual.
                self.assertEqual(g.jugada_prohibida_por_nombre(r, conocida),
                                 (False, None))
                tp, prioridad = g.state.tp, g.state.prioridad
                g.state.tp, g.state.prioridad = TP.GUERRA_TALISMANES, r
                self.assertTrue(any(a.tipo.name == "JUGAR_CARTA" and a.uid == conocida.uid
                                    for a in g.acciones_legales(r)))
                g.state.tp, g.state.prioridad = tp, prioridad
                # Cierre c de la Fase Final: ahí caduca Oro ordinario.
                self.assertEqual(g.state.jugadores[j].oro_virtual, 1)
                g._concluir_efectos_de_turno()
                self.assertEqual(g.state.jugadores[j].oro_virtual, 0)
                g._avanzar_turno()
                self.assertEqual(g.state.turno_de, r)
                self.assertEqual(g.jugada_prohibida_por_nombre(r, conocida),
                                 (True, None))
                self.assertEqual(g.state.jugadores[j].oro_virtual, 0)
                g._concluir_efectos_de_turno()
                self.assertEqual(g.state.jugadores[j].oro_virtual, 0)
                g._avanzar_turno()
                self.assertEqual(g.state.turno_de, j)
                self.assertEqual(g.jugada_prohibida_por_nombre(r, conocida),
                                 (False, None))

    # ------------------------------------------------------------ 3376
    def test_c3376_otros_aliados_ganan_uno(self):
        e = entrada_de_onyria(3376)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        bestia = colocar_onyria(g, P0, 3376, Zone.LINEA_DEFENSA)
        otro = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        self.assertEqual(g.fuerza_efectiva(bestia), 4)
        self.assertEqual(g.fuerza_efectiva(otro), 3)

    def test_c3376_descarta_para_jugarlo_por_un_oro_menos(self):
        g = partida_onyria(1)
        bestia = colocar_onyria(g, P0, 3376, Zone.MANO)
        descarte = colocar_onyria(g, P0, ALIADO_1, Zone.MANO)
        neutralizar_onyria(g, def_de_onyria(ALIADO_1))
        _oro(g, P0, 1)
        _activo(g)
        g.aplicar(Action.jugar(bestia.uid))
        self.assertEqual(g.elecciones[0].clave, f"jugar_descarte:{bestia.uid}")
        g.aplicar(Action.elegir_cartas((descarte.uid,)))
        self.assertIs(descarte.zona, Zone.CEMENTERIO)
        self.assertIs(bestia.zona, Zone.LINEA_DEFENSA)

    def test_c3376_vigilia_destruye_y_juega_aliado_del_cementerio(self):
        g = partida_onyria(1)
        bestia = colocar_onyria(g, P0, 3376, Zone.LINEA_DEFENSA)
        sacrificio = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        en_cem = colocar_onyria(g, P0, ALIADO_2, Zone.CEMENTERIO)
        neutralizar_onyria(g, def_de_onyria(ALIADO_2))
        _oro(g, P0, 1)
        _activo(g)
        accion = next(a for a in g.acciones_legales(P0)
                      if a.uid == bestia.uid and a.uids == (sacrificio.uid,))
        g.aplicar(accion)
        responder_onyria(g, elegir=[en_cem.uid])
        self.assertIs(sacrificio.zona, Zone.CEMENTERIO)
        self.assertIs(en_cem.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.state.jugadores[P0].n_oro_total(""), 0)


    # ------------------------------------------------------------ 3167
    def test_c3167_no_afectada_por_talismanes(self):
        e = entrada_de_onyria(3167)
        self.assertTrue(e["completo_carta"])
        r = e["restricciones"][0]
        self.assertEqual(r["prohibe"], "ser_afectado")
        self.assertEqual(r["fuentes_bloqueadas"], "talisman")

    def test_c3167_aliado_gana_tres_y_roba_dos(self):
        g = partida_onyria(1)
        alicia = colocar_onyria(g, P0, 3167, Zone.LINEA_DEFENSA)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        for _ in range(4):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        base = g.fuerza_efectiva(aliado)
        _activo(g)
        activar_onyria(g, alicia, 0, aliado.uid)
        self.assertEqual(g.fuerza_efectiva(aliado), base + 3)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)

    def test_c3167_oponente_paga_oro_extra_por_habilidades(self):
        g = partida_onyria(2)
        colocar_onyria(g, P0, 3167, Zone.LINEA_DEFENSA)
        card = colocar_onyria(g, P1, 3018, Zone.LINEA_DEFENSA)
        g.state.turno = 1
        self.assertEqual(g.coste_tasa_habilidad(card, P1), 0)
        g._activaciones_jugador_turno[(1, P1)] = 3
        self.assertEqual(g.coste_tasa_habilidad(card, P1), 1)

    def test_c3167_oponente_paga_oro_extra_por_poner_oro(self):
        g = partida_onyria(2)
        colocar_onyria(g, P0, 3167, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.primer_turno = False
        g.state.tp = TP.PONER_ORO
        g.state.registrar_historial(P1, "entrada", tipo_carta="oro")
        self.assertEqual(C.tasas_poner_oro(g, P1), 1)
        oro = colocar_onyria(g, P1, 3014, Zone.MANO)
        with self.assertRaises(GameError):
            g._poner_oro(P1, oro.uid)
        g.state.oro_de_prueba(P1)
        g.state.jugadores[P1].oro_puesto_este_turno = False
        g.state.jugadores[P1].ha_hecho_accion_en_vigilia = False
        g._poner_oro(P1, oro.uid)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual(len(g.state.jugadores[P1].oro_pagado), 1)


if __name__ == "__main__":
    unittest.main()
