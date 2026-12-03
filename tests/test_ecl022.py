"""Integración de ECL-022 con combate, entradas en juego y conversión."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, CardType, Zone, colocar, definicion_libre, eventos, partida, relleno,
)
from test_continuas_ampliadas import aliado, declarar_aura  # noqa: E402

from myl.engine import continuas as C, filtros as F  # noqa: E402
from myl.engine.cards import EFECTO_SILENCIO_NOMBRE, EXP_PERMANENTE  # noqa: E402
from myl.engine.efectos import buscar_castillo, convertir, mostrar  # noqa: E402
from myl.engine.game import GameError  # noqa: E402
from myl.engine.costes import Coste, puede_pagar_accion  # noqa: E402


def oro(g, jugador: int, zona: Zone) -> object:
    return colocar(g, jugador, definicion_libre(g, CardType.ORO).numero, zona)


class EntradasYAntiguedad(unittest.TestCase):
    def test_registra_entradas_a_lineas_reserva_y_oro_pagado_sin_reiniciar(self):
        g = partida(6701)
        st = g.state
        turno = st.turno

        al = aliado(g, 0, zona=Zone.MANO, fuerza=3)
        entrada_observada = []
        callback_original = st._callback_entrada_juego

        def observar_entrada(inst):
            entrada_observada.append(inst.turno_entrada_juego)
            if callback_original is not None:
                callback_original(inst)

        st._callback_entrada_juego = observar_entrada
        st.mover(al, Zone.LINEA_DEFENSA, razon="fixture_entrada")
        st._callback_entrada_juego = callback_original
        self.assertEqual(al.turno_entrada_juego, turno)
        self.assertEqual(entrada_observada, [turno])

        t = next(c for c in relleno(g, 0, Zone.MANO, 1, CardType.TOTEM))
        st.mover(t, Zone.LINEA_APOYO, razon="fixture_entrada")
        self.assertEqual(t.turno_entrada_juego, turno)

        oro_reserva = oro(g, 0, Zone.MANO)
        st.mover(oro_reserva, Zone.RESERVA_ORO, razon="fixture_entrada")
        self.assertEqual(oro_reserva.turno_entrada_juego, turno)

        oro_pagado = oro(g, 0, Zone.MANO)
        st.mover(oro_pagado, Zone.ORO_PAGADO, razon="fixture_entrada")
        self.assertEqual(oro_pagado.turno_entrada_juego, turno)

        al.turno_entrada_juego = turno - 1
        st.mover(al, Zone.LINEA_ATAQUE, razon="movimiento_interno")
        self.assertEqual(al.turno_entrada_juego, turno - 1)

    def test_oro_convertido_respeta_antiguedad_y_furia(self):
        g = partida(6702)
        st = g.state
        objetivo = oro(g, 0, Zone.MANO)
        st.mover(objetivo, Zone.RESERVA_ORO, razon="entrada_oro")
        convertir(g, 0, carta=objetivo.uid, a="aliado")
        self.assertEqual(objetivo.turno_entrada_juego, st.turno)
        with self.assertRaises(GameError):
            g._declarar_ataque([objetivo.uid])

        g = partida(6706)
        st = g.state
        objetivo = oro(g, 0, Zone.MANO)
        st.turno -= 1
        st.mover(objetivo, Zone.RESERVA_ORO, razon="entrada_oro_anterior")
        st.turno += 1
        convertir(g, 0, carta=objetivo.uid, a="aliado")
        self.assertEqual(objetivo.turno_entrada_juego, st.turno - 1)
        g._declarar_ataque([objetivo.uid])
        self.assertIs(objetivo.zona, Zone.LINEA_ATAQUE)

        g = partida(6703)
        st = g.state
        objetivo = oro(g, 0, Zone.MANO)
        st.mover(objetivo, Zone.RESERVA_ORO, razon="entrada_oro")
        fuente_furia = aliado(g, 0, zona=Zone.LINEA_DEFENSA, fuerza=3)
        declarar_aura(g, fuente_furia,
                      [{"tipo": "keyword", "keyword": "furia"}])
        convertir(g, 0, carta=objetivo.uid, a="aliado")
        self.assertEqual(objetivo.turno_entrada_juego, st.turno)
        self.assertTrue(g.es_con_furia(objetivo))
        g._declarar_ataque([objetivo.uid])
        self.assertIs(objetivo.zona, Zone.LINEA_ATAQUE)

    def test_convertir_no_es_nueva_entrada_ni_consume_el_reemplazo_193(self):
        g = partida(6704)
        st = g.state
        objetivo = oro(g, 0, Zone.RESERVA_ORO)
        st.registrar_entrada_sin_habilidad(
            controlador=0, tipos=(CardType.ALIADO,), fuente=None,
            jugador=0,
        )
        pendientes = list(st.entradas_sin_habilidad)
        st.log.clear()

        convertir(g, 0, carta=objetivo.uid, a="aliado")

        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(st.entradas_sin_habilidad, pendientes)
        self.assertFalse(C.silenciada(g, objetivo))
        self.assertEqual(eventos(g, "entra_sin_habilidad"), [])
        self.assertEqual(eventos(g, "etb"), [])
        self.assertEqual(eventos(g, "etb_efecto"), [])

    def test_filtro_sin_habilidad_en_coste_consultivo_es_puro(self):
        g = partida(6705)
        st = g.state
        defn = next(d for d in DB.by_type(CardType.ORO)
                    if d.habilidad.strip())
        objetivo = colocar(g, 0, defn.numero, Zone.MANO)
        fuente = aliado(g, 1, fuerza=3)
        st.agregar_efecto_temporal(
            fuente, EFECTO_SILENCIO_NOMBRE, fuente=fuente.uid,
            expiracion=EXP_PERMANENTE, nombre=st.nombre_de(objetivo),
        )
        coste = Coste(
            accion="descartar", n=1, filtro="sin_habilidad",
            seleccion=(objetivo.uid,), texto="Descarta una carta sin habilidad",
        )
        before = (len(st.log.events), g.rng.getstate(), st.rng.getstate(),
                  tuple(tuple(c.uid for c in st.jugadores[j].mano)
                        for j in (0, 1)))

        pagable, _ = puede_pagar_accion(g, 0, coste)

        after = (len(st.log.events), g.rng.getstate(), st.rng.getstate(),
                 tuple(tuple(c.uid for c in st.jugadores[j].mano)
                       for j in (0, 1)))
        self.assertTrue(pagable)
        self.assertEqual(after, before)


class SaleDelCombatePorConversion(unittest.TestCase):
    def _preparar_combate(self, seed: int):
        g = partida(seed)
        st = g.state
        st.turno_de = st.activo = 0
        st.inactivo = 1
        atacante = aliado(g, 0, zona=Zone.LINEA_ATAQUE, fuerza=4)
        bloqueador = aliado(g, 1, zona=Zone.LINEA_DEFENSA, fuerza=2)
        atacante.turno_entrada_juego = st.turno - 1
        bloqueador.turno_entrada_juego = st.turno - 1
        g.atacantes = [atacante.uid]
        g.bloqueos = {bloqueador.uid: atacante.uid}
        relleno(g, 1, Zone.CASTILLO, 8, CardType.ALIADO)
        return g, atacante, bloqueador

    def _cp073(self, g):
        return [e for e in g.state.log.events
                if e.tipo == "criterio_provisional_aplicado"
                and e.datos.get("criterio") == "CP-073"]

    def _assert_cp073_solo_auditoria(self, g):
        aviso = self._cp073(g)[0]
        self.assertTrue(aviso.datos.get("solo_auditoria"))
        self.assertEqual(aviso.destinatarios_privados, ())
        self.assertEqual(aviso.datos.get("destinatarios"), [])
        for vista in (g.eventos_publicos(), g.eventos_para(0), g.eventos_para(1)):
            self.assertFalse(any(
                evento["tipo"] == "criterio_provisional_aplicado"
                and evento.get("criterio") == "CP-073"
                for evento in vista
            ))

    def test_atacante_convertido_sale_y_no_hace_dano_ni_es_destruido(self):
        g, atacante, bloqueador = self._preparar_combate(6711)
        castillo_antes = list(g.state.jugadores[1].castillo)

        convertir(g, 1, carta=atacante.uid, a="oro")

        self.assertIs(atacante.zona, Zone.RESERVA_ORO)
        self.assertNotIn(atacante.uid, g.atacantes)
        self.assertNotIn(bloqueador.uid, g.bloqueos)
        self.assertEqual(len(self._cp073(g)), 1)
        self._assert_cp073_solo_auditoria(g)
        g._asignar_dano()
        self.assertEqual(list(g.state.jugadores[1].castillo), castillo_antes)
        plan = eventos(g, "plan_dano")[-1].datos
        self.assertEqual(plan.get("detalle"), [])
        self.assertIs(atacante.zona, Zone.RESERVA_ORO)

    def test_bloqueador_convertido_deja_al_atacante_hacer_dano_completo(self):
        g, atacante, bloqueador = self._preparar_combate(6712)

        convertir(g, 0, carta=bloqueador.uid, a="totem")

        self.assertIs(bloqueador.zona, Zone.LINEA_APOYO)
        self.assertNotIn(bloqueador.uid, g.bloqueos)
        self.assertIn(atacante.uid, g.atacantes)
        self.assertEqual(len(self._cp073(g)), 1)
        self._assert_cp073_solo_auditoria(g)
        g._asignar_dano()
        plan = eventos(g, "plan_dano")[-1].datos
        self.assertEqual(plan["detalle"], [{
            "atacante": atacante.uid, "fuerza": 4,
            "bloqueador": None, "dano": 4,
        }])
        self.assertEqual(len(g.state.jugadores[1].castillo), 4)
        self.assertIs(bloqueador.zona, Zone.LINEA_APOYO)
        self.assertNotIn(atacante, g.state.jugadores[0].cementerio)

    def test_conversion_fuera_del_combate_no_emite_cp073(self):
        g = partida(6713)
        objetivo = aliado(g, 0, fuerza=3)

        convertir(g, 1, carta=objetivo.uid, a="totem")

        self.assertIs(objetivo.zona, Zone.LINEA_APOYO)
        self.assertEqual(self._cp073(g), [])


class LimitesDeConversion(unittest.TestCase):
    def test_convertir_no_vuelve_a_comprobar_el_limite_de_copias(self):
        g = partida(6721)
        primera = colocar(g, 0, 183, Zone.LINEA_DEFENSA)
        segunda = colocar(g, 0, 183, Zone.LINEA_DEFENSA)

        self.assertEqual(convertir(g, 0, carta=primera.uid, a="totem"),
                         [primera.uid])
        self.assertIs(g.state.tipo_efectivo(primera), CardType.TOTEM)
        self.assertEqual(g.state.nombre_de(primera), g.state.nombre_de(segunda))
        self.assertEqual(eventos(g, "convertir_omitida"), [])
        self.assertNotIn(primera, g.state.jugadores[0].cementerio)


class FiltrosEnRutasReales(unittest.TestCase):
    def _oro_habilitado_sin_programa(self, g, jugador, zona):
        d = next(d for d in DB.by_type(CardType.ORO)
                 if d.habilidad.strip())
        return colocar(g, jugador, d.numero, zona)

    def _silenciar_nombre(self, g, objetivo):
        fuente = aliado(g, 1, fuerza=3)
        g.state.agregar_efecto_temporal(
            fuente, EFECTO_SILENCIO_NOMBRE, fuente=fuente.uid,
            expiracion=EXP_PERMANENTE,
            nombre=g.state.nombre_de(objetivo),
        )

    def test_buscar_y_mostrar_aplican_sin_habilidad_por_nombre(self):
        g = partida(6731)
        objetivo = self._oro_habilitado_sin_programa(g, 0, Zone.CASTILLO)
        self._silenciar_nombre(g, objetivo)
        resultado = buscar_castillo(
            g, 0, 1, filtro=F.filtro_por_nombre("sin_habilidad"),
            seleccion=(objetivo.uid,),
        )
        self.assertEqual(resultado["movidas"], [objetivo.uid])
        self.assertIs(objetivo.zona, Zone.MANO)

        g = partida(6732)
        objetivo = self._oro_habilitado_sin_programa(g, 0, Zone.CASTILLO)
        self._silenciar_nombre(g, objetivo)
        resultado = mostrar(
            g, 0, n=1, filtro="sin_habilidad", motivo="filtro_ecl022",
        )
        self.assertEqual(resultado["movidas"], [objetivo.uid])
        self.assertIs(objetivo.zona, Zone.MANO)


if __name__ == "__main__":
    unittest.main()
