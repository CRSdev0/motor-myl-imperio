"""F4 lote N: #188 Hacha de Seth, #204 Túnel de Madriguera, #229 Santo, santo,
santo y #247 Nefandos.

Un test por cláusula (``test_cNNN_*``). Las decisiones interpretativas están en
``AMBIGUEDADES_Y_DEFAULTS.md`` (AMB-185 a AMB-188).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, TP, Zone, colocar, def_de, entrada_de,
    eventos, jugar_desde_mano, partida, relleno,
)
from myl.engine import GameError  # noqa: E402
from myl.engine import continuas as C  # noqa: E402

P0, P1 = 0, 1


def montar(seed: int):
    g = partida(seed)
    g.primer_turno = False
    return g


def activaciones(g, fuente):
    return [a for a in g.acciones_legales(fuente.owner)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid]


def con_indice(g, fuente, indice):
    return [a for a in activaciones(g, fuente) if a.objetivo == indice]


def castillo(g, jugador, numeros):
    p = g.state.jugadores[jugador]
    p.castillo.clear()
    return [colocar(g, jugador, n, Zone.CASTILLO) for n in numeros]


def elegir(g, uids):
    """Resuelve una elección de cartas, confirmando si queda a medias."""
    pend = g.elecciones[0]
    uids = tuple(uids)
    g.aplicar(Action.elegir_cartas(uids))
    if g.elecciones and g.elecciones[0] is pend:
        g.aplicar(Action.elegir_cartas(uids))


# ======================================================================
# #188 Hacha de Seth — segunda activada: buscar en cada Castillo
# ======================================================================
class HachaSeth188(PlantillaCartas):
    def _montar(self, seed):
        g = montar(seed)
        hacha = colocar(g, P0, 188, Zone.LINEA_APOYO)
        propio = castillo(g, P0, [163, 56])
        rival = castillo(g, P1, [234, 227])
        return g, hacha, propio, rival

    def test_c188_entrada_del_catalogo_dos_activadas(self):
        e = self.assert_entrada(188, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 2)

    def test_c188_busca_una_en_cada_castillo_y_reparte_cementerio_y_mano(self):
        g, hacha, propio, rival = self._montar(1880)
        acc = con_indice(g, hacha, 1)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        e = g.elecciones[0]
        self.assertEqual(e.clave, "hacha_seth_reparto")
        g.aplicar(Action.elegir_opcion("propio_cementerio_rival_mano"))
        # Primera búsqueda: Castillo propio (privado, se elige la carta).
        eleccion = g.elecciones[0]
        self.assertEqual(eleccion.clave, "buscar:0:castillo_propio")
        self.assertEqual(set(eleccion.candidatos), {propio[0].uid, propio[1].uid})
        elegir(g, (propio[0].uid,))
        # Segunda búsqueda: Castillo rival.
        eleccion = g.elecciones[0]
        self.assertEqual(eleccion.clave, "buscar:0:castillo_rival")
        self.assertIn(rival[1].uid, eleccion.candidatos)
        elegir(g, (rival[1].uid,))
        self.assertFalse(g.elecciones)
        self.assertIs(propio[0].zona, Zone.CEMENTERIO)
        self.assertIs(propio[1].zona, Zone.CASTILLO)
        self.assertIs(rival[1].zona, Zone.MANO)          # mano de su dueño
        self.assertIn(rival[1], g.state.jugadores[P1].mano)
        self.assertIs(rival[0].zona, Zone.CASTILLO)

    def test_c188_la_otra_puede_ir_al_destierro(self):
        g, hacha, propio, rival = self._montar(1881)
        g.aplicar(con_indice(g, hacha, 1)[0])
        g.aplicar(Action.elegir_opcion("propio_cementerio_rival_destierro"))
        elegir(g, (propio[1].uid,))
        elegir(g, (rival[0].uid,))
        self.assertIs(propio[1].zona, Zone.CEMENTERIO)
        self.assertIs(rival[0].zona, Zone.DESTIERRO)
        self.assertIs(rival[1].zona, Zone.CASTILLO)

    def test_c188_el_reparto_puede_invertirse(self):
        g, hacha, propio, rival = self._montar(1882)
        g.aplicar(con_indice(g, hacha, 1)[0])
        g.aplicar(Action.elegir_opcion("rival_cementerio_propio_mano"))
        elegir(g, (rival[1].uid,))
        elegir(g, (propio[0].uid,))
        self.assertIs(rival[1].zona, Zone.CEMENTERIO)
        self.assertIs(propio[0].zona, Zone.MANO)
        self.assertIs(propio[1].zona, Zone.CASTILLO)

    def test_c188_si_un_castillo_esta_vacio_se_busca_solo_en_el_otro(self):
        g, hacha, propio, rival = self._montar(1883)
        g.state.jugadores[P1].castillo.clear()
        g.aplicar(con_indice(g, hacha, 1)[0])
        g.aplicar(Action.elegir_opcion("propio_cementerio_rival_mano"))
        elegir(g, (propio[0].uid,))
        self.assertFalse(g.elecciones)                  # el rival no tenía nada
        self.assertIs(propio[0].zona, Zone.CEMENTERIO)

    def test_c188_cada_activada_es_una_vez_por_turno(self):
        g, hacha, propio, rival = self._montar(1884)
        g.aplicar(con_indice(g, hacha, 1)[0])
        g.aplicar(Action.elegir_opcion("propio_cementerio_rival_mano"))
        elegir(g, (propio[0].uid,))
        elegir(g, (rival[0].uid,))
        self.assertEqual(con_indice(g, hacha, 1), [])
        # La otra activada sigue disponible.
        self.assertEqual(len(con_indice(g, hacha, 0)), 1)


# ======================================================================
# #204 Túnel de Madriguera — condición de juego y Fase Final
# ======================================================================
class TunelMadriguera204(PlantillaCartas):
    def _con_oro(self, seed):
        g = montar(seed)
        tunel = colocar(g, P0, 204, Zone.MANO)
        g.state.oro_de_prueba(P0)
        return g, tunel

    def test_c204_entrada_del_catalogo(self):
        # Dictamen 2026-11-06: dos cartas en total entre Aliados y/o Totems,
        # comprobadas al declarar.
        e = self.assert_entrada(204, completo_carta=True)
        self.assertTrue(e.get("pendiente"))
        self.assertEqual(len(e["activadas"]), 2)
        self.assertEqual(e["condicion_jugar"]["tipo"], "controlas_tipos")
        self.assertEqual(e["condicion_jugar"]["tipos"], ["aliado", "totem"])
        self.assertEqual(e["condicion_jugar"]["n"], 2)

    def test_c204_condicion_jugar_sin_dos_aliados_o_totem_no_se_juega(self):
        g, tunel = self._con_oro(2040)
        self.assertFalse(g.puede_jugar_carta(P0, tunel)[0])
        self.assertFalse(any(a.tipo.name == "JUGAR_CARTA" and a.uid == tunel.uid
                             for a in g.acciones_legales(P0)))
        colocar(g, P0, 163, Zone.LINEA_DEFENSA)          # un Aliado
        self.assertFalse(g.puede_jugar_carta(P0, tunel)[0])

    def test_c204_condicion_jugar_cuenta_aliados_y_totems_juntos(self):
        g, tunel = self._con_oro(2041)
        colocar(g, P0, 163, Zone.LINEA_DEFENSA)          # Aliado
        colocar(g, P0, 144, Zone.LINEA_APOYO)            # Tótem
        self.assertTrue(g.puede_jugar_carta(P0, tunel)[0])
        self.assertTrue(any(a.tipo.name == "JUGAR_CARTA" and a.uid == tunel.uid
                            for a in g.acciones_legales(P0)))

    def test_c204_condicion_jugar_dos_totems_tambien_cumplen(self):
        g, tunel = self._con_oro(2043)
        colocar(g, P0, 144, Zone.LINEA_APOYO)            # Tótem
        colocar(g, P0, 64, Zone.LINEA_APOYO)             # Tótem
        self.assertTrue(g.puede_jugar_carta(P0, tunel)[0])

    def test_c204_condicion_jugar_no_cuentan_otros_tipos(self):
        g, tunel = self._con_oro(2044)
        colocar(g, P0, 212, Zone.RESERVA_ORO)            # Oro
        colocar(g, P0, 187, Zone.LINEA_DEFENSA)          # Arma con portador
        self.assertFalse(g.puede_jugar_carta(P0, tunel)[0])

    def test_c204_no_cuenta_totems_fuera_del_juego(self):
        # El Tótem en el Castillo no esta en juego: no puede cumplir la
        # condicion junto a un unico Aliado.
        g, tunel = self._con_oro(2046)
        colocar(g, P0, 163, Zone.LINEA_DEFENSA)          # Aliado en juego
        colocar(g, P0, 144, Zone.CASTILLO)               # Tótem fuera
        self.assertFalse(g.puede_jugar_carta(P0, tunel)[0])
        colocar(g, P0, 144, Zone.LINEA_APOYO)            # ahora sí
        self.assertTrue(g.puede_jugar_carta(P0, tunel)[0])

    def test_c204_condicion_jugar_no_cuenta_aliados_del_rival(self):
        g, tunel = self._con_oro(2042)
        colocar(g, P1, 163, Zone.LINEA_DEFENSA)
        colocar(g, P1, 144, Zone.LINEA_APOYO)
        self.assertFalse(g.puede_jugar_carta(P0, tunel)[0])

    def _fase_final(self, seed):
        g = montar(seed)
        tunel = colocar(g, P0, 204, Zone.LINEA_APOYO)
        g.state.tp = TP.FASE_FINAL_LIBRE
        g.state.turno_de = g.state.activo = P0
        return g, tunel

    def test_c204_fase_final_roba_una_carta(self):
        g, tunel = self._fase_final(2043)
        castillo(g, P0, [163, 56, 234])
        acc = con_indice(g, tunel, 1)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 2)

    def test_c204_fase_final_hace_que_el_oponente_bote_tres(self):
        g, tunel = self._fase_final(2044)
        castillo(g, P1, [163, 56, 234, 227, 190])
        acc = con_indice(g, tunel, 2)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        self.assertEqual(len(g.state.jugadores[P1].castillo), 2)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), 3)

    def test_c204_fase_final_no_se_ofrece_en_la_vigilia(self):
        g = montar(2045)
        tunel = colocar(g, P0, 204, Zone.LINEA_APOYO)
        self.assertEqual(con_indice(g, tunel, 1), [])
        self.assertEqual(con_indice(g, tunel, 2), [])

    def test_c204_fase_final_una_vez_por_turno(self):
        g, tunel = self._fase_final(2046)
        castillo(g, P0, [163, 56])
        g.aplicar(con_indice(g, tunel, 1)[0])
        self.assertEqual(con_indice(g, tunel, 1), [])
        self.assertEqual(con_indice(g, tunel, 2), [])


# ======================================================================
# #229 Santo, santo, santo — descarte al azar y recuperación opcional
# ======================================================================
class SantoSantoSanto229(PlantillaCartas):
    def _montar(self, seed, *, cartas_rival=16, mano_rival=3, cartas_propias=6):
        g = montar(seed)
        castillo(g, P0, [-1] * cartas_propias)
        castillo(g, P1, [-1] * cartas_rival)
        mano = [colocar(g, P1, -1, Zone.MANO) for _ in range(mano_rival)]
        santo = colocar(g, P0, 229, Zone.MANO)
        jugar_desde_mano(g, santo)
        return g, santo, mano

    def test_c229_entrada_del_catalogo(self):
        e = self.assert_entrada(229, completo_carta=True)
        self.assertTrue(e.get("solo_coste_impreso"))
        self.assertIn("resolucion_talisman", e)
        self.assertEqual(e["resolucion_talisman"]["programa"][1]["v"],
                         "descartar")

    def test_c229_solo_se_juega_pagando_su_coste_impreso(self):
        g = montar(2290)
        santo = colocar(g, P0, 229, Zone.MANO)
        self.assertTrue(g._exige_coste_impreso(santo))
        self.assertFalse(g.puede_jugar_por_efecto(
            P0, santo, reduccion_coste=(1, 0))[0])
        with self.assertRaises(GameError):
            g._jugar_carta(P0, santo.uid, None, origen_autorizado=Zone.MANO,
                           autorizado_por_efecto=True, reduccion_coste=(1, 0))

    def test_c229_oponente_descarta_tres_al_azar(self):
        g, santo, mano = self._montar(2291, cartas_rival=0)
        rival = g.state.jugadores[P1]
        self.assertEqual(len(rival.mano), 0)
        self.assertEqual(len(rival.cementerio), 3)
        self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in mano))
        self.assertFalse(g.elecciones)          # sin Castillo no hay recuperación
        self.assertIs(santo.zona, Zone.CEMENTERIO)

    def test_c229_por_cada_descartada_el_rival_puede_pagar_y_recuperarla(self):
        g, santo, mano = self._montar(2292)
        rival = g.state.jugadores[P1]
        pend = g.elecciones[0]
        self.assertEqual(pend.clave, "santo_recuperar_descartada")
        self.assertEqual(pend.jugador, P1)                 # decide el oponente
        self.assertEqual(pend.minimo, 0)
        self.assertEqual(pend.maximo, 3)
        elegir(g, pend.candidatos)
        self.assertFalse(g.elecciones)
        self.assertEqual(len(rival.mano), 3)
        self.assertEqual(len(rival.cementerio), 0)
        self.assertEqual(len(rival.destierro), 12)
        self.assertEqual(len(g.state.jugadores[P0].mano), 3)   # tú Robas una
        self.assertIs(santo.zona, Zone.CEMENTERIO)

    def test_c229_el_oponente_puede_declinar_todas(self):
        g, santo, mano = self._montar(2293)
        rival = g.state.jugadores[P1]
        elegir(g, ())
        self.assertFalse(g.elecciones)
        self.assertEqual(len(rival.mano), 0)
        self.assertEqual(len(rival.cementerio), 3)
        self.assertEqual(len(rival.destierro), 0)
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)
        self.assertFalse(eventos(g, "robar"))

    def test_c229_puede_recuperar_solo_algunas(self):
        g, santo, mano = self._montar(2294)
        rival = g.state.jugadores[P1]
        pend = g.elecciones[0]
        una = pend.candidatos[0]
        elegir(g, (una,))
        self.assertFalse(g.elecciones)
        self.assertEqual(len(rival.mano), 1)
        self.assertEqual(len(rival.cementerio), 2)
        self.assertEqual(len(rival.destierro), 4)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)

    def test_c229_sin_cuatro_cartas_en_el_castillo_no_hay_recuperacion(self):
        g, santo, mano = self._montar(2295, cartas_rival=3)
        rival = g.state.jugadores[P1]
        self.assertFalse(g.elecciones)
        self.assertEqual(len(rival.cementerio), 3)
        self.assertEqual(len(rival.destierro), 0)

    def test_c229_el_limite_lo_marca_el_castillo_disponible(self):
        # Con 5 cartas solo alcanza para UNA recuperación (4), no para dos.
        g, santo, mano = self._montar(2296, cartas_rival=5)
        pend = g.elecciones[0]
        self.assertEqual(pend.maximo, 1)
        self.assertEqual(len(pend.candidatos), 3)


# ======================================================================
# #247 Nefandos — continuas de Destierro y daño de combate
# ======================================================================
class Nefandos247(PlantillaCartas):
    def _mesa(self, seed):
        g = montar(seed)
        nef = colocar(g, P0, 247, Zone.LINEA_DEFENSA)
        otro = colocar(g, P0, 163, Zone.LINEA_DEFENSA)
        ajeno = colocar(g, P1, 234, Zone.LINEA_DEFENSA)
        return g, nef, otro, ajeno

    def test_c247_entrada_del_catalogo(self):
        e = self.assert_entrada(247, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]], ["etb"])
        self.assertEqual(e["continuas"][0]["ambito"], "aliados_propios")
        self.assertTrue(e["continuas"][0]["excluye_fuente"])
        self.assertEqual(e["restricciones"][0]["prohibe"], "ser_desterrado")
        self.assertTrue(e["restricciones"][0]["excluye_fuente"])

    def test_c247_los_demas_aliados_propios_no_pueden_ser_desterrados(self):
        g, nef, otro, ajeno = self._mesa(2470)
        self.assertTrue(C.prohibido_por_verbo(g, otro, "ser_desterrado"))
        self.assertFalse(C.prohibido_por_verbo(g, ajeno, "ser_desterrado"))

    def test_c247_la_propia_carta_no_queda_protegida(self):
        g, nef, otro, ajeno = self._mesa(2471)
        self.assertFalse(C.prohibido_por_verbo(g, nef, "ser_desterrado"))

    def test_c247_sin_nefandos_en_juego_no_hay_proteccion(self):
        g, nef, otro, ajeno = self._mesa(2472)
        g.state.mover(nef, Zone.CEMENTERIO, razon="fixture")
        self.assertFalse(C.prohibido_por_verbo(g, otro, "ser_desterrado"))

    def test_c247_los_demas_aliados_hacen_dano_de_combate_al_destierro(self):
        g, nef, otro, ajeno = self._mesa(2473)
        self.assertEqual(g.destino_dano_combate(otro), "destierro")
        self.assertEqual(g.destino_dano_combate(ajeno), "cementerio")

    def test_c247_la_propia_carta_no_manda_su_dano_al_destierro(self):
        g, nef, otro, ajeno = self._mesa(2474)
        self.assertEqual(g.destino_dano_combate(nef), "cementerio")

    def test_c247_el_dano_de_combate_del_aliado_va_al_destierro(self):
        g, nef, otro, ajeno = self._mesa(2475)
        castillo(g, P1, [-1] * 5)
        cantidad = g.dano_de_combate(otro, 2, bloqueado=False)
        destino = g.destino_dano_combate(otro, bloqueado=False)
        self.assertEqual(destino, "destierro")
        g.state.danar_castillo(
            P1, cantidad,
            destino=Zone.DESTIERRO if destino == "destierro" else Zone.CEMENTERIO,
        )
        self.assertEqual(len(g.state.jugadores[P1].cementerio), 0)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 2)


if __name__ == "__main__":
    unittest.main()
