"""Regresiones de la segunda etapa del selector de Oro Pagado."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.engine import Action, CardType, GameError, Zone  # noqa: E402
from myl.engine import filtros as F  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402
from myl.engine.efectos import (  # noqa: E402
    ErrorDeEfecto, aplicar_programa, mirar, poner_en_oro_pagado,
)
from tests.test_poner_en_oro_pagado import (  # noqa: E402
    DB, agregar_etb, definicion, eventos, eventos_vista, nueva, poner,
    snapshot, veto_entrada,
)
from myl.engine.continuas import _Declaracion  # noqa: E402


class SelectorPonerEnOroPagado(unittest.TestCase):
    @staticmethod
    def preparar_orden(game):
        pendiente = game.elecciones[0]
        if pendiente.tipo.value != "orden":
            raise AssertionError(
                "las tareas de entrada obligatorias solo requieren ordenar"
            )
        return pendiente

    @staticmethod
    def token_etb(pendiente, uid):
        return next(
            token for token, etiqueta in pendiente.orden_etiquetas.items()
            if f"UID {uid} " in etiqueta
        )

    @staticmethod
    def token_etb_clave(pendiente, uid, clave):
        return next(
            token for token, etiqueta in pendiente.orden_etiquetas.items()
            if f"UID {uid} " in etiqueta and clave in etiqueta
        )

    def test_01_varios_oros_de_reserva_se_mueven_sin_entrada(self):
        game = nueva()
        rng_antes = game.rng.getstate()
        oros = [poner(game, definicion(tipo=CardType.ORO), 0,
                      Zone.RESERVA_ORO) for _ in range(2)]

        resultado = poner_en_oro_pagado(
            game, 0, n=2, desde="reserva_oro",
        )

        self.assertEqual(resultado["movidas"], [c.uid for c in oros])
        self.assertEqual(resultado["bloqueadas"], [])
        self.assertTrue(all(c.zona is Zone.ORO_PAGADO for c in oros))
        self.assertEqual(eventos(game, "etb_dispara"), [])
        self.assertEqual(game.rng.getstate(), rng_antes)

    def test_02_selector_por_tipo_y_coste_en_and(self):
        game = nueva()
        aliado_barato = poner(game, next(
            d for d in DB.all()
            if d.tipo is CardType.ALIADO and d.coste_oro == 1
        ), 0, Zone.RESERVA_ORO)
        aliado_caro = poner(game, next(
            d for d in DB.all()
            if d.tipo is CardType.ALIADO and d.coste_oro == 3
        ), 0, Zone.MANO)
        oro = poner(game, definicion(tipo=CardType.ORO), 0, Zone.RESERVA_ORO)

        resultado = poner_en_oro_pagado(
            game, 0, n=1, desde="mano", filtro={
                "tipo": "Aliados", "coste_min": 2, "coste_max": 3,
            },
        )

        self.assertEqual(resultado["movidas"], [aliado_caro.uid])
        self.assertIs(aliado_caro.zona, Zone.ORO_PAGADO)
        self.assertIs(aliado_barato.zona, Zone.RESERVA_ORO)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)

    def test_03_filtro_invalido_rechaza_antes_de_elegir(self):
        game = nueva()
        poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        antes = snapshot(game)

        with self.assertRaises(ErrorDeEfecto):
            poner_en_oro_pagado(
                game, 0, n=1, desde="mano", filtro={"coste_min": True},
            )

        self.assertEqual(snapshot(game), antes)

    def test_04_eleccion_de_mano_es_privada_y_revela_solo_la_elegida(self):
        game = nueva()
        primero = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        segundo = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)

        resultado = aplicar_programa(game, [{
            "v": "poner_en_oro_pagado",
            "params": {"n": 1, "desde": "mano", "filtro": "Oro"},
        }], 0)

        self.assertEqual(len(resultado["pendientes"]), 1)
        pendiente = game.elecciones[0]
        self.assertTrue(pendiente.privada)
        self.assertEqual(set(pendiente.candidatos), {primero.uid, segundo.uid})
        self.assertEqual(eventos_vista(game, None, "eleccion_resuelta"), [])

        game.aplicar(Action.elegir_cartas((primero.uid,)))

        self.assertIs(primero.zona, Zone.ORO_PAGADO)
        self.assertIs(segundo.zona, Zone.MANO)
        mostradas = [e.datos.get("uid") for e in eventos(game, "mostrar_carta")]
        self.assertEqual(mostradas, [primero.uid])
        self.assertNotIn(segundo.uid, mostradas)

    def test_05_hasta_puede_confirmar_cero(self):
        game = nueva()
        oro = poner(game, definicion(tipo=CardType.ORO), 0,
                    Zone.RESERVA_ORO)

        resultado = aplicar_programa(game, [{
            "v": "poner_en_oro_pagado",
            "params": {"n": 1, "desde": "reserva_oro", "hasta": True},
        }], 0)

        self.assertEqual(len(resultado["pendientes"]), 1)
        self.assertFalse(game.elecciones[0].privada)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        game.aplicar(Action.elegir_cartas(()))
        self.assertEqual(game.elecciones, [])
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual(eventos(game, "mover"), [])

    def test_06_seleccion_expresa_mueve_exactamente_las_uid(self):
        game = nueva()
        oros = [poner(game, definicion(tipo=CardType.ORO), 0,
                      Zone.RESERVA_ORO) for _ in range(3)]

        resultado = poner_en_oro_pagado(
            game, 0, n=2, desde="reserva_oro",
            seleccion=(oros[0].uid, oros[2].uid),
        )

        self.assertEqual(set(resultado["movidas"]),
                         {oros[0].uid, oros[2].uid})
        self.assertIs(oros[1].zona, Zone.RESERVA_ORO)

    def test_07_seleccion_invalida_no_es_sustituida(self):
        game = nueva()
        oros = [poner(game, definicion(tipo=CardType.ORO), 0,
                      Zone.RESERVA_ORO) for _ in range(2)]
        antes = snapshot(game)

        with self.assertRaises(ErrorDeEfecto):
            poner_en_oro_pagado(
                game, 0, n=1, desde="reserva_oro",
                seleccion=(True,),
            )
        self.assertEqual(snapshot(game), antes)

        with self.assertRaises(ErrorDeEfecto):
            poner_en_oro_pagado(
                game, 0, n=1, desde="reserva_oro",
                seleccion=(oros[0].uid, oros[0].uid),
            )
        self.assertEqual(snapshot(game), antes)

    def test_08_cero_no_consulta_y_seleccion_no_vacia_se_rechaza(self):
        game = nueva()
        oro = poner(game, definicion(tipo=CardType.ORO), 0,
                    Zone.RESERVA_ORO)
        antes = snapshot(game)

        resultado = poner_en_oro_pagado(
            game, 0, n=0, desde="reserva_oro", seleccion=(),
        )
        self.assertFalse(resultado["movidas"])
        self.assertEqual(snapshot(game), antes)
        with self.assertRaises(ErrorDeEfecto):
            poner_en_oro_pagado(
                game, 0, n=0, desde="reserva_oro", seleccion=(oro.uid,),
            )
        self.assertEqual(snapshot(game), antes)

    def test_08b_cantidades_del_selector_son_enteros_estrictos(self):
        game = nueva(48008)
        poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        antes = snapshot(game)
        for n in (-1, True, 1.5, "1"):
            with self.subTest(n=n):
                with self.assertRaises(ErrorDeEfecto):
                    poner_en_oro_pagado(game, 0, n=n, desde="mano")
                self.assertEqual(snapshot(game), antes)
        for quien_elige in (True, 2, "nadie"):
            with self.subTest(quien_elige=quien_elige):
                with self.assertRaises(ErrorDeEfecto):
                    poner_en_oro_pagado(
                        game, 0, n=0, desde="mano",
                        quien_elige=quien_elige,
                    )
                self.assertEqual(snapshot(game), antes)

    def test_09_fuente_causal_puede_ser_distinta_de_todos_los_objetivos(self):
        game = nueva()
        fuente = poner(game, definicion(tipo=CardType.TOTEM), 0,
                       Zone.LINEA_APOYO)
        objetivo = poner(game, definicion(tipo=CardType.ORO), 0,
                         Zone.RESERVA_ORO)

        resultado = poner_en_oro_pagado(
            game, 0, n=1, desde="reserva_oro",
            seleccion=(objetivo.uid,), fuente=fuente,
        )

        self.assertEqual(resultado["movidas"], [objetivo.uid])
        self.assertIs(objetivo.zona, Zone.ORO_PAGADO)
        self.assertIs(fuente.zona, Zone.LINEA_APOYO)

    def test_10_selector_no_admite_oro_pagado_como_origen(self):
        game = nueva()
        oro = poner(game, definicion(tipo=CardType.ORO), 0,
                    Zone.ORO_PAGADO)
        antes = snapshot(game)

        with self.assertRaises(ErrorDeEfecto):
            poner_en_oro_pagado(
                game, 0, n=2, desde="oro_pagado", seleccion=(oro.uid,),
            )
        self.assertEqual(snapshot(game), antes)

    def test_11_castillo_exige_uids_previamente_autorizadas_y_no_baraja(self):
        game = nueva()
        cartas = [poner(game, definicion(tipo=CardType.ALIADO), 0,
                        Zone.CASTILLO) for _ in range(3)]
        castillo = game.state.jugadores[0].castillo
        estado_rng = game.rng.getstate()
        antes_publicos = eventos_vista(game, None, "mostrar_carta")

        with self.assertRaisesRegex(ErrorDeEfecto, "selección libre del Castillo"):
            poner_en_oro_pagado(game, 0, n=1, desde="castillo")
        self.assertIs(game.state.jugadores[0].castillo, castillo)
        self.assertEqual(list(game.state.jugadores[0].castillo), cartas)
        self.assertEqual(game.rng.getstate(), estado_rng)
        self.assertEqual(eventos_vista(game, None, "mostrar_carta"), antes_publicos)

        resultado = poner_en_oro_pagado(
            game, 0, n=1, desde="castillo", seleccion=(cartas[1].uid,),
        )
        self.assertEqual(resultado["movidas"], [cartas[1].uid])
        self.assertIs(game.state.jugadores[0].castillo, castillo)
        self.assertEqual(list(game.state.jugadores[0].castillo), [cartas[0], cartas[2]])
        self.assertEqual(game.rng.getstate(), estado_rng)

    def test_12_manorival_solo_el_tenedor_puede_elegir_privadamente(self):
        game = nueva()
        cartas = []
        for _ in range(2):
            carta = CardInst(
                uid=game.state.nuevo_uid(),
                def_id=definicion(tipo=CardType.ORO).id,
                owner=0, controller=None, zona=Zone.MANO,
            )
            game.state.jugadores[1].mano.append(carta)
            cartas.append(carta)

        with self.assertRaisesRegex(ErrorDeEfecto, "quien_elige"):
            poner_en_oro_pagado(game, 0, n=1, desde="mano_rival")
        self.assertEqual(game.elecciones, [])

        resultado = poner_en_oro_pagado(
            game, 0, n=1, desde="mano_rival", quien_elige="tenedor",
        )
        self.assertEqual(resultado["estado"], "pendiente_seleccion")
        pendiente = game.elecciones[0]
        self.assertEqual(pendiente.jugador, 1)
        self.assertTrue(pendiente.privada)
        self.assertEqual(set(pendiente.candidatos), {c.uid for c in cartas})
        self.assertEqual(eventos_vista(game, None, "eleccion_abierta"), [])
        game.aplicar(Action.elegir_cartas((cartas[0].uid,)))
        self.assertIs(cartas[0].zona, Zone.ORO_PAGADO)
        self.assertEqual((cartas[0].owner, cartas[0].controller), (0, 0))
        self.assertIs(cartas[1].zona, Zone.MANO)

    def test_13_lote_mueve_antes_de_continuas_y_etb_independiente_del_vector(self):
        resultados = []
        for semilla in (48110, 48111):
            game = nueva(semilla)
            a = poner(game, definicion(numero="001"), 0, Zone.MANO)
            b = poner(game, definicion(numero="002"), 0, Zone.CEMENTERIO)
            tercero = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)

            restriccion = _Declaracion(
                clave="fixture:a_prohibe_entradas_posteriores",
                texto="No se pueden poner cartas en juego por efectos.",
                objetivo="poner_en_juego_por_efectos",
                prohibe="poner_en_juego_por_efectos",
            )
            restriccion.alcance = "ambos"
            game.restricciones_declaradas[a.def_id] = [restriccion]
            agregar_etb(game, a, [{
                "v": "poner_en_oro_pagado",
                "params": {
                    "n": 1, "desde": "mano", "seleccion": (tercero.uid,),
                },
            }, {"v": "generar_oro", "params": {"n": 1}}])
            agregar_etb(game, b, [{"v": "generar_oro", "params": {"n": 2}}])

            seleccion = (a.uid, b.uid) if semilla == 48110 else (b.uid, a.uid)
            exterior = aplicar_programa(game, [{
                "v": "poner_en_oro_pagado",
                "params": {
                    "n": 2, "desde": "mano_o_cementerio",
                    "seleccion": seleccion,
                },
            }, {"v": "generar_oro", "params": {"n": 5}}], 0)

            # El lote completo ya entró antes de ordenar/procesar un solo ETB.
            self.assertIs(a.zona, Zone.ORO_PAGADO)
            self.assertIs(b.zona, Zone.ORO_PAGADO)
            self.assertIs(tercero.zona, Zone.MANO)
            self.assertEqual(eventos(game, "etb_dispara"), [])
            self.assertEqual(len(game.elecciones), 1)
            orden = self.preparar_orden(game)
            self.assertEqual(orden.tipo.value, "orden")
            self.assertEqual(len(orden.candidatos), 2)
            token_a = self.token_etb(orden, a.uid)
            token_b = self.token_etb(orden, b.uid)

            # La elección de ETB determina el orden, no el vector de selección.
            game.aplicar(Action.elegir_orden(token_a))
            game.aplicar(Action.elegir_orden(token_b))
            self.assertEqual(
                [e.datos.get("carta") for e in eventos(game, "etb_dispara")],
                [a.uid, b.uid],
            )
            self.assertEqual(len(eventos(game, "poner_en_oro_pagado_bloqueado")), 1)
            self.assertIs(tercero.zona, Zone.MANO)
            self.assertEqual(game.state.jugadores[0].oro_virtual, 8)
            self.assertEqual(exterior["errores"], {})
            self.assertEqual(len(eventos(game, "mover")), 2)
            resultados.append((
                tuple(c.uid for c in game.state.jugadores[0].oro_pagado),
                tuple(e.datos.get("carta") for e in eventos(game, "etb_dispara")),
                game.state.jugadores[0].oro_virtual,
                tercero.zona,
            ))
        self.assertEqual(resultados[0], resultados[1])

    def test_14_lote_de_etb_espera_eleccion_anidada_y_luego_el_exterior(self):
        game = nueva(48120)
        a = poner(game, definicion(numero="001"), 0, Zone.MANO)
        b = poner(game, definicion(numero="002"), 0, Zone.CEMENTERIO)
        objetivos = [poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
                     for _ in range(2)]
        agregar_etb(game, a, [{
            "v": "poner_en_oro_pagado",
            "params": {"n": 1, "desde": "mano", "filtro": "Oro"},
        }])
        agregar_etb(game, b, [{"v": "generar_oro", "params": {"n": 1}}])

        resultado = aplicar_programa(game, [{
            "v": "poner_en_oro_pagado",
            "params": {"n": 2, "desde": "mano_o_cementerio",
                        "seleccion": (a.uid, b.uid)},
        }, {"v": "generar_oro", "params": {"n": 4}}], 0)
        self.assertEqual(len(resultado["pendientes"]), 1)
        orden = self.preparar_orden(game)
        game.aplicar(Action.elegir_orden(self.token_etb(orden, a.uid)))
        game.aplicar(Action.elegir_orden(self.token_etb(orden, b.uid)))
        self.assertIn(":seleccion", game.elecciones[0].clave)
        # ECL-017 Q1 (duda 1): el Generar Oro exterior corre antes que los ETB.
        self.assertEqual(game.state.jugadores[0].oro_virtual, 4)
        self.assertEqual(len(eventos(game, "etb_dispara")), 1)

        game.aplicar(Action.elegir_cartas((objetivos[1].uid,)))
        self.assertEqual(game.elecciones, [])
        self.assertIs(objetivos[1].zona, Zone.ORO_PAGADO)
        self.assertIs(objetivos[0].zona, Zone.MANO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 5)
        disparadas = [e.datos.get("carta") for e in eventos(game, "etb_dispara")]
        self.assertEqual(disparadas, [a.uid, objetivos[1].uid, b.uid])
        self.assertEqual(len(eventos(game, "mover")), 3)

    def test_15_filtro_revalidado_y_protegidas_no_se_ofrecen(self):
        game = nueva()
        elegido = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        otra = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        protegido = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        protegido.jugandose = True
        resultado = poner_en_oro_pagado(
            game, 0, n=1, desde="mano", filtro="Oro",
        )
        self.assertEqual(set(game.elecciones[0].candidatos),
                         {elegido.uid, otra.uid})
        self.assertNotIn(protegido.uid, game.elecciones[0].candidatos)
        elegido.jugandose = True
        with self.assertRaises(ErrorDeEfecto):
            game.aplicar(Action.elegir_cartas((elegido.uid,)))
        self.assertIs(elegido.zona, Zone.MANO)
        self.assertIs(protegido.zona, Zone.MANO)
        self.assertEqual(resultado["estado"], "pendiente_seleccion")

    def test_16_hasta_cero_y_escasez_obligatoria_no_revelan_mano_rival(self):
        game = nueva()
        carta = poner(game, definicion(tipo=CardType.ORO), 1, Zone.MANO)
        estado_rng = game.rng.getstate()
        resultado = poner_en_oro_pagado(
            game, 0, n=2, desde="mano_rival", filtro="Tótem",
            hasta=True, quien_elige="tenedor",
        )
        self.assertEqual(resultado["estado"], "sin_candidatas")
        self.assertIs(carta.zona, Zone.MANO)
        self.assertEqual(game.rng.getstate(), estado_rng)
        self.assertEqual(eventos_vista(game, None, "mostrar_carta"), [])
        self.assertEqual(eventos_vista(game, 0, "mostrar_carta"), [])

    def test_17_castillo_rival_explicito_conserva_privacidad_y_dueno(self):
        game = nueva(48170)
        objetivo = poner(game, definicion(tipo=CardType.TOTEM), 1,
                         Zone.CASTILLO)
        otra = poner(game, definicion(tipo=CardType.ORO), 1, Zone.CASTILLO)
        rng_antes = game.rng.getstate()
        resultado = poner_en_oro_pagado(
            game, 0, n=1, desde="castillo_rival",
            seleccion=(objetivo.uid,), destinatario="rival",
        )
        self.assertEqual(resultado["movidas"], [objetivo.uid])
        self.assertEqual((objetivo.owner, objetivo.controller), (1, 1))
        self.assertIs(otra.zona, Zone.CASTILLO)
        self.assertEqual(game.rng.getstate(), rng_antes)
        self.assertEqual(eventos_vista(game, 0, "mostrar_carta"), [])
        self.assertEqual(eventos_vista(game, 1, "mostrar_carta"), [])

    def test_18_pendiente_de_hasta_cero_no_demuestra_escasez(self):
        game = nueva(48180)
        no_coincide = poner(game, definicion(tipo=CardType.TOTEM), 0, Zone.MANO)
        si_coincide = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        antes_rng = game.rng.getstate()
        resultado = aplicar_programa(game, [{
            "v": "poner_en_oro_pagado",
            "params": {"n": 2, "desde": "mano", "filtro": "Oro", "hasta": True},
        }], 0)
        self.assertEqual(resultado["pendientes"], game.elecciones)
        self.assertEqual(set(game.elecciones[0].candidatos), {si_coincide.uid})
        self.assertNotIn(no_coincide.uid, game.elecciones[0].candidatos)
        game.aplicar(Action.elegir_cartas(()))
        self.assertIs(si_coincide.zona, Zone.MANO)
        self.assertIs(no_coincide.zona, Zone.MANO)
        self.assertEqual(eventos_vista(game, None, "mostrar_carta"), [])
        self.assertEqual(game.rng.getstate(), antes_rng)

    def test_19_escasez_obligatoria_mueve_disponibles_y_demuestra_solo_mano(self):
        game = nueva(48190)
        legal = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        irrelevante = poner(game, definicion(tipo=CardType.TOTEM), 0, Zone.MANO)
        resultado = poner_en_oro_pagado(
            game, 0, n=2, desde="mano", filtro="Oro",
        )
        self.assertEqual(resultado["movidas"], [legal.uid])
        self.assertIs(legal.zona, Zone.ORO_PAGADO)
        self.assertIs(irrelevante.zona, Zone.MANO)
        reveladas = {e.datos.get("uid") for e in eventos(game, "mostrar_carta")}
        self.assertEqual(reveladas, {legal.uid, irrelevante.uid})

    def test_20_predicado_interno_no_se_reintenta(self):
        game = nueva(48200)
        poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        llamadas = []

        def predicado(definicion_carta, contexto):
            llamadas.append(definicion_carta.id)
            raise TypeError("fallo interno del predicado")

        with self.assertRaises(RuntimeError) as fallo:
            poner_en_oro_pagado(
                game, 0, n=1, desde="mano", filtro=predicado,
            )
        self.assertIsInstance(fallo.exception.__cause__, TypeError)
        self.assertIn("fallo interno", str(fallo.exception.__cause__))
        self.assertEqual(len(llamadas), 1)

    def test_21_proteccion_preexistente_bloquea_lote_sin_mover(self):
        game = nueva(48210)
        veto_entrada(game, controlador=0)
        cartas = [poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
                  for _ in range(2)]
        resultado = poner_en_oro_pagado(
            game, 0, n=2, desde="mano",
            seleccion=tuple(c.uid for c in cartas),
        )
        self.assertEqual(resultado["movidas"], [])
        self.assertEqual(set(resultado["bloqueadas"]), {c.uid for c in cartas})
        self.assertTrue(all(c.zona is Zone.MANO for c in cartas))
        self.assertEqual(eventos(game, "etb_dispara"), [])

    def test_22_eleccion_de_mano_rival_es_privada_para_el_tenedor(self):
        game = nueva(48220)
        cartas = [CardInst(
            uid=game.state.nuevo_uid(), def_id=definicion(tipo=CardType.ORO).id,
            owner=0, controller=None, zona=Zone.MANO,
        ) for _ in range(2)]
        game.state.jugadores[1].mano.extend(cartas)
        poner_en_oro_pagado(
            game, 0, n=1, desde="mano_rival", quien_elige=1,
        )
        pendiente = game.elecciones[0]
        self.assertEqual(pendiente.jugador, 1)
        self.assertTrue(pendiente.privada)
        self.assertEqual(set(pendiente.candidatos), {c.uid for c in cartas})
        game.aplicar(Action.elegir_cartas((pendiente.candidatos[0],)))
        elegida = next(c for c in cartas if c.uid == pendiente.eleccion_uids[0])
        no_elegida = next(c for c in cartas if c is not elegida)
        self.assertIs(elegida.zona, Zone.ORO_PAGADO)
        self.assertEqual((elegida.owner, elegida.controller), (0, 0))
        self.assertIs(no_elegida.zona, Zone.MANO)
        self.assertEqual(eventos_vista(game, None, "eleccion_resuelta"), [])
        self.assertEqual(eventos_vista(game, 0, "eleccion_resuelta"), [])
        self.assertEqual(len(eventos_vista(game, 1, "eleccion_resuelta")), 1)

    def test_23_lote_de_mano_y_cementerio_conserva_owner_y_destinatario(self):
        game = nueva(48230)
        mano = poner(game, definicion(tipo=CardType.TOTEM), 0, Zone.MANO)
        cementerio = poner(game, definicion(tipo=CardType.TOTEM), 0,
                           Zone.CEMENTERIO)
        game.habilidades[mano.def_id] = {"programa": []}
        game.habilidades[cementerio.def_id] = {"programa": []}
        rng_antes = game.rng.getstate()

        resultado = poner_en_oro_pagado(
            game, 0, n=2, desde="mano_o_cementerio",
            seleccion=(cementerio.uid, mano.uid), destinatario="rival",
        )
        self.assertEqual(resultado["movidas"], [mano.uid, cementerio.uid])
        self.assertEqual((mano.owner, mano.controller), (0, 1))
        self.assertEqual((cementerio.owner, cementerio.controller), (0, 1))
        self.assertEqual((mano.def_id, cementerio.def_id),
                         (definicion(tipo=CardType.TOTEM).id,
                          definicion(tipo=CardType.TOTEM).id))
        self.assertIs(DB.get(mano.def_id).tipo, CardType.TOTEM)
        self.assertIs(DB.get(cementerio.def_id).tipo, CardType.TOTEM)
        self.assertIs(mano.zona, Zone.ORO_PAGADO)
        self.assertIs(cementerio.zona, Zone.ORO_PAGADO)
        self.assertEqual(eventos(game, "etb_dispara"), [])
        self.assertEqual(game.rng.getstate(), rng_antes)

    def test_24_seleccion_expresa_fuera_de_origen_o_filtro_rechaza_atomica(self):
        game = nueva(48240)
        mano_oro = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        cementerio_oro = poner(game, definicion(tipo=CardType.ORO), 0,
                               Zone.CEMENTERIO)
        antes = snapshot(game)

        with self.assertRaises(ErrorDeEfecto):
            poner_en_oro_pagado(
                game, 0, n=1, desde="mano", seleccion=(cementerio_oro.uid,),
            )
        self.assertEqual(snapshot(game), antes)
        with self.assertRaises(ErrorDeEfecto):
            poner_en_oro_pagado(
                game, 0, n=1, desde="mano", filtro="Tótem",
                seleccion=(mano_oro.uid,),
            )
        self.assertEqual(snapshot(game), antes)

    def test_25_predicado_revalidado_al_confirmar_sin_sustitucion(self):
        game = nueva(48250)
        da = definicion(numero="001")
        db = definicion(numero="002")
        a = poner(game, da, 0, Zone.MANO)
        b = poner(game, db, 0, Zone.MANO)
        habilitadas = {a.def_id: True, b.def_id: True}

        def filtro(d, contexto):
            return habilitadas[d.id]

        poner_en_oro_pagado(game, 0, n=1, desde="mano", filtro=filtro)
        self.assertEqual(set(game.elecciones[0].candidatos), {a.uid, b.uid})
        habilitadas[a.def_id] = False
        with self.assertRaises(ErrorDeEfecto):
            game.aplicar(Action.elegir_cartas((a.uid,)))
        self.assertIs(a.zona, Zone.MANO)
        self.assertIs(b.zona, Zone.MANO)
        self.assertEqual(eventos(game, "mover"), [])

    def test_26_cambio_de_copia_durante_eleccion_rechaza_sin_reemplazo(self):
        game = nueva(48260)
        a = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        b = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        poner_en_oro_pagado(game, 0, n=1, desde="mano", filtro="Oro")
        identidad_inicial = game.state.identidad_copia(a)

        game.state.mover(a, Zone.CEMENTERIO, razon="fixture_sale")
        game.state.mover(a, Zone.MANO, razon="fixture_reingresa")
        self.assertNotEqual(game.state.identidad_copia(a), identidad_inicial)
        eventos_antes_confirmar = len(eventos(game, "mover"))
        with self.assertRaises(ErrorDeEfecto):
            game.aplicar(Action.elegir_cartas((a.uid,)))
        self.assertIs(a.zona, Zone.MANO)
        self.assertIs(b.zona, Zone.MANO)
        self.assertEqual(len(eventos(game, "mover")), eventos_antes_confirmar)

    def test_27_error_en_primer_etb_lote_corta_otros_etb_y_no_revierte_el_exterior(self):
        game = nueva(48270)
        a = poner(game, definicion(numero="001"), 0, Zone.MANO)
        b = poner(game, definicion(numero="002"), 0, Zone.CEMENTERIO)
        game.habilidades[a.def_id] = {"programa": []}
        game.habilidades[b.def_id] = {"programa": []}
        agregar_etb(game, a, [{
            "v": "poner_en_oro_pagado",
            "params": {"n": -1, "desde": "mano", "seleccion": ()},
        }])
        agregar_etb(game, b, [{"v": "generar_oro", "params": {"n": 2}}])

        resultado = aplicar_programa(game, [{
            "v": "poner_en_oro_pagado",
            "params": {"n": 2, "desde": "mano_o_cementerio",
                        "seleccion": (b.uid, a.uid)},
        }, {"v": "generar_oro", "params": {"n": 5}}], 0)
        self.assertEqual(len(game.elecciones), 1)
        orden = self.preparar_orden(game)
        game.aplicar(Action.elegir_orden(self.token_etb(orden, a.uid)))
        game.aplicar(Action.elegir_orden(self.token_etb(orden, b.uid)))
        # ECL-017 Q1: el exterior ya corrió; el error del ETB diferido corta el resto.
        self.assertEqual(game.state.jugadores[0].oro_virtual, 5)
        self.assertIs(a.zona, Zone.ORO_PAGADO)
        self.assertIs(b.zona, Zone.ORO_PAGADO)
        self.assertEqual([e.datos.get("carta") for e in eventos(game, "etb_dispara")],
                         [a.uid])
        self.assertTrue(eventos(game, "etb_efecto")[0].datos.get("errores"))
        self.assertTrue(resultado["pendientes"])

    def test_28_dos_cartas_de_mano_y_dos_de_cementerio(self):
        for zona, semilla in ((Zone.MANO, 48280), (Zone.CEMENTERIO, 48281)):
            with self.subTest(zona=zona):
                game = nueva(semilla)
                cartas = [poner(game, definicion(tipo=CardType.TOTEM), 0, zona)
                          for _ in range(2)]
                for carta in cartas:
                    game.habilidades[carta.def_id] = {"programa": []}
                etiqueta = "mano" if zona is Zone.MANO else "cementerio"
                resultado = poner_en_oro_pagado(
                    game, 0, n=2, desde=etiqueta,
                    seleccion=(cartas[1].uid, cartas[0].uid),
                )
                self.assertEqual(set(resultado["movidas"]),
                                 {c.uid for c in cartas})
                self.assertTrue(all(c.zona is Zone.ORO_PAGADO for c in cartas))
                self.assertEqual(eventos(game, "etb_dispara"), [])

    def test_29_hasta_confirma_una_o_el_maximo(self):
        game = nueva(48290)
        cartas = [poner(game, definicion(tipo=CardType.ORO), 0,
                        Zone.RESERVA_ORO) for _ in range(2)]
        poner_en_oro_pagado(game, 0, n=2, desde="reserva_oro", hasta=True)
        game.aplicar(Action.elegir_cartas((cartas[0].uid,)))
        self.assertEqual(len(game.elecciones), 1)
        game.aplicar(Action.elegir_cartas((cartas[0].uid,)))
        self.assertIs(cartas[0].zona, Zone.ORO_PAGADO)
        self.assertIs(cartas[1].zona, Zone.RESERVA_ORO)

        game = nueva(48291)
        cartas = [poner(game, definicion(tipo=CardType.ORO), 0,
                        Zone.RESERVA_ORO) for _ in range(2)]
        poner_en_oro_pagado(game, 0, n=2, desde="reserva_oro", hasta=True)
        game.aplicar(Action.elegir_cartas((cartas[0].uid, cartas[1].uid)))
        self.assertTrue(all(c.zona is Zone.ORO_PAGADO for c in cartas))
        self.assertEqual(game.elecciones, [])

    def test_30_dos_etb_abren_elecciones_anidadas_en_orden_declarado(self):
        game = nueva(48300)
        a = poner(game, definicion(numero="001"), 0, Zone.MANO)
        b = poner(game, definicion(numero="002"), 0, Zone.CEMENTERIO)
        objetivos = [poner(game, definicion(tipo=CardType.TOTEM), 0, Zone.MANO)
                     for _ in range(3)]
        for objetivo in objetivos:
            game.habilidades[objetivo.def_id] = {"programa": []}
        selector_toten = {
            "v": "poner_en_oro_pagado",
            "params": {"n": 1, "desde": "mano", "filtro": "Tótem"},
        }
        agregar_etb(game, a, [selector_toten,
                              {"v": "generar_oro", "params": {"n": 2}}])
        agregar_etb(game, b, [selector_toten,
                              {"v": "generar_oro", "params": {"n": 1}}])

        aplicar_programa(game, [{
            "v": "poner_en_oro_pagado",
            "params": {"n": 2, "desde": "mano_o_cementerio",
                        "seleccion": (a.uid, b.uid)},
        }, {"v": "generar_oro", "params": {"n": 3}}], 0)
        orden = self.preparar_orden(game)
        game.aplicar(Action.elegir_orden(self.token_etb(orden, a.uid)))
        game.aplicar(Action.elegir_orden(self.token_etb(orden, b.uid)))
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(set(game.elecciones[0].candidatos),
                         {c.uid for c in objetivos})
        # ECL-017 Q1: el Generar Oro exterior (3) ya corrió.
        self.assertEqual(game.state.jugadores[0].oro_virtual, 3)

        game.aplicar(Action.elegir_cartas((objetivos[0].uid,)))
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(set(game.elecciones[0].candidatos),
                         {objetivos[1].uid, objetivos[2].uid})
        self.assertEqual(game.state.jugadores[0].oro_virtual, 5)
        game.aplicar(Action.elegir_cartas((objetivos[2].uid,)))
        self.assertEqual(game.elecciones, [])
        self.assertIs(objetivos[0].zona, Zone.ORO_PAGADO)
        self.assertIs(objetivos[2].zona, Zone.ORO_PAGADO)
        self.assertIs(objetivos[1].zona, Zone.MANO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 6)

    def test_31_derrota_al_vaciar_castillo_corta_etb_del_lote_y_exterior(self):
        game = nueva(48310)
        cartas = [poner(game, definicion(numero=str(n).zfill(3)), 0,
                        Zone.CASTILLO) for n in (1, 2)]
        for carta in cartas:
            agregar_etb(game, carta, [{"v": "generar_oro", "params": {"n": 1}}])
        resultado = aplicar_programa(game, [{
            "v": "poner_en_oro_pagado",
            "params": {"n": 2, "desde": "castillo",
                        "seleccion": (cartas[1].uid, cartas[0].uid)},
        }, {"v": "generar_oro", "params": {"n": 5}}], 0)
        self.assertEqual(game.state.ganador, 1)
        self.assertTrue(all(c.zona is Zone.ORO_PAGADO for c in cartas))
        self.assertEqual(eventos(game, "etb_dispara"), [])
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        self.assertTrue(resultado.get("abortar"))

    def test_32_coleccion_rival_y_dueno_distinto_se_mueven_a_destino_propio(self):
        game = nueva(48320)
        desde_cementerio_rival = poner(
            game, definicion(tipo=CardType.TOTEM), 1, Zone.CEMENTERIO,
        )
        game.habilidades[desde_cementerio_rival.def_id] = {"programa": []}
        resultado = poner_en_oro_pagado(
            game, 0, n=1, desde="cementerio_rival",
            seleccion=(desde_cementerio_rival.uid,),
        )
        self.assertEqual(resultado["movidas"], [desde_cementerio_rival.uid])
        self.assertEqual((desde_cementerio_rival.owner,
                          desde_cementerio_rival.controller), (1, 0))
        self.assertIn(desde_cementerio_rival, game.state.jugadores[0].oro_pagado)

        game = nueva(48321)
        ajena = CardInst(
            uid=game.state.nuevo_uid(),
            def_id=definicion(tipo=CardType.TOTEM).id,
            owner=1, controller=None, zona=Zone.MANO,
        )
        game.state.jugadores[0].mano.append(ajena)
        game.habilidades[ajena.def_id] = {"programa": []}
        poner_en_oro_pagado(
            game, 0, n=1, desde="mano", seleccion=(ajena.uid,),
        )
        self.assertEqual((ajena.owner, ajena.controller), (1, 0))
        self.assertIn(ajena, game.state.jugadores[0].oro_pagado)

    def test_33_filtros_de_tipo_coste_y_combinacion(self):
        game = nueva(48330)
        def_aliado_1 = next(
            d for d in DB.all()
            if d.tipo is CardType.ALIADO and d.coste_oro == 1
        )
        def_aliado_2 = next(
            d for d in DB.all()
            if d.tipo is CardType.ALIADO and d.coste_oro == 2
        )
        def_aliado_3 = next(
            d for d in DB.all()
            if d.tipo is CardType.ALIADO and d.coste_oro == 3
        )
        barato = poner(game, def_aliado_1, 0, Zone.MANO)
        coste_2 = poner(game, def_aliado_2, 0, Zone.MANO)
        coste_3 = poner(game, def_aliado_3, 0, Zone.MANO)
        oro = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)

        resultado = poner_en_oro_pagado(
            game, 0, n=1, desde="mano",
            filtro={"tipo": "Aliados", "coste_min": 2, "coste_max": 3},
        )
        self.assertEqual(set(game.elecciones[0].candidatos),
                         {coste_2.uid, coste_3.uid})
        self.assertNotIn(barato.uid, game.elecciones[0].candidatos)
        self.assertNotIn(oro.uid, game.elecciones[0].candidatos)
        self.assertEqual(resultado["estado"], "pendiente_seleccion")

        game = nueva(48331)
        cartas = [poner(game, def_aliado_2, 0, Zone.MANO),
                  poner(game, def_aliado_3, 0, Zone.MANO),
                  poner(game, def_aliado_1, 0, Zone.MANO)]
        poner_en_oro_pagado(
            game, 0, n=1, desde="mano", filtro={"coste_min": 2},
        )
        self.assertEqual(set(game.elecciones[0].candidatos),
                         {cartas[0].uid, cartas[1].uid})

    def test_34_uids_float_y_string_se_rechazan_sin_mutaciones(self):
        game = nueva(48340)
        carta = poner(game, definicion(tipo=CardType.ORO), 0, Zone.RESERVA_ORO)
        antes = snapshot(game)
        for uid in (float(carta.uid), str(carta.uid)):
            with self.subTest(uid=uid):
                with self.assertRaises(ErrorDeEfecto):
                    poner_en_oro_pagado(
                        game, 0, n=1, desde="reserva_oro", seleccion=(uid,),
                    )
                self.assertEqual(snapshot(game), antes)

    def test_35_hasta_sin_candidatas_en_mano_no_revela_por_escasez(self):
        game = nueva(48350)
        irrelevante = poner(game, definicion(tipo=CardType.TOTEM), 0, Zone.MANO)
        antes_rng = game.rng.getstate()
        antes_eventos = len(game.state.log.events)
        resultado = poner_en_oro_pagado(
            game, 0, n=2, desde="mano", filtro="Oro", hasta=True,
        )
        self.assertEqual(resultado["estado"], "sin_candidatas")
        self.assertIs(irrelevante.zona, Zone.MANO)
        self.assertEqual(len(game.state.log.events), antes_eventos)
        self.assertEqual(eventos_vista(game, None, "mostrar_carta"), [])
        self.assertEqual(game.rng.getstate(), antes_rng)

    def test_36_eleccion_7_4_ordena_habilidades_individuales(self):
        game = nueva(48360)
        a = poner(game, definicion(numero="001"), 0, Zone.MANO)
        b = poner(game, definicion(numero="002"), 0, Zone.CEMENTERIO)
        game.habilidades[a.def_id] = {
            "programa": [
                {"evento": "etb", "clave": "a_primero", "v": "generar_oro",
                 "params": {"n": 1}},
                {"evento": "etb", "clave": "a_segundo", "v": "generar_oro",
                 "params": {"n": 10}},
            ],
        }
        game.habilidades[b.def_id] = {
            "programa": [
                {"evento": "etb", "clave": "b_unico", "v": "generar_oro",
                 "params": {"n": 100}},
            ],
        }
        aplicar_programa(game, [{
            "v": "poner_en_oro_pagado",
            "params": {"n": 2, "desde": "mano_o_cementerio",
                        "seleccion": (a.uid, b.uid)},
        }], 0)
        pendiente = self.preparar_orden(game)
        self.assertEqual(len(pendiente.candidatos), 3)
        self.assertEqual(
            {accion.uid for accion in game.acciones_legales(0)},
            set(pendiente.candidatos),
        )
        self.assertIn("a_segundo", str(pendiente))
        tokens = [
            self.token_etb_clave(pendiente, a.uid, "a_segundo"),
            self.token_etb_clave(pendiente, b.uid, "b_unico"),
            self.token_etb_clave(pendiente, a.uid, "a_primero"),
        ]
        for token in tokens:
            game.aplicar(Action.elegir_orden(token))
        self.assertEqual(game.state.jugadores[0].oro_virtual, 111)
        self.assertEqual(
            [e.datos.get("clave") for e in eventos(game, "etb_efecto")],
            ["a_segundo", "b_unico", "a_primero"],
        )

    def test_37_seleccion_obligatoria_se_mide_contra_todo_el_universo_legal(self):
        for indice, forma in enumerate(("vacia", "corta", "larga")):
            game = nueva(48370 + indice)
            cartas = [poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
                      for _ in range(3)]
            seleccion = {
                "vacia": (),
                "corta": (cartas[0].uid,),
                "larga": tuple(c.uid for c in cartas),
            }[forma]
            with self.subTest(seleccion=seleccion):
                antes = snapshot(game)
                vistas = {
                    vista: eventos_vista(game, vista, "mostrar_carta")
                    for vista in (None, 0, 1)
                }
                with self.assertRaises(ErrorDeEfecto):
                    poner_en_oro_pagado(
                        game, 0, n=2, desde="mano", seleccion=seleccion,
                    )
                self.assertEqual(snapshot(game), antes)
                for vista in (None, 0, 1):
                    self.assertEqual(
                        eventos_vista(game, vista, "mostrar_carta"),
                        vistas[vista],
                    )

        game = nueva(48373)
        cartas = [poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
                  for _ in range(3)]
        resultado = poner_en_oro_pagado(
            game, 0, n=2, desde="mano",
            seleccion=(cartas[0].uid, cartas[1].uid),
        )
        self.assertEqual(set(resultado["movidas"]),
                         {cartas[0].uid, cartas[1].uid})
        self.assertIs(cartas[2].zona, Zone.MANO)
        self.assertEqual(eventos(game, "mostrar_carta"), [])

    def test_38_seleccion_corta_no_fabrica_escasez_en_cementerio_ni_reserva(self):
        for zona, desde in ((Zone.CEMENTERIO, "cementerio"),
                            (Zone.RESERVA_ORO, "reserva_oro")):
            for indice, forma in enumerate(("vacia", "corta")):
                with self.subTest(desde=desde, forma=forma):
                    game = nueva(48380 + 3 * int(zona is Zone.RESERVA_ORO) + indice)
                    cartas = [poner(game, definicion(tipo=CardType.ORO), 0, zona)
                              for _ in range(3)]
                    seleccion = (() if forma == "vacia"
                                 else (cartas[0].uid,))
                    antes = snapshot(game)
                    with self.assertRaises(ErrorDeEfecto):
                        poner_en_oro_pagado(
                            game, 0, n=2, desde=desde,
                            seleccion=seleccion,
                        )
                    self.assertEqual(snapshot(game), antes)
            game = nueva(48386 + int(zona is Zone.RESERVA_ORO))
            cartas = [poner(game, definicion(tipo=CardType.ORO), 0, zona)
                      for _ in range(3)]
            resultado = poner_en_oro_pagado(
                game, 0, n=2, desde=desde,
                seleccion=(cartas[0].uid, cartas[1].uid),
            )
            self.assertEqual(set(resultado["movidas"]),
                             {cartas[0].uid, cartas[1].uid})
            self.assertIs(cartas[2].zona, zona)

    def test_39_filtro_obligatorio_usa_solo_escasez_real(self):
        for indice, forma in enumerate(("vacia", "corta")):
            game = nueva(48390 + indice)
            aliados = [poner(game, next(
                d for d in DB.all()
                if d.tipo is CardType.ALIADO and d.coste_oro in (2, 3)
            ), 0, Zone.MANO) for _ in range(2)]
            irrelevantes = [poner(game, definicion(tipo=CardType.TOTEM), 0,
                                  Zone.MANO) for _ in range(2)]
            antes = snapshot(game)
            seleccion = (() if forma == "vacia" else (aliados[0].uid,))
            with self.subTest(seleccion=seleccion):
                with self.assertRaises(ErrorDeEfecto):
                    poner_en_oro_pagado(
                        game, 0, n=2, desde="mano",
                        filtro={"tipo": "Aliados"},
                        seleccion=seleccion,
                    )
                self.assertEqual(snapshot(game), antes)
                self.assertEqual(eventos_vista(game, None, "mostrar_carta"), [])
        game = nueva(48392)
        aliados = [poner(game, next(
            d for d in DB.all()
            if d.tipo is CardType.ALIADO and d.coste_oro in (2, 3)
        ), 0, Zone.MANO) for _ in range(2)]
        irrelevantes = [poner(game, definicion(tipo=CardType.TOTEM), 0,
                              Zone.MANO) for _ in range(2)]
        resultado = poner_en_oro_pagado(
            game, 0, n=2, desde="mano", filtro={"tipo": "Aliados"},
            seleccion=tuple(c.uid for c in aliados),
        )
        self.assertEqual(set(resultado["movidas"]), {c.uid for c in aliados})
        self.assertEqual(
            {fila.get("uid") for fila in eventos_vista(
                game, None, "mostrar_carta")},
            {c.uid for c in aliados},
        )
        self.assertTrue(all(c.zona is Zone.MANO for c in irrelevantes))

    def test_40_insuficiencia_real_admite_seleccion_completa_y_demuestra(self):
        game = nueva(48400)
        legal = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        irrelevante = poner(game, definicion(tipo=CardType.TOTEM), 0, Zone.MANO)
        resultado = poner_en_oro_pagado(
            game, 0, n=2, desde="mano", filtro="Oro",
            seleccion=(legal.uid,),
        )
        self.assertEqual(resultado["movidas"], [legal.uid])
        self.assertIs(legal.zona, Zone.ORO_PAGADO)
        self.assertIs(irrelevante.zona, Zone.MANO)
        self.assertEqual(
            {e.datos.get("uid") for e in eventos(game, "mostrar_carta")},
            {legal.uid, irrelevante.uid},
        )

    def test_41_selector_obligatorio_interactivo_exige_el_minimo(self):
        game = nueva(48410)
        cartas = [poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
                  for _ in range(3)]
        poner_en_oro_pagado(game, 0, n=2, desde="mano")
        self.assertEqual(game.elecciones[0].minimo, 2)
        game.aplicar(Action.elegir_cartas((cartas[0].uid,)))
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(game.elecciones[0].eleccion_uids, (cartas[0].uid,))
        self.assertTrue(all(c.zona is Zone.MANO for c in cartas))
        with self.assertRaises(GameError):
            game.aplicar(Action.elegir_cartas((cartas[0].uid,)))
        self.assertEqual(len(game.elecciones), 1)
        game.aplicar(Action.elegir_cartas((cartas[0].uid, cartas[1].uid)))
        self.assertIs(cartas[0].zona, Zone.ORO_PAGADO)
        self.assertIs(cartas[1].zona, Zone.ORO_PAGADO)
        self.assertIs(cartas[2].zona, Zone.MANO)

    def test_42_seleccion_corta_en_programa_aborta_antes_del_verbo_siguiente(self):
        game = nueva(48420)
        cartas = [poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
                  for _ in range(3)]
        antes = snapshot(game)
        resultado = aplicar_programa(game, [
            {"v": "poner_en_oro_pagado", "params": {
                "n": 2, "desde": "mano", "seleccion": (),
            }},
            {"v": "generar_oro", "params": {"n": 4}},
        ], 0)
        self.assertTrue(resultado["abortar"])
        self.assertIn("poner_en_oro_pagado", resultado["errores"])
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        self.assertEqual(snapshot(game)[0], antes[0])
        self.assertEqual(snapshot(game)[1], antes[1])
        self.assertEqual(snapshot(game)[2:], antes[2:])
        self.assertTrue(all(c.zona is Zone.MANO for c in cartas))

    def test_43_selector_explicito_con_fuente_causal_abre_eleccion(self):
        game = nueva(48430)
        fuente = poner(game, definicion(tipo=CardType.TOTEM), 0,
                       Zone.LINEA_APOYO)
        cartas = [poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
                  for _ in range(2)]
        resultado = aplicar_programa(game, [{
            "v": "poner_en_oro_pagado",
            "params": {"n": 1, "desde": "mano"},
        }, {"v": "generar_oro", "params": {"n": 3}}], 0,
            fuente=fuente)
        self.assertEqual(len(resultado["pendientes"]), 1)
        self.assertEqual(set(game.elecciones[0].candidatos),
                         {c.uid for c in cartas})
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        elegida = cartas[1]
        game.aplicar(Action.elegir_cartas((elegida.uid,)))
        self.assertIs(elegida.zona, Zone.ORO_PAGADO)
        self.assertIs(cartas[0].zona, Zone.MANO)
        self.assertIs(fuente.zona, Zone.LINEA_APOYO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 3)

    def test_44_etb_con_selector_generico_fuente_causal_espera_eleccion(self):
        game = nueva(48440)
        fuente = poner(game, definicion(tipo=CardType.TOTEM), 0,
                       Zone.CEMENTERIO)
        cartas = [poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
                  for _ in range(2)]
        agregar_etb(game, fuente, [
            {"v": "poner_en_oro_pagado", "params": {
                "n": 1, "desde": "mano",
            }},
            {"v": "generar_oro", "params": {"n": 2}},
        ])
        poner_en_oro_pagado(game, 0, carta=fuente.uid, desde="cementerio")
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(set(game.elecciones[0].candidatos),
                         {c.uid for c in cartas})
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        elegida = cartas[0]
        game.aplicar(Action.elegir_cartas((elegida.uid,)))
        self.assertEqual(game.elecciones, [])
        self.assertIs(elegida.zona, Zone.ORO_PAGADO)
        self.assertIs(cartas[1].zona, Zone.MANO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 2)
        self.assertEqual(len(eventos(game, "mover")), 2)

    def test_45_selector_con_fuente_no_selecciona_la_fuente_por_ella_sola(self):
        game = nueva(48450)
        fuente = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        otra = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        resultado = aplicar_programa(game, [{
            "v": "poner_en_oro_pagado",
            "params": {"n": 1, "desde": "mano"},
        }], 0, fuente=fuente)
        self.assertEqual(resultado["pendientes"], game.elecciones)
        self.assertEqual(set(game.elecciones[0].candidatos),
                         {fuente.uid, otra.uid})
        game.aplicar(Action.elegir_cartas((otra.uid,)))
        self.assertIs(otra.zona, Zone.ORO_PAGADO)
        self.assertIs(fuente.zona, Zone.MANO)

    def test_46_fuente_causal_historica_sin_objetivo_se_rechaza(self):
        game = nueva(48460)
        fuente = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        antes = snapshot(game)
        resultado = aplicar_programa(game, [{
            "v": "poner_en_oro_pagado", "params": {},
        }], 0, fuente=fuente)
        self.assertTrue(resultado["abortar"])
        self.assertIn("poner_en_oro_pagado", resultado["errores"])
        self.assertEqual(snapshot(game), antes)

    def test_47_selector_generico_sin_candidatas_no_usa_fuente_como_objetivo(self):
        game = nueva(48470)
        fuente = poner(game, definicion(tipo=CardType.TOTEM), 0,
                       Zone.LINEA_APOYO)
        resultado = aplicar_programa(game, [
            {"v": "poner_en_oro_pagado", "params": {
                "n": 1, "desde": "mano",
            }},
            {"v": "generar_oro", "params": {"n": 1}},
        ], 0, fuente=fuente)
        self.assertFalse(resultado.get("abortar", False))
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)
        self.assertIs(fuente.zona, Zone.LINEA_APOYO)
        self.assertEqual(eventos(game, "mover"), [])

    def test_48_selector_sin_elector_no_inspecciona_mano_rival(self):
        game = nueva(48480)
        rival = poner(game, definicion(tipo=CardType.ORO), 1, Zone.MANO)
        fuente = poner(game, definicion(tipo=CardType.TOTEM), 0,
                       Zone.LINEA_APOYO)
        antes = snapshot(game)
        resultado = aplicar_programa(game, [{
            "v": "poner_en_oro_pagado", "params": {
                "n": 1, "desde": "mano_rival",
            },
        }], 0, fuente=fuente)
        self.assertTrue(resultado["abortar"])
        self.assertIn("tenedor físico", resultado["errores"]["poner_en_oro_pagado"])
        self.assertEqual(snapshot(game)[0], antes[0])
        self.assertEqual(snapshot(game)[1], antes[1])
        self.assertEqual(snapshot(game)[2:5], antes[2:5])
        self.assertEqual(eventos_vista(game, None, "eleccion_resuelta"), [])
        self.assertIs(rival.zona, Zone.MANO)

    def test_49_selector_castillo_libre_sigue_fuera_de_alcance_con_fuente(self):
        game = nueva(48490)
        carta = poner(game, definicion(tipo=CardType.ORO), 0, Zone.CASTILLO)
        fuente = poner(game, definicion(tipo=CardType.TOTEM), 0,
                       Zone.LINEA_APOYO)
        antes = snapshot(game)
        resultado = aplicar_programa(game, [{
            "v": "poner_en_oro_pagado", "params": {
                "n": 1, "desde": "castillo",
            },
        }], 0, fuente=fuente)
        self.assertTrue(resultado["abortar"])
        self.assertIn("selección libre del Castillo",
                      resultado["errores"]["poner_en_oro_pagado"])
        self.assertEqual(snapshot(game), antes)
        self.assertIs(carta.zona, Zone.CASTILLO)

    def test_50_cero_candidatas_obligatorias_demuestra_escasez_real(self):
        game = nueva(48500)
        irrelevantes = [poner(game, definicion(tipo=CardType.TOTEM), 0,
                              Zone.MANO) for _ in range(2)]
        resultado = poner_en_oro_pagado(
            game, 0, n=2, desde="mano", filtro={"tipo": "Oros"},
        )
        self.assertEqual(resultado["estado"], "sin_candidatas")
        self.assertEqual(resultado["movidas"], [])
        self.assertTrue(all(c.zona is Zone.MANO for c in irrelevantes))
        self.assertEqual(
            {e.datos.get("uid") for e in eventos(game, "mostrar_carta")},
            {c.uid for c in irrelevantes},
        )

    def test_51_fuente_causal_y_candidata_unica_resuelven_sin_ambiguedad(self):
        game = nueva(48510)
        fuente = poner(game, definicion(tipo=CardType.TOTEM), 0,
                       Zone.LINEA_APOYO)
        objetivo = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        resultado = aplicar_programa(game, [{
            "v": "poner_en_oro_pagado",
            "params": {"n": 1, "desde": "mano"},
        }], 0, fuente=fuente)
        self.assertFalse(resultado.get("abortar", False))
        self.assertEqual(game.elecciones, [])
        self.assertIs(objetivo.zona, Zone.ORO_PAGADO)
        self.assertIs(fuente.zona, Zone.LINEA_APOYO)

    def test_52_fuente_no_amplia_acceso_a_mano_rival_ni_castillo(self):
        game = nueva(48520)
        fuente = poner(game, definicion(tipo=CardType.TOTEM), 0,
                       Zone.LINEA_APOYO)
        rival_a = poner(game, definicion(tipo=CardType.ORO), 1, Zone.MANO)
        rival_b = poner(game, definicion(tipo=CardType.ORO), 1, Zone.MANO)
        resultado = aplicar_programa(game, [{
            "v": "poner_en_oro_pagado", "params": {
                "n": 1, "desde": "mano_rival",
                "seleccion": (rival_b.uid,),
            },
        }], 0, fuente=fuente)
        self.assertFalse(resultado.get("abortar", False), resultado)
        self.assertIs(rival_b.zona, Zone.ORO_PAGADO)
        self.assertIs(rival_a.zona, Zone.MANO)

        game = nueva(48521)
        fuente = poner(game, definicion(tipo=CardType.TOTEM), 0,
                       Zone.LINEA_APOYO)
        castillo_a = poner(game, definicion(tipo=CardType.ORO), 0,
                           Zone.CASTILLO)
        castillo_b = poner(game, definicion(tipo=CardType.ORO), 0,
                           Zone.CASTILLO)
        castillo_c = poner(game, definicion(tipo=CardType.ORO), 0,
                           Zone.CASTILLO)
        resultado = aplicar_programa(game, [{
            "v": "poner_en_oro_pagado", "params": {
                "n": 1, "desde": "castillo",
                "seleccion": (castillo_b.uid,),
            },
        }], 0, fuente=fuente)
        self.assertFalse(resultado.get("abortar", False), resultado)
        self.assertIs(castillo_b.zona, Zone.ORO_PAGADO)
        self.assertIs(castillo_a.zona, Zone.CASTILLO)
        self.assertIs(castillo_c.zona, Zone.CASTILLO)

    def test_53_alias_de_origen_explicito_tambien_pide_selector_con_fuente(self):
        game = nueva(48530)
        fuente = poner(game, definicion(tipo=CardType.TOTEM), 0,
                       Zone.LINEA_APOYO)
        mano = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        cementerio = poner(game, definicion(tipo=CardType.ORO), 0,
                           Zone.CEMENTERIO)
        resultado = aplicar_programa(game, [{
            "v": "poner_en_oro_pagado", "params": {
                "n": 1, "desde": "mano_o_cementerio",
            },
        }], 0, fuente=fuente)
        self.assertEqual(len(resultado["pendientes"]), 1)
        self.assertEqual(set(game.elecciones[0].candidatos),
                         {mano.uid, cementerio.uid})
        game.aplicar(Action.elegir_cartas((cementerio.uid,)))
        self.assertIs(cementerio.zona, Zone.ORO_PAGADO)
        self.assertIs(mano.zona, Zone.MANO)
        self.assertIs(fuente.zona, Zone.LINEA_APOYO)

    def test_54_owner_distinto_del_tenedor_fisico_de_mano(self):
        game = nueva(48540)
        def_carta = definicion(tipo=CardType.TOTEM)
        carta = CardInst(
            uid=game.state.nuevo_uid(), def_id=def_carta.id,
            owner=0, controller=None, zona=Zone.MANO,
        )
        game.state.jugadores[1].mano.append(carta)

        resultado = poner_en_oro_pagado(
            game, 0, n=1, desde="mano_rival",
            seleccion=(carta.uid,), destinatario="propio",
        )

        self.assertEqual(resultado["movidas"], [carta.uid])
        self.assertIs(carta.zona, Zone.ORO_PAGADO)
        self.assertEqual((carta.owner, carta.controller), (0, 0))
        self.assertIn(carta, game.state.jugadores[0].oro_pagado)
        self.assertNotIn(carta, game.state.jugadores[1].mano)

    def test_55_hasta_no_booleano_rechaza_sin_mutacion(self):
        game = nueva(48550)
        poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        antes = snapshot(game)

        for valor in (1, "true", None):
            with self.subTest(hasta=valor):
                with self.assertRaises(ErrorDeEfecto):
                    poner_en_oro_pagado(
                        game, 0, n=1, desde="mano", hasta=valor,
                    )
                self.assertEqual(snapshot(game), antes)

    def test_56_filtro_invalido_con_n_cero_rechaza_sin_mutacion(self):
        game = nueva(48560)
        poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        antes = snapshot(game)

        with self.assertRaises(ErrorDeEfecto):
            poner_en_oro_pagado(
                game, 0, n=0, desde="mano", filtro={"coste_min": True},
            )

        self.assertEqual(snapshot(game), antes)

    def test_57_carta_unitaria_no_se_combina_con_parametros_de_selector(self):
        game = nueva(48570)
        carta = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        antes = snapshot(game)

        declaraciones = (
            {"seleccion": ()}, {"filtro": "Oro"}, {"hasta": True},
            {"quien_elige": "jugador"},
        )
        for extra in declaraciones:
            with self.subTest(extra=extra):
                with self.assertRaises(ErrorDeEfecto):
                    poner_en_oro_pagado(
                        game, 0, n=1, desde="mano", carta=carta.uid, **extra,
                    )
                self.assertEqual(snapshot(game), antes)

    def test_58_cambio_de_coleccion_durante_espera_rechaza_seleccion(self):
        game = nueva(48580)
        movida = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        restante = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        poner_en_oro_pagado(game, 0, n=1, desde="mano", filtro="Oro")
        identidad = game.state.identidad_copia(movida)

        game.state.mover(movida, Zone.CEMENTERIO, razon="auditoria_mueve_zona")
        n_eventos_antes_de_confirmar = len(eventos(game, "mover"))
        self.assertNotEqual(game.state.identidad_copia(movida), identidad)
        with self.assertRaises(ErrorDeEfecto):
            game.aplicar(Action.elegir_cartas((movida.uid,)))

        self.assertIs(movida.zona, Zone.CEMENTERIO)
        self.assertIs(restante.zona, Zone.MANO)
        self.assertEqual(len(eventos(game, "mover")), n_eventos_antes_de_confirmar)

    def test_59_programa_elector_destinatario_y_etb_conservan_roles(self):
        game = nueva(48590)
        fuente = poner(game, definicion(tipo=CardType.TOTEM), 0,
                       Zone.LINEA_APOYO)
        elegida = poner(game, definicion(tipo=CardType.ORO), 1, Zone.MANO)
        alternativa = poner(game, definicion(tipo=CardType.ORO), 1, Zone.MANO)
        agregar_etb(game, elegida, [{
            "v": "generar_oro", "params": {"n": 2},
        }])

        resultado = aplicar_programa(game, [{
            "v": "poner_en_oro_pagado", "params": {
                "n": 1, "desde": "mano_rival", "quien_elige": 1,
                "destinatario": "rival",
            },
        }, {"v": "generar_oro", "params": {"n": 3}}], 0,
            fuente=fuente)

        pendiente = game.elecciones[0]
        self.assertEqual(pendiente.jugador, 1)
        self.assertEqual(pendiente.jugador_programa, 0)
        self.assertEqual(set(pendiente.candidatos),
                         {elegida.uid, alternativa.uid})
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        self.assertEqual(game.state.jugadores[1].oro_virtual, 0)
        game.aplicar(Action.elegir_cartas((elegida.uid,)))

        self.assertEqual(resultado["pendientes"], [pendiente])
        self.assertEqual(game.elecciones, [])
        self.assertEqual((elegida.owner, elegida.controller), (1, 1))
        self.assertIs(elegida.zona, Zone.ORO_PAGADO)
        self.assertIs(alternativa.zona, Zone.MANO)
        self.assertEqual(game.state.jugadores[1].oro_virtual, 2)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 3)
        self.assertIs(fuente.zona, Zone.LINEA_APOYO)

    def test_60_derrota_durante_etb_corta_etb_restante_tras_el_exterior(self):
        game = nueva(48600)
        entrada = poner(game, definicion(tipo=CardType.TOTEM), 0,
                        Zone.CEMENTERIO)
        poner(game, definicion(tipo=CardType.ORO), 0, Zone.CASTILLO)
        agregar_etb(game, entrada, [
            {"v": "robar", "params": {"n": 1}},
            {"v": "generar_oro", "params": {"n": 2}},
        ])

        resultado = aplicar_programa(game, [{
            "v": "poner_en_oro_pagado", "params": {
                "n": 1, "desde": "cementerio", "seleccion": (entrada.uid,),
            },
        }, {"v": "generar_oro", "params": {"n": 5}}], 0)

        self.assertEqual(game.state.ganador, 1)
        self.assertIs(entrada.zona, Zone.ORO_PAGADO)
        self.assertEqual(len(eventos(game, "etb_dispara")), 1)
        self.assertEqual(len(eventos(game, "robar")), 1)
        # ECL-017 Q1: el Generar Oro exterior (5) corrió antes que el ETB.
        self.assertEqual(game.state.jugadores[0].oro_virtual, 5)
        self.assertTrue(resultado.get("abortar"))

    def test_61_roles_se_conservan_durante_eleccion_etb_anidada(self):
        game = nueva(48610)
        fuente = poner(game, definicion(tipo=CardType.TOTEM), 0,
                       Zone.LINEA_APOYO)
        entrada = poner(game, definicion(tipo=CardType.TOTEM), 1, Zone.MANO)
        opciones_etb = [
            poner(game, definicion(tipo=CardType.ORO, sin_programa=True,
                                   game=game), 1, Zone.MANO)
            for _ in range(2)
        ]
        agregar_etb(game, entrada, [
            {"v": "poner_en_oro_pagado", "params": {
                "n": 1, "desde": "mano", "destinatario": "rival",
                "quien_elige": 1,
            }},
            {"v": "generar_oro", "params": {"n": 2}},
        ])

        exterior = aplicar_programa(game, [{
            "v": "poner_en_oro_pagado", "params": {
                "n": 1, "desde": "mano_rival", "quien_elige": 1,
                "destinatario": "rival",
            },
        }, {"v": "generar_oro", "params": {"n": 5}}], 0,
            fuente=fuente)
        primera = game.elecciones[0]
        self.assertEqual(primera.jugador, 1)
        self.assertEqual(primera.jugador_programa, 0)
        game.aplicar(Action.elegir_cartas((entrada.uid,)))

        segunda = game.elecciones[0]
        self.assertEqual(segunda.jugador, 1)
        self.assertEqual(segunda.jugador_programa, 1)
        self.assertEqual(set(segunda.candidatos),
                         {c.uid for c in opciones_etb})
        self.assertIs(entrada.zona, Zone.ORO_PAGADO)
        self.assertEqual((entrada.owner, entrada.controller), (1, 1))
        # ECL-017 Q1: el Generar Oro exterior (5) corrió antes que el ETB.
        self.assertEqual(game.state.jugadores[0].oro_virtual, 5)
        self.assertEqual(game.state.jugadores[1].oro_virtual, 0)

        game.aplicar(Action.elegir_cartas((opciones_etb[0].uid,)))
        self.assertEqual(game.elecciones, [])
        self.assertEqual((opciones_etb[0].owner, opciones_etb[0].controller), (1, 0))
        self.assertIs(opciones_etb[0].zona, Zone.ORO_PAGADO)
        self.assertIs(opciones_etb[1].zona, Zone.MANO)
        self.assertEqual(game.state.jugadores[1].oro_virtual, 2)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 5)
        self.assertIs(fuente.zona, Zone.LINEA_APOYO)
        self.assertEqual(exterior["pendientes"], [primera])

    def test_62_rechazo_preserva_oro_virtual_y_recursos_fisicos(self):
        game = nueva(48620)
        oro_fisico = poner(game, definicion(tipo=CardType.ORO), 0,
                           Zone.RESERVA_ORO)
        objetivo = poner(game, definicion(tipo=CardType.TOTEM), 0, Zone.MANO)
        game.state.jugadores[0].oro_virtual = 7
        antes = snapshot(game)

        with self.assertRaises(ErrorDeEfecto):
            poner_en_oro_pagado(
                game, 0, n=1, desde="mano", seleccion=(oro_fisico.uid,),
            )

        self.assertEqual(snapshot(game), antes)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 7)
        self.assertIs(oro_fisico.zona, Zone.RESERVA_ORO)
        self.assertIs(objetivo.zona, Zone.MANO)

    def test_63_etb_capturado_resuelve_tras_salida_y_revalida_accion(self):
        game = nueva(48630)
        a = poner(game, definicion(tipo=CardType.TOTEM), 0,
                  Zone.CEMENTERIO)
        b = poner(game, definicion(tipo=CardType.ALIADO), 0,
                  Zone.CEMENTERIO)
        agregar_etb(game, a, [{
            "v": "destruir", "params": {
                "n": 1, "a": "propio", "filtro": F.tipo("Aliado"),
            },
        }])
        agregar_etb(game, b, [
            {"v": "destruir", "params": {
                "n": 1, "a": "propio", "filtro": F.tipo("Aliado"),
            }},
            {"v": "generar_oro", "params": {"n": 2}},
        ])

        aplicar_programa(game, [{
            "v": "poner_en_oro_pagado", "params": {
                "n": 2, "desde": "cementerio",
                "seleccion": (a.uid, b.uid),
            },
        }, {"v": "generar_oro", "params": {"n": 5}}], 0)
        identidad_b = b.identidad_copia
        orden = self.preparar_orden(game)
        game.aplicar(Action.elegir_orden(self.token_etb(orden, a.uid)))
        game.aplicar(Action.elegir_orden(self.token_etb(orden, b.uid)))

        # La acción de B que requiere un objetivo en juego no afecta a la copia
        # que ya salió; el paso independiente de generación sí se resuelve.
        self.assertIs(b.zona, Zone.CEMENTERIO)
        self.assertNotEqual(b.identidad_copia, identidad_b)
        disparadas = [e.datos.get("carta") for e in eventos(game, "etb_dispara")]
        self.assertEqual(disparadas, [a.uid, b.uid])
        self.assertEqual(len(eventos(game, "destruir_sin_objetivos")), 1)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 7)

    def test_64_etb_usa_fuerza_efectiva_inmediatamente_antes_de_salida(self):
        game = nueva(48640)
        a = poner(game, definicion(tipo=CardType.TOTEM), 0,
                  Zone.CEMENTERIO)
        aliado_def = next(
            d for d in DB.all()
            if d.tipo is CardType.ALIADO and d.fuerza == 2
        )
        b = poner(game, aliado_def, 0, Zone.CEMENTERIO)
        for _ in range(6):
            poner(game, definicion(tipo=CardType.ORO), 1, Zone.CASTILLO)
        agregar_etb(game, a, [{
            "v": "destruir", "params": {
                "n": 1, "a": "propio", "filtro": F.tipo("Aliado"),
            },
        }])
        agregar_etb(game, b, [{
            "v": "botar", "params": {
                "n": {"tipo": "fuerza_fuente"}, "a": "rival",
            },
        }])

        aplicar_programa(game, [{
            "v": "poner_en_oro_pagado", "params": {
                "n": 2, "desde": "cementerio",
                "seleccion": (a.uid, b.uid),
            },
        }], 0)
        identidad_b = b.identidad_copia
        # B entra con Fuerza 2; una modificación previa a la resolución del
        # ETB lleva su Fuerza efectiva a 5 antes de que A lo saque.
        self.assertEqual(game.fuerza_efectiva(b), 2)
        b.fuerza_mod = 3
        self.assertEqual(game.fuerza_efectiva(b), 5)
        orden = self.preparar_orden(game)
        game.aplicar(Action.elegir_orden(self.token_etb(orden, a.uid)))
        game.aplicar(Action.elegir_orden(self.token_etb(orden, b.uid)))

        self.assertIs(b.zona, Zone.CEMENTERIO)
        botadas = eventos(game, "botar_castillo")
        self.assertEqual(len(botadas), 1)
        self.assertEqual(botadas[0].datos["pedido"], 5)
        self.assertEqual(len(game.state.jugadores[1].castillo), 1)
        self.assertEqual(len(game.state.jugadores[1].cementerio), 5)
        self.assertEqual(game.datos_origen_salida(b, identidad_b)["fuerza_efectiva"], 5)

    def test_65_etb_antiguo_concluye_con_controlador_capturado_tras_reentrada(self):
        game = nueva(48650)
        a = poner(game, definicion(tipo=CardType.TOTEM), 0,
                  Zone.CEMENTERIO)
        b = poner(game, definicion(tipo=CardType.ALIADO), 0,
                  Zone.CEMENTERIO)
        agregar_etb(game, a, [
            {"v": "destruir", "params": {
                "n": 1, "a": "propio", "filtro": F.tipo("Aliado"),
            }},
            {"v": "poner_en_oro_pagado", "params": {
                "n": 1, "desde": "cementerio", "seleccion": (b.uid,),
                "destinatario": "rival",
            }},
        ])
        agregar_etb(game, b, [{"v": "generar_oro", "params": {"n": 2}}])

        aplicar_programa(game, [{
            "v": "poner_en_oro_pagado", "params": {
                "n": 2, "desde": "cementerio",
                "seleccion": (a.uid, b.uid),
            },
        }, {"v": "generar_oro", "params": {"n": 5}}], 0)
        identidad_original = b.identidad_copia
        orden = self.preparar_orden(game)
        game.aplicar(Action.elegir_orden(self.token_etb(orden, a.uid)))
        game.aplicar(Action.elegir_orden(self.token_etb(orden, b.uid)))

        # El ETB nuevo de la copia reingresada beneficia a su controlador P1;
        # el ETB ya capturado conserva el controlador P0 de la copia original.
        self.assertIs(b.zona, Zone.ORO_PAGADO)
        self.assertEqual((b.owner, b.controller), (0, 1))
        self.assertNotEqual(b.identidad_copia, identidad_original)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 7)
        self.assertEqual(game.state.jugadores[1].oro_virtual, 2)
        disparadas_b = [e for e in eventos(game, "etb_dispara")
                        if e.datos.get("carta") == b.uid]
        self.assertEqual(len(disparadas_b), 2)

    def test_66_mirar_y_poner_castillo_usa_solo_uid_vista_privadamente(self):
        game = nueva(48660)
        vista = poner(game, definicion(
            tipo=CardType.ORO, sin_programa=True, game=game,
        ), 0, Zone.CASTILLO)
        oculta = poner(game, definicion(
            tipo=CardType.ALIADO, sin_programa=True, game=game,
        ), 0, Zone.CASTILLO)
        castillo = game.state.jugadores[0].castillo
        rng_antes = game.rng.getstate()

        mirar(game, 0, n=1, de="propio")
        ids_vistas = tuple(
            evento["uid"] for evento in eventos_vista(game, 0, "mirar_carta")
        )
        self.assertEqual(ids_vistas, (vista.uid,))
        self.assertEqual(eventos_vista(game, None, "mirar_carta"), [])
        self.assertEqual(eventos_vista(game, 1, "mirar_carta"), [])

        resultado = poner_en_oro_pagado(
            game, 0, n=1, desde="castillo", seleccion=ids_vistas,
        )
        self.assertEqual(resultado["movidas"], [vista.uid])
        self.assertIs(castillo, game.state.jugadores[0].castillo)
        self.assertEqual(list(castillo), [oculta])
        self.assertIs(vista.zona, Zone.ORO_PAGADO)
        self.assertIs(oculta.zona, Zone.CASTILLO)
        self.assertEqual(game.rng.getstate(), rng_antes)

    def test_67_etb_reingresado_no_usa_fuerza_de_la_copia_nueva_en_etb_viejo(self):
        game = nueva(48670)
        a = poner(game, definicion(tipo=CardType.TOTEM), 0,
                  Zone.CEMENTERIO)
        aliado_def = next(
            d for d in DB.all()
            if d.tipo is CardType.ALIADO and d.fuerza == 2
        )
        b = poner(game, aliado_def, 0, Zone.CEMENTERIO)
        alternativas = [poner(
            game, definicion(tipo=CardType.ORO, sin_programa=True, game=game),
            1, Zone.MANO,
        ) for _ in range(2)]
        for _ in range(13):
            poner(game, definicion(tipo=CardType.ORO), 0, Zone.CASTILLO)
            poner(game, definicion(tipo=CardType.ORO), 1, Zone.CASTILLO)

        agregar_etb(game, a, [
            {"v": "destruir", "params": {
                "n": 1, "a": "propio", "filtro": F.tipo("Aliado"),
            }},
            {"v": "poner_en_oro_pagado", "params": {
                "n": 1, "desde": "cementerio", "seleccion": (b.uid,),
                "destinatario": "rival",
            }},
        ])
        agregar_etb(game, b, [
            {"v": "poner_en_oro_pagado", "params": {"n": 1, "desde": "mano"}},
            {"v": "botar", "params": {
                "n": {"tipo": "fuerza_fuente"}, "a": "rival",
            }},
            {"v": "generar_oro", "params": {"n": 2}},
        ])

        aplicar_programa(game, [{
            "v": "poner_en_oro_pagado", "params": {
                "n": 2, "desde": "cementerio",
                "seleccion": (a.uid, b.uid),
            },
        }, {"v": "generar_oro", "params": {"n": 5}}], 0)
        identidad_original = b.identidad_copia
        b.fuerza_mod = 3
        orden = self.preparar_orden(game)
        game.aplicar(Action.elegir_orden(self.token_etb(orden, a.uid)))
        game.aplicar(Action.elegir_orden(self.token_etb(orden, b.uid)))

        # La nueva copia de B, bajo P1, abre su propio selector. El cambio de
        # Fuerza durante esa espera solo pertenece a la copia reingresada.
        pendiente_nueva = game.elecciones[0]
        self.assertEqual(set(pendiente_nueva.candidatos),
                         {c.uid for c in alternativas})
        self.assertEqual((b.owner, b.controller), (0, 1))
        identidad_nueva = b.identidad_copia
        self.assertNotEqual(identidad_nueva, identidad_original)
        b.fuerza_mod = 6  # la copia nueva tiene Fuerza efectiva 8
        game.aplicar(Action.elegir_cartas((alternativas[0].uid,)))

        # El ETB nuevo bota 8 a P0. Después se resuelve el ETB capturado de la
        # copia vieja y bota 5 a P1, no 8 desde el estado mutado de la nueva.
        botadas = eventos(game, "botar_castillo")
        self.assertEqual([e.datos["pedido"] for e in botadas], [8, 5])
        self.assertEqual([e.jugador for e in botadas], [0, 1])
        self.assertEqual(game.state.jugadores[0].oro_virtual, 7)
        self.assertEqual(game.state.jugadores[1].oro_virtual, 2)
        self.assertEqual(game.datos_origen_salida(b, identidad_original)
                         ["fuerza_efectiva"], 5)
        self.assertEqual(len(game.elecciones), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
