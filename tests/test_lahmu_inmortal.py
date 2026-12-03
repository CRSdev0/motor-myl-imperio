"""F4 lote J: #177 Lahmu Inmortal.

Un test por cláusula:

* Furia (palabra clave impresa);
* «Cuando un Aliado entre en juego desde tu Cementerio, puedes jugar este
  Aliado desde tu Cementerio sin pagar su coste» (observador `entrada` desde
  fuera del juego, opcional);
* «Cuando haga daño de combate, Destrúyelo y Destierra hasta una carta de un
  Cementerio».

Interpretación de IA (EDE), no ruling oficial: AMB-169.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, TP, Zone, colocar, definicion_libre,
    eventos, jugar_desde_mano, partida, relleno,
)
from myl.engine import efectos as E  # noqa: E402
from test_cartas_oleada3_fuerza import responder  # noqa: E402

P0, P1 = 0, 1
LAHMU = 177


def _resolver_declaracion(g, usar=True):
    """Resuelve la ventana de declaración de disparadores de entrada."""
    for _ in range(10):
        if not g.elecciones:
            return False
        e = g.elecciones[0]
        if e.clave.startswith("entrada:declarar_entrada"):
            g.aplicar(Action.elegir_cartas((-1,) if usar else ()))
            return True
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        elif e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
        else:
            g.aplicar(Action.elegir_cartas(()))
    return False


def _entra_desde_cementerio(g, aliado):
    E.jugar(g, P0, objetivo=aliado.uid, sin_coste=True)


class LahmuInmortal177(PlantillaCartas):
    def test_c177_entrada_del_catalogo(self):
        e = self.assert_entrada(LAHMU, completo_carta=True)
        self.assertEqual(len(e["programa"]), 2)
        entrada = e["programa"][0]
        self.assertEqual(entrada["evento"], "entrada")
        self.assertEqual(entrada["desde_zonas"], ["cementerio"])
        self.assertTrue(entrada["opcional"])
        self.assertEqual(entrada["pasos"][0]["v"], "jugar")

    # -- Furia ---------------------------------------------------------
    def test_c177_tiene_furia(self):
        g = partida(7201)
        lahmu = colocar(g, P0, LAHMU, Zone.LINEA_DEFENSA)
        self.assertTrue(g.es_con_furia(lahmu))

    # -- Entrada desde tu Cementerio -----------------------------------
    def test_c177_juega_desde_el_cementerio_sin_pagar(self):
        g = partida(7202)
        lahmu = colocar(g, P0, LAHMU, Zone.CEMENTERIO)
        aliado = colocar(g, P0, definicion_libre(g, CardType.ALIADO).numero,
                         Zone.CEMENTERIO)
        _entra_desde_cementerio(g, aliado)
        self.assertTrue(_resolver_declaracion(g, usar=True))
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertIs(lahmu.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(eventos(g, "jugada_sin_coste"))

    def test_c177_es_opcional_y_se_puede_declinar(self):
        g = partida(7203)
        lahmu = colocar(g, P0, LAHMU, Zone.CEMENTERIO)
        aliado = colocar(g, P0, definicion_libre(g, CardType.ALIADO).numero,
                         Zone.CEMENTERIO)
        _entra_desde_cementerio(g, aliado)
        self.assertTrue(_resolver_declaracion(g, usar=False))
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertIs(lahmu.zona, Zone.CEMENTERIO)

    def test_c177_no_dispara_si_el_aliado_entra_desde_la_mano(self):
        g = partida(7204)
        lahmu = colocar(g, P0, LAHMU, Zone.CEMENTERIO)
        d = definicion_libre(g, CardType.ALIADO)
        aliado = colocar(g, P0, d.numero, Zone.MANO)
        jugar_desde_mano(g, aliado)
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        disparos = [e for e in g.state.log.events
                    if e.tipo == "entrada_dispara"
                    and e.datos.get("carta") == lahmu.uid]
        self.assertEqual(disparos, [])
        self.assertIs(lahmu.zona, Zone.CEMENTERIO)

    def test_c177_no_dispara_si_la_copia_no_esta_en_el_cementerio(self):
        g = partida(7205)
        lahmu = colocar(g, P0, LAHMU, Zone.MANO)
        aliado = colocar(g, P0, definicion_libre(g, CardType.ALIADO).numero,
                         Zone.CEMENTERIO)
        _entra_desde_cementerio(g, aliado)
        self.assertFalse(_resolver_declaracion(g, usar=True))
        self.assertIs(lahmu.zona, Zone.MANO)

    # -- Daño de combate ----------------------------------------------
    def test_c177_al_hacer_dano_se_destruye_y_destierra(self):
        g = partida(7206)
        lahmu = colocar(g, P0, LAHMU, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(lahmu)
        lahmu.turno_entrada_juego = g.state.turno - 1
        relleno(g, P1, Zone.CASTILLO, 8)
        victima = colocar(g, P1, definicion_libre(g, CardType.ALIADO).numero,
                          Zone.CEMENTERIO)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([lahmu.uid])
        g.state.tp = TP.DECLARAR_BLOQUEO
        g._declarar_bloqueo([])
        g._asignar_dano()
        responder(g, opcion="1", elegir=(victima.uid,))
        self.assertTrue(eventos(g, "dano_combate_dispara"))
        self.assertIs(lahmu.zona, Zone.CEMENTERIO)
        self.assertIs(victima.zona, Zone.DESTIERRO)


if __name__ == "__main__":
    unittest.main()
