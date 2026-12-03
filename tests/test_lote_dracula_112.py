"""Lote 112 de la edicion Dracula: #1031 VINCULO DE SANGRE.

Clausulas (texto impreso):
1. Al jugarlo se destierra.
2. Elige dos cartas que controles que no sean Oro.
3. Para afectarlas, el oponente paga un Oro adicional mientras la otra siga
   en juego (una vez por jugada/activacion, modelo AMB-078).
4. Baraja hasta tres cartas de los Cementerios.
5. Roba hasta dos cartas.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, CardType, PlantillaDracula, TP, Zone, colocar_dracula,
    jugar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine.game import GameError  # noqa: E402

P0, P1 = 0, 1
VINCULO = 1031


def montar(seed=112001, *, no_oro=2):
    """Partida con VINCULO en la Mano de P0 y ``no_oro`` cartas propias."""
    g = partida_dracula(seed)
    g.state.turno = 5
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    relleno_dracula(g, P1, Zone.CASTILLO, 10)
    relleno_dracula(g, P0, Zone.CASTILLO, 10)
    cartas = relleno_dracula(g, P0, Zone.LINEA_DEFENSA, max(0, no_oro - 1))
    if no_oro >= 1:
        cartas.append(relleno_dracula(
            g, P0, Zone.LINEA_APOYO, 1, tipo=CardType.TOTEM)[0])
    v = colocar_dracula(g, P0, VINCULO, Zone.MANO)
    return g, v, cartas


class VinculoDeSangre1031(PlantillaDracula):
    def test_c1031_entrada_del_catalogo(self):
        e = self.assert_entrada(1031, completo_carta=True)
        self.assertEqual(e["destino_final"], "destierro")
        (ranura,) = e["resolucion_talisman"]["objetivos_declaracion"]
        self.assertEqual((ranura["clave"], ranura["n"], ranura["minimo"]),
                         ("elegidas", 2, 2))
        self.assertEqual(ranura["filtro"], "no_oro")
        self.assertEqual(ranura["de"], "propio")
        verbos = [p["v"] for p in e["resolucion_talisman"]["programa"]]
        self.assertEqual(verbos,
                         ["recargo_afectar_pareja", "barajar", "robar"])

    def test_c1031_se_destierra_al_jugarse(self):
        g, v, cartas = montar()
        jugar_dracula(g, v)
        responder_dracula(g, elegir=[c.uid for c in cartas])
        self.assertIs(v.zona, Zone.DESTIERRO)

    def test_c1031_elige_dos_de_tres_y_encarece_solo_esas(self):
        g, v, cartas = montar(no_oro=3)
        jugar_dracula(g, v)
        elecciones = [e for e in g.elecciones
                      if e.clave.startswith("talisman_objetivo")]
        self.assertEqual(len(elecciones), 1)
        self.assertEqual((elecciones[0].minimo, elecciones[0].maximo),
                         (2, 2))
        elegidas = [cartas[0], cartas[2]]
        responder_dracula(g, elegir=[c.uid for c in elegidas])
        (entrada,) = [r for r in g.state.recargos_afectar
                      if r.get("objetivo_uids")]
        self.assertEqual(set(entrada["objetivo_uids"]),
                         {c.uid for c in elegidas})
        self.assertEqual(g.recargo_afectar_max(P1), 1)
        for c in elegidas:
            self.assertEqual(g.recargo_por_afectar(P1, (c.uid,)), 1)
        self.assertEqual(g.recargo_por_afectar(P1, (cartas[1].uid,)), 0)

    def test_c1031_no_se_puede_jugar_con_menos_de_dos_no_oro(self):
        g, v, _cartas = montar(no_oro=1)
        # Un segundo candidato que NO vale: un Oro en juego.
        relleno_dracula(g, P0, Zone.RESERVA_ORO, 1, tipo=CardType.ORO)
        with self.assertRaises(GameError):
            jugar_dracula(g, v)
        self.assertIs(v.zona, Zone.MANO)

    def test_c1031_la_declaracion_rechaza_una_carta_ajena(self):
        g, v, cartas = montar(no_oro=3)
        jugar_dracula(g, v)
        with self.assertRaises(GameError):
            g.aplicar(Action.elegir_cartas((cartas[0].uid, 999999)))
        with self.assertRaises(GameError):
            g.aplicar(Action.elegir_cartas((cartas[0].uid, cartas[0].uid)))

    def test_c1031_recargo_una_vez_por_jugada_aunque_afecte_a_las_dos(self):
        g, v, cartas = montar()
        jugar_dracula(g, v)
        responder_dracula(g, elegir=[c.uid for c in cartas])
        a, b = cartas
        self.assertEqual(g.recargo_por_afectar(P1, (a.uid, b.uid)), 1)
        # El controlador del Vinculo no paga su propio recargo.
        self.assertEqual(g.recargo_por_afectar(P0, (a.uid,)), 0)

    def test_c1031_el_oponente_necesita_el_oro_extra(self):
        g, v, cartas = montar()
        jugar_dracula(g, v)
        responder_dracula(g, elegir=[c.uid for c in cartas])
        victima = cartas[0]
        fuente = relleno_dracula(g, P1, Zone.LINEA_DEFENSA, 1)[0]
        g.habilidades[fuente.def_id] = {
            "nombre": "Fixture del lote 112",
            "activadas": [{
                "clave": "act:fixture_112",
                "texto": "afecta a un Aliado del par",
                "objetivos_declaracion": [{
                    "clave": "aliado", "clase": "carta",
                    "zonas": ["linea_defensa", "linea_ataque", "linea_apoyo"],
                    "de": "rival", "filtro": "aliado", "n": 1, "minimo": 1,
                }],
                "programa": [{"v": "modificar_fuerza", "params": {
                    "carta": {"ref": "aliado"}, "n": 1,
                    "duracion": "turno"}}],
            }],
        }
        g.registrar_habilidades_de(fuente)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0

        def ofertas():
            return [a for a in g.acciones_legales(P1)
                    if a.tipo.name == "ACTIVAR_HABILIDAD"
                    and a.uid == fuente.uid]

        self.assertEqual(ofertas(), [])
        g.state.oro_de_prueba(P1)
        self.assertEqual(len(ofertas()), 1)
        g.aplicar(ofertas()[0])
        responder_dracula(g, elegir=[victima.uid])
        self.assertEqual(g.state.jugadores[P1].reserva_oro, [])

    def test_c1031_el_recargo_cae_al_romperse_el_par(self):
        g, v, cartas = montar()
        jugar_dracula(g, v)
        responder_dracula(g, elegir=[c.uid for c in cartas])
        a, b = cartas
        g.state.mover(b, Zone.CEMENTERIO, razon="test")
        self.assertEqual(g.recargo_afectar_max(P1), 0)
        self.assertEqual(g.recargo_por_afectar(P1, (a.uid,)), 0)
        g._concluir_efectos_de_turno()
        self.assertEqual(g.state.recargos_afectar, [])

    def test_c1031_el_recargo_sigue_con_el_par_intacto(self):
        g, v, cartas = montar()
        jugar_dracula(g, v)
        responder_dracula(g, elegir=[c.uid for c in cartas])
        g._concluir_efectos_de_turno()
        self.assertEqual(g.recargo_afectar_max(P1), 1)
        self.assertEqual(g.recargo_por_afectar(
            P1, (cartas[0].uid,)), 1)

    def test_c1031_baraja_hasta_tres_y_roba_dos(self):
        g, v, cartas = montar()
        cem = relleno_dracula(g, P0, Zone.CEMENTERIO, 3)
        mano_antes = len(g.state.jugadores[P0].mano)
        jugar_dracula(g, v)
        # 1a eleccion: cuantas baraja (0..3); 2a: cuales.
        responder_dracula(g, elegir=[cem[0].uid, cem[1].uid], opcion="2")
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 1)
        self.assertEqual(len(g.state.jugadores[P0].mano),
                         mano_antes - 1 + 2)

    def test_c1031_regresion_037_sigue_funcionando(self):
        g, _v, cartas = montar(no_oro=2)
        g.conceder_recargo_afectar(P0, 1, "proximo_turno")
        self.assertEqual(g.recargo_afectar_max(P1), 1)
        self.assertEqual(g.recargo_por_afectar(P1, (cartas[0].uid,)), 1)
        g.state.turno += 1
        g._concluir_efectos_de_turno()
        self.assertEqual(g.recargo_afectar_max(P1), 0)


if __name__ == "__main__":
    unittest.main()
