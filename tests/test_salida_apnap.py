"""ECL-014 Q3 (hueco cerrado): las disparadas de salida pasan por el coordinador
APNAP comun con Paso D.

Contrato probado (fixtures inyectados en `game.habilidades` sobre definiciones
reales sin programa, y Castiel #124 como carta real):
  - Una salida `opcional` se declara (CP-001 CP-03/CP-04), y la aceptada recorre
    su A-E con Paso D (ventana antes del efecto, `MarcoHabilidad` disparada).
  - Una salida opcional declinada no se declara en el efecto ni abre Paso D.
  - Salidas simultaneas de ambos jugadores: bloque del jugador del turno primero,
    luego el rival; en un mismo bloque se ordena (eleccion ORDEN).
  - Una salida obligatoria que sale junto a una opcional va por el mismo
    coordinador (mismo lote), con su propio Paso D.
  - Las consultas siguen puras con la declaracion o el orden pendientes.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))

from auditar_partidas import Auditor  # noqa: E402
from myl.engine import Action, CardType, Zone  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.elecciones import TipoEleccion  # noqa: E402
from tests import test_talismanes_objetivos as O  # noqa: E402
from tests.test_buscar_jugar_talismanes import poner  # noqa: E402
from tests.test_paso_d_disparadas import (  # noqa: E402
    ROBAR, correr, eventos, foto, preparar, ventana, no_responder,
    marco_de_habilidad,
)

P0, P1 = 0, 1


def salida(clave, opcional=False, pasos=None):
    decl = {"evento": "salida", "clave": clave, "op": "secuencia",
            "pasos": list(pasos or [ROBAR])}
    if opcional:
        decl["opcional"] = True
    return decl


def aliado_en_juego(game, dueno, *declaraciones):
    d = O.def_limpia(game, CardType.ALIADO)
    a = poner(game, d, dueno, Zone.LINEA_DEFENSA)
    game.habilidades[d.id] = {
        "nombre": "Fixture salida", "programa": list(declaraciones),
        "completo": False, "completo_carta": False,
    }
    game.registrar_habilidades_de(a)
    return a


def declarar(game, usar=True):
    e = game.elecciones[0]
    assert e.parametro == "declaracion_disparadores", e.parametro
    game.aplicar(Action.elegir_cartas(tuple(e.candidatos) if usar else ()))


def hasta_declaracion(game):
    """Cierra las ventanas del bloque anterior hasta la declaracion siguiente."""
    while game.elecciones and game.elecciones[0].tipo is TipoEleccion.RESPUESTA:
        no_responder(game)


def robos(game):
    return len(eventos(game, "robar"))


class SalidaOpcionalConPasoD(unittest.TestCase):
    def test_aceptada_abre_ventana_antes_del_efecto(self):
        g = preparar(97001)
        a = aliado_en_juego(g, P0, salida("fix:s", opcional=True))
        E.barajar(g, P0, carta=a.uid)
        self.assertEqual(g.elecciones[0].parametro, "declaracion_disparadores")
        self.assertIsNone(ventana(g))
        declarar(g)
        self.assertIsNotNone(ventana(g))
        marco = marco_de_habilidad(g)
        self.assertEqual((marco.tipo, marco.fuente, marco.clave),
                         ("disparada", a.uid, "fix:s"))
        self.assertEqual(robos(g), 0)            # Paso E aun no ha corrido
        correr(g)
        self.assertEqual(robos(g), 1)
        self.assertEqual(g.en_curso, [])

    def test_declinada_no_abre_paso_d_ni_efecto(self):
        g = preparar(97002)
        a = aliado_en_juego(g, P0, salida("fix:s", opcional=True))
        E.barajar(g, P0, carta=a.uid)
        declarar(g, usar=False)
        self.assertEqual(g.elecciones, [])
        self.assertEqual(robos(g), 0)
        self.assertEqual(g.en_curso, [])

    def test_consultas_puras_con_la_declaracion_pendiente(self):
        g = preparar(97003)
        a = aliado_en_juego(g, P0, salida("fix:s", opcional=True))
        E.barajar(g, P0, carta=a.uid)
        antes = foto(g)
        for j in (P0, P1):
            g.acciones_legales(j)
        self.assertEqual(foto(g), antes)


class SalidasSimultaneas(unittest.TestCase):
    def test_ambos_jugadores_activo_primero_con_su_paso_d(self):
        g = preparar(97010, turno_de=P0)
        a0 = aliado_en_juego(g, P0, salida("fix:p0", opcional=True))
        a1 = aliado_en_juego(g, P1, salida("fix:p1", opcional=True))
        g.destruir_varias([a1, a0])
        e = g.elecciones[0]
        self.assertEqual((e.parametro, e.jugador),
                         ("declaracion_disparadores", P0))
        declarar(g)
        vistas = []
        while g.elecciones[0].tipo is TipoEleccion.RESPUESTA:   # bloque activo
            m = marco_de_habilidad(g)
            if not vistas or vistas[-1] != (m.clave, m.controlador):
                vistas.append((m.clave, m.controlador))
            no_responder(g)
        e = g.elecciones[0]
        self.assertEqual((e.parametro, e.jugador),
                         ("declaracion_disparadores", P1))
        declarar(g)
        vistas += correr(g)
        self.assertEqual(vistas, [("fix:p0", P0), ("fix:p1", P1)])
        self.assertEqual(robos(g), 2)

    def test_un_jugador_declina_y_el_otro_acepta(self):
        g = preparar(97011, turno_de=P1)
        a0 = aliado_en_juego(g, P0, salida("fix:p0", opcional=True))
        a1 = aliado_en_juego(g, P1, salida("fix:p1", opcional=True))
        g.destruir_varias([a0, a1])
        self.assertEqual(g.elecciones[0].jugador, P1)   # activo = turno de P1
        declarar(g, usar=False)
        hasta_declaracion(g)
        self.assertEqual(g.elecciones[0].jugador, P0)
        declarar(g)
        vistas = correr(g)
        self.assertEqual(vistas, [("fix:p0", P0)])
        self.assertEqual(robos(g), 1)

    def test_obligatoria_y_opcional_comparten_coordinador(self):
        g = preparar(97012, turno_de=P0)
        a0 = aliado_en_juego(g, P0, salida("fix:op", opcional=True))
        a1 = aliado_en_juego(g, P1, salida("fix:ob"))
        g.destruir_varias([a0, a1])
        declarar(g)                                  # P0 declara su opcional
        vistas = correr(g)
        self.assertEqual(vistas, [("fix:op", P0), ("fix:ob", P1)])

    def test_mismo_bloque_ordena_con_orden(self):
        g = preparar(97013, turno_de=P0)
        a = aliado_en_juego(g, P0, salida("fix:x", opcional=True))
        b = aliado_en_juego(g, P0, salida("fix:y", opcional=True))
        g.destruir_varias([a, b])
        declarar(g)                                  # ambas aceptadas
        e = g.elecciones[0]
        self.assertIs(e.tipo, TipoEleccion.ORDEN)
        etiquetas = e.orden_etiquetas
        orden = sorted(etiquetas, key=lambda t: "fix:y" not in etiquetas[t])
        for token in orden:
            g.aplicar(Action.elegir_orden(token))
        vistas = correr(g)
        self.assertEqual([c for c, _ in vistas], ["fix:y", "fix:x"])

    def test_declinada_en_el_bloque_no_entra_en_el_orden(self):
        g = preparar(97014, turno_de=P0)
        a = aliado_en_juego(g, P0, salida("fix:x", opcional=True))
        b = aliado_en_juego(g, P0, salida("fix:y"))
        g.destruir_varias([a, b])
        e = g.elecciones[0]                          # fix:y es obligatoria
        obligatoria = next(t for t, et in e.candidatos_etiquetas.items()
                           if "fix:y" in et)
        g.aplicar(Action.elegir_cartas((obligatoria,)))   # omite fix:x
        g.aplicar(Action.elegir_cartas((obligatoria,)))   # confirma («listo»)
        vistas = correr(g)
        self.assertEqual([c for c, _ in vistas], ["fix:y"])
        self.assertEqual(robos(g), 1)


class SalidaSinOpcionalNoCambia(unittest.TestCase):
    def test_obligatoria_sola_sigue_sin_declaracion(self):
        g = preparar(97020)
        g.modo_ventana_respuesta = "solo_si_hay_respuesta"
        a = aliado_en_juego(g, P0, salida("fix:s"))
        E.barajar(g, P0, carta=a.uid)
        self.assertEqual(robos(g), 1)
        self.assertEqual(g.elecciones, [])


class Castiel124(unittest.TestCase):
    def test_castiel_salida_con_paso_d(self):
        from tests.test_cartas_F3_agrupar_exhumar import (
            montar_turno, poner_aliado,
        )
        from plantilla_cartas import colocar
        g = montar_turno(97030)
        g.modo_ventana_respuesta = "siempre"
        c = colocar(g, 0, 124, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(c)
        ok = poner_aliado(g, 1, 2)
        E.barajar(g, 0, carta=c.uid)
        declarar(g)
        self.assertEqual(g.elecciones[0].tipo, TipoEleccion.RESPUESTA)
        marco = marco_de_habilidad(g)
        self.assertEqual((marco.tipo, marco.fuente), ("disparada", c.uid))
        self.assertIs(ok.zona, Zone.LINEA_DEFENSA)   # Paso E aun no ha corrido
        while g.elecciones and g.elecciones[0].tipo is TipoEleccion.RESPUESTA:
            no_responder(g)
        self.assertIs(ok.zona, Zone.CASTILLO)   # objetivo unico: tras el Paso D
        self.assertEqual(g.elecciones, [])


class Auditoria(unittest.TestCase):
    def test_auditor_sin_hallazgos(self):
        g = preparar(97040, turno_de=P0)
        a0 = aliado_en_juego(g, P0, salida("fix:p0", opcional=True))
        a1 = aliado_en_juego(g, P1, salida("fix:p1", opcional=True))
        g.destruir_varias([a0, a1])
        declarar(g)
        hasta_declaracion(g)
        declarar(g)
        correr(g)
        auditor = Auditor()
        auditor.revisar(g.state.log.events)
        self.assertEqual(auditor.hallazgos, [])


if __name__ == "__main__":
    unittest.main()
