"""Regresiones de ofertas observadas en Dragón vs Sacerdote."""
from __future__ import annotations
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plantilla_cartas import Action, TP, Zone, colocar, partida, relleno
from myl.bot.politica_piloto import autocancelacion_dominada, elegir_accion_piloto
from myl.engine import efectos as E
from myl.engine.elecciones import EleccionPendiente, TipoEleccion
from myl.engine.marcos import MarcoHabilidad


def mesa(n=2, m=2, *, elias=False):
    g = partida(7314)
    g.primer_turno = False
    g.state.turno = 2
    for j in (0, 1):
        relleno(g, j, Zone.CASTILLO, 12)
    atacantes = [colocar(g, 0, 0, Zone.LINEA_DEFENSA) for _ in range(n)]
    defensores = [
        colocar(g, 1, 86 if elias and i == 0 else 0, Zone.LINEA_DEFENSA)
        for i in range(m)
    ]
    for c in atacantes:
        c.turno_entrada_juego = 1
    g.state.tp = TP.DECLARAR_ATAQUE
    a = Action.atacar([c.uid for c in atacantes])
    # Si hay 14 atacantes, el completo sí se ofrece aun con la poda habitual.
    assert a in g.acciones_legales()
    g.aplicar(a)
    g.auto_avanzar()
    assert g.state.tp is TP.DECLARAR_BLOQUEO
    return g, [c.uid for c in atacantes], [c.uid for c in defensores]


class OpcionesBloqueo(unittest.TestCase):
    def test_dos_contra_dos_ofrece_cada_emparejamiento(self):
        g, (a, b), (x, y) = mesa()
        esperados = {(), ((x, a),), ((x, b),), ((y, a),), ((y, b),),
                     ((x, a), (y, b)), ((x, b), (y, a))}
        ofertas = {p.pares for p in g.acciones_legales(1)}
        self.assertEqual(ofertas, esperados)
        self.assertEqual({p.pares for p in g.iterar_bloqueos_legales(1)}, esperados)
        self.assertEqual(list(g.iterar_bloqueos_legales(0)), [])
        g.aplicar(Action.bloquear(((x, a), (y, b))))
        self.assertCountEqual(g.pares_de_bloqueo(), [(x, a), (y, b)])

    def test_limites_con_elias_e_imbloqueable(self):
        g, (a, b, c), (x, y) = mesa(3, 2, elias=True)
        act = Action.bloquear(((x, a), (x, b), (y, c)),
                              max_por_bloqueador={x: 2})
        self.assertIn(act, g.acciones_legales(1))
        self.assertTrue(all(len({u for _, u in a0.pares}) == len(a0.pares)
                            for a0 in g.acciones_legales(1)))
        # Imbloqueable descarta las aristas cuando no existe la excepción.
        E.conceder_keyword(g, 0, carta=a, keyword="imbloqueable", duracion="turno")
        self.assertTrue(all(a not in {u for _, u in a0.pares}
                            for a0 in g.acciones_legales(1)))
        with self.assertRaises(ValueError):
            Action.bloquear(((x, b), (y, b)))

    def test_forzado_existente_y_obligaciones_no_sobrescriben_atacante(self):
        g, (a, b, c), (x, y, z) = mesa(3, 3)
        g.bloqueos[x] = a  # Simula una pareja fijada antes de declarar C2.
        for u in (y, z):
            E.conceder_estado(g, 1, carta=u, estado="debe_bloquear", duracion="turno")
        esperada = Action.bloquear(((y, b), (z, c)))
        self.assertIn(esperada, g.acciones_legales(1))
        self.assertNotIn(Action.bloquear([]), g.acciones_legales(1))
        g.aplicar(esperada)
        self.assertCountEqual(g.pares_de_bloqueo(), [(x, a), (y, b), (z, c)])

    def test_api_exacta_no_depende_del_presupuesto_de_politica(self):
        g, _, _ = mesa()
        g.LIMITE_OFERTAS_BLOQUEO = 5
        self.assertEqual(len(g.acciones_legales(1)), 5)
        self.assertEqual(len(list(g.iterar_bloqueos_legales(1))), 7)


class RafaelPolitica(unittest.TestCase):
    def escena(self, *, controlador=0, cantidad=2, cartas=8, rama="robar"):
        g = partida(141)
        for j in (0, 1):
            relleno(g, j, Zone.CASTILLO, cartas)
        r = colocar(g, 0, 3, Zone.LINEA_DEFENSA)
        marco = MarcoHabilidad(701, controlador, fuente=r.uid,
                               clave="etb:rafael_baraja_o_roba")
        g.en_curso.append(marco)
        g.elecciones.append(EleccionPendiente(
            clave="respuesta", jugador=0, tipo=TipoEleccion.RESPUESTA,
            prompt="responde", marco=marco.id,
            programa_restante=[
                {"op": "disparada_paso_e", "_inyectado_paso_d": True},
                {"v": rama, "params": {"n": cantidad}},
            ]))
        return g, Action.habilidad(r.uid, objetivo=0)

    def test_prefiere_pasar_ante_el_propio_robo_con_castillo_suficiente(self):
        g, a = self.escena()
        ofertas = [Action.no_responder(), a]
        self.assertTrue(autocancelacion_dominada(g, a))
        self.assertEqual(elegir_accion_piloto(g, ofertas, random.Random(0)),
                         Action.no_responder())

    def test_no_elimina_cancelar_rival_bloquear_derrota_o_rama_distinta(self):
        for params in ({"controlador": 1}, {"cartas": 2}, {"rama": "barajar"}):
            with self.subTest(params=params):
                g, a = self.escena(**params)
                self.assertFalse(autocancelacion_dominada(g, a))
                self.assertEqual(elegir_accion_piloto(
                    g, [Action.no_responder(), a], random.Random(0)), a)


if __name__ == "__main__":
    unittest.main()
