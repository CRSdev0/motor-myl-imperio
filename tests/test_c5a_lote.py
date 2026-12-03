"""C.5A: cierre técnico de C2-D1 y contrato C1-57.

C2-D1 separa la GANANCIA de una habilidad («gana Indestructible», #238) de la
protección directa («no puede ser destruido») y de la SUSTITUCIÓN de la caja de
texto («cambia su habilidad por Indestructible», #085). Solo la ganancia queda
impedida por «no puede ganar habilidades», y una concesión puntual bloqueada no
queda latente.

C1-57 comprueba el contrato ya implementado: el Aliado cambia de controlador,
el Arma restringida no lo acompaña, va al Cementerio de su dueño por
`arma_sin_portador_control`, dispara su salida una vez y no es destruida.

Las restricciones, Armas y Aliados de los fixtures son sintéticos; no se añaden
cartas al catálogo.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, Zone, colocar, definicion_libre, partida,
)
from myl.engine import continuas as C, efectos as E  # noqa: E402
from myl.engine.cards import estado_temporal  # noqa: E402
from myl.engine.keywords import KW_FURIA, KW_INDESTRUCTIBLE  # noqa: E402
from myl.engine.triggers import Disparador  # noqa: E402

P0, P1 = 0, 1


def _aliado(g, jugador=P0):
    d = definicion_libre(g, CardType.ALIADO)
    return colocar(g, jugador, d.numero, Zone.LINEA_DEFENSA)


def _arma(g, jugador=P0):
    d = definicion_libre(g, CardType.ARMA)
    return colocar(g, jugador, d.numero, Zone.LINEA_APOYO)


def _decl_aura(g, arma, *, keyword=None):
    efectos = []
    if keyword:
        efectos.append({"tipo": "keyword", "keyword": keyword})
    g.continuas_declaradas[arma.def_id] = [C._Declaracion(
        clave="fixture:c5a_aura_arma",
        texto="Aura de prueba del Arma.",
        ambito="portador",
        efectos=efectos,
        condiciones=[],
        requiere_tipo="arma",
    )]


def _no_ganar(g, carta):
    g.restricciones_declaradas[carta.def_id] = [C._Declaracion(
        clave="fixture:c5a_no_ganar",
        texto="No puede ganar habilidades.",
        objetivo="propia",
        prohibe="ganar_habilidad",
    )]


def _no_cambiar_control(g, arma):
    g.restricciones_declaradas[arma.def_id] = [C._Declaracion(
        clave="fixture:c5a_arma_no_cambia",
        texto="Esta Arma no puede cambiar de controlador.",
        objetivo="propia",
        prohibe="cambiar_control",
    )]


def _registrar_salida_y_destruccion(g, arma):
    g.registro.registrar(
        arma.uid, Disparador("salida", "fixture:c5a_salida", [], params={}))
    g.registro.registrar(
        arma.uid, Disparador("destruida", "fixture:c5a_destruida", [],
                             params={}))


def _claves_salida(g, arma):
    return [c for e in g.state.log.of_type("salida_dispara")
            if e.datos.get("carta") == arma.uid
            for c in (e.datos.get("habilidades") or [])]


class C2D1Concesiones(unittest.TestCase):
    def test_ganancia_puntual_bloqueada_no_queda_latente(self):
        g = partida(95001)
        a = _aliado(g)
        _no_ganar(g, a)

        r = E.conceder_estado(
            g, P0, estado="indestructible", carta=a.uid,
            duracion="proximo_turno", gana_habilidad=True,
        )

        self.assertEqual(r, [])
        self.assertFalse(estado_temporal(a, "indestructible"))
        self.assertFalse(g.es_indestructible(a))
        self.assertEqual(
            [e for e in a.efectos_temporales
             if e.clave == "estado" and e.datos.get("estado") == "indestructible"],
            [],
        )

        g.restricciones_declaradas[a.def_id] = []
        self.assertFalse(estado_temporal(a, "indestructible"))
        self.assertFalse(g.es_indestructible(a))

    def test_c238_gana_indestructible_bloqueada_no_reaparece(self):
        from tests.test_marcados_belial import (  # noqa: E402
            ALIADO, BELIAL, montar, resolver,
        )

        g = montar(95002, activo=P1)
        belial = colocar(g, P1, BELIAL, Zone.MANO)
        objetivo = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        _no_ganar(g, objetivo)
        g.state.oro_de_prueba(P1)

        g.aplicar(Action.jugar(belial.uid))
        resolver(g)

        self.assertFalse(g.es_indestructible(objetivo))
        self.assertFalse(estado_temporal(objetivo, "indestructible"))
        # La otra cláusula de #238 sigue siendo una restricción de estado y no
        # se convierte en una ganancia de habilidad.
        self.assertTrue(estado_temporal(objetivo, "debe_atacar"))

        g.restricciones_declaradas[objetivo.def_id] = []
        self.assertFalse(g.es_indestructible(objetivo))
        self.assertFalse(estado_temporal(objetivo, "indestructible"))

    def test_concesion_continua_se_suspende_y_reanuda(self):
        g = partida(95003)
        a = _aliado(g)
        arma = _arma(g)
        _decl_aura(g, arma, keyword="indestructible")
        a.armas.append(arma.uid)
        _no_ganar(g, a)

        self.assertFalse(
            C.keywords_con_auras(g, a) & KW_INDESTRUCTIBLE)
        g.restricciones_declaradas[a.def_id] = []
        self.assertTrue(
            C.keywords_con_auras(g, a) & KW_INDESTRUCTIBLE)

    def test_proteccion_directa_no_es_ganancia_de_habilidad(self):
        g = partida(95004)
        a = _aliado(g)
        _no_ganar(g, a)
        g.restricciones_declaradas[a.def_id].append(C._Declaracion(
            clave="fixture:c5a_no_destruido",
            texto="No puede ser destruido.",
            objetivo="propia",
            prohibe="ser_destruido",
        ))

        self.assertFalse(g.puede_destruir(a))
        self.assertFalse(
            C.keywords_con_auras(g, a) & KW_INDESTRUCTIBLE)
        self.assertFalse(estado_temporal(a, "indestructible"))
        self.assertFalse([
            e for e in g.state.log.events
            if e.tipo in ("keyword_concedida", "estado_concedido")
            and e.datos.get("carta") == a.uid
        ])

    def test_sustitucion_de_habilidad_no_se_completa_si_no_puede_ganar(self):
        from tests.test_cam import jugar, montar  # noqa: E402

        g = montar(95005)
        a = colocar(g, P0, 12, Zone.LINEA_DEFENSA)  # Mammon: Furia impresa
        _no_ganar(g, a)
        fuerza_antes = g.fuerza_efectiva(a)

        jugar(g, "indestructible")
        # «Hasta dos»: la primera selección es parcial; la segunda, idéntica,
        # es la confirmación explícita para este único objetivo (coste 3).
        g.aplicar(Action.elegir_cartas((a.uid,)))
        g.aplicar(Action.elegir_cartas((a.uid,)))

        self.assertFalse(C.silenciada(g, a))
        self.assertFalse(g.es_indestructible(a))
        self.assertTrue(C.keywords_con_auras(g, a) & KW_FURIA)
        self.assertEqual(g.fuerza_efectiva(a), fuerza_antes)

    def test_regresion_238_y_085_sin_prohibicion(self):
        from tests.test_marcados_belial import (  # noqa: E402
            ALIADO, BELIAL, montar as montar238, resolver,
        )
        from tests.test_cam import jugar as jugar085  # noqa: E402
        from tests.test_cam import montar as montar085  # noqa: E402

        g = montar238(95006, activo=P1)
        belial = colocar(g, P1, BELIAL, Zone.MANO)
        objetivo = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P1)
        g.aplicar(Action.jugar(belial.uid))
        resolver(g)
        self.assertTrue(g.es_indestructible(objetivo))

        g = montar085(95007)
        a = colocar(g, P0, 88, Zone.LINEA_DEFENSA)   # coste 2
        relleno = colocar(g, P0, -1, Zone.LINEA_DEFENSA)  # coste 1
        jugar085(g, "indestructible")
        g.aplicar(Action.elegir_cartas((a.uid, relleno.uid)))
        self.assertTrue(C.silenciada(g, a))
        self.assertTrue(g.es_indestructible(a))
        self.assertEqual(g.fuerza_efectiva(a), 0)


class C157ControlArmas(unittest.TestCase):
    def test_arma_restringida_no_acompana_y_no_es_destruccion(self):
        g = partida(96001)
        a = colocar(g, P0, 77, Zone.LINEA_DEFENSA, controlador=P1)
        a.owner = P0
        arma = _arma(g, P1)
        a.armas.append(arma.uid)
        _no_cambiar_control(g, arma)
        _registrar_salida_y_destruccion(g, arma)

        self.assertEqual(
            E.ganar_control(g, P0, carta=a.uid, nuevo=P0), [a.uid])
        g.despachar_armas_sin_portador()

        self.assertEqual(a.owner, P0)
        self.assertEqual(a.controller, P0)
        self.assertEqual(arma.owner, P1)
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertIsNone(arma.controller)
        self.assertIn(arma, g.state.jugadores[P1].cementerio)
        self.assertEqual(a.armas, [])
        self.assertIn("arma_sin_portador_control",
                      [e.datos.get("razon") for e in g.state.log.events
                       if e.tipo == "mover"])
        self.assertFalse([e for e in g.state.log.events
                          if "destru" in e.tipo])

        salidas = [e for e in g.state.log.of_type("salida_dispara")
                   if e.datos.get("carta") == arma.uid]
        self.assertEqual(len(salidas), 1)
        self.assertEqual(salidas[0].datos.get("controlador_previo"), P1)
        self.assertEqual(_claves_salida(g, arma), ["fixture:c5a_salida"])

    def test_intercambio_de_aliados_permite_caer_el_arma_restringida(self):
        g = partida(96002)
        a = colocar(g, P0, 77, Zone.LINEA_DEFENSA, controlador=P1)
        a.owner = P0
        b = colocar(g, P1, 88, Zone.LINEA_DEFENSA, controlador=P0)
        b.owner = P1
        arma = _arma(g, P1)
        a.armas.append(arma.uid)
        _no_cambiar_control(g, arma)
        _registrar_salida_y_destruccion(g, arma)

        self.assertEqual(
            E.intercambiar_control(g, P0, carta=b.uid, otra=a.uid),
            [b.uid, a.uid])
        g.despachar_armas_sin_portador()

        self.assertEqual(a.controller, P0)
        self.assertEqual(b.controller, P1)
        self.assertEqual(arma.owner, P1)
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertIn(arma, g.state.jugadores[P1].cementerio)
        self.assertEqual(_claves_salida(g, arma), ["fixture:c5a_salida"])
        self.assertFalse([e for e in g.state.log.events
                          if "destru" in e.tipo])

    def test_intercambio_directo_del_arma_restringida_es_ilegal_y_atomico(self):
        g = partida(96003)
        b = colocar(g, P0, 88, Zone.LINEA_DEFENSA)
        arma = _arma(g, P1)
        _no_cambiar_control(g, arma)

        self.assertEqual(
            E.intercambiar_control(g, P0, carta=b.uid, otra=arma.uid), [])
        self.assertEqual(b.controller, P0)
        self.assertEqual(arma.controller, P1)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertIn("control_denegado",
                      [e.tipo for e in g.state.log.events])
        self.assertNotIn("intercambio_control",
                         [e.tipo for e in g.state.log.events])


if __name__ == "__main__":
    unittest.main()
