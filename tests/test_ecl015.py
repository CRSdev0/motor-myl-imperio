"""ECL-015 (adoptado por el usuario, F3_adopciones): disparadas de salida.

Q1: toda disparada de salida (tambien la obligatoria sola) pasa por el
coordinador APNAP con su Paso D. Q2: la disparada de salida la controla quien
controlaba la carta al salir (CP-056). Q3: salvaguardas de la mezcla
obligatoria + opcional.

Fixtures inyectados en `game.habilidades` sobre definiciones reales sin
programa; #172 Garras de Demonio y #124 Castiel son cartas reales.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.elecciones import TipoEleccion  # noqa: E402
from tests.test_paso_d_disparadas import (  # noqa: E402
    correr, eventos, foto, preparar, ventana, no_responder,
    marco_de_habilidad,
)
from tests.test_salida_apnap import (  # noqa: E402
    aliado_en_juego, salida, declarar, hasta_declaracion, robos,
)

P0, P1 = 0, 1


class Q1SalidaObligatoriaPasoD(unittest.TestCase):
    def test_obligatoria_sola_abre_paso_d_antes_del_efecto(self):
        g = preparar(98001)
        a = aliado_en_juego(g, P0, salida("fix:s"))
        E.barajar(g, P0, carta=a.uid)
        self.assertIsNotNone(ventana(g))
        marco = marco_de_habilidad(g)
        self.assertEqual((marco.tipo, marco.fuente, marco.clave),
                         ("disparada", a.uid, "fix:s"))
        self.assertEqual(robos(g), 0)
        correr(g)
        self.assertEqual(robos(g), 1)

    def test_dos_obligatorias_del_mismo_jugador_ordenan_con_dos_paso_d(self):
        g = preparar(98002, turno_de=P0)
        a = aliado_en_juego(g, P0, salida("fix:x"))
        b = aliado_en_juego(g, P0, salida("fix:y"))
        g.destruir_varias([a, b])
        e = g.elecciones[0]
        self.assertIs(e.tipo, TipoEleccion.ORDEN)
        self.assertEqual(e.jugador, P0)
        etiquetas = e.orden_etiquetas
        for token in sorted(etiquetas, key=lambda t: "fix:y" not in etiquetas[t]):
            g.aplicar(Action.elegir_orden(token))
        vistas = correr(g)
        self.assertEqual([c for c, _ in vistas], ["fix:y", "fix:x"])
        self.assertEqual(robos(g), 2)

    def test_obligatorias_de_ambos_resuelve_primero_el_activo(self):
        g = preparar(98003, turno_de=P1)
        a0 = aliado_en_juego(g, P0, salida("fix:p0"))
        a1 = aliado_en_juego(g, P1, salida("fix:p1"))
        g.destruir_varias([a0, a1])
        vistas = correr(g)
        self.assertEqual(vistas, [("fix:p1", P1), ("fix:p0", P0)])

    def test_garras_172_real_abre_paso_d_antes_de_botar(self):
        from tests.plantilla_cartas import colocar
        g = preparar(98004)
        garras = colocar(g, P0, 172, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(garras)
        antes = len(g.state.jugadores[P1].castillo)
        g.destruir_varias([garras])
        self.assertIsNotNone(ventana(g))
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes)
        correr(g)
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes - 2)


class Q2ControladorPrevio(unittest.TestCase):
    def test_garras_robada_la_controla_quien_la_controlaba(self):
        from tests.plantilla_cartas import colocar
        g = preparar(98010, turno_de=P1)
        garras = colocar(g, P0, 172, Zone.LINEA_DEFENSA, controlador=P1)
        g.registrar_habilidades_de(garras)
        c0 = len(g.state.jugadores[P0].castillo)
        c1 = len(g.state.jugadores[P1].castillo)
        g.destruir_varias([garras])
        v = ventana(g)
        self.assertIsNotNone(v)
        marco = marco_de_habilidad(g)
        self.assertEqual(marco.controlador, P1)       # d_controlador
        correr(g)
        # «tu oponente» = rival del controlador previo (B) = A (dueno)
        self.assertEqual(len(g.state.jugadores[P0].castillo), c0 - 2)
        self.assertEqual(len(g.state.jugadores[P1].castillo), c1)
        self.assertIs(garras.zona, Zone.CEMENTERIO)
        self.assertIn(garras, g.state.jugadores[P0].cementerio)
        self.assertEqual(
            [e for e in g.state.log.events
             if e.tipo == "criterio_provisional_aplicado"
             and "CP-056" in str(e.datos)].__len__(), 1)

    def test_sin_control_ajeno_no_emite_cp056(self):
        from tests.plantilla_cartas import colocar
        g = preparar(98011)
        garras = colocar(g, P0, 172, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(garras)
        g.destruir_varias([garras])
        correr(g)
        self.assertEqual(
            [e for e in g.state.log.events
             if e.tipo == "criterio_provisional_aplicado"
             and "CP-056" in str(e.datos)], [])

    def test_castiel_ajeno_lo_declara_el_controlador(self):
        from tests.plantilla_cartas import colocar
        from tests.test_cartas_F3_agrupar_exhumar import (
            montar_turno, poner_aliado,
        )
        g = montar_turno(98012)
        g.modo_ventana_respuesta = "siempre"
        c = colocar(g, P0, 124, Zone.LINEA_DEFENSA, controlador=P1)
        g.registrar_habilidades_de(c)
        ok = poner_aliado(g, P0, 2)        # carta de A (rival del controlador)
        propia = poner_aliado(g, P1, 2)    # carta de B: no es objetivo
        E.barajar(g, P1, carta=c.uid)
        e = g.elecciones[0]
        self.assertEqual(e.parametro, "declaracion_disparadores")
        self.assertEqual(e.jugador, P1)
        declarar(g)
        hasta_declaracion(g)
        while g.elecciones:
            e = g.elecciones[0]
            if e.tipo is TipoEleccion.RESPUESTA:
                no_responder(g)
            else:
                self.assertEqual(e.jugador, P1)
                g.aplicar(Action.elegir_cartas((ok.uid,)))
        self.assertIs(ok.zona, Zone.CASTILLO)
        self.assertIs(propia.zona, Zone.LINEA_DEFENSA)


class Q3MezclaObligatoriaOpcional(unittest.TestCase):
    def _lote(self, seed):
        g = preparar(seed, turno_de=P0)
        ob = aliado_en_juego(g, P0, salida("fix:ob"))
        op = aliado_en_juego(g, P0, salida("fix:op", opcional=True))
        g.destruir_varias([ob, op])
        return g, ob, op

    def test_omitir_obligatoria_utilizable_se_rechaza_sin_mutar(self):
        g, _ob, _op = self._lote(98020)
        e = g.elecciones[0]
        self.assertEqual(e.parametro, "declaracion_disparadores")
        antes = foto(g)
        with self.assertRaises(Exception):
            g.aplicar(Action.elegir_cartas(()))
        self.assertEqual(foto(g), antes)
        op_token = next(t for t, et in e.candidatos_etiquetas.items()
                        if "fix:op" in et)
        with self.assertRaises(Exception):
            g.aplicar(Action.elegir_cartas((op_token,)))   # sin la obligatoria
        self.assertEqual(foto(g), antes)

    def test_obligatoria_inutilizable_no_bloquea(self):
        g = preparar(98021, turno_de=P0)
        decl = salida("fix:ob")
        decl["condiciones"] = [{"tipo": "controlas_al_menos", "n": 99,
                                "de": "aliado"}]
        ob = aliado_en_juego(g, P0, decl)
        op = aliado_en_juego(g, P0, salida("fix:op", opcional=True))
        g.destruir_varias([ob, op])
        e = g.elecciones[0]
        self.assertEqual(e.parametro, "declaracion_disparadores")
        self.assertEqual(len(e.candidatos), 1)          # solo la opcional
        self.assertEqual(e.minimo, 0)
        declarar(g, usar=False)
        self.assertEqual(correr(g), [])
        self.assertEqual(robos(g), 0)

    def test_reenviar_la_seleccion_no_duplica_ni_reordena(self):
        g, _ob, _op = self._lote(98022)
        e = g.elecciones[0]
        ob_token = next(t for t, et in e.candidatos_etiquetas.items()
                        if "fix:ob" in et)
        g.aplicar(Action.elegir_cartas((ob_token,)))
        g.aplicar(Action.elegir_cartas((ob_token,)))   # confirmacion
        vistas = correr(g)
        self.assertEqual([c for c, _ in vistas], ["fix:ob"])
        self.assertEqual(robos(g), 1)


class Pureza(unittest.TestCase):
    def test_consulta_pura_con_orden_pendiente(self):
        g = preparar(98030, turno_de=P0)
        a = aliado_en_juego(g, P0, salida("fix:x"))
        b = aliado_en_juego(g, P0, salida("fix:y"))
        g.destruir_varias([a, b])
        self.assertIs(g.elecciones[0].tipo, TipoEleccion.ORDEN)
        antes = foto(g)
        for j in (P0, P1):
            g.acciones_legales(j)
        self.assertEqual(foto(g), antes)


if __name__ == "__main__":
    unittest.main()
