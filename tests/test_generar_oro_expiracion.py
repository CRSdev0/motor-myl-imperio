"""Expiración independiente por crédito de Generar Oro."""

from __future__ import annotations

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo
from myl.engine import ActionType, CardDb, Game, TP, Zone
from myl.engine.costes import Coste, CosteNoPagable, pagar_accion
from myl.engine.efectos import generar_oro


DB = CardDb.load()
DURACION_PROXIMO_TURNO = "comienzo_proximo_turno"


def nueva(seed: int = 6811) -> Game:
    game = Game(
        [construir_mazo(DB, seed=seed, nombre="A"),
         construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 7, nombres=("A", "B"),
    )
    while game.pendientes_mul:
        game.aplicar(game.acciones_legales()[0])
    game.auto_avanzar()
    return game


def avanzar_turno(game: Game) -> None:
    """Completa el turno actual usando solo acciones legales de la partida."""
    st = game.state
    turno_inicial = st.turno
    for _ in range(64):
        if st.turno != turno_inicial:
            return
        requiere_descartar = (
            st.tp is TP.DESCARTE_POR_LIMITE
            and st.exceso_mano(st.turno_de) > 0
        )
        if (not requiere_descartar
                and st.tp in (TP.INICIO_DE_TURNO, TP.INICIO_DE_VIGILIA,
                              TP.INICIO_FASE_FINAL, TP.FIN_DE_TURNO,
                              TP.ROBAR_Y_LIMITE, TP.DESCARTE_POR_LIMITE)):
            game.auto_avanzar()
            if st.turno != turno_inicial:
                return
            if st.tp in (TP.INICIO_DE_TURNO, TP.INICIO_DE_VIGILIA,
                         TP.INICIO_FASE_FINAL, TP.FIN_DE_TURNO,
                         TP.ROBAR_Y_LIMITE):
                continue

        acciones = game.acciones_legales()
        if not acciones:
            raise AssertionError(f"sin acciones en {st.tp.name}")
        preferidas = {
            TP.PONER_ORO: ActionType.CERRAR_VENTANA_ORO,
            TP.VIGILIA_LIBRE: ActionType.OMITIR_BATALLA,
        }
        tipo = preferidas.get(st.tp)
        accion = next((a for a in acciones if a.tipo is tipo), None) if tipo else None
        if accion is None:
            accion = acciones[0]
        game.aplicar(accion)
        game.auto_avanzar()
    raise AssertionError("el turno no avanzó dentro del límite de pasos")


def generar_siguiente(game: Game, jugador: int, cantidad: int = 1, *, filtro="Aliados"):
    return game.state.generar_oro_virtual(
        jugador, cantidad, filtro=filtro,
        duracion=DURACION_PROXIMO_TURNO,
    )


class TestExpiracionGenerarOro(unittest.TestCase):
    def test_fin_turno_expira_creditos_de_ambos_jugadores(self):
        game = nueva()
        activo = game.state.turno_de
        rival = game.rival(activo)
        game.state.generar_oro_virtual(activo, 2)
        game.state.generar_oro_virtual(rival, 3, filtro="Armas")

        avanzar_turno(game)

        self.assertEqual(game.state.jugadores[activo].oro_virtual, 0)
        self.assertEqual(game.state.jugadores[rival].oro_virtual, 0)
        eventos = [e for e in game.state.log.events
                   if e.tipo == "oro_virtual_expira"]
        self.assertEqual({e.jugador for e in eventos}, {activo, rival})
        self.assertEqual(sum(e.datos["perdidos"] for e in eventos), 5)

    def test_duracion_especial_generada_en_turno_propio_sobrevive_hasta_inicio_propio(self):
        game = nueva()
        jugador = game.state.turno_de
        self.assertEqual(
            generar_oro(game, jugador, 2, duracion=DURACION_PROXIMO_TURNO),
            2,
        )
        credito, = game.state.jugadores[jugador].creditos_oro_virtual

        avanzar_turno(game)
        self.assertEqual(game.state.turno_de, game.rival(jugador))
        self.assertEqual(game.state.jugadores[jugador].oro_virtual, 2)
        self.assertEqual(credito.restriccion.compatible("Aliados"), True)

        avanzar_turno(game)
        self.assertEqual(game.state.turno_de, jugador)
        self.assertEqual(game.state.jugadores[jugador].oro_virtual, 0)
        expiracion, = [e for e in game.state.log.events
                       if e.tipo == "oro_virtual_expira"
                       and e.jugador == jugador]
        self.assertEqual(expiracion.datos["perdidos"], 2)

    def test_credito_generado_durante_turno_rival_vence_en_proximo_inicio_beneficiario(self):
        game = nueva()
        beneficiario = game.state.turno_de
        avanzar_turno(game)
        self.assertEqual(game.state.turno_de, game.rival(beneficiario))
        generar_siguiente(game, beneficiario, 1)

        avanzar_turno(game)

        self.assertEqual(game.state.turno_de, beneficiario)
        self.assertEqual(game.state.jugadores[beneficiario].oro_virtual, 0)

    def test_duraciones_ordinaria_y_especial_coexisten_y_vencen_por_separado(self):
        game = nueva()
        jugador = game.state.turno_de
        game.state.generar_oro_virtual(jugador, 1, filtro="Aliados")
        generar_siguiente(game, jugador, 2)
        antes = {c.duracion: c.identificador
                 for c in game.state.jugadores[jugador].creditos_oro_virtual}

        avanzar_turno(game)

        lotes = game.state.jugadores[jugador].creditos_oro_virtual
        self.assertEqual([(c.identificador, c.cantidad) for c in lotes],
                         [(antes[DURACION_PROXIMO_TURNO], 2)])

    def test_creditos_de_varios_beneficiarios_expiran_en_sus_propios_inicios(self):
        game = nueva()
        primero = game.state.turno_de
        segundo = game.rival(primero)
        generar_siguiente(game, primero)
        generar_siguiente(game, segundo)

        avanzar_turno(game)
        self.assertEqual(game.state.turno_de, segundo)
        self.assertEqual(game.state.jugadores[primero].oro_virtual, 1)
        self.assertEqual(game.state.jugadores[segundo].oro_virtual, 0)

        avanzar_turno(game)
        self.assertEqual(game.state.turno_de, primero)
        self.assertEqual(game.state.jugadores[primero].oro_virtual, 0)

    def test_credito_generado_durante_agrupacion_no_vence_retroactivamente(self):
        game = nueva()
        beneficiario = game.state.turno_de
        generar_siguiente(game, beneficiario)
        previo, = game.state.jugadores[beneficiario].creditos_oro_virtual
        agrupar_original = game.state.agrupar
        generado_en_agrupacion = []

        def agrupar_con_generacion(jugador):
            agrupar_original(jugador)
            if jugador == beneficiario and not generado_en_agrupacion:
                generar_siguiente(game, jugador)
                generado_en_agrupacion.append(
                    game.state.jugadores[jugador].creditos_oro_virtual[-1]
                )

        game.state.agrupar = agrupar_con_generacion
        avanzar_turno(game)
        avanzar_turno(game)

        estado = game.state.jugadores[beneficiario]
        self.assertEqual(game.state.turno_de, beneficiario)
        self.assertEqual([c.identificador for c in estado.creditos_oro_virtual],
                         [generado_en_agrupacion[0].identificador])
        self.assertNotEqual(generado_en_agrupacion[0].identificador,
                            previo.identificador)
        self.assertEqual(generado_en_agrupacion[0].inicio_turno_vencimiento,
                         estado.inicios_turno + 1)

        avanzar_turno(game)
        avanzar_turno(game)
        self.assertEqual(estado.oro_virtual, 0)

    def test_consumo_parcial_expira_solo_el_saldo_restante(self):
        game = nueva()
        jugador = game.state.turno_de
        game.state.jugadores[jugador].reserva_oro.clear()
        generar_siguiente(game, jugador, 2)
        pagar_accion(game, jugador, Coste(oro=1, n=0), filtro_oro="Aliados")
        credito, = game.state.jugadores[jugador].creditos_oro_virtual
        self.assertEqual(credito.cantidad, 1)

        avanzar_turno(game)
        avanzar_turno(game)

        self.assertEqual(game.state.jugadores[jugador].oro_virtual, 0)
        expiracion, = [e for e in game.state.log.events
                       if e.tipo == "oro_virtual_expira"
                       and e.jugador == jugador]
        self.assertEqual(expiracion.datos["perdidos"], 1)
        self.assertEqual(expiracion.datos["creditos"][0]["credito_id"],
                         credito.identificador)

    def test_credito_totalmente_consumido_no_expira_por_segunda_vez(self):
        game = nueva()
        jugador = game.state.turno_de
        game.state.jugadores[jugador].reserva_oro.clear()
        generar_siguiente(game, jugador)
        pagar_accion(game, jugador, Coste(oro=1, n=0), filtro_oro="Aliados")

        avanzar_turno(game)
        avanzar_turno(game)

        expiraciones = [e for e in game.state.log.events
                        if e.tipo == "oro_virtual_expira"
                        and e.jugador == jugador]
        self.assertEqual(expiraciones, [])

    def test_restriccion_sigue_activa_entre_turnos(self):
        game = nueva()
        jugador = game.state.turno_de
        game.state.jugadores[jugador].reserva_oro.clear()
        generar_siguiente(game, jugador, filtro="Aliados")

        avanzar_turno(game)

        self.assertTrue(game.puede_pagar(jugador, 1, "Aliados"))
        self.assertFalse(game.puede_pagar(jugador, 1, "Armas"))
        credito, = game.state.jugadores[jugador].creditos_oro_virtual
        self.assertEqual(credito.restriccion.tipos, ("Aliados",))

    def test_veto_a_generar_no_elimina_creditos_existentes(self):
        game = nueva()
        jugador = game.state.turno_de
        generar_siguiente(game, jugador, 2)
        antes = tuple(game.state.jugadores[jugador].creditos_oro_virtual)
        game.prohibe_generar_oro = lambda _jugador: (True, "veto de prueba")

        generar_oro(game, jugador, 1, duracion=DURACION_PROXIMO_TURNO)

        self.assertEqual(tuple(game.state.jugadores[jugador].creditos_oro_virtual),
                         antes)

    def test_duracion_invalida_es_atomica(self):
        game = nueva()
        jugador = game.state.turno_de
        antes = (
            tuple(game.state.jugadores[jugador].creditos_oro_virtual),
            tuple(game.state.log.events), game.rng.getstate(),
            game.state.rng.getstate(),
        )
        for duracion in (None, "hasta_comienzo_proximo_turno",
                         "fin_turno,comienzo_proximo_turno", "inmediato"):
            with self.subTest(duracion=duracion):
                with self.assertRaises((TypeError, ValueError)):
                    generar_oro(game, jugador, 1, duracion=duracion)
                despues = (
                    tuple(game.state.jugadores[jugador].creditos_oro_virtual),
                    tuple(game.state.log.events), game.rng.getstate(),
                    game.state.rng.getstate(),
                )
                self.assertEqual(despues, antes)

    def test_metadatos_de_duracion_contradictorios_no_agregan_credito(self):
        game = nueva()
        jugador = game.state.jugadores[game.state.turno_de]
        antes = (tuple(jugador.creditos_oro_virtual),
                 jugador._siguiente_credito_oro_virtual)

        with self.assertRaises(ValueError):
            jugador.agregar_credito_oro_virtual(
                1, "", duracion="fin_turno", turno_generacion=game.state.turno,
                inicio_turno_vencimiento=jugador.inicios_turno + 1,
            )
        with self.assertRaises(ValueError):
            jugador.agregar_credito_oro_virtual(
                1, "", duracion=DURACION_PROXIMO_TURNO,
                turno_generacion=game.state.turno,
            )

        despues = (tuple(jugador.creditos_oro_virtual),
                   jugador._siguiente_credito_oro_virtual)
        self.assertEqual(despues, antes)

    def test_creditos_equivalentes_mismo_vencimiento_no_piden_eleccion(self):
        game = nueva()
        jugador = game.state.turno_de
        game.state.jugadores[jugador].reserva_oro.clear()
        generar_siguiente(game, jugador)
        primero, = game.state.jugadores[jugador].creditos_oro_virtual

        avanzar_turno(game)
        generar_siguiente(game, jugador)
        segundo = game.state.jugadores[jugador].creditos_oro_virtual[-1]

        plan = game.state.jugadores[jugador].planificar_consumo_oro_virtual(
            1, filtro="Aliados",
        )
        self.assertFalse(plan.requiere_eleccion)
        self.assertTrue(plan.consumible, plan.motivo)
        self.assertEqual(plan.asignaciones, ((primero.identificador, 1),))
        self.assertEqual(primero.inicio_turno_vencimiento,
                         segundo.inicio_turno_vencimiento)

    def test_vencimientos_distintos_requieren_eleccion_estrategica(self):
        game = nueva()
        jugador = game.state.turno_de
        game.state.jugadores[jugador].reserva_oro.clear()
        game.state.generar_oro_virtual(jugador, 1, filtro="Aliados")
        generar_siguiente(game, jugador)

        plan = game.state.jugadores[jugador].planificar_consumo_oro_virtual(
            1, filtro="Aliados",
        )
        self.assertTrue(plan.requiere_eleccion)
        antes = game.state.jugadores[jugador].oro_virtual
        with self.assertRaises(CosteNoPagable):
            pagar_accion(game, jugador, Coste(oro=1, n=0),
                         filtro_oro="Aliados")
        self.assertEqual(game.state.jugadores[jugador].oro_virtual, antes)

    def test_plan_con_id_expirado_no_cobra_ni_sustituye(self):
        game = nueva()
        jugador = game.state.turno_de
        estado = game.state.jugadores[jugador]
        estado.reserva_oro.clear()
        oro_fisico = game.state.oro_de_prueba(jugador)
        generar_siguiente(game, jugador)
        credito, = estado.creditos_oro_virtual
        avanzar_turno(game)
        avanzar_turno(game)
        self.assertEqual(estado.oro_virtual, 0)
        before = tuple(game.state.log.events)

        with self.assertRaises(CosteNoPagable):
            pagar_accion(
                game, jugador,
                Coste(oro=1, n=0,
                      seleccion_oro_virtual=((credito.identificador, 1),)),
                filtro_oro="Aliados",
            )

        self.assertEqual(estado.oro_virtual, 0)
        self.assertEqual(tuple(game.state.log.events), before)
        self.assertIs(oro_fisico.zona, Zone.RESERVA_ORO)

    def test_credito_es_pagable_antes_y_no_despues_del_vencimiento(self):
        game = nueva()
        jugador = game.state.turno_de
        game.state.jugadores[jugador].reserva_oro.clear()
        generar_siguiente(game, jugador)
        self.assertTrue(game.puede_pagar(jugador, 1, "Aliados"))
        pagar_accion(game, jugador, Coste(oro=1, n=0), filtro_oro="Aliados")
        self.assertEqual(game.state.jugadores[jugador].oro_virtual, 0)

        generar_siguiente(game, jugador)
        avanzar_turno(game)
        avanzar_turno(game)
        self.assertFalse(game.puede_pagar(jugador, 1, "Aliados"))


if __name__ == "__main__":
    unittest.main()
