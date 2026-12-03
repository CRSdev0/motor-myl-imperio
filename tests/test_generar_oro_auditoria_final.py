"""Auditoría genérica de las restricciones locales de Generar Oro."""

from __future__ import annotations

import os
import sys
import unittest
from unittest.mock import patch

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo
from myl.engine import Action, CardDb, CardInst, CardType, Game, Zone
from myl.engine.costes import (
    Coste, CosteNoPagable, _preparar_pago_subir,
    puede_pagar_accion, pagar_accion,
)
from myl.engine.efectos import aplicar_programa, generar_oro
from myl.engine.filtros import razas_de
from myl.engine.game import GameError
from myl.engine.oro_virtual import (
    RestriccionOroVirtual, enumerar_asignaciones_oro_virtual,
    normalizar_restriccion_oro, serializar_restriccion_oro,
)
from myl.engine.timing import TP


DB = CardDb.load()


def nueva(seed: int = 13731) -> Game:
    game = Game(
        [construir_mazo(DB, seed=seed, nombre="A"),
         construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 3, nombres=("A", "B"),
    )
    while game.pendientes_mul:
        game.aplicar(game.acciones_legales()[0])
    return game


def poner_en_mano(game: Game, definicion, jugador: int = 0) -> CardInst:
    carta = CardInst(
        uid=game.state.nuevo_uid(), def_id=definicion.id, owner=jugador,
        controller=None, zona=Zone.MANO,
        texto_flags=definicion.texto_flags,
    )
    game.state.jugadores[jugador].mano.append(carta)
    return carta


class TestAuditoriaFinalGenerarOro(unittest.TestCase):
    def test_alternativas_entre_tipo_y_raza_con_coste_impreso(self):
        restriccion = normalizar_restriccion_oro({
            "accion": "jugar_carta",
            "cualquiera_de": [
                {"tipo": "Armas"},
                {"raza": "Caballero"},
            ],
            "coste_impreso_min": 2,
        })

        self.assertTrue(restriccion.compatible("Armas", 2))
        self.assertTrue(restriccion.compatible(
            "Aliados", 2, razas_carta=("caballero",),
        ))
        self.assertFalse(restriccion.compatible(
            "Aliados", 2, razas_carta=("dragon",),
        ))
        self.assertFalse(restriccion.compatible("Armas", 1))

    def test_alternativas_tipos_y_orden_declarativo_se_normalizan(self):
        por_cualquiera = normalizar_restriccion_oro({
            "accion": "jugar_carta",
            "cualquiera_de": [
                {"raza": "Caballero"}, {"tipo": "Armas"},
            ],
            "coste_impreso_min": 2,
        })
        invertida = normalizar_restriccion_oro({
            "accion": "jugar_carta",
            "cualquiera_de": [
                {"tipo": "Armas"}, {"raza": "Caballero"},
            ],
            "coste_impreso_min": 2,
        })
        tipada = RestriccionOroVirtual(
            accion="jugar_carta", coste_impreso_min=2,
            alternativas=(("tipo", "Armas"), ("raza", "caballero")),
        )
        self.assertEqual(por_cualquiera, invertida)
        self.assertEqual(por_cualquiera, tipada)
        self.assertEqual(
            normalizar_restriccion_oro(serializar_restriccion_oro(por_cualquiera)),
            por_cualquiera,
        )

    def test_oro_armeria_o_caballero_combina_alternativas_con_coste(self):
        restriccion = normalizar_restriccion_oro({
            "accion": "jugar_carta",
            "cualquiera_de": [
                {"tipo": "Armas"}, {"raza": "Caballero"},
            ],
            "coste_impreso_min": 2,
            "coste_impreso_max": 4,
        })
        self.assertTrue(restriccion.compatible("Armas", 2))
        self.assertTrue(restriccion.compatible("Armas", 4))
        self.assertTrue(restriccion.compatible(
            "Aliados", 3, razas_carta=("caballero",),
        ))
        self.assertFalse(restriccion.compatible("Armas", 1))
        self.assertFalse(restriccion.compatible("Armas", 5))
        self.assertFalse(restriccion.compatible(
            "Aliados", 3, razas_carta=("dragon",),
        ))
        self.assertFalse(restriccion.compatible(
            "Tótems", 3,
        ))

    def test_generacion_rechaza_alternativas_invalidas_sin_mutar(self):
        for restriccion in (
            {"accion": "jugar_carta", "cualquiera_de": []},
            {"accion": "jugar_carta", "cualquiera_de": [{"raza": "Azi"}]},
            {"accion": "jugar_carta", "cualquiera_de": [{"tipo": "Aliados"}, {"tipo": "Aliados"}]},
            {"accion": "jugar_carta", "cualquiera_de": [{"tipo": "Aliados", "raza": "Caballero"}]},
            {"accion": "jugar_carta", "tipo": "Aliados", "cualquiera_de": [{"raza": "Caballero"}]},
        ):
            with self.subTest(restriccion=restriccion):
                game = nueva()
                before = self.foto(game)
                with self.assertRaises((TypeError, ValueError)):
                    generar_oro(game, 0, 1, restriccion=restriccion)
                self.assertEqual(self.foto(game), before)

    def test_consulta_y_pago_usan_tipo_raza_y_coste_impreso_sin_mutar_consulta(self):
        game = nueva()
        pagador = game.state.jugadores[0]
        pagador.reserva_oro.clear()
        restriccion = {
            "accion": "jugar_carta",
            "cualquiera_de": [
                {"tipo": "Armas"}, {"raza": "Caballero"},
            ],
            "coste_impreso_min": 2,
            "coste_impreso_max": 4,
        }
        generar_oro(game, 0, 2, restriccion=restriccion)
        coste = Coste(oro=1, n=0)
        antes = self.foto(game)
        caballero = ("caballero",)

        for tipo, impreso, razas, esperado in (
            ("Armas", 2, (), True),
            ("Aliados", 3, caballero, True),
            ("Aliados", 3, ("dragon",), False),
            ("Armas", 1, (), False),
            ("Armas", 5, (), False),
            ("Tótems", 3, (), False),
        ):
            with self.subTest(tipo=tipo, impreso=impreso, razas=razas):
                for _ in range(4):
                    self.assertEqual(puede_pagar_accion(
                        game, 0, coste, filtro_oro=tipo,
                        coste_impreso=impreso, razas_carta=razas,
                    )[0], esperado)
                self.assertEqual(self.foto(game), antes)

        pagar_accion(
            game, 0, coste, filtro_oro="Aliados", coste_impreso=3,
            razas_carta=caballero,
        )
        self.assertEqual(pagador.oro_virtual, 1)

    def test_habilidad_de_fuente_caballero_no_infiere_pago_para_caballeros(self):
        game = nueva()
        game.state.jugadores[0].reserva_oro.clear()
        generar_oro(game, 0, 1, restriccion={
            "accion": "jugar_carta",
            "cualquiera_de": [{"raza": "Caballero"}],
        })
        definicion = next(
            d for d in [x for x in DB.by_type(CardType.ALIADO) if x.numero.lstrip("0") not in ("1", "15", "28")]
            if "caballero" in razas_de(d)
        )
        fuente = CardInst(
            uid=game.state.nuevo_uid(), def_id=definicion.id, owner=0,
            controller=0, zona=Zone.LINEA_DEFENSA,
            texto_flags=definicion.texto_flags,
        )
        game.state.jugadores[0].linea_defensa.append(fuente)
        coste = Coste(oro=1, n=0)
        self.assertFalse(puede_pagar_accion(game, 0, coste)[0])
        with self.assertRaises(CosteNoPagable):
            pagar_accion(game, 0, coste, fuente=fuente)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)

    def test_activacion_real_no_infiere_contexto_de_la_fuente(self):
        game = nueva()
        game.state.turno_de = game.state.activo = 0
        game.state.inactivo = 1
        game.state.tp = TP.VIGILIA_LIBRE
        pagador = game.state.jugadores[0]
        pagador.reserva_oro.clear()
        definicion = next(
            d for d in [x for x in DB.by_type(CardType.ALIADO) if x.numero.lstrip("0") not in ("1", "15", "28")]
            if "caballero" in razas_de(d)
        )
        fuente = CardInst(
            uid=game.state.nuevo_uid(), def_id=definicion.id, owner=0,
            controller=0, zona=Zone.LINEA_DEFENSA,
            texto_flags=definicion.texto_flags,
        )
        pagador.linea_defensa.append(fuente)
        game.habilidades[fuente.def_id] = {
            "activadas": [{
                "clave": "fixture:habilidad_fuente_caballero",
                "coste": {"tipo": "oro", "n": 1}, "programa": [],
            }],
        }
        generar_oro(game, 0, 1, restriccion={
            "accion": "jugar_carta",
            "cualquiera_de": [{"raza": "Caballero"}],
        })
        antes = self.foto(game)

        puede, motivo = game.puede_activar_habilidad(
            fuente, "fixture:habilidad_fuente_caballero",
        )
        self.assertFalse(puede, motivo)
        with self.assertRaises(GameError):
            game.aplicar(Action.habilidad(fuente.uid))
        self.assertEqual(self.foto(game), antes)

    def test_juego_normal_propaga_raza_impresa_hasta_consulta_y_cobro(self):
        game = nueva()
        game.state.turno_de = game.state.activo = 0
        game.state.inactivo = 1
        game.state.tp = TP.VIGILIA_LIBRE
        pagador = game.state.jugadores[0]
        pagador.reserva_oro.clear()
        definicion = next(
            d for d in [x for x in DB.by_type(CardType.ALIADO) if x.numero.lstrip("0") not in ("1", "15", "28")]
            if "caballero" in razas_de(d)
            and d.coste_oro == 3
        )
        carta = poner_en_mano(game, definicion)
        generar_oro(game, 0, definicion.coste_oro, restriccion={
            "accion": "jugar_carta",
            "cualquiera_de": [{"raza": "Caballero"}],
            "coste_impreso_min": 2,
        })

        self.assertIn(Action.jugar(carta.uid), game.acciones_legales())
        game.aplicar(Action.jugar(carta.uid))

        self.assertTrue(carta.zona.en_juego)
        self.assertEqual(pagador.oro_virtual, 0)

    def test_juego_normal_con_eleccion_revalida_y_cobra_contexto_de_raza(self):
        game = nueva()
        game.state.turno_de = game.state.activo = 0
        game.state.inactivo = 1
        game.state.tp = TP.VIGILIA_LIBRE
        pagador = game.state.jugadores[0]
        pagador.reserva_oro.clear()
        definicion = next(
            d for d in [x for x in DB.by_type(CardType.ALIADO) if x.numero.lstrip("0") not in ("1", "15", "28")]
            if "caballero" in razas_de(d)
            and d.coste_oro == 3
        )
        carta = poner_en_mano(game, definicion)
        # Las dos restricciones aceptan a esta carta, pero representan
        # decisiones estratégicas distintas que deben conservarse en la UI.
        generar_oro(game, 0, 2, restriccion={
            "accion": "jugar_carta", "tipo": "Aliados",
        })
        generar_oro(game, 0, 2, restriccion={
            "accion": "jugar_carta",
            "cualquiera_de": [{"raza": "Caballero"}],
        })

        self.assertIn(Action.jugar(carta.uid), game.acciones_legales())
        game.aplicar(Action.jugar(carta.uid))
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(len(game.elecciones[0].opciones), 2)
        self.assertIs(carta.zona, Zone.MANO)
        self.assertEqual(pagador.oro_virtual, 4)
        self.assertFalse(game.state.log.of_type("coste_pagado"))

        opcion = game.elecciones[0].opciones[-1]
        game.aplicar(Action.elegir_opcion(opcion))

        self.assertFalse(game.elecciones)
        self.assertTrue(carta.zona.en_juego)
        self.assertEqual(pagador.oro_virtual, 4 - definicion.coste_oro)
        self.assertEqual(len(game.state.log.of_type("coste_pagado")), 1)

    def test_buscar_jugar_propaga_raza_impresa_hasta_pago(self):
        game = nueva()
        pagador = game.state.jugadores[0]
        pagador.reserva_oro.clear()
        definicion = next(
            d for d in [x for x in DB.by_type(CardType.ALIADO) if x.numero.lstrip("0") not in ("1", "15", "28")]
            if "caballero" in razas_de(d)
            and type(d.coste_oro) is int and d.coste_oro >= 2
        )
        carta = CardInst(
            uid=game.state.nuevo_uid(), def_id=definicion.id, owner=0,
            controller=None, zona=Zone.CASTILLO,
            texto_flags=definicion.texto_flags,
        )
        pagador.castillo.append(carta)
        generar_oro(game, 0, definicion.coste_oro, restriccion={
            "accion": "jugar_carta",
            "cualquiera_de": [{"raza": "Caballero"}],
            "coste_impreso_min": 2,
        })

        resultado = aplicar_programa(game, [{
            "v": "buscar",
            "params": {
                "n": 1, "origen": "castillo_propio", "destino": "jugar",
                "seleccion": [carta.uid], "jugador_juega": 0,
                "autorizar_jugar_desde_origen": True,
            },
        }], 0)

        self.assertEqual(resultado["errores"], {})
        self.assertIs(carta.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(pagador.oro_virtual, 0)
        self.assertEqual(len(game.state.log.of_type("coste_pagado")), 1)

    def test_plan_mixto_de_subir_propaga_razas_al_componente_oro(self):
        game = nueva()
        pagador = game.state.jugadores[0]
        pagador.reserva_oro.clear()
        definicion = next(
            d for d in [x for x in DB.by_type(CardType.ALIADO) if x.numero.lstrip("0") not in ("1", "15", "28")]
            if "caballero" in razas_de(d)
            and type(d.coste_oro) is int and d.coste_oro >= 2
        )
        carta = CardInst(
            uid=game.state.nuevo_uid(), def_id=definicion.id, owner=0,
            controller=0, zona=Zone.LINEA_DEFENSA,
            texto_flags=definicion.texto_flags,
        )
        pagador.linea_defensa.append(carta)
        generar_oro(game, 0, 1, restriccion={
            "accion": "jugar_carta",
            "cualquiera_de": [{"raza": "Caballero"}],
            "coste_impreso_min": 2,
        })
        coste = Coste(
            oro=1, accion="subir", n=1, seleccion=(carta.uid,),
        )
        contexto = {
            "filtro_oro": "Aliados",
            "coste_impreso": definicion.coste_oro,
            "razas_carta": tuple(razas_de(definicion)),
        }

        plan = _preparar_pago_subir(game, 0, coste, **contexto)
        pago = pagar_accion(game, 0, coste, _plan_subir=plan, **contexto)

        self.assertEqual(pago.cartas, [carta.uid])
        self.assertIs(carta.zona, Zone.MANO)
        self.assertEqual(pagador.oro_virtual, 0)

    def test_consulta_no_materializa_todas_las_asignaciones_estrategicas(self):
        game = nueva()
        pagador = game.state.jugadores[0]
        pagador.reserva_oro.clear()
        # 40 grupos con vencimiento/restricción distintos producen
        # C(40, 20) paquetes posibles; para detectar ambigüedad solo hacen
        # falta dos testigos.
        for minimo in range(40):
            generar_oro(game, 0, 1, restriccion={
                "accion": "jugar_carta",
                "coste_impreso_min": minimo,
            })
        coste = Coste(oro=20, n=0)

        with patch(
            "myl.engine.oro_virtual.enumerar_asignaciones_oro_virtual",
            side_effect=AssertionError("la consulta enumeró todas las asignaciones"),
        ):
            puede, motivo = puede_pagar_accion(
                game, 0, coste, filtro_oro="Aliados", coste_impreso=50,
            )

        self.assertTrue(puede, motivo)
        self.assertIn("elegir", motivo)
        self.assertEqual(pagador.oro_virtual, 40)

    def test_creditos_equivalentes_en_orden_inverso_no_piden_eleccion(self):
        game = nueva()
        pagador = game.state.jugadores[0]
        pagador.reserva_oro.clear()
        primero = {
            "accion": "jugar_carta",
            "cualquiera_de": [
                {"tipo": "Armas"}, {"raza": "Caballero"},
            ],
            "coste_impreso_min": 2,
        }
        segundo = {
            "accion": "jugar_carta",
            "cualquiera_de": [
                {"raza": "Caballero"}, {"tipo": "Armas"},
            ],
            "coste_impreso_min": 2,
        }
        generar_oro(game, 0, 1, restriccion=primero)
        generar_oro(game, 0, 1, restriccion=segundo)
        coste = Coste(oro=1, n=0)
        contexto = {
            "filtro_oro": "Aliados", "coste_impreso": 3,
            "razas_carta": ("caballero",),
        }

        self.assertTrue(puede_pagar_accion(game, 0, coste, **contexto)[0])
        pagar_accion(game, 0, coste, **contexto)
        self.assertEqual(pagador.oro_virtual, 1)

    def test_creditos_de_tipo_y_raza_distintos_siguen_pidiendo_eleccion(self):
        game = nueva()
        pagador = game.state.jugadores[0]
        pagador.reserva_oro.clear()
        generar_oro(game, 0, 1, restriccion={
            "accion": "jugar_carta", "tipo": "Aliados",
        })
        generar_oro(game, 0, 1, restriccion={
            "accion": "jugar_carta",
            "cualquiera_de": [{"raza": "Caballero"}],
        })
        coste = Coste(oro=1, n=0)
        contexto = {
            "filtro_oro": "Aliados", "coste_impreso": 3,
            "razas_carta": ("caballero",),
        }

        puede, motivo = puede_pagar_accion(game, 0, coste, **contexto)
        self.assertTrue(puede, motivo)
        with self.assertRaisesRegex(CosteNoPagable, "elegir entre créditos"):
            pagar_accion(game, 0, coste, **contexto)
        self.assertEqual(pagador.oro_virtual, 2)

    @staticmethod
    def foto(game: Game):
        st = game.state
        return (
            tuple((c.identificador, c.cantidad, c.restriccion, c.duracion,
                   c.turno_generacion) for p in st.jugadores
                  for c in p.creditos_oro_virtual),
            tuple((e.tipo, e.jugador, dict(e.datos)) for e in st.log.events),
            tuple((p.indice, z.value, tuple(c.uid for c in p.zona(z)))
                  for p in st.jugadores for z in Zone),
            game.rng.getstate(), st.rng.getstate(),
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
