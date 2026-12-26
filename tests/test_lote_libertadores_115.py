"""Lote 115 de Libertadores: Rey de Amarillo (2243)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine.marcos import MarcoHabilidad  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, relleno_libertadores, responder_libertadores,
    jugar_libertadores,
)

P0, P1 = 0, 1


def _base():
    g = partida_libertadores(1)
    relleno_libertadores(g, P0, Zone.CASTILLO, 8)
    relleno_libertadores(g, P1, Zone.CASTILLO, 8)
    rey = colocar_libertadores(g, P0, 2243, Zone.LINEA_DEFENSA)
    sac = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    return g, rey, sac


class LoteLibertadores115(unittest.TestCase):
    def test_c2243_etb_busca_por_aliados_mas_uno(self):
        g = partida_libertadores(1)
        rey = colocar_libertadores(g, P0, 2243, Zone.MANO)
        colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        relleno_libertadores(g, P0, Zone.CASTILLO, 6)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(rey.uid))
        g.aplicar(Action.elegir_opcion("propio"))
        # La respuesta del propio Rey a su ETB es legal tras JO-045. No
        # cancelarla en este test de Buscar: ambos asientos declinan D.
        for _ in range(12):
            self.assertTrue(g.elecciones)
            eleccion = g.elecciones[0]
            if eleccion.tipo.value != "respuesta":
                break
            g.aplicar(Action.no_responder())
        else:
            self.fail("ventana D del ETB no termina")
        self.assertEqual(eleccion.tipo.value, "cartas")
        self.assertTrue(eleccion.privada)
        # Rey + dos Aliados = 3 Aliados, mas una = 4 cartas.
        self.assertEqual(eleccion.maximo, 4)
        g.aplicar(Action.elegir_cartas(tuple(eleccion.candidatos[:4])))
        self.assertEqual(len(g.state.jugadores[P0].destierro), 4)

    def test_c2243_sacrifica_para_silenciar_coste_3(self):
        # Identificador historico conservado. La imagen JO-045 dice
        # CANCELAR la habilidad de una carta de coste <=3, no silenciarla.
        # Caso real: ETB Antonio Pincheira #2006 (Bota seis y recupera Oro).
        for j in (P0, P1):
            with self.subTest(asiento=j):
                rival = 1-j
                g = partida_libertadores(1)
                rey = colocar_libertadores(g, j, 2243, Zone.LINEA_DEFENSA)
                sac = colocar_libertadores(g, j, 2018, Zone.LINEA_DEFENSA)
                otro = colocar_libertadores(g, j, 2001, Zone.LINEA_DEFENSA)
                obj = colocar_libertadores(g, rival, 2006, Zone.MANO)
                for k in (j, rival):
                    relleno_libertadores(g, k, Zone.CASTILLO, 12)
                g.state.turno_de = g.state.activo = j
                g.state.inactivo = rival
                g.state.tp = TP.VIGILIA_LIBRE
                # No se ofrece cancelar en reposo ni paga nada por observar.
                self.assertFalse([a for a in activaciones_libertadores(g, rey, j)
                                  if a.objetivo == 0])
                self.assertIs(sac.zona, Zone.LINEA_DEFENSA)
                g.modo_ventana_respuesta = "siempre"
                n = len(g.state.jugadores[j].castillo)
                jugar_libertadores(g, obj)
                for _ in range(40):
                    self.assertTrue(g.elecciones)
                    e = g.elecciones[0]
                    marco = g._marco_por_id(e.marco) if e.tipo.value == "respuesta" else None
                    if (isinstance(marco, MarcoHabilidad) and marco.fuente == obj.uid
                            and g.quien_decide() == j and not marco.en_e):
                        break
                    if e.tipo.value == "respuesta":
                        g.aplicar(Action.no_responder())
                    elif e.tipo.value == "cartas":
                        # Accept the announced ETB, but no optional Oro target.
                        xs = tuple(e.candidatos) if e.parametro in (
                             "declaracion_disparadores", "declaracion_salida") else ()
                        g.aplicar(Action.elegir_cartas(xs))
                    else:
                        self.fail(f"continuacion no prevista {e.clave}")
                else:
                    self.fail("ETB de Pincheira no alcanzo D")
                self.assertEqual(marco.clave, "etb:antonio_pincheira_bota_y_oro")
                self.assertLessEqual(g.db.get(obj.def_id).coste_oro, 3)
                acc = [a for a in activaciones_libertadores(g, rey, j)
                       if a.uids == (sac.uid,) and a.objetivo == 0]
                self.assertEqual(len(acc), 1)
                g.aplicar(acc[0])
                responder_libertadores(g)
                self.assertTrue(marco.cancelada)
                self.assertFalse(marco.ejecutada)
                self.assertEqual(len(g.state.jugadores[j].castillo), n)
                self.assertIs(sac.zona, Zone.CEMENTERIO)
                self.assertIs(rey.zona, Zone.LINEA_DEFENSA)
                self.assertIs(otro.zona, Zone.LINEA_DEFENSA)
                self.assertIs(obj.zona, Zone.LINEA_DEFENSA)
                self.assertFalse(C.silenciada(g, obj))
                self.assertFalse([a for a in activaciones_libertadores(g, rey, j)
                                  if a.objetivo in (0, 1)])
                # Cancelar una habilidad no elimina otras habilidades de la
                # carta fuente. Pincheira conserva una activada distinta.
                robos = activaciones_libertadores(g, obj, rival)
                self.assertEqual(len(robos), 1)
                robo = robos[0]
                # El contrato de Action usa None para una activada univoca.
                # Validar el programa real, no imponer un indice crudo.
                indice = 0 if robo.objetivo is None else robo.objetivo
                habilidad = g._activadas_de(obj)[indice]
                self.assertEqual(habilidad["clave"], "activada:antonio_roba_dos")
                self.assertEqual(habilidad["programa"], [{"v": "robar", "params": {"n": 2}}])
                self.assertEqual(robo.uids, ())
                self.assertIsNone(habilidad.get("coste"))
                mano = len(g.state.jugadores[rival].mano)
                g.aplicar(robo)
                responder_libertadores(g)
                self.assertEqual(len(g.state.jugadores[rival].mano), mano+2)

    def test_c2243_sacrifica_para_robar_dos(self):
        g, rey, sac = _base()
        mano_antes = len(g.state.jugadores[P0].mano)
        acc = [a for a in activaciones_libertadores(g, rey)
               if a.uids == (sac.uid,) and a.objetivo == 1]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        self.assertIs(sac.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 2)
        # El grupo de limite comparte el uso entre silenciar y robar.
        self.assertFalse([a for a in activaciones_libertadores(g, rey)
                          if a.objetivo in (0, 1)])

    def test_c2243_configuracion(self):
        e = entrada_de_libertadores(2243)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["programa"][0]["evento"], "etb")
        activadas = e["activadas"]
        self.assertEqual(activadas[0]["grupo_limite"],
                         activadas[1]["grupo_limite"])
        self.assertEqual(activadas[0]["coste"]["accion"], "destruir")


if __name__ == "__main__":
    unittest.main()
