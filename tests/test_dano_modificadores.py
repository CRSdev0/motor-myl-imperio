"""F4 oleada 3 / D.DANO 1B-1: modificadores de la CANTIDAD de dano de combate.

Contrato del punto unico ``Game.dano_de_combate`` (EIM-001, adoptado el
2026-11-02). Cubre:

* el doble por copia (#033 Enoc) y la anulacion por copia (#223 Hem Hem Real);
* la continua global «los Aliados bloqueados no hacen dano» (#077 Moloch), que
  solo alcanza al atacante bloqueado y no impide la destruccion por comparacion;
* ``anula`` prevalece sobre ``doble`` y dos dobles no se apilan (EIM-001,
  contrato 2; Regla del Negativo);
* la purga al salir del juego (copia nueva sin el efecto) y la expiracion en el
  paso c de la Fase Final (DAR 7.5);
* la consulta es pura: no escribe log.

La ventana de evento (CP-079) se aplica DESPUES, en ``_aporte``: un dano
prevenido sigue siendo 0 aunque el Aliado tenga el doble.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    PlantillaCartas, Zone, colocar, partida, relleno,
)

from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import (  # noqa: E402
    EFECTO_DANO_COMBATE, EXP_FIN_TURNO, modificador_dano_combate,
)
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1


def preparar_combate(g, atacante, bloqueador=None):
    """Declara el ataque de ``atacante`` (J0) y, si se da, su bloqueo (J1).

    Deja el Castillo del defensor con cartas suficientes para contar el dano.
    """
    atacante.turno_entrada_juego = g.state.turno - 1
    relleno(g, P1, Zone.CASTILLO, 30, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.DECLARAR_ATAQUE
    g._declarar_ataque([atacante.uid])
    g.state.tp = TP.DECLARAR_BLOQUEO
    if bloqueador is not None:
        bloqueador.turno_entrada_juego = g.state.turno - 1
        g._declarar_bloqueo([(bloqueador.uid, atacante.uid)])
    else:
        g._declarar_bloqueo([])
    return len(g.state.jugadores[P1].castillo)


def dano_recibido(g, castillo_antes):
    return castillo_antes - len(g.state.jugadores[P1].castillo)


def doble(g, inst):
    g.state.agregar_efecto_temporal(
        inst, EFECTO_DANO_COMBATE, expiracion=EXP_FIN_TURNO, modo="doble")


def anula(g, inst):
    g.state.agregar_efecto_temporal(
        inst, EFECTO_DANO_COMBATE, expiracion=EXP_FIN_TURNO, modo="anula")


class DoblePorCopia(PlantillaCartas):
    def test_doble_duplica_el_dano_sin_bloqueador(self):
        g = partida(11)
        a = colocar(g, P0, 33, Zone.LINEA_DEFENSA)   # Enoc, Fuerza 5
        doble(g, a)
        n0 = preparar_combate(g, a)
        g._asignar_dano()
        self.assertEqual(dano_recibido(g, n0), 2 * g.fuerza_efectiva(a))

    def test_doble_duplica_solo_el_exceso_sobre_el_bloqueador(self):
        g = partida(12)
        a = colocar(g, P0, 33, Zone.LINEA_DEFENSA)   # Fuerza 5
        b = colocar(g, P1, 158, Zone.LINEA_DEFENSA)  # Cush, Fuerza 3
        doble(g, a)
        n0 = preparar_combate(g, a, b)
        exceso = g.fuerza_efectiva(a) - g.fuerza_efectiva(b)
        g._asignar_dano()
        self.assertEqual(dano_recibido(g, n0), 2 * exceso)
        self.assertIs(b.zona, Zone.CEMENTERIO, "la comparacion destruye igual")

    def test_doble_no_se_apila(self):
        g = partida(13)
        a = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        doble(g, a)
        doble(g, a)
        n0 = preparar_combate(g, a)
        g._asignar_dano()
        self.assertEqual(dano_recibido(g, n0), 2 * g.fuerza_efectiva(a))

    def test_dos_no_resucita_un_dano_anulado(self):
        g = partida(14)
        a = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        doble(g, a)
        anula(g, a)
        self.assertEqual(modificador_dano_combate(a), "anula")
        n0 = preparar_combate(g, a)
        g._asignar_dano()
        self.assertEqual(dano_recibido(g, n0), 0)


class AnulacionPorCopia(PlantillaCartas):
    def test_anula_deja_el_dano_en_cero(self):
        g = partida(21)
        a = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        anula(g, a)
        n0 = preparar_combate(g, a)
        g._asignar_dano()
        self.assertEqual(dano_recibido(g, n0), 0)

    def test_anula_no_impide_la_destruccion_por_comparacion(self):
        g = partida(22)
        a = colocar(g, P0, 33, Zone.LINEA_DEFENSA)   # 5
        b = colocar(g, P1, 158, Zone.LINEA_DEFENSA)  # Cush, Fuerza 3
        anula(g, a)
        n0 = preparar_combate(g, a, b)
        g._asignar_dano()
        self.assertEqual(dano_recibido(g, n0), 0)
        self.assertIs(b.zona, Zone.CEMENTERIO)


class ContinuaBloqueados(PlantillaCartas):
    def _moloch(self, g):
        # En la Linea de Apoyo: aporta la continua sin ser el bloqueador.
        m = colocar(g, P1, 77, Zone.LINEA_APOYO)
        m.turno_entrada_juego = g.state.turno - 1
        return m

    def test_el_atacante_bloqueado_no_hace_dano(self):
        g = partida(31)
        a = colocar(g, P0, 33, Zone.LINEA_DEFENSA)   # 5
        self._moloch(g)
        b = colocar(g, P1, 158, Zone.LINEA_DEFENSA)  # Cush bloquea, 3
        n0 = preparar_combate(g, a, b)
        self.assertIn("anula", C.modos_dano_combate(g, a, bloqueado=True))
        self.assertEqual(C.modos_dano_combate(g, a, bloqueado=False), set())
        g._asignar_dano()
        self.assertEqual(dano_recibido(g, n0), 0)
        self.assertIs(b.zona, Zone.CEMENTERIO, "el bloqueador se destruye igual")

    def test_el_atacante_no_bloqueado_sigue_haciendo_dano(self):
        g = partida(32)
        self._moloch(g)
        a = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        n0 = preparar_combate(g, a)
        g._asignar_dano()
        self.assertEqual(dano_recibido(g, n0), g.fuerza_efectiva(a))

    def test_el_bloqueador_que_salio_antes_no_activa_la_continua(self):
        g = partida(33)
        a = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        self._moloch(g)
        b = colocar(g, P1, 158, Zone.LINEA_DEFENSA)
        n0 = preparar_combate(g, a, b)
        g.state.mover(b, Zone.CEMENTERIO, razon="test_bloqueador_sale")
        g._asignar_dano()
        self.assertEqual(dano_recibido(g, n0), g.fuerza_efectiva(a))

    def test_la_continua_alcanza_a_los_dos_jugadores(self):
        g = partida(34)
        self._moloch(g)
        a = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        b = colocar(g, P1, 149, Zone.LINEA_DEFENSA)
        self.assertEqual(
            C.modos_dano_combate(g, a, bloqueado=True), {"anula"})
        self.assertEqual(
            C.modos_dano_combate(g, b, bloqueado=True), {"anula"})


class DuracionYPurga(PlantillaCartas):
    def test_expira_al_final_del_turno(self):
        g = partida(41)
        a = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        doble(g, a)
        self.assertEqual(modificador_dano_combate(a), "doble")
        g.state.expirar_efectos_fin_turno()
        self.assertIsNone(modificador_dano_combate(a))

    def test_se_purga_al_salir_y_una_reentrada_es_copia_nueva(self):
        g = partida(42)
        a = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        doble(g, a)
        g.state.mover(a, Zone.CEMENTERIO, razon="test_sale")
        self.assertEqual(a.efectos_temporales, [])
        self.assertIsNone(modificador_dano_combate(a))
        g.state.mover(a, Zone.LINEA_DEFENSA, razon="test_reentra")
        self.assertIsNone(modificador_dano_combate(a))

    def test_la_consulta_es_pura(self):
        g = partida(43)
        a = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        doble(g, a)
        antes = len(g.state.log.events)
        self.assertEqual(g.dano_de_combate(a, 4, bloqueado=False), 8)
        self.assertEqual(len(g.state.log.events), antes)
        self.assertEqual(modificador_dano_combate(a), "doble")


if __name__ == "__main__":
    unittest.main()
