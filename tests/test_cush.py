"""#158 Cush: disparada desde el Cementerio y activada de modo.

«Cuando un Aliado entre en juego, puedes subir este Aliado de tu Cementerio a
tu mano» es un observador ``entrada`` con ``desde_zonas: [cementerio]``: la
carta no está en juego, pero el motor consulta su programa y mueve la propia
copia con ``subir: fuente_propia``.
"""

from __future__ import annotations

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "tests"))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, TP, Zone, colocar, definicion_libre,
    jugar_desde_mano, partida,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_IMBLOQUEABLE  # noqa: E402
from test_cartas_oleada3_fuerza import activaciones, activar  # noqa: E402


def _preparar(seed, zona=Zone.CEMENTERIO):
    g = partida(seed)
    p0, p1 = g.st.jugadores
    for p in (p0, p1):
        p.castillo.clear()
        p.mano.clear()
        p.cementerio.clear()
        p.destierro.clear()
        p.linea_defensa.clear()
        p.linea_ataque.clear()
        p.linea_apoyo.clear()
    cush = colocar(g, 0, 158, zona)
    d = definicion_libre(g, CardType.ALIADO, excluir=(158,))
    aliado = colocar(g, 0, d.numero, Zone.MANO)
    return g, cush, aliado, d


def _resolver_declaracion(g, usar=True):
    """Resuelve la ventana de declaración de disparadores de entrada."""
    for _ in range(8):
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


class Cush158(PlantillaCartas):
    def test_c158_entrada_del_catalogo_completa(self):
        e = self.assert_entrada(158, completo_carta=True)
        self.assertEqual(e["programa"][0]["evento"], "entrada")
        self.assertEqual(e["programa"][0]["desde_zonas"], ["cementerio"])
        self.assertTrue(e["programa"][0]["opcional"])

    def test_c158_sube_al_entrar_un_aliado(self):
        g, cush, aliado, _d = _preparar(501)
        jugar_desde_mano(g, aliado)
        self.assertTrue(_resolver_declaracion(g, usar=True))
        self.assertIs(cush.zona, Zone.MANO)
        self.assertIn(cush, g.st.jugadores[0].mano)

    def test_c158_es_opcional(self):
        g, cush, aliado, _d = _preparar(502)
        jugar_desde_mano(g, aliado)
        self.assertTrue(_resolver_declaracion(g, usar=False))
        self.assertIs(cush.zona, Zone.CEMENTERIO)

    def test_c158_no_dispara_si_no_esta_en_el_cementerio(self):
        g, cush, aliado, _d = _preparar(503, zona=Zone.MANO)
        jugar_desde_mano(g, aliado)
        disparos = [e for e in g.st.log.events
                    if e.tipo == "entrada_dispara"
                    and e.datos.get("carta") == cush.uid]
        self.assertEqual(disparos, [])
        self.assertIs(cush.zona, Zone.MANO)

    def test_c158_tambien_dispara_con_un_aliado_rival(self):
        g, cush, _aliado, d = _preparar(504)
        rival = colocar(g, 1, d.numero, Zone.MANO)
        g.st.turno_de = g.st.activo = 1
        g.st.tp = TP.VIGILIA_LIBRE
        jugar_desde_mano(g, rival)
        self.assertTrue(_resolver_declaracion(g, usar=True))
        self.assertIs(cush.zona, Zone.MANO)

    def test_c158_activada_imbloqueable(self):
        g, cush, _aliado, _d = _preparar(505, zona=Zone.LINEA_DEFENSA)
        objetivo = colocar(g, 0, 33, Zone.LINEA_DEFENSA)
        activar(g, cush, 0, objetivo.uid)
        self.assertTrue(C.keywords_con_auras(g, objetivo) & KW_IMBLOQUEABLE)

    def test_c158_activada_una_vez_por_turno(self):
        g, cush, _aliado, _d = _preparar(506, zona=Zone.LINEA_DEFENSA)
        objetivo = colocar(g, 0, 33, Zone.LINEA_DEFENSA)
        activar(g, cush, 0, objetivo.uid)
        self.assertEqual(activaciones(g, cush), [])


if __name__ == "__main__":
    unittest.main()
