"""Lote 119 de Libertadores: 5 cartas (2032, 2040, 2052, 2209, 2237)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, ActionType, Zone  # noqa: E402
from myl.engine.costes import Coste, CosteNoPagable, pagar_accion, puede_pagar_accion  # noqa: E402
from myl.engine.efectos import buscar_castillo, desterrar, poner_en_juego  # noqa: E402
from myl.engine.game import GameError  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, partida_libertadores, relleno_libertadores,
)

P0, P1 = 0, 1

_EXCLUIR_RELLENO = (
    2032, 2040, 2052, 2209, 2237, 2001, 2002, 2003, 2013, 2014, 2019, 2046, 2249, 2253,
)


def _nuevo_juego(seed: int = 119):
    g = partida_libertadores(seed=seed)
    relleno_libertadores(g, P0, Zone.CASTILLO, 12, excluir=_EXCLUIR_RELLENO)
    relleno_libertadores(g, P1, Zone.CASTILLO, 12, excluir=_EXCLUIR_RELLENO)
    return g


def _dar_oros(g, jugador: int, n: int):
    return [g.state.oro_de_prueba(jugador) for _ in range(n)]


def _cerrar_paso_d(g, max_pasos: int = 12) -> None:
    for _ in range(max_pasos):
        if g.elecciones and g.elecciones[0].tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        else:
            break


def _pasar_a_fase_final(g, max_pasos: int = 40) -> None:
    turno_ini = g.state.turno
    for _ in range(max_pasos):
        if g.state.ganador is not None or g.state.turno > turno_ini:
            return
        if not g.elecciones:
            g.auto_avanzar()
        if g.state.ganador is not None or g.state.turno > turno_ini:
            return
        if g.elecciones:
            e = g.elecciones[0]
            if e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "cartas":
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))
            else:
                g.aplicar(Action.elegir_opcion(e.opciones[0]))
            continue
        accs = g.acciones_legales()
        if not accs:
            return
        elegida = next(
            (a for a in accs if a.tipo in (
                ActionType.PASAR_PRIORIDAD, ActionType.NO_RESPONDER,
                ActionType.DESCARTAR, ActionType.DECLARAR_BLOQUEO,
            )),
            accs[0],
        )
        g.aplicar(elegida)


class LoteLibertadores119(unittest.TestCase):

    # ------------------------------------------------------------------
    # 2032 Fusil Patriota
    # ------------------------------------------------------------------
    def test_c2032_exhumar_y_continua_portador_mas2_indesterrable(self):
        g = _nuevo_juego(11901)
        aliado = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)  # F:5
        fusil = colocar_libertadores(g, P0, 2032, Zone.CEMENTERIO)
        _dar_oros(g, P0, 1)

        # Jugable via Exhumar desde Cementerio sobre portador
        g.aplicar(Action.jugar(fusil.uid, objetivo=aliado.uid, via_exhumar=True))
        _cerrar_paso_d(g)
        self.assertIn(fusil.uid, aliado.armas)
        self.assertEqual(g.fuerza_efectiva(aliado), 7)
        self.assertTrue(g.es_indesterrable(aliado))

    def test_c2032_activada_busca_y_bono_dos_aliados_coste_2_o_mas_no_anulables(self):
        g = _nuevo_juego(11902)
        st = g.state
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        fusil = colocar_libertadores(g, P0, 2032, Zone.LINEA_DEFENSA)
        portador.armas.append(fusil.uid)
        a_cem = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)  # C:2
        a_c1 = colocar_libertadores(g, P0, 2019, Zone.MANO)  # C:1 -> NO consume bono
        a_c2_1 = colocar_libertadores(g, P0, 2001, Zone.MANO)  # C:2 -> baja a 1
        a_c2_2 = colocar_libertadores(g, P0, 2003, Zone.MANO)  # C:3 -> baja a 2
        a_c2_3 = colocar_libertadores(g, P0, 2003, Zone.MANO)  # 3ro -> sin bono (C:3)
        _dar_oros(g, P0, 10)

        g.aplicar(Action.habilidad(fusil.uid))
        _cerrar_paso_d(g)
        # Elegir zona Cementerio (o Castillo) y el Aliado
        while g.elecciones:
            e = g.elecciones[0]
            if e.tipo.value == "opcion":
                opt = next((o for o in e.opciones if "cementerio" in o.lower()), e.opciones[0])
                g.aplicar(Action.elegir_opcion(opt))
            elif e.tipo.value == "cartas":
                sel = (a_cem.uid,) if a_cem.uid in e.candidatos else tuple(e.candidatos[:e.minimo])
                g.aplicar(Action.elegir_cartas(sel))
            else:
                g.aplicar(Action.no_responder())

        self.assertIs(a_cem.zona, Zone.MANO)
        # Aliado coste 1 NO recibe bono ni lo consume
        self.assertIsNone(g.bono_proximo_talisman_pendiente(a_c1, P0))
        self.assertEqual(g.coste_efectivo(a_c1, jugador=P0), 1)
        # Aliados coste >= 2 reciben -1 B1 (min 1) y no_anulable
        self.assertEqual(g.coste_efectivo(a_c2_1, jugador=P0), 1)
        self.assertEqual(g.coste_efectivo(a_c2_2, jugador=P0), 2)

        # Jugar 1er Aliado coste 2 -> paga 1 Oro (1 uso consumido, queda 1)
        g.aplicar(Action.jugar(a_c2_1.uid))
        _cerrar_paso_d(g)
        self.assertEqual(len(st.jugadores[P0].oro_pagado), 1)
        self.assertIsNotNone(g.bono_proximo_talisman_pendiente(a_c2_2, P0))

        # Jugar 2do Aliado coste 3 -> paga 2 Oros (2do uso consumido, queda 0)
        g.aplicar(Action.jugar(a_c2_2.uid))
        _cerrar_paso_d(g)
        self.assertEqual(len(st.jugadores[P0].oro_pagado), 3)
        self.assertIsNone(g.bono_proximo_talisman_pendiente(a_c2_3, P0))
        self.assertEqual(g.coste_efectivo(a_c2_3, jugador=P0), 3)

    # ------------------------------------------------------------------
    # 2040 Guerrillero Rodríguez
    # ------------------------------------------------------------------
    def test_c2040_etb_roba_inmune_oros_oponentes_y_ventana_vigilia(self):
        g = _nuevo_juego(11903)
        st = g.state
        guerr = colocar_libertadores(g, P0, 2040, Zone.MANO)
        _dar_oros(g, P0, 1)
        self.assertIn("vigilia_inicio", g._momentos_jugar_de(guerr, g.db.get(guerr.def_id)))
        self.assertIn("vigilia_oponente", g._momentos_jugar_de(guerr, g.db.get(guerr.def_id)))

        mano_antes = len(st.jugadores[P0].mano) - 1
        g.aplicar(Action.jugar(guerr.uid))
        _cerrar_paso_d(g)
        self.assertIs(guerr.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(g.es_indestructible(guerr))
        self.assertEqual(len(st.jugadores[P0].mano), mano_antes + 1)

    def test_c2040_inmune_oros_oponentes_no_propios(self):
        g = _nuevo_juego(11911)
        guerr = colocar_libertadores(g, P0, 2040, Zone.LINEA_DEFENSA)
        oro_rival = colocar_libertadores(g, P1, 2014, Zone.RESERVA_ORO)
        oro_propio = colocar_libertadores(g, P0, 2014, Zone.RESERVA_ORO)
        self.assertFalse(g.puede_ser_afectado(guerr, oro_rival)[0])
        self.assertTrue(g.puede_ser_afectado(guerr, oro_propio)[0])

    def test_c2040_solo_poner_en_juego_desde_mano_de_su_dueno(self):
        g = _nuevo_juego(11904)
        colocar_libertadores(g, P0, 2040, Zone.LINEA_DEFENSA)
        aliado_cem = colocar_libertadores(g, P1, 2001, Zone.CEMENTERIO)
        aliado_mano = colocar_libertadores(g, P1, 2001, Zone.MANO)
        aliado_ajeno = colocar_libertadores(g, P0, 2001, Zone.MANO)
        aliado_ajeno.owner = P1

        # Bloquea poner_en_juego desde Cementerio
        res_cem = poner_en_juego(g, P1, carta=aliado_cem.uid, desde="cementerio_propio")
        self.assertIs(aliado_cem.zona, Zone.CEMENTERIO)
        self.assertIn(aliado_cem.uid, res_cem["bloqueadas"])

        # Bloquea jugar carta ajena en Mano
        self.assertFalse(g.puede_jugar_carta(P0, aliado_ajeno)[0])

        # Permite poner_en_juego desde la Mano de su propio dueño
        poner_en_juego(g, P1, carta=aliado_mano.uid, desde="mano")
        self.assertIs(aliado_mano.zona, Zone.LINEA_DEFENSA)

    # ------------------------------------------------------------------
    # 2052 Pihuchén
    # ------------------------------------------------------------------
    def test_c2052_no_pierde_habilidad_y_reduccion_por_oros_min_2(self):
        g = _nuevo_juego(11905)
        pih = colocar_libertadores(g, P0, 2052, Zone.MANO)  # C:4
        self.assertEqual(g.coste_efectivo(pih, jugador=P0), 4)
        colocar_libertadores(g, P0, 2014, Zone.RESERVA_ORO)
        self.assertEqual(g.coste_efectivo(pih, jugador=P0), 3)
        colocar_libertadores(g, P0, 2014, Zone.RESERVA_ORO)
        colocar_libertadores(g, P0, 2014, Zone.RESERVA_ORO)
        self.assertEqual(g.coste_efectivo(pih, jugador=P0), 2)  # suelo 2

        pih_mesa = colocar_libertadores(g, P0, 2052, Zone.LINEA_DEFENSA)
        from myl.engine import continuas as C
        self.assertTrue(C.protegida(g, pih_mesa))

    def test_c2052_peaje_desterrar_2_al_jugar_y_poner_aliados_coste_2_o_menos(self):
        g = _nuevo_juego(11906)
        st = g.state
        colocar_libertadores(g, P0, 2052, Zone.LINEA_DEFENSA)
        aliado_c2 = colocar_libertadores(g, P0, 2001, Zone.MANO)  # C:2 -> paga peaje
        aliado_c3 = colocar_libertadores(g, P0, 2003, Zone.MANO)  # C:3 -> NO paga peaje
        aliado_cem = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        _dar_oros(g, P0, 5)

        cast_ini = len(st.jugadores[P0].castillo)
        g.aplicar(Action.jugar(aliado_c2.uid))
        _cerrar_paso_d(g)
        self.assertIs(aliado_c2.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(st.jugadores[P0].destierro), 2)
        self.assertEqual(len(st.jugadores[P0].castillo), cast_ini - 2)

        # Aliado coste 3 NO paga peaje
        g.aplicar(Action.jugar(aliado_c3.uid))
        _cerrar_paso_d(g)
        self.assertEqual(len(st.jugadores[P0].destierro), 2)

        # poner_en_juego por efecto también cobra Desterrar 2 del tope
        poner_en_juego(g, P0, carta=aliado_cem.uid, desde="cementerio_propio")
        self.assertIs(aliado_cem.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(st.jugadores[P0].destierro), 4)

        # Con < 2 cartas en Castillo queda impedido
        while len(st.jugadores[P0].castillo) > 1:
            st.jugadores[P0].castillo.pop()
        otro_c2 = colocar_libertadores(g, P0, 2001, Zone.MANO)
        self.assertFalse(g.puede_jugar_carta(P0, otro_c2)[0])

    # ------------------------------------------------------------------
    # 2209 Hain
    # ------------------------------------------------------------------
    def test_c2209_en_cementerio_cuesta_oro_desterrar_y_bloquea_buscar_castillos(self):
        g = _nuevo_juego(11907)
        st = g.state
        hain = colocar_libertadores(g, P0, 2209, Zone.CEMENTERIO)
        otra_cem = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)

        # Mientras Hain está en Cementerio, buscar en Castillos bloqueado para ambos
        res_b0 = buscar_castillo(g, P0, n=1, origen="castillo_propio", destino="mano")
        res_b1 = buscar_castillo(g, P1, n=1, origen="castillo_propio", destino="mano")
        self.assertEqual(res_b0["estado"], "bloqueada_prohibicion")
        self.assertEqual(res_b1["estado"], "bloqueada_prohibicion")
        # Buscar en Cementerio SÍ funciona
        res_cem = buscar_castillo(g, P0, n=1, origen="cementerio_propio", destino="mano", seleccion=[otra_cem.uid])
        self.assertIn(otra_cem.uid, res_cem["movidas"])
        st.mover(otra_cem, Zone.CEMENTERIO, razon="test")

        # Sin Oro: coste de desterrar a Hain no es pagable, y efecto masivo la omite
        self.assertFalse(puede_pagar_accion(
            g, P0, Coste(accion="desterrar", zona=Zone.CEMENTERIO, n=1, seleccion=(hain.uid,)))[0])
        desterrar(g, P1, n=10, zonas=("cementerio",), a="rival", todas=True)
        self.assertIs(otra_cem.zona, Zone.DESTIERRO)
        self.assertIs(hain.zona, Zone.CEMENTERIO)  # omitida por falta de Oro

        # Con 1 Oro: coste o efecto la destierra pagando +1 Oro
        _dar_oros(g, P0, 1)
        pagar_accion(g, P0, Coste(accion="desterrar", zona=Zone.CEMENTERIO, n=1, seleccion=(hain.uid,)))
        self.assertIs(hain.zona, Zone.DESTIERRO)
        self.assertEqual(len(st.jugadores[P0].oro_pagado), 1)

    def test_c2209_resolucion_modal_aliados_o_totems_y_hasta_cuatro_cementerio(self):
        g = _nuevo_juego(11908)
        st = g.state
        hain = colocar_libertadores(g, P0, 2209, Zone.MANO)
        a_p0 = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        a_p1 = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        tot_p1 = colocar_libertadores(g, P1, 2013, Zone.LINEA_APOYO)
        c1 = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        c2 = colocar_libertadores(g, P0, 2003, Zone.CEMENTERIO)
        _dar_oros(g, P0, 2)

        g.aplicar(Action.jugar(hain.uid))
        # Elegir modo barajar_aliados
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_opcion("barajar_aliados"))
        _cerrar_paso_d(g)
        # Elegir c1 y c2 del Cementerio (el propio Hain NO es candidato por jugandose=True)
        self.assertTrue(g.elecciones)
        pend = g.elecciones[0]
        self.assertNotIn(hain.uid, pend.candidatos)
        g.aplicar(Action.elegir_cartas((c1.uid, c2.uid)))
        _cerrar_paso_d(g)

        self.assertIs(a_p0.zona, Zone.CASTILLO)
        self.assertIs(a_p1.zona, Zone.CASTILLO)
        self.assertIs(tot_p1.zona, Zone.LINEA_APOYO)  # Tótem intacto
        self.assertIs(c1.zona, Zone.CASTILLO)
        self.assertIs(c2.zona, Zone.CASTILLO)
        self.assertIs(hain.zona, Zone.CEMENTERIO)

    def test_c2209_modo_totems_y_buscar_castillos_se_rehabilita_al_salir(self):
        g = _nuevo_juego(11912)
        st = g.state
        hain = colocar_libertadores(g, P0, 2209, Zone.MANO)
        a_p1 = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        tot_p0 = colocar_libertadores(g, P0, 2013, Zone.LINEA_APOYO)
        tot_p1 = colocar_libertadores(g, P1, 2013, Zone.LINEA_APOYO)
        _dar_oros(g, P0, 2)

        g.aplicar(Action.jugar(hain.uid))
        g.aplicar(Action.elegir_opcion("barajar_totems"))
        _cerrar_paso_d(g)
        if g.elecciones:
            g.aplicar(Action.elegir_cartas(()))
            _cerrar_paso_d(g)

        self.assertIs(tot_p0.zona, Zone.CASTILLO)
        self.assertIs(tot_p1.zona, Zone.CASTILLO)
        self.assertIs(a_p1.zona, Zone.LINEA_DEFENSA)  # Aliado intacto
        # Hain en Cementerio -> buscar en Castillo bloqueado; al salir se rehabilita
        self.assertEqual(
            buscar_castillo(g, P0, n=1, origen="castillo_propio", destino="mano")["estado"],
            "bloqueada_prohibicion",
        )
        st.mover(hain, Zone.DESTIERRO, razon="test")
        res_ok = buscar_castillo(g, P0, n=1, origen="castillo_propio", destino="mano", hasta=True)
        self.assertNotEqual(res_ok.get("estado"), "bloqueada_prohibicion")

    # ------------------------------------------------------------------
    # 2237 Behemot
    # ------------------------------------------------------------------
    def test_c2237_activada_baraja_mano_juega_bestia_menos1_furia_y_baraja_fase_final(self):
        g = _nuevo_juego(11909)
        st = g.state
        beh = colocar_libertadores(g, P0, 2237, Zone.LINEA_DEFENSA)
        carta_coste = colocar_libertadores(g, P0, 2013, Zone.MANO)
        bestia_c1 = colocar_libertadores(g, P0, 2046, Zone.MANO)  # Tue Tue, Bestia C:1 -> 0 Oro
        # Sin Oros en Reserva: solo pagable gracias a reduccion -1 min 0!

        acc_beh = next(
            a for a in g.acciones_legales(P0)
            if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == beh.uid
            and carta_coste.uid in a.uids
        )
        g.aplicar(acc_beh)
        while g.elecciones:
            e = g.elecciones[0]
            if e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "cartas":
                if carta_coste.uid in e.candidatos and bestia_c1.uid in e.candidatos and len(e.candidatos) >= 2:
                    # Primera elección: coste Barajar 1 de Mano -> elegir carta_coste
                    g.aplicar(Action.elegir_cartas((carta_coste.uid,)))
                elif bestia_c1.uid in e.candidatos:
                    g.aplicar(Action.elegir_cartas((bestia_c1.uid,)))
                else:
                    g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))
            else:
                g.aplicar(Action.elegir_opcion(e.opciones[0]))

        self.assertIs(carta_coste.zona, Zone.CASTILLO)
        self.assertIs(bestia_c1.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(g.es_con_furia(bestia_c1))

        # Al llegar a la Fase Final de este turno, bestia_c1 se baraja al Castillo
        _pasar_a_fase_final(g)
        self.assertIs(bestia_c1.zona, Zone.CASTILLO)

    def test_c2237_limite_un_talisman_por_jugador_en_vigilia_no_en_guerra(self):
        g = _nuevo_juego(11910)
        st = g.state
        colocar_libertadores(g, P0, 2237, Zone.LINEA_DEFENSA)
        t1 = colocar_libertadores(g, P0, 2253, Zone.MANO)  # Pie de Cueca C:0
        t2 = colocar_libertadores(g, P0, 2253, Zone.MANO)
        t_rival = colocar_libertadores(g, P1, 2253, Zone.MANO)

        g.aplicar(Action.jugar(t1.uid))
        _cerrar_paso_d(g)
        # Segundo Talismán de P0 en Vigilia -> bloqueado
        self.assertFalse(g.puede_jugar_carta(P0, t2)[0])
        # El rival todavía tiene su propio cupo de 1 Talismán en Vigilia (DAR 08:230-232)
        self.assertTrue(g.puede_jugar_carta(P1, t_rival)[0])
        # En Guerra de Talismanes el límite de Vigilia NO aplica
        st.tp = TP.GUERRA_TALISMANES
        self.assertTrue(g.puede_jugar_carta(P0, t2)[0])


if __name__ == "__main__":
    unittest.main()
