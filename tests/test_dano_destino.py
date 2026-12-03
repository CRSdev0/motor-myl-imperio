"""F4 oleada 3 / D.DANO 1B-2: destino del dano de combate (Cementerio o Destierro).

Contrato (EIM-001 y `05_fases.md:103-110`):

* el destino es una propiedad de la APORTACION de cada atacante (#186 portador,
  #203/#247/#248/#267 continuas, #158/#205/#302 efectos por el turno);
* el dano sigue siendo «un solo dano total»: `dano_recibido` se consulta UNA vez
  con la suma, y solo despues se reparte por destino;
* la derrota corta en el acto (DAR 2.1, D17): si el Castillo se vacia, no se
  aplica la parte restante;
* el destino no cambia la supresion (#077/#149/#297/#218) ni la duplicacion
  (#033/#183): se calcula sobre la aportacion ya modificada;
* `destino_dano_combate` es una consulta PURA.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import PlantillaCartas, Zone, colocar, partida, relleno  # noqa: E402
from test_dano_modificadores import dano_recibido, preparar_combate  # noqa: E402

from myl.engine.cards import (  # noqa: E402
    EFECTO_DANO_COMBATE, EFECTO_DESTINO_DANO, EXP_FIN_TURNO,
    destino_dano_combate,
)
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1


def al_destierro(g, inst):
    g.state.agregar_efecto_temporal(
        inst, EFECTO_DESTINO_DANO, expiracion=EXP_FIN_TURNO, destino="destierro")


class DestinoPorCopia(PlantillaCartas):
    def test_el_efecto_marca_el_destino(self):
        g = partida(101)
        a = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        self.assertEqual(destino_dano_combate(a), "cementerio")
        al_destierro(g, a)
        self.assertEqual(destino_dano_combate(a), "destierro")

    def test_el_dano_va_al_destierro(self):
        g = partida(102)
        a = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        al_destierro(g, a)
        n0 = preparar_combate(g, a)
        g._asignar_dano()
        self.assertEqual(dano_recibido(g, n0), g.fuerza_efectiva(a))
        self.assertEqual(len(g.state.jugadores[P1].destierro), g.fuerza_efectiva(a))
        self.assertEqual(len(g.state.jugadores[P1].cementerio), 0)

    def test_el_destino_no_cambia_la_anulacion(self):
        g = partida(103)
        a = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        al_destierro(g, a)
        g.state.agregar_efecto_temporal(
            a, EFECTO_DANO_COMBATE, expiracion=EXP_FIN_TURNO, modo="anula")
        n0 = preparar_combate(g, a)
        g._asignar_dano()
        self.assertEqual(dano_recibido(g, n0), 0)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 0)

    def test_se_purga_al_salir_del_juego(self):
        g = partida(104)
        a = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        al_destierro(g, a)
        g.state.mover(a, Zone.CEMENTERIO, razon="test_sale")
        g.state.mover(a, Zone.LINEA_DEFENSA, razon="test_reentra")
        self.assertEqual(destino_dano_combate(a), "cementerio")

    def test_la_consulta_es_pura(self):
        g = partida(105)
        a = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        al_destierro(g, a)
        antes = len(g.state.log.events)
        self.assertEqual(destino_dano_combate(a), "destierro")
        self.assertEqual(len(g.state.log.events), antes)


class RepartoPorDestino(PlantillaCartas):
    def _dos_atacantes(self, g):
        a = colocar(g, P0, 33, Zone.LINEA_DEFENSA)   # Fuerza 5
        b = colocar(g, P0, 158, Zone.LINEA_DEFENSA)  # Fuerza 3
        al_destierro(g, a)
        b.turno_entrada_juego = g.state.turno - 1
        a.turno_entrada_juego = g.state.turno - 1
        relleno(g, P1, Zone.CASTILLO, 30, permitir_conectadas=True)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([a.uid, b.uid])
        g.state.tp = TP.DECLARAR_BLOQUEO
        g._declarar_bloqueo([])
        return a, b, len(g.state.jugadores[P1].castillo)

    def test_cada_aporte_va_a_su_zona_y_el_total_se_suma(self):
        g = partida(111)
        a, b, n0 = self._dos_atacantes(g)
        g._asignar_dano()
        fa, fb = g.fuerza_efectiva(a), g.fuerza_efectiva(b)
        self.assertEqual(dano_recibido(g, n0), fa + fb)
        self.assertEqual(len(g.state.jugadores[P1].destierro), fa)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), fb)

    def test_plan_dano_registra_el_total_y_el_reparto(self):
        g = partida(112)
        self._dos_atacantes(g)
        plan = g._plan_dano_combate(registrar=False)
        self.assertEqual(plan["dano_total"], sum(plan["dano_por_destino"].values()))
        self.assertEqual(set(plan["dano_por_destino"]), {"cementerio", "destierro"})
        self.assertGreater(plan["dano_por_destino"]["destierro"], 0)

    def test_la_derrota_corta_la_parte_restante(self):
        g = partida(113)
        a = colocar(g, P0, 33, Zone.LINEA_DEFENSA)   # 5, al Destierro
        al_destierro(g, a)
        b = colocar(g, P0, 158, Zone.LINEA_DEFENSA)  # 3, al Cementerio
        relleno(g, P1, Zone.CASTILLO, 2)
        a.turno_entrada_juego = b.turno_entrada_juego = g.state.turno - 1
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([a.uid, b.uid])
        g.state.tp = TP.DECLARAR_BLOQUEO
        g._declarar_bloqueo([])
        g._asignar_dano()
        self.assertEqual(len(g.state.jugadores[P1].castillo), 0)
        self.assertIsNotNone(g.state.ganador)
        self.assertEqual(len(g.state.jugadores[P1].destierro)
                         + len(g.state.jugadores[P1].cementerio), 2)


class DestinoContinuo(PlantillaCartas):
    def test_arco_del_triunfo_manda_el_dano_al_destierro(self):
        g = partida(121)
        colocar(g, P0, 203, Zone.LINEA_APOYO)
        a = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        self.assertEqual(g.destino_dano_combate(a), "destierro")
        n0 = preparar_combate(g, a)
        g._asignar_dano()
        self.assertEqual(dano_recibido(g, n0), g.fuerza_efectiva(a))
        self.assertEqual(len(g.state.jugadores[P1].cementerio), 0)

    def test_carro_egipcio_solo_al_portador(self):
        g = partida(122)
        carro = colocar(g, P0, 186, Zone.LINEA_APOYO)
        portador = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        otro = colocar(g, P0, 158, Zone.LINEA_DEFENSA)
        portador.armas.append(carro.uid)
        self.assertEqual(g.destino_dano_combate(portador), "destierro")
        self.assertEqual(g.destino_dano_combate(otro), "cementerio")

    def test_jinetes_de_la_guerra_con_cuatro(self):
        g = partida(123)
        for _ in range(4):
            colocar(g, P0, 267, Zone.LINEA_DEFENSA)
        a = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        self.assertEqual(g.destino_dano_combate(a), "cementerio")
        for c in g.state.jugadores[P0].zona(Zone.LINEA_DEFENSA):
            if c.def_id >= 0 and g.state.nombre_de(c) == "Jinete de la Guerra":
                self.assertEqual(g.destino_dano_combate(c), "destierro")


if __name__ == "__main__":
    unittest.main()
