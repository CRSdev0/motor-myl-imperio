"""Auditoría de Buscar con destino jugar (fixtures genéricos, sin catálogo)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, CardDb, CardType, Game, Zone  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402
from myl.engine.continuas import _Declaracion  # noqa: E402
from myl.engine.costes import Coste, puede_pagar_accion  # noqa: E402
from myl.engine.efectos import aplicar_programa  # noqa: E402
from myl.engine.timing import TP  # noqa: E402


DB = CardDb.load()


def nueva(seed: int = 76201) -> Game:
    game = Game(
        [construir_mazo(DB, seed=seed, nombre="A"),
         construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 17, nombres=("A", "B"),
    )
    while game.pendientes_mul:
        game.aplicar(game.acciones_legales()[0])
    for player in game.state.jugadores:
        for zone in Zone:
            player.zona(zone).clear()
        player.ha_perdido = False
    game.elecciones.clear()
    game.state.log.clear()
    game.state.ganador = None
    game.state.tp = __import__("myl.engine.timing", fromlist=["TP"]).TP.VIGILIA_LIBRE
    game.state.turno_de = 0
    return game


def definicion(tipo: CardType, *, coste_min: int | None = None):
    return next(
        d for d in DB.all()
        if d.tipo is tipo
        and (coste_min is None or (d.coste_oro or 0) >= coste_min)
    )


def poner(game: Game, d, owner: int, zona: Zone) -> CardInst:
    inst = CardInst(
        uid=game.state.nuevo_uid(), def_id=d.id, owner=owner,
        controller=owner if zona.en_juego else None, zona=zona,
        texto_flags=d.texto_flags,
    )
    game.state.jugadores[owner].zona(zona).append(inst)
    return inst


def poner_oro(game: Game, jugador: int, cantidad: int) -> list[CardInst]:
    return [
        poner(game, definicion(CardType.ORO), jugador, Zone.RESERVA_ORO)
        for _ in range(cantidad)
    ]


def buscar_y_jugar(
    game: Game, jugador: int, carta: CardInst, *, origen: str = "castillo_propio",
    sin_pagar_coste_impreso: bool = False, autorizar: bool = True,
    filtro=None,
):
    params = {
        "n": 1, "origen": origen, "destino": "jugar",
        "seleccion": [carta.uid],
        "jugador_juega": jugador,
        "autorizar_jugar_desde_origen": autorizar,
        "sin_pagar_coste_impreso": sin_pagar_coste_impreso,
    }
    if filtro is not None:
        params["filtro"] = filtro
    return aplicar_programa(game, [{
        "v": "buscar",
        "params": params,
    }], jugador)


def agregar_etb(game: Game, inst: CardInst, pasos: list[dict]) -> None:
    game.habilidades[inst.def_id] = {
        "nombre": "Fixture de Buscar/Jugar",
        "programa": [{
            "evento": "etb", "clave": "fixture:etb_buscar_jugar",
            "op": "secuencia", "pasos": pasos,
        }],
        "completo": False, "completo_carta": False,
    }


class BuscarJugar(unittest.TestCase):
    def test_aliado_se_juega_y_paga_el_coste_impreso(self):
        game = nueva()
        d = definicion(CardType.ALIADO, coste_min=1)
        elegido = poner(game, d, 0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        agregar_etb(game, elegido, [{"v": "robar", "params": {"n": 0}}])
        oros = poner_oro(game, 0, int(d.coste_oro or 0))
        antes = len(game.state.jugadores[0].oro_pagado)

        resultado = buscar_y_jugar(game, 0, elegido)

        self.assertEqual(resultado["errores"], {})
        self.assertIs(elegido.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(elegido.owner, 0)
        self.assertEqual(elegido.controller, 0)
        self.assertEqual(
            len(game.state.jugadores[0].oro_pagado), antes + len(oros),
        )
        self.assertTrue(all(oro.zona is Zone.ORO_PAGADO for oro in oros))
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 1)
        self.assertEqual(len(game.state.log.of_type("etb_dispara")), 1)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)

    def test_autorizacion_explicita_exime_coste_impreso(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO, coste_min=1),
                        0, Zone.CEMENTERIO)

        resultado = buscar_y_jugar(
            game, 0, elegido, origen="cementerio_propio",
            sin_pagar_coste_impreso=True,
        )

        self.assertEqual(resultado["errores"], {})
        self.assertIs(elegido.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(elegido.jugada_sin_coste_impreso)
        self.assertEqual(len(game.state.jugadores[0].oro_pagado), 0)
        self.assertEqual(len(game.state.log.of_type("jugada_sin_coste")), 1)

    def test_totem_se_juega_por_la_ruta_comun_a_linea_de_apoyo(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.TOTEM, coste_min=1),
                        0, Zone.CEMENTERIO)
        coste = int(DB.get(elegido.def_id).coste_oro or 0)
        poner_oro(game, 0, coste)

        resultado = buscar_y_jugar(
            game, 0, elegido, origen="cementerio_propio",
        )

        self.assertEqual(resultado["errores"], {})
        self.assertIs(elegido.zona, Zone.LINEA_APOYO)
        self.assertIs(elegido.controller, 0)
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 1)

    def test_veto_de_origen_se_aplica_sin_pagar(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO, coste_min=1),
                        0, Zone.CEMENTERIO)
        fuente = poner(game, definicion(CardType.TOTEM), 1, Zone.LINEA_APOYO)
        veto = _Declaracion(
            clave="fixture:no_jugar_desde_cementerio",
            texto="No puedes jugar cartas desde Cementerio.",
            objetivo="jugar_desde_zona", prohibe="jugar_desde_zona",
        )
        veto.alcance = "oponente"
        veto.zonas = ("cementerio",)
        game.restricciones_declaradas[fuente.def_id] = [veto]
        poner_oro(game, 0, int(DB.get(elegido.def_id).coste_oro or 0))
        pagos_antes = len(game.state.log.of_type("coste_pagado"))

        resultado = buscar_y_jugar(
            game, 0, elegido, origen="cementerio_propio",
        )

        self.assertEqual(resultado["errores"], {})
        self.assertIs(elegido.zona, Zone.CEMENTERIO)
        self.assertEqual(len(game.state.log.of_type("coste_pagado")), pagos_antes)
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 0)
        self.assertEqual(len(game.state.log.of_type("buscar_jugar_no_realizada")), 1)

    def test_veto_a_jugar_sin_coste_sigue_vigente(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO, coste_min=1),
                        0, Zone.CEMENTERIO)
        fuente = poner(game, definicion(CardType.TOTEM), 1, Zone.LINEA_APOYO)
        veto = _Declaracion(
            clave="fixture:no_jugar_sin_coste",
            texto="No puedes jugar cartas sin pagar su coste.",
            objetivo="jugar_sin_coste", prohibe="jugar_sin_coste",
        )
        veto.alcance = "oponente"
        game.restricciones_declaradas[fuente.def_id] = [veto]

        resultado = buscar_y_jugar(
            game, 0, elegido, origen="cementerio_propio",
            sin_pagar_coste_impreso=True,
        )

        self.assertEqual(resultado["errores"], {})
        self.assertIs(elegido.zona, Zone.CEMENTERIO)
        self.assertEqual(len(game.state.log.of_type("jugada_sin_coste")), 0)
        self.assertEqual(len(game.state.log.of_type("coste_pagado")), 0)

    def test_sin_coste_impreso_conserva_coste_adicional_de_jugar(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO, coste_min=1),
                        0, Zone.CEMENTERIO)
        elegido.coste_adicional = 1
        poner_oro(game, 0, 1)

        resultado = buscar_y_jugar(
            game, 0, elegido, origen="cementerio_propio",
            sin_pagar_coste_impreso=True,
        )

        self.assertEqual(resultado["errores"], {})
        self.assertIs(elegido.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(game.state.log.of_type("coste_pagado")), 1)
        self.assertEqual(game.state.jugadores[0].n_oro_disponible, 0)
        self.assertEqual(len(game.state.log.of_type("jugada_sin_coste")), 1)

    def test_buscar_y_jugar_cobra_costes_separados(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO, coste_min=1),
                        0, Zone.CEMENTERIO)
        oro_fuente = poner(game, definicion(CardType.TOTEM), 1, Zone.LINEA_APOYO)
        declaracion = _Declaracion(
            clave="fixture:buscar_cuesta_oro",
            texto="Buscar cuesta un Oro.",
            costes_adicionales=[{
                "accion": "buscar", "pagador": "controlador",
                "origenes": ["cementerio"],
                "coste": {"tipo": "oro", "n": 1},
            }],
        )
        game.continuas_declaradas[oro_fuente.def_id] = [declaracion]
        poner_oro(game, 0, 1 + int(DB.get(elegido.def_id).coste_oro or 0))

        resultado = aplicar_programa(game, [{
            "v": "buscar", "params": {
                "n": 1, "origen": "cementerio_propio", "destino": "jugar",
                "seleccion": [elegido.uid], "jugador_juega": 0,
                "autorizar_jugar_desde_origen": True,
            },
        }], 0)

        self.assertTrue(resultado["pendientes"])
        self.assertEqual(elegido.zona, Zone.CEMENTERIO)
        self.assertEqual(len(game.state.log.of_type("buscar_coste_adicional_pagado")), 0)
        game.aplicar(Action.elegir_opcion("pagar"))

        self.assertEqual(resultado["errores"], {})
        self.assertIs(elegido.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(game.state.log.of_type("buscar_coste_adicional_pagado")), 1)
        pagos = game.state.log.of_type("coste_pagado")
        self.assertEqual(len(pagos), 2)
        self.assertEqual({e.datos["motivo"] for e in pagos}, {
            "Coste adicional de Buscar", f"jugar {DB.get(elegido.def_id).nombre}",
        })
        tipos = [e.tipo for e in game.state.log]
        self.assertLess(
            tipos.index("buscar_coste_adicional_pagado"),
            tipos.index("carta_jugada_declarada"),
        )
        self.assertLess(
            next(i for i, e in enumerate(game.state.log)
                 if e.tipo == "coste_pagado"
                 and e.datos.get("motivo") == "Coste adicional de Buscar"),
            next(i for i, e in enumerate(game.state.log)
                 if e.tipo == "mover" and e.datos.get("carta") == elegido.uid),
        )

    def test_buscar_y_jugar_pide_asignaciones_separadas_de_creditos(self):
        game = nueva()
        aliado = next(
            d for d in DB.by_type(CardType.ALIADO) if d.coste_oro == 1
        )
        elegido = poner(game, aliado, 0, Zone.CEMENTERIO)
        oro_fuente = poner(game, definicion(CardType.TOTEM), 1, Zone.LINEA_APOYO)
        declaracion = _Declaracion(
            clave="fixture:buscar_cuesta_oro_creditos",
            texto="Buscar cuesta un Oro.",
            costes_adicionales=[{
                "accion": "buscar", "pagador": "controlador",
                "origenes": ["cementerio"],
                "coste": {"tipo": "oro", "n": 1},
            }],
        )
        game.continuas_declaradas[oro_fuente.def_id] = [declaracion]
        p = game.state.jugadores[0]
        game.state.generar_oro_virtual(0, 1)
        libre_buscar, = p.creditos_oro_virtual
        game.state.generar_oro_virtual(0, 1)
        libre_jugar, = p.creditos_oro_virtual[-1:]
        libre_jugar.turno_generacion -= 1
        game.state.generar_oro_virtual(0, 1, filtro="Aliados")
        restringido_jugar, = p.creditos_oro_virtual[-1:]

        resultado = aplicar_programa(game, [{
            "v": "buscar", "params": {
                "n": 1, "origen": "cementerio_propio", "destino": "jugar",
                "seleccion": [elegido.uid], "jugador_juega": 0,
                "autorizar_jugar_desde_origen": True,
            },
        }], 0, fuente=oro_fuente)

        self.assertTrue(resultado["pendientes"])
        self.assertEqual(game.elecciones[0].opciones, ("pagar", "no_pagar"))
        game.aplicar(Action.elegir_opcion("pagar"))
        self.assertEqual(
            set(game.elecciones[0].opciones),
            {f"{libre_buscar.identificador}:1",
             f"{libre_jugar.identificador}:1"},
        )
        asignacion_buscar = f"{libre_jugar.identificador}:1"
        game.aplicar(Action.elegir_opcion(asignacion_buscar))

        # Buscar ya consumió el lote elegido. Jugar presenta una segunda
        # elección completa, sin reutilizar aquella asignación ni cobrar aún.
        self.assertEqual(libre_jugar.cantidad, 0)
        self.assertEqual(libre_buscar.cantidad, 1)
        self.assertEqual(restringido_jugar.cantidad, 1)
        self.assertEqual(elegido.zona, Zone.CEMENTERIO)
        self.assertEqual(len(game.elecciones), 1)
        opciones_jugar = game.elecciones[0].opciones
        self.assertEqual(len(opciones_jugar), 2)
        self.assertTrue(all(asignacion_buscar not in opcion
                            for opcion in opciones_jugar))
        self.assertEqual(
            set(opciones_jugar),
            {f"{libre_buscar.identificador}:1",
             f"{restringido_jugar.identificador}:1"},
        )
        game.aplicar(Action.elegir_opcion(opciones_jugar[0]))

        self.assertEqual(resultado["errores"], {})
        self.assertIs(elegido.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(libre_buscar.cantidad + libre_jugar.cantidad
                         + restringido_jugar.cantidad, 1)
        self.assertEqual(len(game.state.log.of_type("coste_pagado")), 2)
        self.assertEqual(
            len(game.state.log.of_type("buscar_coste_adicional_pagado")), 1,
        )
        self.assertEqual(len(game.state.log.of_type("carta_jugada_declarada")), 1)
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 1)
        self.assertFalse(game.elecciones)

    def test_seleccion_de_credito_se_reanuda_hasta_eleccion_etb(self):
        game = nueva()
        aliado = next(
            d for d in DB.by_type(CardType.ALIADO) if d.coste_oro == 1
        )
        elegido = poner(game, aliado, 0, Zone.CEMENTERIO)
        objetivo_1 = poner(game, definicion(CardType.TOTEM), 0, Zone.CEMENTERIO)
        objetivo_2 = poner(game, definicion(CardType.TALISMAN), 0, Zone.CEMENTERIO)
        agregar_etb(game, elegido, [{
            "v": "buscar", "params": {
                "n": 1, "origen": "cementerio_propio",
            },
        }])
        p = game.state.jugadores[0]
        game.state.generar_oro_virtual(0, 1)
        libre, = p.creditos_oro_virtual
        game.state.generar_oro_virtual(0, 1, filtro="Aliados")
        aliado_restringido, = p.creditos_oro_virtual[-1:]

        resultado = buscar_y_jugar(
            game, 0, elegido, origen="cementerio_propio",
        )

        self.assertEqual(len(game.elecciones), 1)
        credit_options = game.elecciones[0].opciones
        self.assertEqual(len(credit_options), 2)
        self.assertIs(elegido.zona, Zone.CEMENTERIO)
        seleccion_credito = f"{aliado_restringido.identificador}:1"
        self.assertIn(seleccion_credito, credit_options)
        game.aplicar(Action.elegir_opcion(seleccion_credito))

        # La elección que aparece ahora procede del ETB. El pago y la entrada
        # ocurrieron una vez; confirmar el ETB no debe volver a jugar ni cobrar.
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(set(game.elecciones[0].candidatos),
                         {objetivo_1.uid, objetivo_2.uid})
        self.assertIs(elegido.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(aliado_restringido.cantidad, 0)
        self.assertEqual(libre.cantidad, 1)
        self.assertEqual(len(game.state.log.of_type("coste_pagado")), 1)
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 1)
        game.aplicar(Action.elegir_cartas((objetivo_1.uid,)))

        self.assertEqual(resultado["errores"], {})
        self.assertIs(objetivo_1.zona, Zone.MANO)
        self.assertIs(objetivo_2.zona, Zone.CEMENTERIO)
        self.assertEqual(len(game.state.log.of_type("coste_pagado")), 1)
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 1)
        self.assertFalse(game.elecciones)

    def test_veto_de_origen_se_revalida_despues_de_elegir_zona(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO, coste_min=1),
                        0, Zone.CEMENTERIO)
        poner(game, definicion(CardType.ALIADO), 0, Zone.DESTIERRO)
        poner_oro(game, 0, int(DB.get(elegido.def_id).coste_oro or 0))

        resultado = aplicar_programa(game, [{
            "v": "buscar", "params": {
                "n": 1, "origenes": ["cementerio_propio", "destierro_propio"],
                "destino": "jugar", "jugador_juega": 0,
                "autorizar_jugar_desde_origen": True,
            },
        }], 0)
        self.assertTrue(resultado["pendientes"])
        game.aplicar(Action.elegir_opcion("cementerio_propio"))
        self.assertTrue(game.elecciones)

        fuente = poner(game, definicion(CardType.TOTEM), 1, Zone.LINEA_APOYO)
        veto = _Declaracion(
            clave="fixture:no_jugar_desde_cementerio_tardio",
            texto="No puedes jugar desde Cementerio.",
            objetivo="jugar_desde_zona", prohibe="jugar_desde_zona",
        )
        veto.alcance = "oponente"
        veto.zonas = ("cementerio",)
        game.restricciones_declaradas[fuente.def_id] = [veto]
        pagos_antes = len(game.state.log.of_type("coste_pagado"))

        game.aplicar(Action.elegir_cartas((elegido.uid,)))

        self.assertIs(elegido.zona, Zone.CEMENTERIO)
        self.assertEqual(len(game.state.log.of_type("coste_pagado")), pagos_antes)
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 0)
        self.assertEqual(len(game.state.log.of_type("buscar_jugar_no_realizada")), 1)

    def test_eleccion_privada_no_publica_uid_hasta_declarar_jugada(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO, coste_min=1),
                        0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        poner_oro(game, 0, int(DB.get(elegido.def_id).coste_oro or 0))

        resultado = aplicar_programa(game, [{
            "v": "buscar", "params": {
                "n": 1, "origen": "castillo_propio", "destino": "jugar",
                "jugador_juega": 0, "autorizar_jugar_desde_origen": True,
            },
        }], 0)
        self.assertTrue(resultado["pendientes"])
        self.assertNotIn(str(elegido.uid), repr(game.eventos_publicos()))
        self.assertEqual(len(game.elecciones_para(0)), 1)
        self.assertEqual(len(game.elecciones_para(1)), 0)

        game.aplicar(Action.elegir_cartas((elegido.uid,)))

        declaracion = next(
            e for e in game.eventos_publicos()
            if e["tipo"] == "carta_jugada_declarada"
        )
        self.assertEqual(declaracion["carta"], elegido.uid)
        self.assertIs(elegido.zona, Zone.LINEA_DEFENSA)

    def test_origen_rival_conserva_dueno_y_el_controlador_juega(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO, coste_min=1),
                        1, Zone.DESTIERRO)
        poner_oro(game, 0, int(DB.get(elegido.def_id).coste_oro or 0))

        resultado = buscar_y_jugar(
            game, 0, elegido, origen="destierro_rival",
        )

        self.assertEqual(resultado["errores"], {})
        self.assertIs(elegido.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(elegido.owner, 1)
        self.assertEqual(elegido.controller, 0)
        self.assertIn(elegido, game.state.jugadores[0].linea_defensa)

    def test_sin_autorizacion_de_origen_rechaza_antes_de_pagar_o_mover(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO, coste_min=1),
                        1, Zone.CASTILLO)
        poner(game, definicion(CardType.ORO), 0, Zone.RESERVA_ORO)
        antes = (tuple(c.uid for c in game.state.jugadores[0].castillo),
                 tuple(c.uid for c in game.state.jugadores[1].castillo),
                 tuple(c.uid for c in game.state.jugadores[0].oro_pagado),
                 len(game.state.log), repr(game.rng.getstate()))

        resultado = buscar_y_jugar(
            game, 0, elegido, origen="castillo_rival", autorizar=False,
        )

        self.assertTrue(resultado["errores"])
        self.assertIs(elegido.zona, Zone.CASTILLO)
        self.assertEqual(
            (tuple(c.uid for c in game.state.jugadores[0].castillo),
             tuple(c.uid for c in game.state.jugadores[1].castillo),
             tuple(c.uid for c in game.state.jugadores[0].oro_pagado),
             len(game.state.log), repr(game.rng.getstate())), antes,
        )

    def test_efecto_autorizado_puede_jugar_fuera_de_vigilia(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO, coste_min=1),
                        0, Zone.CEMENTERIO)
        poner_oro(game, 0, int(DB.get(elegido.def_id).coste_oro or 0))
        game.state.tp = TP.ROBAR_Y_LIMITE

        resultado = buscar_y_jugar(
            game, 0, elegido, origen="cementerio_propio",
        )

        self.assertEqual(resultado["errores"], {})
        self.assertIs(elegido.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 1)

    def test_coste_impagable_no_revela_mueve_ni_paga(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO, coste_min=2),
                        0, Zone.CEMENTERIO)
        antes = (tuple(c.uid for c in game.state.jugadores[0].castillo),
                 tuple(c.uid for c in game.state.jugadores[0].oro_pagado),
                 len(game.state.log.of_type("coste_pagado")),
                 repr(game.rng.getstate()))

        resultado = buscar_y_jugar(
            game, 0, elegido, origen="cementerio_propio",
        )

        self.assertEqual(resultado["errores"], {})
        self.assertIs(elegido.zona, Zone.CEMENTERIO)
        self.assertEqual(len(game.state.log.of_type("buscar_jugar_no_realizada")), 1)
        self.assertEqual(len(game.state.log.of_type("carta_jugada_declarada")), 0)
        self.assertEqual(len(game.state.log.of_type("mover")), 0)
        self.assertEqual(
            (tuple(c.uid for c in game.state.jugadores[0].castillo),
             tuple(c.uid for c in game.state.jugadores[0].oro_pagado),
             len(game.state.log.of_type("coste_pagado")),
             repr(game.rng.getstate())), antes,
        )

    def test_coste_de_jugar_que_requiere_seleccion_se_rechaza_sin_parcialidad(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO, coste_min=1),
                        0, Zone.CEMENTERIO)
        elegido.coste_adicional = {"accion": "descartar", "n": 1}
        poner_oro(game, 0, int(DB.get(elegido.def_id).coste_oro or 0))
        mano_antes = tuple(c.uid for c in game.state.jugadores[0].mano)

        resultado = buscar_y_jugar(
            game, 0, elegido, origen="cementerio_propio",
        )

        self.assertEqual(resultado["errores"], {})
        self.assertIs(elegido.zona, Zone.CEMENTERIO)
        self.assertEqual(tuple(c.uid for c in game.state.jugadores[0].mano), mano_antes)
        self.assertEqual(len(game.state.log.of_type("coste_pagado")), 0)
        self.assertEqual(len(game.state.log.of_type("carta_jugada_declarada")), 0)
        self.assertEqual(len(game.state.log.of_type("mover")), 0)
        self.assertEqual(len(game.state.log.of_type("buscar_jugar_no_realizada")), 1)

    def test_buscar_castillo_con_jugada_impagable_baraja_al_cerrar(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO, coste_min=2),
                        0, Zone.CASTILLO)
        restante = poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        poner_oro(game, 0, 1)

        resultado = aplicar_programa(game, [{
            "v": "buscar", "params": {
                "n": 1, "origen": "castillo_propio", "destino": "jugar",
                "seleccion": [elegido.uid], "jugador_juega": 0,
                "autorizar_jugar_desde_origen": True,
            },
        }], 0)

        self.assertEqual(resultado["errores"], {})
        self.assertIs(elegido.zona, Zone.CASTILLO)
        self.assertIs(restante.zona, Zone.CASTILLO)
        self.assertEqual(len(game.state.log.of_type("coste_pagado")), 0)
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 0)
        self.assertEqual(len(game.state.log.of_type("buscar_jugar_no_realizada")), 1)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)
        self.assertNotIn(str(elegido.uid), repr(game.eventos_publicos()))

    def test_jugada_no_realizada_no_cumple_luego(self):
        game = nueva()
        no_jugable = poner(game, definicion(CardType.TALISMAN),
                           0, Zone.CEMENTERIO)
        poner(game, definicion(CardType.ORO), 0, Zone.CASTILLO)

        resultado = aplicar_programa(game, [{
            "op": "luego",
            "verbos_1": ["buscar"],
            "verbos_2": ["robar"],
            "n": 1,
            "origen": "cementerio_propio",
            "destino": "jugar",
            "seleccion": [no_jugable.uid],
            "jugador_juega": 0,
            "autorizar_jugar_desde_origen": True,
        }], 0)

        self.assertEqual(resultado["errores"], {})
        self.assertIs(no_jugable.zona, Zone.CEMENTERIO)
        self.assertEqual(len(game.state.jugadores[0].mano), 0)
        self.assertEqual(len(game.state.log.of_type("buscar_jugar_no_realizada")), 1)
        self.assertEqual(len(game.state.log.of_type("luego_primera_completa")), 0)

    def test_arma_talisman_y_oro_se_rechazan_sin_mover(self):
        for tipo in (CardType.ARMA, CardType.TALISMAN, CardType.ORO):
            with self.subTest(tipo=tipo):
                game = nueva(76210 + len(tipo.value))
                elegido = poner(game, definicion(tipo), 0, Zone.CEMENTERIO)
                poner(game, definicion(CardType.ORO), 0, Zone.RESERVA_ORO)
                antes = len(game.state.log)

                resultado = buscar_y_jugar(
                    game, 0, elegido, origen="cementerio_propio",
                )

                self.assertEqual(resultado["errores"], {})
                self.assertIs(elegido.zona, Zone.CEMENTERIO)
                no_jugadas = game.state.log.of_type("buscar_jugar_no_realizada")
                self.assertEqual(len(no_jugadas), 1)
                self.assertTrue(no_jugadas[0].datos["motivo"])
                self.assertGreater(len(game.state.log), antes)

    def test_last_castillo_defeat_cuts_etb_shuffle_and_outer_program(self):
        game = nueva()
        ultima = poner(game, definicion(CardType.ALIADO, coste_min=1),
                       0, Zone.CASTILLO)
        agregar_etb(game, ultima, [{"v": "robar", "params": {"n": 1}}])
        poner_oro(game, 0, int(DB.get(ultima.def_id).coste_oro or 0))

        resultado = aplicar_programa(game, [
            {"v": "buscar", "params": {
                "n": 1, "origen": "castillo_propio", "destino": "jugar",
                "seleccion": [ultima.uid], "jugador_juega": 0,
                "autorizar_jugar_desde_origen": True,
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)

        self.assertEqual(game.state.ganador, 1)
        self.assertEqual(len(game.state.jugadores[0].mano), 0)
        self.assertEqual(len(game.state.log.of_type("etb_dispara")), 0)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 0)
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 0)
        self.assertEqual(resultado["errores"], {})

    def test_etb_con_eleccion_suspende_buscar_y_programa_exterior(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO, coste_min=1),
                        0, Zone.CEMENTERIO)
        otra = poner(game, definicion(CardType.ALIADO), 0, Zone.DESTIERRO)
        poner(game, definicion(CardType.ORO), 0, Zone.CASTILLO)
        agregar_etb(game, elegido, [{
            "v": "buscar", "params": {
                "n": 1, "origen": "destierro_propio", "destino": "cementerio",
            },
        }])
        poner_oro(game, 0, int(DB.get(elegido.def_id).coste_oro or 0))

        resultado = aplicar_programa(game, [
            {"v": "buscar", "params": {
                "n": 1, "origen": "cementerio_propio", "destino": "jugar",
                "seleccion": [elegido.uid], "jugador_juega": 0,
                "autorizar_jugar_desde_origen": True,
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)

        self.assertTrue(resultado["pendientes"])
        self.assertEqual(len(game.state.jugadores[0].mano), 0)
        self.assertIs(elegido.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 1)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 0)

        game.aplicar(Action.elegir_cartas((otra.uid,)))

        self.assertEqual(len(game.state.jugadores[0].mano), 1)
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 1)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 0)

    def test_disparador_de_jugada_sin_coste_suspende_antes_de_entrada(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO, coste_min=1),
                        0, Zone.CEMENTERIO)
        objetivo_trigger = poner(game, definicion(CardType.TOTEM),
                                 0, Zone.DESTIERRO)
        fuente = poner(game, definicion(CardType.TOTEM), 0, Zone.LINEA_APOYO)
        poner(game, definicion(CardType.ORO), 0, Zone.CASTILLO)
        poner(game, definicion(CardType.ORO), 0, Zone.CASTILLO)
        agregar_etb(game, elegido, [{"v": "robar", "params": {"n": 1}}])
        game.habilidades[fuente.def_id] = {
            "nombre": "Fixture de disparo al jugar sin coste",
            "programa": [{
                "evento": "jugada_sin_coste",
                "clave": "fixture:intercepta_jugada_sin_coste",
                "op": "secuencia",
                "pasos": [{"v": "buscar", "params": {
                    "n": 1, "origen": "destierro_propio",
                    "destino": "cementerio",
                }}],
            }],
            "completo": False, "completo_carta": False,
        }

        resultado = aplicar_programa(game, [
            {"v": "buscar", "params": {
                "n": 1, "origen": "cementerio_propio", "destino": "jugar",
                "seleccion": [elegido.uid], "jugador_juega": 0,
                "autorizar_jugar_desde_origen": True,
                "sin_pagar_coste_impreso": True,
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)

        self.assertTrue(resultado["pendientes"])
        self.assertIs(elegido.zona, Zone.CEMENTERIO)
        self.assertIs(objetivo_trigger.zona, Zone.DESTIERRO)
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 0)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 0)
        self.assertEqual(len(game.state.jugadores[0].mano), 0)

        game.aplicar(Action.elegir_cartas((objetivo_trigger.uid,)))

        self.assertIs(elegido.zona, Zone.LINEA_DEFENSA)
        self.assertIs(objetivo_trigger.zona, Zone.CEMENTERIO)
        self.assertEqual(len(game.state.log.of_type("jugada_sin_coste")), 1)
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 1)
        self.assertEqual(len(game.state.log.of_type("etb_dispara")), 1)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 0)
        robos = game.state.log.of_type("robar")
        self.assertCountEqual([evento.datos["n"] for evento in robos], [1, 1])
        self.assertEqual(len(game.state.jugadores[0].mano), 2)
        self.assertEqual(len(game.elecciones), 0)

    def test_impagable_sin_coste_impreso_no_consumo_parcial_ni_declaracion(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO, coste_min=1),
                        0, Zone.CASTILLO)
        resto = poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        elegido.coste_adicional = 2
        jugador = game.state.jugadores[0]
        jugador.oro_virtual = 1
        jugador.oro_virtual_filtro = ""

        resultado = buscar_y_jugar(
            game, 0, elegido, sin_pagar_coste_impreso=True,
        )

        self.assertEqual(resultado["errores"], {})
        self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])
        self.assertEqual(game.state.log.of_type("coste_pagado"), [])
        self.assertEqual(jugador.oro_virtual, 1)
        self.assertEqual(jugador.oro_virtual_filtro, "")
        self.assertIs(elegido.zona, Zone.CASTILLO)
        self.assertIs(resto.zona, Zone.CASTILLO)
        self.assertEqual(len(game.state.log.of_type("buscar_jugar_no_realizada")), 1)
        self.assertNotIn(str(elegido.uid), repr(game.eventos_publicos()))
        self.assertNotIn(DB.get(elegido.def_id).nombre, repr(game.eventos_publicos()))
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)

    def test_impagable_sin_oro_no_publica_declaracion_ni_pago_fallido(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO, coste_min=1),
                        0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        elegido.coste_adicional = 2

        resultado = buscar_y_jugar(
            game, 0, elegido, sin_pagar_coste_impreso=True,
        )

        self.assertEqual(resultado["errores"], {})
        self.assertIs(elegido.zona, Zone.CASTILLO)
        self.assertEqual(game.state.log.of_type("coste_pagado"), [])
        self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])
        self.assertEqual(len(game.state.log.of_type("buscar_jugar_no_realizada")), 1)
        self.assertNotIn(str(elegido.uid), repr(game.eventos_publicos()))
        self.assertNotIn(DB.get(elegido.def_id).nombre, repr(game.eventos_publicos()))
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)

    def test_pagador_directo_impagable_no_consumo_oro_virtual(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO), 0, Zone.CEMENTERIO)
        jugador = game.state.jugadores[0]
        jugador.oro_virtual = 1
        jugador.oro_virtual_filtro = "Armas"
        oro_fisico = poner_oro(game, 0, 1)[0]
        log_antes = len(game.state.log)
        rng_antes = repr(game.rng.getstate())

        pagado = game._pagar_coste(
            0, 3, elegido.uid, "regresion_pago_atomico",
        )

        self.assertFalse(pagado)
        self.assertEqual(jugador.oro_virtual, 1)
        self.assertEqual(jugador.oro_virtual_filtro, "Armas")
        self.assertIs(oro_fisico.zona, Zone.RESERVA_ORO)
        self.assertEqual(len(game.state.log), log_antes)
        self.assertEqual(repr(game.rng.getstate()), rng_antes)

    def test_pagador_directo_respeta_filtro_y_no_consumo_oro_restringido(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO), 0, Zone.CEMENTERIO)
        jugador = game.state.jugadores[0]
        jugador.oro_virtual = 1
        jugador.oro_virtual_filtro = "Armas"
        log_antes = len(game.state.log)

        pagado = game._pagar_coste(
            0, 1, elegido.uid, "filtro_incompatible",
            filtro_oro="Aliados",
        )

        self.assertFalse(pagado)
        self.assertEqual(jugador.oro_virtual, 1)
        self.assertEqual(jugador.oro_virtual_filtro, "Armas")
        self.assertEqual(len(game.state.log), log_antes)

    def test_consulta_filtrada_de_pagabilidad_es_pura(self):
        game = nueva()
        carta = poner(game, definicion(CardType.ALIADO, coste_min=1),
                      0, Zone.MANO)
        jugador = game.state.jugadores[0]
        jugador.oro_virtual = 1
        jugador.oro_virtual_filtro = "Armas"
        log_antes = tuple(game.state.log)
        rng_antes = repr(game.rng.getstate())
        rng_state_antes = repr(game.state.rng.getstate())

        self.assertFalse(game.puede_pagar(0, 1, "Aliados"))
        self.assertNotIn(Action.jugar(carta.uid), game._acciones_jugar(jugador))
        puede, _ = puede_pagar_accion(
            game, 0, Coste(oro=1), filtro_oro="Aliados",
        )

        self.assertFalse(puede)
        self.assertEqual(tuple(game.state.log), log_antes)
        self.assertEqual(repr(game.rng.getstate()), rng_antes)
        self.assertEqual(repr(game.state.rng.getstate()), rng_state_antes)
        self.assertEqual(jugador.oro_virtual, 1)
        self.assertEqual(jugador.oro_virtual_filtro, "Armas")

    def test_oro_virtual_condicionado_no_paga_una_carta_de_otro_tipo(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO, coste_min=1),
                        0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        elegido.coste_adicional = 1
        jugador = game.state.jugadores[0]
        jugador.oro_virtual = 1
        jugador.oro_virtual_filtro = "Armas"
        nombre = DB.get(elegido.def_id).nombre

        resultado = buscar_y_jugar(
            game, 0, elegido, sin_pagar_coste_impreso=True,
        )

        self.assertEqual(resultado["errores"], {})
        self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])
        self.assertEqual(game.state.log.of_type("coste_pagado"), [])
        self.assertEqual(jugador.oro_virtual, 1)
        self.assertEqual(jugador.oro_virtual_filtro, "Armas")
        self.assertIs(elegido.zona, Zone.CASTILLO)
        self.assertEqual(len(game.state.log.of_type("buscar_jugar_no_realizada")), 1)
        self.assertNotIn(str(elegido.uid), repr(game.eventos_publicos()))
        self.assertNotIn(nombre, repr(game.eventos_publicos()))

    def test_oro_virtual_y_fisico_pagan_juntos_una_sola_vez(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO, coste_min=1),
                        0, Zone.CEMENTERIO)
        elegido.coste_adicional = 2
        jugador = game.state.jugadores[0]
        jugador.oro_virtual = 1
        jugador.oro_virtual_filtro = "Aliados"
        oro_fisico = poner_oro(game, 0, 1)[0]
        agregar_etb(game, elegido, [{"v": "robar", "params": {"n": 0}}])

        resultado = buscar_y_jugar(
            game, 0, elegido, origen="cementerio_propio",
            sin_pagar_coste_impreso=True,
        )

        self.assertEqual(resultado["errores"], {})
        self.assertEqual(jugador.oro_virtual, 0)
        self.assertEqual(jugador.oro_virtual_filtro, "")
        self.assertIs(oro_fisico.zona, Zone.ORO_PAGADO)
        self.assertIs(elegido.zona, Zone.LINEA_DEFENSA)
        pagos = game.state.log.of_type("coste_pagado")
        self.assertEqual(len(pagos), 1)
        self.assertEqual(pagos[0].datos["virtual"], 1)
        self.assertEqual(pagos[0].datos["oros"], [oro_fisico.uid])
        self.assertEqual(len(game.state.log.of_type("carta_jugada_declarada")), 1)
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 1)
        self.assertEqual(len(game.state.log.of_type("etb_dispara")), 1)

    def test_oro_virtual_condicionado_coincidente_se_consume(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO, coste_min=1),
                        0, Zone.CEMENTERIO)
        elegido.coste_adicional = 1
        jugador = game.state.jugadores[0]
        jugador.oro_virtual = 1
        jugador.oro_virtual_filtro = "Aliados"

        resultado = buscar_y_jugar(
            game, 0, elegido, origen="cementerio_propio",
            sin_pagar_coste_impreso=True,
        )

        self.assertEqual(resultado["errores"], {})
        self.assertEqual(jugador.oro_virtual, 0)
        self.assertIs(elegido.zona, Zone.LINEA_DEFENSA)
        pago, = game.state.log.of_type("coste_pagado")
        self.assertEqual(pago.datos["virtual"], 1)

    def test_oro_virtual_incompatible_se_conserva_si_paga_oro_fisico(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO), 0, Zone.CEMENTERIO)
        jugador = game.state.jugadores[0]
        jugador.oro_virtual = 1
        jugador.oro_virtual_filtro = "Armas"
        oro_fisico = poner_oro(game, 0, 1)[0]

        pagado = game._pagar_coste(
            0, 1, elegido.uid, "solo_fisico_utilizable",
            filtro_oro="Aliados",
        )

        self.assertTrue(pagado)
        self.assertEqual(jugador.oro_virtual, 1)
        self.assertEqual(jugador.oro_virtual_filtro, "Armas")
        self.assertIs(oro_fisico.zona, Zone.ORO_PAGADO)
        pago, = game.state.log.of_type("coste_pagado")
        self.assertEqual(pago.datos["virtual"], 0)
        self.assertEqual(pago.datos["oros"], [oro_fisico.uid])

    def test_filtro_de_busqueda_revela_sin_declaracion_fallida(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO, coste_min=1),
                        0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        elegido.coste_adicional = 2
        filtro = lambda d, _ctx: d.id == elegido.def_id

        resultado = buscar_y_jugar(
            game, 0, elegido, sin_pagar_coste_impreso=True,
            filtro=filtro,
        )

        self.assertEqual(resultado["errores"], {})
        self.assertIs(elegido.zona, Zone.CASTILLO)
        revelaciones = game.state.log.of_type("mostrar_carta")
        self.assertEqual(len(revelaciones), 1)
        self.assertEqual(revelaciones[0].datos["motivo"], "buscar_con_filtro")
        self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])
        self.assertEqual(game.state.log.of_type("coste_pagado"), [])
        self.assertIn(str(elegido.uid), repr(game.eventos_publicos()))
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)

    def test_pago_de_buscar_se_conserva_si_jugar_resulta_impagable(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO, coste_min=1),
                        0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        elegido.coste_adicional = 2
        fuente = poner(game, definicion(CardType.TOTEM), 0, Zone.LINEA_APOYO)
        imposicion = _Declaracion(
            clave="fixture:buscar_cuesta_oro",
            texto="Buscar cuesta un Oro.",
            costes_adicionales=[{
                "accion": "buscar", "pagador": "controlador",
                "origenes": ["castillo"],
                "coste": {"tipo": "oro", "n": 1},
            }],
        )
        game.continuas_declaradas[fuente.def_id] = [imposicion]
        oro_buscar = poner_oro(game, 0, 1)[0]
        resultado = aplicar_programa(game, [
            {"v": "buscar", "params": {
                "n": 1, "origen": "castillo_propio", "destino": "jugar",
                "seleccion": [elegido.uid], "jugador_juega": 0,
                "autorizar_jugar_desde_origen": True,
                "sin_pagar_coste_impreso": True,
            }},
        ], 0, fuente=fuente)

        self.assertTrue(resultado["pendientes"])
        self.assertIs(oro_buscar.zona, Zone.RESERVA_ORO)
        self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])
        game.aplicar(Action.elegir_opcion("pagar"))

        self.assertIs(oro_buscar.zona, Zone.ORO_PAGADO)
        self.assertIs(elegido.zona, Zone.CASTILLO)
        pagos = game.state.log.of_type("coste_pagado")
        self.assertEqual(len(pagos), 1)
        self.assertEqual(pagos[0].datos["motivo"], "Coste adicional de Buscar")
        self.assertEqual(len(game.state.log.of_type("buscar_coste_adicional_pagado")), 1)
        self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])
        self.assertEqual(game.state.log.of_type("buscar_jugar_no_realizada")[0].datos[
            "motivo"
        ].startswith("no se puede pagar"), True)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)

    def test_luego_no_roba_si_buscar_no_puede_pagar_la_jugada(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO, coste_min=1),
                        0, Zone.CEMENTERIO)
        elegido.coste_adicional = 2
        poner(game, definicion(CardType.ORO), 0, Zone.CASTILLO)

        resultado = aplicar_programa(game, [{
            "op": "luego",
            "verbos_1": ["buscar"],
            "verbos_2": ["robar"],
            "n": 1,
            "origen": "cementerio_propio",
            "destino": "jugar",
            "seleccion": [elegido.uid],
            "jugador_juega": 0,
            "autorizar_jugar_desde_origen": True,
            "sin_pagar_coste_impreso": True,
        }], 0)

        self.assertEqual(resultado["errores"], {})
        self.assertIs(elegido.zona, Zone.CEMENTERIO)
        self.assertEqual(game.state.log.of_type("robar"), [])
        self.assertEqual(game.state.log.of_type("luego_primera_completa"), [])
        self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])
        self.assertEqual(game.state.log.of_type("coste_pagado"), [])

    def test_jugada_ordinaria_paga_oro_virtual_condicionado_coincidente(self):
        game = nueva()
        elegido = poner(game, definicion(CardType.ALIADO, coste_min=1),
                        0, Zone.MANO)
        jugador = game.state.jugadores[0]
        jugador.oro_virtual = int(DB.get(elegido.def_id).coste_oro or 0)
        jugador.oro_virtual_filtro = "Aliados"

        game.aplicar(Action.jugar(elegido.uid))

        self.assertIs(elegido.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(jugador.oro_virtual, 0)
        pago, = game.state.log.of_type("coste_pagado")
        self.assertEqual(pago.datos["virtual"], int(DB.get(elegido.def_id).coste_oro or 0))


if __name__ == "__main__":
    unittest.main()
