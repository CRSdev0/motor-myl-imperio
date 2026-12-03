"""Regresiones del constructor Luego con Buscar y continuaciones."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, CardDb, Game, Zone  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402
from myl.engine.continuas import _Declaracion  # noqa: E402
from myl.engine.efectos import (  # noqa: E402
    EFECTOS, aplicar, aplicar_programa, luego,
)


DB = CardDb.load()


def nueva(seed: int = 83801) -> Game:
    game = Game(
        [construir_mazo(DB, seed=seed, nombre="A"),
         construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 11, nombres=("A", "B"),
    )
    while game.pendientes_mul:
        game.aplicar(game.acciones_legales()[0])
    for player in game.state.jugadores:
        for zone in Zone:
            player.zona(zone).clear()
    game.elecciones.clear()
    game.state.log.clear()
    game.state.ganador = None
    for player in game.state.jugadores:
        player.ha_perdido = False
    return game


def poner(game: Game, numero: str, jugador: int, zona: Zone) -> CardInst:
    definicion = next(
        d for d in DB.all()
        if d.numero.lstrip("0") == str(numero).lstrip("0")
    )
    inst = CardInst(
        uid=game.state.nuevo_uid(), def_id=definicion.id, owner=jugador,
        controller=jugador if zona.en_juego else None, zona=zona,
        texto_flags=definicion.texto_flags,
    )
    game.state.jugadores[jugador].zona(zona).append(inst)
    return inst


def fuente_sintetica(game: Game, jugador: int = 0) -> CardInst:
    usados = set(game.restricciones_declaradas)
    definicion = next(d for d in DB.all() if d.id not in usados)
    fuente = CardInst(
        uid=game.state.nuevo_uid(), def_id=definicion.id, owner=jugador,
        controller=jugador, zona=Zone.ORO_PAGADO,
        texto_flags=definicion.texto_flags,
    )
    game.state.jugadores[jugador].oro_pagado.append(fuente)
    return fuente


def imponer_oro(game: Game, fuente: CardInst, n: int = 1,
                origenes=("*",)) -> None:
    declaracion = _Declaracion(
        clave="restr:test_luego_buscar_oro",
        texto=f"Para Buscar, paga {n} Oro", condiciones=[],
        objetivo="", prohibe="",
    )
    declaracion.alcance = "controlador"
    declaracion.costes_adicionales = [{
        "accion": "buscar", "pagador": "controlador",
        "origenes": list(origenes), "coste": {"tipo": "oro", "n": n},
    }]
    game.restricciones_declaradas.setdefault(fuente.def_id, []).append(declaracion)


def resolver_opcion(game: Game, opcion: str) -> None:
    game.aplicar(Action.elegir_opcion(opcion))


class AuditoriaLuegoBuscar(unittest.TestCase):
    def test_impagable_no_habilita_robar_en_llamada_directa(self):
        game = nueva()
        fuente = fuente_sintetica(game)
        imponer_oro(game, fuente)
        poner(game, "53", 0, Zone.CASTILLO)
        mano_antes = len(game.state.jugadores[0].mano)

        resultado = luego(game, ["buscar"], ["robar"], 0,
                          n=1, fuente=fuente)

        self.assertIsNone(resultado["segunda"])
        self.assertEqual(len(game.state.jugadores[0].mano), mano_antes)
        self.assertEqual(resultado["primera"]["hecho"]["buscar"]["estado"],
                         "no_realizada")

    def test_rechazar_pago_no_habilita_robar(self):
        game = nueva()
        fuente = fuente_sintetica(game)
        imponer_oro(game, fuente)
        game.state.oro_de_prueba(0)
        buscar = poner(game, "53", 0, Zone.CASTILLO)
        robar = poner(game, "56", 0, Zone.CASTILLO)
        mano_antes = len(game.state.jugadores[0].mano)

        resultado = aplicar_programa(game, [{"op": "luego",
            "verbos_1": ["buscar"], "verbos_2": ["robar"],
            "n": 1, "fuente": fuente,
        }], 0)
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(len(game.state.jugadores[0].mano), mano_antes)
        resolver_opcion(game, "no_pagar")

        self.assertEqual(len(game.state.jugadores[0].mano), mano_antes)
        self.assertIs(buscar.zona, Zone.CASTILLO)
        self.assertIs(robar.zona, Zone.CASTILLO)
        self.assertIsNone(resultado.get("abortar"))

    def test_pago_pendiente_no_inicia_segunda_parte(self):
        game = nueva()
        fuente = fuente_sintetica(game)
        imponer_oro(game, fuente)
        game.state.oro_de_prueba(0)
        poner(game, "53", 0, Zone.CASTILLO)
        robar = poner(game, "56", 0, Zone.CASTILLO)
        mano_antes = len(game.state.jugadores[0].mano)

        aplicar_programa(game, [{"op": "luego",
            "verbos_1": ["buscar"], "verbos_2": ["robar"],
            "n": 1, "fuente": fuente,
        }], 0)

        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(game.elecciones[0].opciones, ("pagar", "no_pagar"))
        self.assertEqual(len(game.state.jugadores[0].mano), mano_antes)
        self.assertIs(robar.zona, Zone.CASTILLO)

    def test_pago_seleccion_y_luego_roban_exactamente_una_vez(self):
        game = nueva()
        fuente = fuente_sintetica(game)
        imponer_oro(game, fuente)
        oro = game.state.oro_de_prueba(0)
        candidata = poner(game, "53", 0, Zone.CASTILLO)
        carta_robar = poner(game, "56", 0, Zone.CASTILLO)
        carta_robar_alternativa = poner(game, "58", 0, Zone.CASTILLO)
        mano_antes = len(game.state.jugadores[0].mano)

        aplicar_programa(game, [
            {"op": "luego", "verbos_1": ["buscar"],
             "verbos_2": ["robar"], "n": 1, "fuente": fuente},
            {"v": "generar_oro", "params": {"n": 1}},
        ], 0)
        resolver_opcion(game, "pagar")
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(len(game.state.jugadores[0].mano), mano_antes)
        game.aplicar(Action.elegir_cartas((candidata.uid,)))

        self.assertEqual(len(game.state.jugadores[0].mano), mano_antes + 2)
        self.assertIs(candidata.zona, Zone.MANO)
        self.assertEqual(sum(
            c.zona is Zone.MANO for c in (carta_robar, carta_robar_alternativa)
        ), 1)
        self.assertEqual(len(game.state.log.of_type("buscar_coste_adicional_pagado")), 1)
        self.assertEqual(len(game.state.log.of_type("robar")), 1)
        self.assertEqual(len(game.state.log.of_type("buscar_resuelto")), 1)
        self.assertEqual(len(game.elecciones), 0)
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)
        eventos = game.state.log.events
        self.assertLess(
            max(i for i, e in enumerate(eventos) if e.tipo == "robar"),
            max(i for i, e in enumerate(eventos) if e.tipo == "oro_virtual_generado"),
        )

    def test_origen_pago_y_seleccion_encadenan_sin_duplicar_luego(self):
        game = nueva()
        fuente = fuente_sintetica(game)
        imponer_oro(game, fuente, origenes=("castillo_rival",))
        oro = game.state.oro_de_prueba(0)
        propia = poner(game, "53", 0, Zone.CASTILLO)
        ajena = poner(game, "56", 1, Zone.CASTILLO)
        poner(game, "58", 1, Zone.CASTILLO)
        robo = poner(game, "57", 0, Zone.CASTILLO)
        mano_antes = len(game.state.jugadores[0].mano)

        aplicar_programa(game, [{"op": "luego",
            "verbos_1": ["buscar"], "verbos_2": ["robar"],
            "origenes": ["castillo_propio", "castillo_rival"],
            "n": 1, "fuente": fuente, "permitir_mano_ajena": True,
        }], 0)
        self.assertEqual(game.elecciones[0].opciones,
                         ("castillo_propio", "castillo_rival"))
        resolver_opcion(game, "castillo_rival")
        self.assertEqual(game.elecciones[0].opciones, ("pagar", "no_pagar"))
        self.assertEqual(len(game.state.log.of_type("buscar_coste_adicional_pagado")), 0)
        resolver_opcion(game, "pagar")
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(len(game.state.jugadores[0].mano), mano_antes)
        game.aplicar(Action.elegir_cartas((ajena.uid,)))

        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertIs(ajena.zona, Zone.MANO)
        self.assertEqual(sum(c.zona is Zone.MANO for c in (propia, robo)), 1)
        self.assertEqual(sum(c.zona is Zone.CASTILLO for c in (propia, robo)), 1)
        self.assertEqual(len(game.state.log.of_type("buscar_coste_adicional_pagado")), 1)
        self.assertEqual(len(game.state.log.of_type("robar")), 1)
        self.assertEqual(len(game.state.log.of_type("buscar_resuelto")), 1)

    def test_paso_exterior_de_secuencia_ordinaria_sigue_tras_rechazo(self):
        game = nueva()
        fuente = fuente_sintetica(game)
        imponer_oro(game, fuente)
        game.state.oro_de_prueba(0)
        carta_robar = poner(game, "56", 0, Zone.CASTILLO)
        mano_antes = len(game.state.jugadores[0].mano)

        aplicar_programa(game, [
            {"v": "buscar", "params": {"n": 1, "fuente": fuente}},
            {"v": "robar", "params": {"n": 1}},
        ], 0)
        resolver_opcion(game, "no_pagar")

        self.assertEqual(len(game.state.jugadores[0].mano), mano_antes + 1)
        self.assertIs(carta_robar.zona, Zone.MANO)
        self.assertEqual(len(game.state.log.of_type("robar")), 1)

    def test_luego_con_otro_verbo_que_abre_eleccion(self):
        game = nueva()
        fuente = fuente_sintetica(game)
        a = poner(game, "53", 0, Zone.LINEA_DEFENSA)
        b = poner(game, "56", 1, Zone.LINEA_DEFENSA)
        robo = poner(game, "57", 0, Zone.CASTILLO)
        mano_antes = len(game.state.jugadores[0].mano)

        aplicar_programa(game, [{"op": "luego",
            "verbos_1": ["barajar"], "verbos_2": ["robar"],
            "n": 1, "objetivo": "en_juego", "fuente": fuente,
        }], 0)

        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(len(game.state.jugadores[0].mano), mano_antes)
        game.aplicar(Action.elegir_cartas((a.uid,)))
        self.assertEqual(len(game.state.jugadores[0].mano), mano_antes + 1)
        self.assertEqual(len(game.state.log.of_type("robar")), 1)
        self.assertNotEqual(a.zona, Zone.LINEA_DEFENSA)
        self.assertIs(b.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(game.state.log.of_type("robar")), 1)

    def test_controlador_original_se_conserva_con_turno_de_rival(self):
        game = nueva()
        game.state.turno_de = 1
        fuente = fuente_sintetica(game, 0)
        imponer_oro(game, fuente)
        oro0 = game.state.oro_de_prueba(0)
        oro1 = game.state.oro_de_prueba(1)
        candidata = poner(game, "53", 0, Zone.CASTILLO)
        carta_robar = poner(game, "56", 0, Zone.CASTILLO)
        mano_antes = len(game.state.jugadores[0].mano)

        aplicar_programa(game, [{"op": "luego",
            "verbos_1": ["buscar"], "verbos_2": ["robar"],
            "n": 1, "fuente": fuente,
        }], 0)
        self.assertEqual(game.elecciones[0].jugador, 0)
        resolver_opcion(game, "pagar")
        game.aplicar(Action.elegir_cartas((candidata.uid,)))

        self.assertIs(oro0.zona, Zone.ORO_PAGADO)
        self.assertIs(oro1.zona, Zone.RESERVA_ORO)
        self.assertEqual(len(game.state.jugadores[0].mano), mano_antes + 2)
        self.assertIs(carta_robar.zona, Zone.MANO)

    def test_buscar_sin_candidatas_no_se_considera_cumplimiento_total(self):
        game = nueva()
        poner(game, "56", 0, Zone.CASTILLO)
        mano_antes = len(game.state.jugadores[0].mano)

        resultado = luego(game, ["buscar"], ["robar"], 0,
                          n=1, destino="mano", filtro=lambda d, ctx: False)

        self.assertIsNone(resultado["segunda"])
        self.assertEqual(resultado["cumplimiento"], "incompleta")
        self.assertEqual(len(game.state.jugadores[0].mano), mano_antes)
        self.assertEqual(game.state.log.of_type("buscar_resuelto")[-1].datos["movidas"], [])

    def test_hasta_cero_es_un_resultado_completo_y_luego_continua(self):
        game = nueva()
        candidata = poner(game, "53", 0, Zone.CEMENTERIO)
        poner(game, "56", 0, Zone.CASTILLO)
        poner(game, "58", 0, Zone.CASTILLO)
        mano_antes = len(game.state.jugadores[0].mano)

        aplicar_programa(game, [{"op": "luego",
            "verbos_1": ["buscar"], "verbos_2": ["robar"],
            "n": 1, "origen": "cementerio_propio", "hasta": True,
        }], 0)
        self.assertEqual(len(game.elecciones), 1)
        game.aplicar(Action.elegir_cartas(()))

        self.assertIs(candidata.zona, Zone.CEMENTERIO)
        self.assertEqual(len(game.state.jugadores[0].mano), mano_antes + 1)
        self.assertEqual(len(game.state.log.of_type("robar")), 1)
        self.assertEqual(len(game.state.log.of_type("luego_primera_completa")), 1)

    def test_hasta_cementerio_vacio_completa_luego(self):
        game = nueva()
        a_robar = poner(game, "56", 0, Zone.CASTILLO)
        mano_antes = len(game.state.jugadores[0].mano)

        aplicar_programa(game, [{"op": "luego",
            "verbos_1": ["buscar"], "verbos_2": ["robar"],
            "n": 1, "origen": "cementerio_propio", "hasta": True,
        }], 0)

        self.assertEqual(len(game.state.log.of_type("robar")), 1)
        self.assertIs(a_robar.zona, Zone.MANO)
        self.assertEqual(len(game.state.jugadores[0].mano), mano_antes + 1)
        self.assertEqual(len(game.state.log.of_type("luego_primera_completa")), 1)
        self.assertEqual(
            game.state.log.of_type("buscar_resuelto")[-1].datos["motivo"],
            "sin_candidatas",
        )

    def test_hasta_cartas_que_no_pasan_filtro_completa_luego(self):
        game = nueva()
        no_candidata = poner(game, "53", 0, Zone.CEMENTERIO)
        a_robar = poner(game, "56", 0, Zone.CASTILLO)
        mano_antes = len(game.state.jugadores[0].mano)

        aplicar_programa(game, [{"op": "luego",
            "verbos_1": ["buscar"], "verbos_2": ["robar"],
            "n": 1, "origen": "cementerio_propio", "hasta": True,
            "filtro": lambda _d, _ctx: False,
        }], 0)

        self.assertIs(no_candidata.zona, Zone.CEMENTERIO)
        self.assertIs(a_robar.zona, Zone.MANO)
        self.assertEqual(len(game.state.jugadores[0].mano), mano_antes + 1)
        self.assertEqual(len(game.state.log.of_type("robar")), 1)
        self.assertEqual(len(game.state.log.of_type("luego_primera_completa")), 1)
        self.assertEqual(
            game.state.log.of_type("buscar_resuelto")[-1].datos["motivo"],
            "sin_candidatas",
        )

    def test_buscar_obligatorio_sin_candidatas_no_habilita_luego(self):
        casos = (
            {"origen": "cementerio_propio"},
            {"origen": "cementerio_propio",
             "filtro": lambda _d, _ctx: False},
        )
        for extras in casos:
            with self.subTest(extras=bool(extras.get("filtro"))):
                game = nueva()
                a_robar = poner(game, "56", 0, Zone.CASTILLO)
                mano_antes = len(game.state.jugadores[0].mano)
                buscar_params = {"n": 1, **extras}

                aplicar_programa(game, [{"op": "luego",
                    "verbos_1": ["buscar"], "verbos_2": ["robar"],
                    **buscar_params,
                }], 0)

                self.assertIs(a_robar.zona, Zone.CASTILLO)
                self.assertEqual(len(game.state.jugadores[0].mano), mano_antes)
                self.assertEqual(game.state.log.of_type("robar"), [])
                self.assertEqual(game.state.log.of_type("luego_primera_completa"), [])
                self.assertEqual(len(game.state.log.of_type("luego_no_se_resuelve")), 1)

    def test_hasta_con_coste_espera_pago_y_sin_candidatas_roba_una_vez(self):
        game = nueva()
        fuente = fuente_sintetica(game)
        imponer_oro(game, fuente, origenes=("cementerio_propio",))
        game.state.oro_de_prueba(0)
        oro = game.state.jugadores[0].reserva_oro[0]
        a_robar = poner(game, "56", 0, Zone.CASTILLO)
        mano_antes = len(game.state.jugadores[0].mano)

        aplicar_programa(game, [{"op": "luego",
            "verbos_1": ["buscar"], "verbos_2": ["robar"],
            "n": 1, "origen": "cementerio_propio", "hasta": True,
            "fuente": fuente,
        }], 0)

        self.assertEqual(game.elecciones[0].opciones, ("pagar", "no_pagar"))
        self.assertEqual(game.state.log.of_type("robar"), [])
        self.assertEqual(game.state.log.of_type("buscar_resuelto"), [])
        resolver_opcion(game, "pagar")

        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertIs(a_robar.zona, Zone.MANO)
        self.assertEqual(len(game.state.jugadores[0].mano), mano_antes + 1)
        self.assertEqual(len(game.state.log.of_type("robar")), 1)
        self.assertEqual(len(game.state.log.of_type("buscar_resuelto")), 1)
        self.assertEqual(len(game.state.log.of_type("buscar_coste_adicional_pagado")), 1)

    def test_hasta_con_coste_rechazado_o_impagable_no_habilita_luego(self):
        for pagar in (False, True):
            with self.subTest(pagar_disponible=pagar):
                game = nueva()
                fuente = fuente_sintetica(game)
                imponer_oro(game, fuente, origenes=("cementerio_propio",))
                if pagar:
                    game.state.oro_de_prueba(0)
                a_robar = poner(game, "56", 0, Zone.CASTILLO)
                mano_antes = len(game.state.jugadores[0].mano)

                aplicar_programa(game, [{"op": "luego",
                    "verbos_1": ["buscar"], "verbos_2": ["robar"],
                    "n": 1, "origen": "cementerio_propio", "hasta": True,
                    "fuente": fuente,
                }], 0)
                if pagar:
                    self.assertEqual(game.elecciones[0].opciones,
                                     ("pagar", "no_pagar"))
                    resolver_opcion(game, "no_pagar")

                self.assertIs(a_robar.zona, Zone.CASTILLO)
                self.assertEqual(len(game.state.jugadores[0].mano), mano_antes)
                self.assertEqual(game.state.log.of_type("robar"), [])
                self.assertEqual(game.state.log.of_type("buscar_resuelto"), [])
                self.assertEqual(game.state.log.of_type("barajar_castillo"), [])

    def test_hasta_con_destino_bloqueado_no_habilita_luego(self):
        game = nueva()
        fuente = poner(game, "266", 1, Zone.ORO_PAGADO)
        restriccion = _Declaracion(
            clave="restr:test_luego_bloquea_mano",
            texto="El oponente no puede poner cartas en su Mano por efectos.",
            condiciones=[], objetivo="oponente", prohibe="poner_en_mano",
        )
        restriccion.alcance = "oponente"
        game.restricciones_declaradas.setdefault(fuente.def_id, []).append(
            restriccion,
        )
        candidata = poner(game, "53", 0, Zone.CEMENTERIO)
        a_robar = poner(game, "56", 0, Zone.CASTILLO)
        mano_antes = len(game.state.jugadores[0].mano)

        aplicar_programa(game, [{"op": "luego",
            "verbos_1": ["buscar"], "verbos_2": ["robar"],
            "n": 1, "origen": "cementerio_propio", "hasta": True,
        }], 0)
        game.aplicar(Action.elegir_cartas((candidata.uid,)))

        self.assertIs(candidata.zona, Zone.CEMENTERIO)
        self.assertIs(a_robar.zona, Zone.CASTILLO)
        self.assertEqual(len(game.state.jugadores[0].mano), mano_antes)
        self.assertEqual(game.state.log.of_type("robar"), [])
        motivos = [e.datos["motivo"] for e in game.state.log.of_type(
            "luego_no_se_resuelve",
        )]
        self.assertEqual(len(motivos), 1)
        self.assertEqual(
            motivos[0], "Buscar no cumplió su destino: movimiento bloqueado",
        )

    def test_fallo_voluntario_privado_no_habilita_segunda_parte(self):
        game = nueva()
        fuente = fuente_sintetica(game)
        imponer_oro(game, fuente)
        game.state.oro_de_prueba(0)
        candidata = poner(game, "53", 0, Zone.CASTILLO)
        robar = poner(game, "56", 0, Zone.CASTILLO)
        mano_antes = len(game.state.jugadores[0].mano)

        aplicar_programa(game, [{"op": "luego",
            "verbos_1": ["buscar"], "verbos_2": ["robar"],
            "n": 1, "fuente": fuente,
        }], 0)
        resolver_opcion(game, "pagar")
        game.aplicar(Action.elegir_cartas(()))

        self.assertEqual(len(game.state.jugadores[0].mano), mano_antes)
        self.assertIs(candidata.zona, Zone.CASTILLO)
        self.assertIs(robar.zona, Zone.CASTILLO)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)
        self.assertEqual(
            len(game.state.log.of_type("luego_cumplimiento_indeterminado")), 1,
        )

    def test_derrota_en_primera_parte_detiene_segunda(self):
        game = nueva()
        ultima = poner(game, "53", 0, Zone.CASTILLO)
        resultado = luego(game, ["robar"], ["robar"], 0, n=1)

        self.assertIsNotNone(game.state.ganador)
        self.assertIs(ultima.zona, Zone.MANO)
        self.assertIsNone(resultado["segunda"])
        self.assertEqual(len(game.state.log.of_type("robar")), 1)

    def test_aborto_en_primera_parte_detiene_segunda(self):
        game = nueva()
        mano_antes = len(game.state.jugadores[0].mano)
        anterior = EFECTOS.get("_test_abort_luego")
        EFECTOS["_test_abort_luego"] = lambda _g, _j, **_p: {"abortar": True}
        try:
            resultado = aplicar_programa(game, [
                {"op": "luego", "verbos_1": ["_test_abort_luego"],
                 "verbos_2": ["robar"], "n": 1},
                {"v": "robar", "params": {"n": 1}},
            ], 0)
        finally:
            if anterior is None:
                EFECTOS.pop("_test_abort_luego", None)
            else:
                EFECTOS["_test_abort_luego"] = anterior

        self.assertTrue(resultado.get("abortar"))
        self.assertEqual(len(game.state.jugadores[0].mano), mano_antes)
        self.assertEqual(game.state.log.of_type("robar"), [])

    def test_despacho_publico_de_luego_no_duplica_verbos_1(self):
        game = nueva()
        candidata = poner(game, "53", 0, Zone.CASTILLO)
        robar = poner(game, "56", 0, Zone.CASTILLO)
        mano_antes = len(game.state.jugadores[0].mano)

        resultado = aplicar(
            game, ["luego"], 0,
            verbos_1=["buscar"], verbos_2=["robar"], n=1,
        )

        self.assertEqual(resultado["errores"], {})
        self.assertEqual(len(resultado["pendientes"]), 1)
        self.assertEqual(len(game.state.jugadores[0].mano), mano_antes)
        game.aplicar(Action.elegir_cartas((candidata.uid,)))
        self.assertEqual(len(game.state.jugadores[0].mano), mano_antes + 2)
        self.assertIs(robar.zona, Zone.MANO)
        self.assertEqual(len(game.state.log.of_type("robar")), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
