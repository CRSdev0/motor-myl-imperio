"""Regresiones de la etapa 5: Armas y Oros puestos en juego por efectos."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.engine import Action, CardType, Zone  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402
from myl.engine.continuas import _Declaracion  # noqa: E402
from myl.engine.efectos import (  # noqa: E402
    EFECTOS, ErrorDeEfecto, aplicar_programa, poner_en_juego,
    poner_en_oro_pagado,
)
from myl.engine.elecciones import TipoEleccion  # noqa: E402
from tests.test_poner_en_juego import (  # noqa: E402
    DB, agregar_etb, definicion, eventos, eventos_vista, nueva, poner,
    snapshot,
)


def crear(game, tipo, owner, zona, *, tenedor=None, controller=None,
          sin_habilidad=True):
    d = definicion(tipo, game, sin_habilidad=sin_habilidad)
    return poner(game, d, owner, zona, tenedor=tenedor, controller=controller)


def prohibir_portar(game, fuente):
    game.restricciones_declaradas[fuente.def_id] = [_Declaracion(
        clave=f"fixture:no_portar:{fuente.uid}",
        texto="No puede portar Armas.",
        objetivo="aliados",
        prohibe="portar_arma",
    )]


class PonerEnJuegoEtapa5(unittest.TestCase):
    def test_01_arma_explicita_desde_mano_se_anexa_sin_jugarse(self):
        game = nueva()
        portador = crear(game, CardType.ALIADO, 0, Zone.LINEA_DEFENSA)
        arma = crear(game, CardType.ARMA, 0, Zone.MANO)
        cuota = game.state.jugadores[0].oro_puesto_este_turno

        resultado = poner_en_juego(
            game, 0, carta=arma, desde="mano", portador=portador.uid,
        )

        self.assertEqual(resultado["movidas"], [arma.uid])
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertEqual((arma.owner, arma.controller), (0, 0))
        self.assertEqual(portador.armas, [arma.uid])
        self.assertFalse(eventos(game, "carta_jugada"))
        self.assertEqual(game.state.jugadores[0].oro_puesto_este_turno, cuota)

    def test_02_arma_con_unico_portador_legal_no_elige_al_azar(self):
        game = nueva()
        portador = crear(game, CardType.ALIADO, 0, Zone.LINEA_DEFENSA)
        arma = crear(game, CardType.ARMA, 0, Zone.CEMENTERIO)
        agregar_etb(game, arma, [{"v": "generar_oro", "n": 1}])
        rng = game.rng.getstate()

        resultado = poner_en_juego(game, 0, carta=arma, desde="cementerio")

        self.assertEqual(resultado["movidas"], [arma.uid])
        self.assertEqual(portador.armas, [arma.uid])
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)
        self.assertEqual(len(eventos(game, "etb_dispara")), 1)
        self.assertEqual(game.rng.getstate(), rng)

    def test_03_varios_portadores_abren_eleccion_y_no_cambian_actor_exterior(self):
        game = nueva()
        p0 = crear(game, CardType.ALIADO, 0, Zone.LINEA_DEFENSA)
        p1 = crear(game, CardType.ALIADO, 0, Zone.LINEA_ATAQUE)
        arma = crear(game, CardType.ARMA, 0, Zone.MANO)
        resultado = aplicar_programa(game, [
            {"v": "poner_en_juego", "carta": arma, "desde": "mano"},
            {"v": "generar_oro", "n": 1},
        ], 0, fuente=p1)

        self.assertEqual(resultado["pendientes"][0].tipo, TipoEleccion.CARTAS)
        pendiente = game.elecciones[0]
        self.assertEqual(set(pendiente.candidatos), {p0.uid, p1.uid})
        self.assertIs(arma.zona, Zone.MANO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        game.aplicar(Action.elegir_cartas((p1.uid,)))
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertEqual(p1.armas, [arma.uid])
        self.assertEqual(p0.armas, [])
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)

    def test_04_sin_portador_legal_inicial_arma_permanece_sin_etb(self):
        for jugador in (0, 1):
            with self.subTest(jugador=jugador):
                game = nueva()
                arma = crear(game, CardType.ARMA, jugador, Zone.MANO)
                agregar_etb(game, arma, [{"v": "generar_oro", "n": 2}])
                before = snapshot(game)

                resultado = poner_en_juego(
                    game, jugador, carta=arma, desde="mano",
                )

                self.assertEqual(resultado["movidas"], [])
                self.assertIs(arma.zona, Zone.MANO)
                self.assertEqual(
                    game.state.jugadores[jugador].oro_virtual, 0,
                )
                self.assertEqual(before, snapshot(game))

    def test_05_oro_desde_mano_va_a_reserva_sin_jugada_ni_cuota(self):
        game = nueva()
        oro = crear(game, CardType.ORO, 0, Zone.MANO)
        agregar_etb(game, oro, [{"v": "generar_oro", "n": 1}])

        resultado = poner_en_juego(game, 0, carta=oro, desde="mano")

        self.assertEqual(resultado["movidas"], [oro.uid])
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual((oro.owner, oro.controller), (0, 0))
        self.assertFalse(game.state.jugadores[0].oro_puesto_este_turno)
        self.assertFalse(eventos(game, "carta_jugada"))
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)

    def test_06_oro_de_owner_distinto_va_a_reserva_del_destinatario(self):
        game = nueva()
        oro = crear(game, CardType.ORO, 1, Zone.CEMENTERIO)

        resultado = poner_en_juego(
            game, 0, carta=oro, desde="cementerio_rival", destinatario=1,
        )

        self.assertEqual(resultado["movidas"], [oro.uid])
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual((oro.owner, oro.controller), (1, 1))

    def test_07_oro_pagado_expreso_reutiliza_verbo_y_no_consume_cuota(self):
        game = nueva()
        oro = crear(game, CardType.ORO, 0, Zone.MANO)

        resultado = poner_en_oro_pagado(game, 0, carta=oro, desde="mano")

        self.assertTrue(resultado["puesta"])
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertFalse(game.state.jugadores[0].oro_puesto_este_turno)
        self.assertFalse(eventos(game, "carta_jugada"))

    def test_08_oro_sin_habilidades_no_se_convierte_y_tipo_se_conserva(self):
        game = nueva()
        oro = crear(game, CardType.ORO, 0, Zone.DESTIERRO)
        flags = oro.texto_flags

        resultado = poner_en_juego(game, 0, carta=oro.uid, desde=Zone.DESTIERRO)

        self.assertEqual(resultado["movidas"], [oro.uid])
        self.assertIs(game.db.get(oro.def_id).tipo, CardType.ORO)
        self.assertEqual(oro.texto_flags, flags)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)

    def test_09_arma_desde_castillo_cementerio_y_destierro_conserva_destinatario(self):
        for zona, desde in (
            (Zone.CASTILLO, "castillo_rival"),
            (Zone.CEMENTERIO, "cementerio_rival"),
            (Zone.DESTIERRO, "destierro_rival"),
        ):
            with self.subTest(origen=zona.value):
                game = nueva()
                portador = crear(
                    game, CardType.ALIADO, 1, Zone.LINEA_ATAQUE,
                    tenedor=0, controller=0,
                )
                arma = crear(game, CardType.ARMA, 1, zona, tenedor=1)
                resto_castillo = None
                if zona is Zone.CASTILLO:
                    resto_castillo = crear(
                        game, CardType.TOTEM, 1, Zone.CASTILLO,
                    )
                    rng = game.rng.getstate()
                resultado = poner_en_juego(
                    game, 0, carta=arma, desde=desde,
                    destinatario=0, portador=portador.uid,
                )
                self.assertEqual(resultado["entrantes"], [arma.uid])
                self.assertIs(arma.zona, Zone.LINEA_APOYO)
                self.assertEqual((arma.owner, arma.controller), (1, 0))
                self.assertEqual(portador.armas, [arma.uid])
                if resto_castillo is not None:
                    self.assertEqual(
                        list(game.state.jugadores[1].castillo), [resto_castillo],
                    )
                    self.assertEqual(game.rng.getstate(), rng)

    def test_10_armas_de_ambos_jugadores_y_portador_en_ataque(self):
        game = nueva()
        portador = crear(game, CardType.ALIADO, 1, Zone.LINEA_ATAQUE,
                         tenedor=1, controller=1)
        arma = crear(game, CardType.ARMA, 0, Zone.MANO)
        resultado = poner_en_juego(
            game, 1, carta=arma.uid, desde="mano_rival",
            destinatario=1, portador=portador.uid,
        )
        self.assertEqual(resultado["movidas"], [arma.uid])
        self.assertEqual((arma.owner, arma.controller), (0, 1))
        self.assertEqual(portador.armas, [arma.uid])
        self.assertIs(arma.zona, Zone.LINEA_APOYO)

    def test_11_dos_armas_compiten_y_el_elector_decide_sin_prioridad_de_seleccion(self):
        game = nueva()
        portador = crear(game, CardType.ALIADO, 0, Zone.LINEA_DEFENSA)
        w1 = crear(game, CardType.ARMA, 0, Zone.MANO)
        w2 = crear(game, CardType.ARMA, 1, Zone.MANO, tenedor=0)
        agregar_etb(game, w1, [{"v": "generar_oro", "n": 2}])
        agregar_etb(game, w2, [{"v": "generar_oro", "n": 4}])
        resultado = poner_en_juego(
            game, 0, n=2, desde="mano", seleccion=(w2.uid, w1.uid),
            portador=portador.uid,
        )
        self.assertEqual(resultado["estado"], "pendiente_cupo_portador")
        self.assertEqual(set(game.elecciones[0].candidatos), {w1.uid, w2.uid})
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        game.aplicar(Action.elegir_cartas((w2.uid,)))
        self.assertIs(w2.zona, Zone.LINEA_APOYO)
        self.assertIs(w1.zona, Zone.CEMENTERIO)
        self.assertEqual(portador.armas, [w2.uid])
        self.assertEqual(game.state.jugadores[0].oro_virtual, 4)
        self.assertEqual(eventos(game, "etb_resuelto"), [])

    def test_12_aliado_y_arma_del_mismo_lote_no_crean_portador_futuro(self):
        for jugador in (0, 1):
            for seleccion in (("P", "W"), ("W", "P")):
                for designar_futuro in (False, True):
                    with self.subTest(
                        jugador=jugador, seleccion=seleccion,
                        designar_futuro=designar_futuro,
                    ):
                        game = nueva()
                        portador = crear(
                            game, CardType.ALIADO, jugador, Zone.MANO,
                        )
                        arma = crear(
                            game, CardType.ARMA, jugador, Zone.MANO,
                        )
                        agregar_etb(
                            game, portador,
                            [{"v": "generar_oro", "n": 2}],
                        )
                        agregar_etb(
                            game, arma,
                            [{"v": "generar_oro", "n": 3}],
                        )
                        elegidas = tuple(
                            portador.uid if simbolo == "P" else arma.uid
                            for simbolo in seleccion
                        )
                        params = {
                            "n": 2, "desde": "mano",
                            "seleccion": elegidas,
                        }
                        if designar_futuro:
                            params["portador"] = portador.uid
                        rng = game.rng.getstate()

                        resultado = aplicar_programa(game, [
                            {"v": "poner_en_juego", **params},
                            {"v": "generar_oro", "n": 5},
                        ], jugador)

                        puesta = next(
                            hecho["poner_en_juego"]
                            for hecho in resultado["hechos"]
                            if "poner_en_juego" in hecho
                        )
                        self.assertEqual(puesta["movidas"], [portador.uid])
                        self.assertEqual(puesta["entrantes"], [portador.uid])
                        self.assertEqual(puesta["desviadas"], [])
                        self.assertEqual(puesta["sin_portador"], [arma.uid])
                        self.assertIs(portador.zona, Zone.LINEA_DEFENSA)
                        self.assertIs(arma.zona, Zone.MANO)
                        self.assertEqual((portador.owner, portador.controller),
                                         (jugador, jugador))
                        self.assertEqual((arma.owner, arma.controller),
                                         (jugador, None))
                        self.assertEqual(portador.armas, [])
                        self.assertEqual(game.state.jugadores[jugador].oro_virtual, 7)
                        self.assertEqual(len(eventos(game, "etb_dispara")), 1)
                        movidas_arma = [
                            evento for evento in eventos(game, "mover")
                            if evento.datos.get("carta") == arma.uid
                        ]
                        self.assertEqual(movidas_arma, [])
                        self.assertFalse(eventos(game, "carta_jugada"))
                        self.assertEqual(game.rng.getstate(), rng)
                        vista_oponente = eventos_vista(game, 1 - jugador)
                        self.assertNotIn(
                            f"carta={arma.uid}", repr(vista_oponente),
                        )

    def test_13_lote_mixto_coloca_armas_y_oro_en_sus_destinos(self):
        game = nueva()
        portador = crear(game, CardType.ALIADO, 1, Zone.LINEA_DEFENSA,
                         tenedor=1, controller=1)
        aliada = crear(game, CardType.ALIADO, 0, Zone.MANO)
        arma = crear(game, CardType.ARMA, 0, Zone.DESTIERRO)
        oro = crear(game, CardType.ORO, 1, Zone.MANO, tenedor=0)
        resultado = poner_en_juego(
            game, 0, n=3, desde=("mano", "destierro"),
            seleccion=(aliada.uid, arma.uid, oro.uid),
            alcance="propio", destinatario=1, portador=portador.uid,
        )
        self.assertEqual(set(resultado["entrantes"]),
                         {aliada.uid, arma.uid, oro.uid})
        self.assertEqual((aliada.zona, arma.zona, oro.zona), (
            Zone.LINEA_DEFENSA, Zone.LINEA_APOYO, Zone.RESERVA_ORO,
        ))
        self.assertEqual(portador.armas, [arma.uid])
        # Este caso verifica destinos y movimiento del lote. La resolución de
        # ETB y sus elecciones simultáneas se cubren en el coordinador común.
        self.assertEqual(game.state.jugadores[1].oro_virtual, 0)

    def test_14_portador_que_pierde_control_o_capacidad_desvia_arma(self):
        for perdida in ("control", "capacidad"):
            with self.subTest(perdida=perdida):
                game = nueva()
                portador = crear(game, CardType.ALIADO, 0, Zone.LINEA_DEFENSA)
                q = crear(game, CardType.ALIADO, 0, Zone.LINEA_ATAQUE)
                arma = crear(game, CardType.ARMA, 0, Zone.MANO)
                resultado = poner_en_juego(game, 0, carta=arma, desde="mano")
                self.assertEqual(resultado["estado"], "pendiente_portador")
                if perdida == "control":
                    game.state.mover(
                        portador, Zone.LINEA_ATAQUE,
                        razon="fixture_cambio_control", controlador=1,
                        arrastrar_armas=False,
                    )
                else:
                    otro = crear(game, CardType.ARMA, 1, Zone.CEMENTERIO)
                    portador.armas.append(otro.uid)
                game.aplicar(Action.elegir_cartas((portador.uid,)))
                if perdida == "control":
                    # El control rival ya es un portador legal por la regla
                    # general; el Arma entra y sigue al portador.
                    self.assertIs(arma.zona, Zone.LINEA_APOYO)
                    self.assertEqual(portador.controller, 1)
                    self.assertIn(arma.uid, portador.armas)
                    continue
                self.assertIs(arma.zona, Zone.CEMENTERIO)
                self.assertNotIn(arma.uid, portador.armas)
                self.assertEqual(eventos(game, "etb_resuelto"), [])
                self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
                self.assertNotEqual(q.uid, arma.uid)

    def test_15_prohibicion_de_portar_sobrevenida_desvia_sin_etb(self):
        game = nueva()
        portador = crear(game, CardType.ALIADO, 0, Zone.LINEA_DEFENSA)
        segundo = crear(game, CardType.ALIADO, 0, Zone.LINEA_ATAQUE)
        fuente_restriccion = crear(game, CardType.TOTEM, 0, Zone.LINEA_APOYO)
        arma = crear(game, CardType.ARMA, 0, Zone.MANO)
        agregar_etb(game, arma, [{"v": "generar_oro", "n": 1}])
        resultado = poner_en_juego(game, 0, carta=arma, desde="mano")
        self.assertEqual(resultado["estado"], "pendiente_portador")
        prohibir_portar(game, fuente_restriccion)
        game.aplicar(Action.elegir_cartas((portador.uid,)))
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        self.assertNotEqual(segundo.uid, portador.uid)

    def test_16_copia_nueva_de_portador_no_sustituye_la_capturada(self):
        game = nueva()
        portador = crear(game, CardType.ALIADO, 0, Zone.LINEA_DEFENSA)
        alternativo = crear(game, CardType.ALIADO, 0, Zone.LINEA_ATAQUE)
        arma = crear(game, CardType.ARMA, 0, Zone.MANO)
        resultado = poner_en_juego(game, 0, carta=arma, desde="mano")
        self.assertEqual(resultado["estado"], "pendiente_portador")
        game.state.mover(portador, Zone.CEMENTERIO, razon="fixture_sale")
        game.state.mover(portador, Zone.LINEA_DEFENSA, controlador=0,
                         razon="fixture_reentra")
        with self.assertRaises(ErrorDeEfecto):
            game.aplicar(Action.elegir_cartas((portador.uid,)))
        self.assertIs(arma.zona, Zone.MANO)
        self.assertEqual(alternativo.armas, [])
        self.assertFalse(game.elecciones)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)

    def test_17_defensa_a_ataque_conserva_legalidad_de_portador_en_espera(self):
        game = nueva()
        portador = crear(game, CardType.ALIADO, 0, Zone.LINEA_DEFENSA)
        alternativo = crear(game, CardType.ALIADO, 0, Zone.LINEA_ATAQUE)
        arma = crear(game, CardType.ARMA, 0, Zone.MANO)
        resultado = poner_en_juego(game, 0, carta=arma, desde="mano")
        self.assertEqual(resultado["estado"], "pendiente_portador")
        game.state.mover(portador, Zone.LINEA_ATAQUE,
                         razon="fixture_defensa_a_ataque", controlador=0)
        game.aplicar(Action.elegir_cartas((portador.uid,)))
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertEqual(portador.armas, [arma.uid])
        self.assertEqual(alternativo.armas, [])

    def test_18_uid_de_portador_es_estricta_y_no_muta_en_rechazo(self):
        game = nueva()
        portador = crear(game, CardType.ALIADO, 0, Zone.LINEA_DEFENSA)
        arma = crear(game, CardType.ARMA, 0, Zone.MANO)
        for uid in (True, 1.5, str(portador.uid), 999999,
                    (portador.uid, portador.uid)):
            before = snapshot(game)
            with self.subTest(uid=uid):
                with self.assertRaises(ErrorDeEfecto):
                    poner_en_juego(
                        game, 0, carta=arma.uid, desde="mano", portador=uid,
                    )
                self.assertEqual(snapshot(game), before)

    def test_19_arma_jugandose_bloqueada_sin_pedir_portador(self):
        game = nueva()
        p0 = crear(game, CardType.ALIADO, 0, Zone.LINEA_DEFENSA)
        p1 = crear(game, CardType.ALIADO, 0, Zone.LINEA_ATAQUE)
        arma = crear(game, CardType.ARMA, 0, Zone.MANO)
        arma.jugandose = True
        antes_rng = game.rng.getstate()
        resultado = poner_en_juego(game, 0, carta=arma, desde="mano")
        self.assertEqual(resultado["estado"], "bloqueada")
        self.assertEqual(resultado["bloqueadas"], [arma.uid])
        self.assertIs(arma.zona, Zone.MANO)
        self.assertEqual(game.rng.getstate(), antes_rng)
        self.assertEqual(p0.armas, [])
        self.assertEqual(p1.armas, [])
        self.assertFalse(game.elecciones)

    def test_20_prohibicion_de_entrada_bloquea_arma_y_oro_por_efecto(self):
        game = nueva()
        portador = crear(game, CardType.ALIADO, 0, Zone.LINEA_DEFENSA)
        fuente_restriccion = crear(game, CardType.TOTEM, 0, Zone.LINEA_APOYO)
        from tests.test_poner_en_juego import veto_entrada
        veto_entrada(game, jugador=0, carta=fuente_restriccion)
        arma = crear(game, CardType.ARMA, 0, Zone.MANO)
        oro = crear(game, CardType.ORO, 0, Zone.CEMENTERIO)
        resultado = poner_en_juego(
            game, 0, n=2, desde=("mano", "cementerio"),
            alcance="propio", seleccion=(arma.uid, oro.uid),
            portador=portador.uid,
        )
        self.assertEqual(set(resultado["bloqueadas"]), {arma.uid, oro.uid})
        self.assertIs(arma.zona, Zone.MANO)
        self.assertIs(oro.zona, Zone.CEMENTERIO)
        self.assertEqual(portador.armas, [])
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)

    def test_21_oro_desde_origenes_autorizados_entra_en_reserva_sin_cuota(self):
        for zone, desde in (
            (Zone.MANO, "mano"),
            (Zone.CEMENTERIO, "cementerio"),
            (Zone.DESTIERRO, "destierro"),
            (Zone.CASTILLO, "castillo"),
        ):
            with self.subTest(origen=zone.value):
                game = nueva()
                oro = crear(game, CardType.ORO, 0, zone)
                resto = None
                if zone is Zone.CASTILLO:
                    resto = crear(game, CardType.TOTEM, 0, Zone.CASTILLO)
                cuota = game.state.jugadores[0].oro_puesto_este_turno
                rng = game.rng.getstate()
                resultado = poner_en_juego(
                    game, 0, carta=oro.uid, desde=desde,
                )
                self.assertEqual(resultado["entrantes"], [oro.uid])
                self.assertIs(oro.zona, Zone.RESERVA_ORO)
                self.assertFalse(game.state.jugadores[0].oro_puesto_este_turno)
                self.assertEqual(cuota, game.state.jugadores[0].oro_puesto_este_turno)
                self.assertFalse(eventos(game, "carta_jugada"))
                self.assertEqual(game.rng.getstate(), rng)
                if resto is not None:
                    self.assertEqual(list(game.state.jugadores[0].castillo), [resto])

    def test_22_oro_desde_castillo_que_vacia_castillo_derrota_y_corta_etb(self):
        game = nueva()
        oro = crear(game, CardType.ORO, 0, Zone.CASTILLO)
        agregar_etb(game, oro, [{"v": "generar_oro", "n": 4}])
        resultado = aplicar_programa(game, [
            {"v": "poner_en_juego", "carta": oro.uid, "desde": "castillo"},
            {"v": "generar_oro", "n": 2},
        ], 0)
        self.assertEqual(game.state.ganador, 1)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        self.assertTrue(resultado["abortar"])

    def test_23_oro_pagado_expreso_y_reserva_a_pagado_no_fabrican_otra_entrada(self):
        game = nueva()
        oro = crear(game, CardType.ORO, 0, Zone.MANO)
        agregar_etb(game, oro, [{"v": "generar_oro", "n": 2}])
        resultado = poner_en_oro_pagado(game, 0, carta=oro, desde="mano")
        self.assertTrue(resultado["puesta"])
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 2)
        self.assertFalse(game.state.jugadores[0].oro_puesto_este_turno)

        otro = crear(game, CardType.ORO, 0, Zone.RESERVA_ORO)
        agregar_etb(game, otro, [{"v": "generar_oro", "n": 3}])
        resultado_pagado = poner_en_oro_pagado(
            game, 0, carta=otro, desde="reserva_oro",
        )
        self.assertFalse(resultado_pagado["entra_en_juego"])
        self.assertIs(otro.zona, Zone.ORO_PAGADO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 2)

    def test_24_etb_de_oro_suspende_programa_exterior_y_lo_ejecuta_una_vez(self):
        game = nueva()
        oro = crear(game, CardType.ORO, 0, Zone.CEMENTERIO)
        descartable = crear(game, CardType.TOTEM, 0, Zone.MANO)
        descartable_2 = crear(game, CardType.TOTEM, 0, Zone.MANO)
        agregar_etb(game, oro, [{"v": "descartar", "n": 1}])
        resultado = aplicar_programa(game, [
            {"v": "poner_en_juego", "carta": oro.uid,
             "desde": "cementerio"},
            {"v": "generar_oro", "n": 1},
        ], 0)
        self.assertTrue(resultado["pendientes"])
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)  # ECL-017 Q1: el exterior corre antes que el ETB
        game.aplicar(Action.elegir_cartas((descartable.uid,)))
        self.assertIs(descartable.zona, Zone.CEMENTERIO)
        self.assertIs(descartable_2.zona, Zone.MANO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)

    def test_25_lote_arma_y_aliado_revalida_proteccion_sobrevenida_parcial(self):
        game = nueva()
        portador = crear(game, CardType.ALIADO, 0, Zone.LINEA_DEFENSA)
        arma = crear(game, CardType.ARMA, 0, Zone.MANO)
        agregar_etb(game, arma, [{"v": "generar_oro", "n": 6}])
        aliado = crear(game, CardType.ALIADO, 0, Zone.MANO)
        alternativa = crear(game, CardType.TOTEM, 0, Zone.MANO)
        resultado = poner_en_juego(game, 0, n=2, desde="mano")
        self.assertEqual(resultado["estado"], "pendiente_seleccion")
        arma.jugandose = True
        game.aplicar(Action.elegir_cartas((arma.uid, aliado.uid)))
        self.assertIs(arma.zona, Zone.MANO)
        self.assertTrue(arma.jugandose)
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertIs(alternativa.zona, Zone.MANO)
        self.assertEqual(portador.armas, [])
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)

    def test_26_portador_destinatario_y_controlador_exterior_son_independientes(self):
        game = nueva()
        portador = crear(game, CardType.ALIADO, 1, Zone.LINEA_ATAQUE,
                         tenedor=1, controller=1)
        arma = crear(game, CardType.ARMA, 0, Zone.MANO)
        fuente = crear(game, CardType.TOTEM, 0, Zone.LINEA_APOYO)
        resultado = aplicar_programa(game, [
            {"v": "poner_en_juego", "carta": arma.uid, "desde": "mano",
             "portador": portador.uid, "destinatario": 1},
            {"v": "generar_oro", "n": 1},
        ], 0, fuente=fuente)
        resultado_puesta = next(
            item["poner_en_juego"] for item in resultado["hechos"]
            if "poner_en_juego" in item
        )
        self.assertEqual(resultado_puesta["destinatario"], 1)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)
        self.assertEqual(game.state.jugadores[1].oro_virtual, 0)
        self.assertEqual((arma.owner, arma.controller), (0, 1))
        self.assertEqual(portador.armas, [arma.uid])

    def test_27_identidad_perezosa_se_fija_solo_al_abrir_eleccion_valida(self):
        game = nueva()
        p0 = crear(game, CardType.ALIADO, 0, Zone.LINEA_DEFENSA)
        p1 = crear(game, CardType.ALIADO, 0, Zone.LINEA_ATAQUE)
        arma = crear(game, CardType.ARMA, 0, Zone.MANO)
        self.assertIsNone(arma.identidad_copia)
        resultado = poner_en_juego(game, 0, carta=arma, desde="mano")
        self.assertEqual(resultado["estado"], "pendiente_portador")
        self.assertIsNotNone(arma.identidad_copia)
        self.assertIsNotNone(p0.identidad_copia)
        self.assertIsNotNone(p1.identidad_copia)
        game.aplicar(Action.elegir_cartas((p0.uid,)))
        self.assertIs(arma.zona, Zone.LINEA_APOYO)

    def test_28_oro_protegido_es_bloqueo_sin_cobro_ni_etb(self):
        game = nueva()
        oro = crear(game, CardType.ORO, 0, Zone.MANO)
        agregar_etb(game, oro, [{"v": "generar_oro", "n": 3}])
        oro.jugandose = True
        before_rng = game.rng.getstate()
        resultado = poner_en_juego(game, 0, carta=oro, desde="mano")
        self.assertEqual(resultado["bloqueadas"], [oro.uid])
        self.assertEqual(resultado["entrantes"], [])
        self.assertIs(oro.zona, Zone.MANO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        self.assertEqual(game.rng.getstate(), before_rng)

    def test_29_lote_dos_oro_procesa_ambas_entradas_antes_de_etb(self):
        game = nueva()
        oro_a = crear(game, CardType.ORO, 0, Zone.MANO)
        oro_b = crear(game, CardType.ORO, 0, Zone.CEMENTERIO)
        agregar_etb(game, oro_a, [{"v": "generar_oro", "n": 1}])
        agregar_etb(game, oro_b, [{"v": "generar_oro", "n": 2}])
        resultado = poner_en_juego(
            game, 0, n=2, desde=("mano", "cementerio"), alcance="propio",
            seleccion=(oro_a.uid, oro_b.uid),
        )
        self.assertEqual(set(resultado["entrantes"]), {oro_a.uid, oro_b.uid})
        self.assertIs(oro_a.zona, Zone.RESERVA_ORO)
        self.assertIs(oro_b.zona, Zone.RESERVA_ORO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        self.assertTrue(game.elecciones)
        self.assertEqual(game.elecciones[0].tipo.value, "orden")
        from tests.test_poner_en_juego_disparadores import completar_orden_actual
        while game.elecciones:
            completar_orden_actual(game)
        # Las dos copias comparten definición fixture: cada una dispara el
        # mismo ETB registrado sobre esa definición.
        self.assertEqual(game.state.jugadores[0].oro_virtual, 4)
        self.assertEqual(len(eventos(game, "etb_dispara")), 2)

    def test_30_portador_que_sale_durante_eleccion_envia_arma_al_cementerio(self):
        game = nueva()
        portador = crear(game, CardType.ALIADO, 0, Zone.LINEA_DEFENSA)
        alternativo = crear(game, CardType.ALIADO, 0, Zone.LINEA_ATAQUE)
        arma = crear(game, CardType.ARMA, 0, Zone.MANO)
        agregar_etb(game, arma, [{"v": "generar_oro", "n": 5}])
        resultado = poner_en_juego(game, 0, carta=arma, desde="mano")
        self.assertEqual(resultado["estado"], "pendiente_portador")

        game.state.mover(portador, Zone.CEMENTERIO, razon="fixture_sale")
        game.aplicar(Action.elegir_cartas((portador.uid,)))

        self.assertIs(portador.zona, Zone.CEMENTERIO)
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertEqual(arma.owner, 0)
        self.assertEqual(alternativo.armas, [])
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        self.assertEqual(eventos(game, "etb_dispara"), [])

    def test_31_error_aborto_y_derrota_en_etb_cortan_programa_exterior(self):
        abort_key = "_test_p5_abortar_etb"
        defeat_key = "_test_p5_derrotar_etb"
        previous = {key: EFECTOS.get(key) for key in (abort_key, defeat_key)}

        def abort(_game, _jugador, **_params):
            return {"abortar": True}

        def defeat(game, jugador, **_params):
            game.state.ganador = game.state.rival(jugador)
            return {"hecho": True}

        EFECTOS[abort_key] = abort
        EFECTOS[defeat_key] = defeat
        try:
            for caso in ("error", "aborto", "derrota"):
                with self.subTest(caso=caso):
                    game = nueva()
                    oro = crear(game, CardType.ORO, 0, Zone.CEMENTERIO)
                    paso = (
                        {"v": "generar_oro", "n": -1}
                        if caso == "error" else
                        {"v": abort_key if caso == "aborto" else defeat_key}
                    )
                    agregar_etb(game, oro, [paso])
                    resultado = aplicar_programa(game, [
                        {"v": "poner_en_juego", "carta": oro.uid,
                         "desde": "cementerio"},
                        {"v": "generar_oro", "n": 9},
                    ], 0)

                    self.assertIs(oro.zona, Zone.RESERVA_ORO)
                    self.assertEqual(
                        len([e for e in game.state.log.of_type("mover")
                             if e.datos.get("carta") == oro.uid]), 1,
                    )
                    self.assertEqual(game.state.jugadores[0].oro_virtual, 9)  # ECL-017 Q1: el exterior corre antes que el ETB
                    self.assertTrue(
                        resultado.get("abortar") or resultado.get("errores")
                    )
                    self.assertEqual(game.state.ganador is not None,
                                     caso == "derrota")
        finally:
            for key, value in previous.items():
                if value is None:
                    EFECTOS.pop(key, None)
                else:
                    EFECTOS[key] = value

    def test_32_eleccion_de_portador_anidada_en_etb_espera_todo_y_reanuda_una_vez(self):
        game = nueva()
        oro = crear(game, CardType.ORO, 0, Zone.CEMENTERIO)
        arma = crear(game, CardType.ARMA, 0, Zone.MANO)
        portador_0 = crear(game, CardType.ALIADO, 0, Zone.LINEA_DEFENSA)
        portador_1 = crear(game, CardType.ALIADO, 0, Zone.LINEA_ATAQUE)
        agregar_etb(game, oro, [
            {"v": "poner_en_juego", "carta": arma.uid, "desde": "mano"},
            {"v": "generar_oro", "n": 3},
        ])
        agregar_etb(game, arma, [{"v": "generar_oro", "n": 2}])

        resultado = aplicar_programa(game, [
            {"v": "poner_en_juego", "carta": oro.uid,
             "desde": "cementerio"},
            {"v": "generar_oro", "n": 9},
        ], 0)

        self.assertEqual(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual(arma.zona, Zone.MANO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 9)  # ECL-017 Q1: el exterior corre antes que el ETB
        self.assertTrue(resultado["pendientes"])
        self.assertEqual(game.elecciones[0].parametro, "portador")
        game.aplicar(Action.elegir_cartas((portador_1.uid,)))

        self.assertEqual(arma.zona, Zone.LINEA_APOYO)
        self.assertEqual(portador_1.armas, [arma.uid])
        self.assertEqual(portador_0.armas, [])
        self.assertEqual(game.state.jugadores[0].oro_virtual, 14)
        self.assertFalse(game.elecciones)

    def test_33_oro_puesto_dispara_bloques_de_entrada_activo_y_rival(self):
        from tests.test_poner_en_juego_disparadores import declarar, observa

        for activo in (0, 1):
            with self.subTest(activo=activo):
                game = nueva()
                game.state.turno_de = activo
                game.state.activo = activo
                game.state.inactivo = game.state.rival(activo)
                rival = game.state.rival(activo)
                oro = crear(game, CardType.ORO, rival, Zone.CEMENTERIO,
                            tenedor=rival)
                observador_activo = crear(
                    game, CardType.TOTEM, activo, Zone.LINEA_APOYO,
                )
                observador_rival = crear(
                    game, CardType.TOTEM, rival, Zone.LINEA_APOYO,
                )
                declarar(game, observador_activo, [observa(
                    {"v": "generar_oro", "params": {"n": 1}},
                    clave=f"p5:oro:activo:{activo}", tipos="Oro",
                )])
                declarar(game, observador_rival, [observa(
                    {"v": "generar_oro", "params": {"n": 2}},
                    clave=f"p5:oro:rival:{activo}", tipos="Oro",
                )])

                poner_en_juego(
                    game, activo, carta=oro.uid, desde="cementerio_rival",
                )

                self.assertIs(oro.zona, Zone.RESERVA_ORO)
                self.assertFalse(game.elecciones)
                self.assertEqual(game.state.jugadores[activo].oro_virtual, 1)
                self.assertEqual(game.state.jugadores[rival].oro_virtual, 2)
                disparos = eventos(game, "entrada_dispara")
                self.assertEqual([e.datos["carta"] for e in disparos], [
                    observador_activo.uid, observador_rival.uid,
                ])

    def test_34_etb_de_P_abre_eleccion_y_W_sigue_en_mano_sin_reintento(self):
        game = nueva()
        portador = crear(game, CardType.ALIADO, 0, Zone.MANO)
        arma = crear(game, CardType.ARMA, 0, Zone.MANO)
        descartables = [
            crear(game, CardType.ORO, 0, Zone.MANO)
            for _ in range(2)
        ]
        agregar_etb(game, portador, [
            {"v": "descartar", "n": 1},
            {"v": "generar_oro", "n": 2},
        ])
        agregar_etb(game, arma, [{"v": "generar_oro", "n": 3}])

        resultado = aplicar_programa(game, [
            {"v": "poner_en_juego", "n": 2, "desde": "mano",
             "seleccion": (portador.uid, arma.uid),
             "portador": portador.uid},
            {"v": "generar_oro", "n": 5},
        ], 0)

        self.assertTrue(resultado["pendientes"])
        self.assertEqual(game.elecciones[0].tipo, TipoEleccion.CARTAS)
        self.assertEqual(set(game.elecciones[0].candidatos),
                         {c.uid for c in descartables} | {arma.uid})
        self.assertIs(portador.zona, Zone.LINEA_DEFENSA)
        self.assertIs(arma.zona, Zone.MANO)
        self.assertEqual(portador.armas, [])
        self.assertEqual(game.state.jugadores[0].oro_virtual, 5)  # ECL-017 Q1: el exterior corre antes que el ETB
        self.assertEqual(len(eventos(game, "etb_dispara")), 1)
        self.assertEqual(
            [e.datos.get("carta") for e in eventos(game, "mover")],
            [portador.uid],
        )

        game.aplicar(Action.elegir_cartas((descartables[0].uid,)))

        self.assertIs(arma.zona, Zone.MANO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 7)
        self.assertEqual(len(eventos(game, "etb_dispara")), 1)
        movidas = [e.datos.get("carta") for e in eventos(game, "mover")]
        self.assertEqual(movidas.count(portador.uid), 1)
        self.assertNotIn(arma.uid, movidas)
        self.assertFalse(game.elecciones)

    def test_35_otra_entrada_legal_no_reintenta_arma_sin_portador(self):
        game = nueva()
        portador = crear(game, CardType.ALIADO, 0, Zone.MANO)
        arma = crear(game, CardType.ARMA, 0, Zone.MANO)
        oro = crear(game, CardType.ORO, 1, Zone.MANO, tenedor=0)
        agregar_etb(game, portador, [{"v": "generar_oro", "n": 1}])
        agregar_etb(game, arma, [{"v": "generar_oro", "n": 3}])
        rng = game.rng.getstate()

        resultado = aplicar_programa(game, [
            {"v": "poner_en_juego", "n": 3, "desde": "mano",
             "seleccion": (arma.uid, oro.uid, portador.uid),
             "portador": portador.uid},
            {"v": "generar_oro", "n": 2},
        ], 0)

        puesta = next(
            hecho["poner_en_juego"] for hecho in resultado["hechos"]
            if "poner_en_juego" in hecho
        )
        self.assertEqual(set(puesta["movidas"]), {portador.uid, oro.uid})
        self.assertEqual(set(puesta["entrantes"]), {portador.uid, oro.uid})
        self.assertEqual(puesta["sin_portador"], [arma.uid])
        self.assertEqual(puesta["desviadas"], [])
        self.assertIs(portador.zona, Zone.LINEA_DEFENSA)
        self.assertIs(arma.zona, Zone.MANO)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual((oro.owner, oro.controller), (1, 0))
        self.assertEqual(portador.armas, [])
        self.assertEqual(game.state.jugadores[0].oro_virtual, 3)
        self.assertEqual(len(eventos(game, "etb_dispara")), 1)
        movidas = [e.datos.get("carta") for e in eventos(game, "mover")]
        self.assertNotIn(arma.uid, movidas)
        self.assertEqual(game.rng.getstate(), rng)


if __name__ == "__main__":
    unittest.main(verbosity=2)

