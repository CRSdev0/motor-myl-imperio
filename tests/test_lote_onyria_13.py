"""Lote 13 de Onyria (F1): 3156/3255 Gran Maelström, 3160/3259 El Último
Hombre, 3348 Atenea en Wonderland, 3357 León Indiferente y 3385 Red de Plata.

Criterio del lote:

* 3156/3255: completa. En la Fase Final propia, si no controlas Aliados,
  puedes poner una carta de un Cementerio o del tope de un Castillo en tu
  Línea de Defensa como Aliado de Fuerza 3 sin habilidad; puedes Desterrar el
  Tótem para suprimir todo el daño que recibirías hasta el inicio de tu
  próximo turno. «Desterrarlo» se interpreta sobre la propia carta (la fuente
  de la habilidad), no sobre la carta puesta en juego.
* 3160/3259: pendiente. No hay primitiva que muestre públicamente las N
  primeras cartas del Castillo y las devuelva al tope en el orden elegido sin
  barajar, ni forma de contar los Aliados del conjunto mostrado para el
  incremento de Fuerza.
* 3348: completa (Indestructible impresa; ETB y salida que muestran hasta un
  Arma o Tótem y un Aliado; activada de una vez por turno que da doble daño de
  combate al Destierro).
* 3357: completa. Coste adicional si controlas Aliados, robo de dos si pagaste
  al menos un Oro, conversión de dos cartas del tope en Aliados de Fuerza 2 sin
  habilidad bajo tu control y protección temporal conjunta `no_sale` +
  `no_cambia_control` hasta tu próximo turno.
* 3385: completa. Conectados el modo Anular una jugada de Aliado (con el
  destierro condicionado por coste), el modo Cancelar su habilidad con
  destierro condicionado «si tenía coste 2 o menos», el destino final al
  Destierro y la activada desde el Cementerio.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, CardType, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import estado_temporal  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activaciones_onyria, activar_onyria, colocar_onyria, def_de_onyria,
    entrada_de_onyria, jugar_onyria, neutralizar_onyria, partida_onyria,
    responder_onyria,
)

P0, P1 = 0, 1
TOTEM_MAELSTROM = 3156
TOTEM_MAELSTROM_FOIL = 3255
ATENEA = 3348
LEON = 3357
RED_PLATA = 3385

ALIADO = 3001          # El Monstruo, Aliado de coste 3
ALIADO_BARATO = 3005   # Peter Pan, Aliado de coste 2
ARMA = 3012            # Estaca


def _activo(g, jugador: int = P0) -> None:
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False


def _oro(g, jugador: int, n: int) -> None:
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def _jugar_accion(g, jugador: int, uid: int):
    return next(a for a in g.acciones_legales(jugador)
                if a.tipo.name == "JUGAR_CARTA" and a.uid == uid)


class LoteOnyria13(unittest.TestCase):
    # ------------------------------------------------------- 3156 / 3255
    def _gm_fase_final_desde_cementerio(self, numero):
        g = partida_onyria(1)
        colocar_onyria(g, P0, numero, Zone.LINEA_APOYO)
        en_cem = colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
        _activo(g)
        g.state.tp = TP.FASE_FINAL_LIBRE
        g._disparar_ventana("fase_final")
        responder_onyria(g, opcion="cem_propio_1")
        self.assertIs(en_cem.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(en_cem.controller, P0)
        self.assertIs(g.state.tipo_efectivo(en_cem), CardType.ALIADO)
        self.assertEqual(g.fuerza_efectiva(en_cem), 3)
        self.assertTrue(C.silenciada(g, en_cem))

    def _gm_fase_final_desde_tope(self, numero):
        g = partida_onyria(1)
        colocar_onyria(g, P0, numero, Zone.LINEA_APOYO)
        en_tope = colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _activo(g)
        g.state.tp = TP.FASE_FINAL_LIBRE
        g._disparar_ventana("fase_final")
        responder_onyria(g, opcion="tope_propio_1")
        self.assertIs(en_tope.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(en_tope), 3)
        self.assertTrue(C.silenciada(g, en_tope))

    def _gm_exige_no_controlar_aliados(self, numero):
        g = partida_onyria(1)
        colocar_onyria(g, P0, numero, Zone.LINEA_APOYO)
        colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        en_cem = colocar_onyria(g, P0, ALIADO_BARATO, Zone.CEMENTERIO)
        _activo(g)
        g.state.tp = TP.FASE_FINAL_LIBRE
        g._disparar_ventana("fase_final")
        self.assertFalse(g.elecciones)
        self.assertIs(en_cem.zona, Zone.CEMENTERIO)

    def _gm_desterrarlo_suprime_dano(self, numero):
        g = partida_onyria(1)
        totem = colocar_onyria(g, P0, numero, Zone.LINEA_APOYO)
        _activo(g)
        self.assertTrue(activaciones_onyria(g, totem, P0))
        activar_onyria(g, totem, 0)
        self.assertIs(totem.zona, Zone.DESTIERRO)
        self.assertEqual(g.dano_recibido(P0, 5, via="combate"), 0)
        self.assertEqual(g.dano_recibido(P0, 5, via="directo"), 0)
        g.state.expirar_efectos_comienzo_turno(P0)
        self.assertEqual(g.dano_recibido(P0, 5, via="todo"), 5)

    def test_c3156_fase_final_pone_aliado_f3_desde_cementerio(self):
        self._gm_fase_final_desde_cementerio(TOTEM_MAELSTROM)

    def test_c3156_fase_final_pone_aliado_f3_desde_tope(self):
        self._gm_fase_final_desde_tope(TOTEM_MAELSTROM)

    def test_c3156_exige_no_controlar_aliados(self):
        self._gm_exige_no_controlar_aliados(TOTEM_MAELSTROM)

    def test_c3156_desterrarlo_suprime_todo_el_dano(self):
        self._gm_desterrarlo_suprime_dano(TOTEM_MAELSTROM)

    def test_c3156_fase_final_oponente(self):
        g = partida_onyria(1)
        colocar_onyria(g, P0, TOTEM_MAELSTROM, Zone.LINEA_APOYO)
        en_cem = colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
        _activo(g, P1)
        g.state.tp = TP.FASE_FINAL_LIBRE
        g._disparar_ventana("fase_final")
        responder_onyria(g, opcion="cem_propio_1")
        self.assertIs(en_cem.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(en_cem.controller, P0)
        self.assertEqual(g.fuerza_efectiva(en_cem), 3)

    def test_c3255_fase_final_pone_aliado_f3_desde_cementerio(self):
        self._gm_fase_final_desde_cementerio(TOTEM_MAELSTROM_FOIL)

    def test_c3255_fase_final_pone_aliado_f3_desde_tope(self):
        self._gm_fase_final_desde_tope(TOTEM_MAELSTROM_FOIL)

    def test_c3255_exige_no_controlar_aliados(self):
        self._gm_exige_no_controlar_aliados(TOTEM_MAELSTROM_FOIL)

    def test_c3255_desterrarlo_suprime_todo_el_dano(self):
        self._gm_desterrarlo_suprime_dano(TOTEM_MAELSTROM_FOIL)

    # ------------------------------------------------------- 3160 / 3259
    def _ultimo_hombre_muestra_tres(self, numero):
        e = entrada_de_onyria(numero)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        ultimo = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        objetivo = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        p = g.state.jugadores[P0]
        p.castillo.clear()
        a1 = colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        a2 = colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        arma = colocar_onyria(g, P0, ARMA, Zone.CASTILLO)
        _activo(g)
        activar_onyria(g, ultimo, 0, objetivo.uid)
        self.assertEqual(g.fuerza_efectiva(objetivo), 6)
        self.assertEqual({c.uid for c in p.castillo},
                         {a1.uid, a2.uid, arma.uid})

    def test_c3160_muestra_tres_y_gana_por_aliado(self):
        self._ultimo_hombre_muestra_tres(3160)

    def test_c3259_muestra_tres_y_gana_por_aliado(self):
        self._ultimo_hombre_muestra_tres(3259)

    # ------------------------------------------------------------ 3348
    def test_c3348_etb_muestra_arma_o_totem_y_aliado(self):
        g = partida_onyria(1)
        atenea = colocar_onyria(g, P0, ATENEA, Zone.MANO)
        arma = colocar_onyria(g, P0, ARMA, Zone.CASTILLO)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        jugar_onyria(g, atenea)
        self.assertIs(arma.zona, Zone.MANO)
        self.assertIs(aliado.zona, Zone.MANO)

    def test_c3348_salida_repite_la_muestra(self):
        g = partida_onyria(1)
        atenea = colocar_onyria(g, P0, ATENEA, Zone.LINEA_DEFENSA)
        arma = colocar_onyria(g, P0, ARMA, Zone.CASTILLO)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _activo(g)
        g.desterrar_varias([atenea])
        responder_onyria(g)
        self.assertIs(atenea.zona, Zone.DESTIERRO)
        self.assertIs(arma.zona, Zone.MANO)
        self.assertIs(aliado.zona, Zone.MANO)

    def test_c3348_activada_doble_dano_de_combate_al_destierro(self):
        g = partida_onyria(1)
        atenea = colocar_onyria(g, P0, ATENEA, Zone.LINEA_DEFENSA)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        base = g.fuerza_efectiva(aliado)
        _activo(g)
        activar_onyria(g, atenea, 0, aliado.uid)
        self.assertEqual(g.dano_de_combate(aliado, base, bloqueado=False),
                         2 * base)
        self.assertEqual(g.destino_dano_combate(aliado), "destierro")
        # Una vez por turno.
        self.assertFalse(activaciones_onyria(g, atenea, P0))
        # Indestructible impresa.
        self.assertTrue(g.es_indestructible(atenea))

    # ------------------------------------------------------------ 3357
    def test_c3357_si_controlas_aliados_cuesta_un_oro_adicional(self):
        g = partida_onyria(1)
        leon = colocar_onyria(g, P0, LEON, Zone.MANO)
        self.assertEqual(g.coste_efectivo(leon, jugador=P0), 0)
        colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(leon, jugador=P0), 1)

    def test_c3357_convierte_dos_cartas_del_tope_en_aliados_f2(self):
        g = partida_onyria(1)
        leon = colocar_onyria(g, P0, LEON, Zone.MANO)
        a = colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        b = colocar_onyria(g, P0, ARMA, Zone.CASTILLO)
        jugar_onyria(g, leon)
        responder_onyria(g, opcion="propio")
        for inst in (a, b):
            self.assertIs(inst.zona, Zone.LINEA_DEFENSA)
            self.assertEqual(inst.controller, P0)
            self.assertIs(g.state.tipo_efectivo(inst), CardType.ALIADO)
            self.assertEqual(g.fuerza_efectiva(inst), 2)

    def test_c3357_si_paga_oro_roba_dos(self):
        g = partida_onyria(1)
        leon = colocar_onyria(g, P0, LEON, Zone.MANO)
        colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        a = colocar_onyria(g, P0, ALIADO_BARATO, Zone.CASTILLO)
        b = colocar_onyria(g, P0, ALIADO_BARATO, Zone.CASTILLO)
        for _ in range(4):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        mano = len(g.state.jugadores[P0].mano) - 1  # Leon sale
        jugar_onyria(g, leon)
        responder_onyria(g, opcion="propio")
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 2)

    def test_c3357_protege_las_cartas_convertidas(self):
        g = partida_onyria(1)
        leon = colocar_onyria(g, P0, LEON, Zone.MANO)
        a = colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        b = colocar_onyria(g, P0, ARMA, Zone.CASTILLO)
        for _ in range(2):
            colocar_onyria(g, P0, ALIADO_BARATO, Zone.CASTILLO)
        jugar_onyria(g, leon)
        responder_onyria(g, opcion="propio")
        for inst in (a, b):
            self.assertTrue(estado_temporal(inst, "no_sale"))
            self.assertTrue(estado_temporal(inst, "no_cambia_control"))
            self.assertFalse(g._ganar_control(inst, P1))
            self.assertEqual(inst.controller, P0)
            self.assertEqual(g.fuerza_efectiva(inst), 2)
            self.assertTrue(C.silenciada(g, inst))

    # ------------------------------------------------------------ 3385
    def _preparar_anular(self, coste_aliado):
        g = partida_onyria(1)
        red = colocar_onyria(g, P0, RED_PLATA, Zone.MANO)
        _oro(g, P0, 1)
        aliado = colocar_onyria(g, P1, coste_aliado, Zone.MANO)
        from plantilla_onyria import neutralizar_onyria
        neutralizar_onyria(g, g.db.get(aliado.def_id))
        _activo(g, P1)
        _oro(g, P1, def_de_onyria(coste_aliado).coste_oro)
        g.aplicar(_jugar_accion(g, P1, aliado.uid))
        return g, red, aliado

    def test_c3385_anula_aliado_barato_y_lo_destierra(self):
        g, red, aliado = self._preparar_anular(ALIADO_BARATO)
        g.aplicar(_jugar_accion(g, P0, red.uid))
        responder_onyria(g)
        self.assertIs(aliado.zona, Zone.DESTIERRO)
        self.assertIs(red.zona, Zone.DESTIERRO)

    def test_c3385_anula_aliado_caro_al_cementerio(self):
        g, red, aliado = self._preparar_anular(ALIADO)
        g.aplicar(_jugar_accion(g, P0, red.uid))
        responder_onyria(g)
        self.assertIs(aliado.zona, Zone.CEMENTERIO)
        self.assertIs(red.zona, Zone.DESTIERRO)

    def _preparar_cancelar(self, coste_fuente, inyectar=False):
        g = partida_onyria(1)
        red = colocar_onyria(g, P0, RED_PLATA, Zone.MANO)
        _oro(g, P0, 1)
        fuente = def_de_onyria(coste_fuente)
        if inyectar:
            g.habilidades[fuente.id] = {
                "nombre": fuente.nombre,
                "activadas": [{
                    "clave": "activada:fixture_lote13",
                    "programa": [{"v": "robar", "params": {"n": 1}}],
                }],
            }
        aliado = colocar_onyria(g, P1, coste_fuente, Zone.LINEA_DEFENSA)
        objetivo = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(aliado)
        _activo(g, P1)
        acc = next(a for a in g.acciones_legales(P1)
                   if a.tipo.name == "ACTIVAR_HABILIDAD"
                   and a.uid == aliado.uid)
        g.aplicar(acc)
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        return g, red, aliado, objetivo

    def test_c3385_cancela_habilidad_de_aliado_barato(self):
        g, red, fuente, objetivo = self._preparar_cancelar(ATENEA)
        g.aplicar(_jugar_accion(g, P0, red.uid))
        responder_onyria(g)
        self.assertIs(red.zona, Zone.DESTIERRO)
        self.assertIs(fuente.zona, Zone.DESTIERRO)

    def test_c3385_cancela_habilidad_de_aliado_caro(self):
        g, red, fuente, objetivo = self._preparar_cancelar(ALIADO, inyectar=True)
        g.aplicar(_jugar_accion(g, P0, red.uid))
        responder_onyria(g)
        self.assertIs(fuente.zona, Zone.LINEA_DEFENSA)
        self.assertIs(red.zona, Zone.DESTIERRO)

    def test_c3385_desterrarlo_de_cementerio_silencia_por_el_turno(self):
        g = partida_onyria(1)
        aliado = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        red = colocar_onyria(g, P0, RED_PLATA, Zone.CEMENTERIO)
        g.registrar_habilidades_de(red)
        _activo(g)
        activar_onyria(g, red, 0, aliado.uid)
        self.assertIs(red.zona, Zone.DESTIERRO)
        self.assertTrue(C.silenciada(g, aliado))
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(C.silenciada(g, aliado))


if __name__ == "__main__":
    unittest.main()
