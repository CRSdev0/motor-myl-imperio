"""FAQ Imperio: protección temporal de Fisión y recargo latente de Manuel.

Se usan tres impresiones de Fisión y cartas reales de otras dos ediciones.
El montaje solo fija la mesa; el ataque, la declaración, el pago y el
cambio de turno pasan por Game.acciones_legales / Game.aplicar.
"""
from __future__ import annotations

import unittest
from myl.engine import Action, ActionType as A, Zone as Z, TP
from plantilla_cartas import colocar as V
from plantilla_libertadores import colocar_libertadores as L
from plantilla_onyria import colocar_onyria as N
from tests.plantilla_titanes import colocar_titanes as T
import test_meta_siete_reparaciones as U


class FisionRecargoManuel(unittest.TestCase):
    def preparar(self, lado, numero, oros_libres):
        g = U.setup(lado)
        pago, autor = lado, 1-lado
        inicio = g.state.turno
        U.oro(pago, oros_libres + int(numero is not None))
        # La fuente del recargo es Manuel mismo, sin usar el bug colateral
        # previo de disparar cuando ataca solo otro Aliado.
        if numero is not None:
            fision = U.carta(T if numero == 4269 else V, pago, numero, Z.MANO)
            U.abrir(fision)
            U.sim(aceptar=False)
            self.assertIs(fision.zona, Z.DESTIERRO)
            self.assertTrue(g.jugador_protegido(pago))
        U.roll_until(lambda: g.state.turno_de == autor and
                                  g.state.tp is TP.VIGILIA_LIBRE and not g.elecciones)
        self.assertEqual(g.state.turno, inicio + 1)
        manuel = U.carta(L, autor, 2007, Z.LINEA_DEFENSA)
        objetivo = U.carta(L, autor, 2018, Z.LINEA_DEFENSA)
        # Danza tiene una búsqueda real además de destruir al aliado que elijamos.
        U.carta(V, pago, 25, Z.CASTILLO)
        danza = U.carta(N, pago, 3111, Z.MANO)
        U.roll_until(lambda: g.state.tp is TP.DECLARAR_ATAQUE)
        t0 = len(g.state.log.events)
        U.aplicar(Action.atacar((manuel.uid,)))
        U.sim(aceptar=False)
        self.assertEqual([1], [e.datos["n"] for e in g.state.log.events[t0:]
                                if e.tipo == "robar" and e.jugador == autor])
        self.assertTrue(any(r.get("jugador") == autor and r.get("hasta_turno") == inicio + 3
                            for r in g.state.recargos_afectar))
        U.roll_until(lambda: g.state.tp is TP.GUERRA_TALISMANES and
                                  g.quien_decide() == pago and not g.elecciones)
        return g, pago, autor, inicio, objetivo, danza

    def compra(self, g, carta, objetivo, importe):
        inicio = len(g.state.log.events)
        acciones = U.por(carta.uid, A.JUGAR_CARTA)
        self.assertTrue(acciones, "La Danza pagable no aparece en el menú")
        elegida = next((a for a in acciones if a.objetivo == objetivo.uid), acciones[0])
        U.aplicar(elegida)
        U.sim((objetivo.uid,), aceptar=True)
        pagos = [e.datos["coste"] for e in g.state.log.events[inicio:]
                 if e.tipo == "coste_pagado" and e.datos.get("carta") == carta.uid]
        self.assertEqual(pagos, [importe])
        self.assertIs(objetivo.zona, Z.CEMENTERIO)

    def test_tres_impresiones_danza_cobra_dos_y_manuel_sigue_robando(self):
        for numero in (254, 292, 4269):
            for lado in (0, 1):
                with self.subTest(numero=numero, lado=lado):
                    g, pago, _autor, _inicio, objetivo, danza = self.preparar(lado, numero, 2)
                    self.assertTrue(g.jugador_protegido(pago))
                    self.assertEqual(g.state.jugadores[pago].n_oro_disponible, 2)
                    self.assertEqual(g.recargo_afectar_max(pago), 0)
                    self.assertEqual(g.recargo_por_afectar(pago, (objetivo.uid,)), 0)
                    self.compra(g, danza, objetivo, 2)

    def test_sin_fision_el_recargo_sigue_cobrando_tres(self):
        for lado in (0, 1):
            with self.subTest(lado=lado):
                g, pago, _autor, _inicio, objetivo, danza = self.preparar(lado, None, 3)
                self.assertFalse(g.jugador_protegido(pago))
                self.assertEqual(g.recargo_por_afectar(pago, (objetivo.uid,)), 1)
                self.compra(g, danza, objetivo, 3)

    def test_sin_fision_dos_oros_no_ofrecen_ni_cobran_la_danza(self):
        g, pago, _autor, _inicio, objetivo, danza = self.preparar(0, None, 2)
        self.assertEqual(g.recargo_afectar_max(pago), 1)
        self.assertFalse(U.por(danza.uid, A.JUGAR_CARTA))
        self.assertIs(danza.zona, Z.MANO)
        self.assertIs(objetivo.zona, Z.LINEA_DEFENSA)

    def test_recargo_latente_reaparece_al_acabar_fision_sin_nuevo_disparo(self):
        for numero in (254, 292, 4269):
            with self.subTest(numero=numero):
                g, pago, autor, inicio, objetivo, danza = self.preparar(0, numero, 4)
                self.assertEqual(g.recargo_por_afectar(pago, (objetivo.uid,)), 0)
                previo = sum(e.tipo == "recargo_afectar" and e.jugador == autor
                             for e in g.state.log.events)
                # En fase final rival elegimos Robar expresamente. En el cambio
                # natural de turno (no alteramos state.turno) el otro efecto sigue.
                def diferida():
                    return bool(g.elecciones and
                        "fision_nuclear_barajar_o_robar" in g.elecciones[0].clave)
                U.roll_until(diferida)
                U.aplicar(Action.elegir_opcion("robar"))
                U.sim(aceptar=False)
                U.roll_until(lambda: g.state.turno_de == pago and
                                          g.state.tp is TP.VIGILIA_LIBRE and not g.elecciones)
                self.assertEqual(g.state.turno, inicio + 2)
                self.assertFalse(g.jugador_protegido(pago))
                self.assertEqual(g.recargo_por_afectar(pago, (objetivo.uid,)), 1)
                self.assertEqual(previo, sum(e.tipo == "recargo_afectar" and e.jugador == autor
                                             for e in g.state.log.events))
                self.compra(g, danza, objetivo, 3)
                # El recargo original termina en el próximo turno propio de Manuel.
                U.roll_until(lambda:g.state.turno == inicio + 3 and g.state.turno_de == autor)
                self.assertEqual(g.recargo_afectar_max(pago), 0)


if __name__ == "__main__":
    unittest.main()