"""F4 D.RESP: #207 Huitzilin y #195 Invocar Anfibios.

Un test por cláusula:

* #207: sólo puedes controlar una copia; si está en tu Reserva, puedes Barajarlo
  para cancelar una habilidad y esa habilidad no puede volver a utilizarse este
  turno.
* #195: para jugarla se muestra tu mano a los oponentes (al resolver, AMB-106) y
  cancela la habilidad de una carta dentro o fuera del juego.

Interpretación de IA (EDE), no ruling oficial. AMB-105 / AMB-106.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida, relleno,
)

P0, P1 = 0, 1
HUITZILIN = 207
ANFIBIOS = 195
HEM_HEM = 223        # Oro de coste 0 con activada
VOCES = 199          # activada desde el Cementerio


def montar(seed, activo=P1):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = activo
    g.state.inactivo = 1 - activo
    return g


def resolver(g, limite=10):
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
            continue
        if e.parametro == "declaracion_disparadores":
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
            continue
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
            continue
        g.aplicar(Action.elegir_cartas(
            tuple(e.candidatos[:max(e.minimo, 0)])))


def activar_hem_hem(g, jugador, objetivo):
    """Pone a punto la habilidad de Hem Hem Real y la activa."""
    oro = colocar(g, jugador, HEM_HEM, Zone.RESERVA_ORO)
    g.registrar_habilidades_de(oro)
    acts = [a for a in g.acciones_legales(jugador) if a.uid == oro.uid]
    assert acts, "Hem Hem Real no se ofrece"
    g.aplicar(acts[0])
    return oro


class Huitzilin207(PlantillaCartas):
    def test_c207_entrada_del_catalogo(self):
        e = self.assert_entrada(HUITZILIN, completo_carta=True)
        self.assertEqual(e["limites"], [{"tipo": "controlar_copias", "n": 1}])
        act = e["activadas"][0]
        self.assertEqual(act["respuesta"], {"categoria": "cancelar"})
        self.assertEqual(act["condiciones"],
                         [{"tipo": "fuente_en_zona", "zonas": ["reserva_oro"]}])
        paso = act["programa"][0]
        self.assertEqual(paso["v"], "cancelar")
        self.assertTrue(paso["params"]["no_reutilizable"])

    def test_c207_cancela_la_habilidad_de_un_oro_rival(self):
        g = montar(2301)
        h = colocar(g, P0, HUITZILIN, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(h)
        aliado = colocar(g, P1, 158, Zone.LINEA_DEFENSA)
        oro = activar_hem_hem(g, P1, aliado)
        self.assertTrue(g.elecciones)
        respuestas = [a for a in g.acciones_legales(P0) if a.uid == h.uid]
        self.assertTrue(respuestas)
        g.aplicar(respuestas[0])
        resolver(g)
        self.assertIs(h.zona, Zone.CASTILLO)             # coste: se barajó
        self.assertEqual(len([e for e in g.state.log.events
                              if e.tipo == "habilidad_cancelada"]), 1)
        self.assertFalse([e for e in g.state.log.events
                          if e.tipo == "dano_combate_modificado"])

    def test_c207_la_habilidad_cancelada_no_se_reutiliza_este_turno(self):
        g = montar(2302)
        h = colocar(g, P0, HUITZILIN, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(h)
        aliado = colocar(g, P1, 158, Zone.LINEA_DEFENSA)
        oro = activar_hem_hem(g, P1, aliado)
        respuestas = [a for a in g.acciones_legales(P0) if a.uid == h.uid]
        g.aplicar(respuestas[0])
        resolver(g)
        usos = g._usos_disparador_en_copia(
            oro.identidad_copia, "activada:hem_hem_real_un_aliado_sin_dano")
        self.assertEqual(usos, 1)
        # #223 tiene DOS activadas: tras cancelar solo puede ofrecerse la otra.
        # Si la cancelada se pudiera reutilizar, habria dos acciones.
        self.assertEqual(
            len([a for a in g.acciones_legales(P1) if a.uid == oro.uid]), 1)

    def test_c207_fuera_de_la_reserva_no_se_ofrece(self):
        g = montar(2303)
        h = colocar(g, P0, HUITZILIN, Zone.ORO_PAGADO)
        g.registrar_habilidades_de(h)
        activar_hem_hem(g, P1, colocar(g, P1, 158, Zone.LINEA_DEFENSA))
        self.assertEqual([a for a in g.acciones_legales(P0) if a.uid == h.uid],
                         [])


class InvocarAnfibios195(PlantillaCartas):
    def test_c195_entrada_del_catalogo(self):
        e = self.assert_entrada(ANFIBIOS, completo_carta=True)
        res = e["resolucion_talisman"]
        self.assertEqual(res["respuesta"], {"categoria": "cancelar"})
        ranura = res["objetivos_declaracion"][0]
        self.assertEqual(ranura["clase"], "habilidad_en_curso")
        self.assertEqual(ranura["zonas_fuente"], "cualquiera")
        self.assertEqual([p["v"] for p in res["programa"]],
                         ["mostrar", "cancelar"])

    def test_c195_muestra_la_mano_y_cancela_una_habilidad_de_fuera_del_juego(self):
        g = montar(2311)
        voces = colocar(g, P1, VOCES, Zone.CEMENTERIO)
        g.registrar_habilidades_de(voces)
        g.state.oro_de_prueba(P1)
        anfibios = colocar(g, P0, ANFIBIOS, Zone.MANO)
        g.state.oro_de_prueba(P0)
        acts = [a for a in g.acciones_legales(P1) if a.uid == voces.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        respuestas = [a for a in g.acciones_legales(P0)
                      if a.uid == anfibios.uid]
        self.assertTrue(respuestas)
        g.aplicar(respuestas[0])
        resolver(g)
        self.assertIs(anfibios.zona, Zone.CEMENTERIO)
        self.assertEqual(len([e for e in g.state.log.events
                              if e.tipo == "habilidad_cancelada"]), 1)
        self.assertTrue([e for e in g.state.log.events
                         if e.tipo == "mostrar_resuelto"])

    def test_c195_cancela_una_habilidad_en_juego(self):
        g = montar(2312)
        hem = colocar(g, P1, HEM_HEM, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(hem)
        colocar(g, P1, 158, Zone.LINEA_DEFENSA)
        anfibios = colocar(g, P0, ANFIBIOS, Zone.MANO)
        g.state.oro_de_prueba(P0)
        acts = [a for a in g.acciones_legales(P1) if a.uid == hem.uid]
        g.aplicar(acts[0])
        respuestas = [a for a in g.acciones_legales(P0)
                      if a.uid == anfibios.uid]
        self.assertTrue(respuestas)
        g.aplicar(respuestas[0])
        resolver(g)
        self.assertEqual(len([e for e in g.state.log.events
                              if e.tipo == "habilidad_cancelada"]), 1)
        self.assertFalse([e for e in g.state.log.events
                          if e.tipo == "dano_combate_modificado"])


if __name__ == "__main__":
    unittest.main()
