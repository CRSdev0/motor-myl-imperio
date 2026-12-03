"""Pruebas de etapa 3: selector y entradas múltiples de poner_en_juego."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.engine import Action, CardType, Zone  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402
from myl.engine.continuas import _Declaracion  # noqa: E402
from myl.engine.efectos import (  # noqa: E402
    EFECTOS, ErrorDeEfecto, aplicar_programa, buscar_castillo, mirar,
    mostrar, poner_en_juego,
)
from myl.engine.elecciones import TipoEleccion  # noqa: E402
from tests.test_poner_en_juego import (  # noqa: E402
    DB, agregar_etb, definicion, eventos, nueva, poner, snapshot,
)


def aliados(game, cantidad: int, *, zona: Zone = Zone.MANO, owner: int = 0):
    return [
        poner(game, definicion(CardType.ALIADO, game, sin_habilidad=True),
              owner, zona)
        for _ in range(cantidad)
    ]


def totens(game, cantidad: int, *, zona: Zone = Zone.MANO, owner: int = 0):
    return [
        poner(game, definicion(CardType.TOTEM, game, sin_habilidad=True),
              owner, zona)
        for _ in range(cantidad)
    ]


def definicion_distinta(game, tipo: CardType, excluir: int):
    candidatas = [
        d for d in DB.all()
        if d.tipo is tipo and d.id != excluir
        and not game.habilidades.get(d.id)
    ]
    if candidatas:
        return candidatas[0]
    # El pool de cartas SIN entrada puede agotarse al conectar el catalogo:
    # `definicion_libre` toma una conectada inocua y la neutraliza.
    from tests.plantilla_cartas import definicion_libre

    return definicion_libre(game, tipo, excluir=(excluir,))


def ordenar_por_carta(game, primero: CardInst, segundo: CardInst):
    pendiente = declarar_todas_habilidades(game)
    tokens = {
        uid: next(token for token, texto in pendiente.orden_etiquetas.items()
                  if f"UID {uid} " in texto)
        for uid in (primero.uid, segundo.uid)
    }
    game.aplicar(Action.elegir_orden(tokens[primero.uid]))
    game.aplicar(Action.elegir_orden(tokens[segundo.uid]))


def declarar_todas_habilidades(game):
    """Obtiene la orden: las tareas capturadas no se omiten."""
    pendiente = game.elecciones[0]
    if pendiente.tipo is not TipoEleccion.ORDEN:
        raise AssertionError(
            f"se esperaba orden obligatorio, llegó {pendiente.tipo.value}"
        )
    return pendiente


def confirmar_hasta(game, uids):
    """Acumula la selección interactiva y confirma menos del máximo."""
    seleccion = tuple(uids)
    game.aplicar(Action.elegir_cartas(seleccion))
    if game.elecciones:
        game.aplicar(Action.elegir_cartas(seleccion))


class PonerEnJuegoSelector(unittest.TestCase):
    def test_01_aliados_totems_y_lote_mixto_desde_varios_origenes(self):
        game = nueva()
        cartas = [
            poner(game, definicion(CardType.ALIADO, game, sin_habilidad=True),
                  0, Zone.MANO),
            poner(game, definicion(CardType.ALIADO, game, sin_habilidad=True),
                  0, Zone.CEMENTERIO),
            poner(game, definicion(CardType.TOTEM, game, sin_habilidad=True),
                  0, Zone.DESTIERRO),
            poner(game, definicion(CardType.TOTEM, game, sin_habilidad=True),
                  0, Zone.MANO),
        ]
        rng = game.rng.getstate()
        resultado = poner_en_juego(
            game, 0, n=4, desde=("mano", "cementerio", "destierro"),
            alcance="propio",
        )
        self.assertEqual(set(resultado["movidas"]), {c.uid for c in cartas})
        self.assertEqual(resultado["bloqueadas"], [])
        for carta in cartas:
            destino = (Zone.LINEA_DEFENSA if game.db.get(carta.def_id).tipo
                       is CardType.ALIADO else Zone.LINEA_APOYO)
            self.assertIs(carta.zona, destino)
            self.assertEqual((carta.owner, carta.controller), (0, 0))
        self.assertEqual(game.rng.getstate(), rng)

    def test_02_controlador_tenedor_y_destinatario_son_independientes(self):
        for actor in (0, 1):
            for relacion in ("propio", "rival"):
                for destinatario in (actor, 1 - actor):
                    with self.subTest(actor=actor, relacion=relacion,
                                      destinatario=destinatario):
                        game = nueva(seed=62102 + actor * 10 + destinatario)
                        tenedor = actor if relacion == "propio" else 1 - actor
                        carta = poner(
                            game, definicion(CardType.ALIADO, game,
                                             sin_habilidad=True),
                            1 - tenedor, Zone.MANO, tenedor=tenedor,
                        )
                        origen = "mano" if relacion == "propio" else "mano_rival"
                        resultado = poner_en_juego(
                            game, actor, n=1, desde=origen,
                            destinatario=destinatario,
                            quien_elige=(tenedor if relacion == "rival" else None),
                        )
                        self.assertEqual(resultado["movidas"], [carta.uid])
                        self.assertEqual((carta.owner, carta.controller),
                                         (1 - tenedor, destinatario))
                        self.assertIs(carta.zona, Zone.LINEA_DEFENSA)

    def test_03_ambos_usa_un_presupuesto_y_conserva_duenos(self):
        game = nueva()
        p0 = poner(game, definicion(CardType.ALIADO, game, sin_habilidad=True),
                   0, Zone.CEMENTERIO)
        p1 = poner(game, definicion(CardType.TOTEM, game, sin_habilidad=True),
                   1, Zone.CEMENTERIO)
        resultado = poner_en_juego(
            game, 0, n=2, desde="cementerio", alcance="ambos",
            destinatario="rival",
        )
        self.assertEqual(set(resultado["movidas"]), {p0.uid, p1.uid})
        self.assertEqual((p0.owner, p0.controller), (0, 1))
        self.assertEqual((p1.owner, p1.controller), (1, 1))
        self.assertIs(p0.zona, Zone.LINEA_DEFENSA)
        self.assertIs(p1.zona, Zone.LINEA_APOYO)

    def test_04_seleccion_explicita_e_interactiva_y_exterior_una_vez(self):
        game = nueva()
        cartas = aliados(game, 3)
        rng = game.rng.getstate()
        resultado = poner_en_juego(
            game, 0, n=1, desde="mano", seleccion=(cartas[1].uid,),
        )
        self.assertEqual(resultado["movidas"], [cartas[1].uid])
        self.assertEqual(sum(c.zona is Zone.LINEA_DEFENSA for c in cartas), 1)
        self.assertEqual(game.rng.getstate(), rng)

        game = nueva()
        cartas = aliados(game, 3)
        resultado = aplicar_programa(game, [
            {"v": "poner_en_juego", "params": {"n": 1, "desde": "mano"}},
            {"v": "generar_oro", "params": {"n": 2}},
        ], 0)
        self.assertEqual(resultado["pendientes"], game.elecciones)
        self.assertEqual(len(game.elecciones), 1)
        pendiente = game.elecciones[0]
        self.assertEqual((pendiente.minimo, pendiente.maximo), (1, 1))
        self.assertTrue(pendiente.privada)
        self.assertTrue(all(c.zona is Zone.MANO for c in cartas))
        game.aplicar(Action.elegir_cartas((cartas[2].uid,)))
        self.assertIs(cartas[2].zona, Zone.LINEA_DEFENSA)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 2)
        self.assertFalse(game.elecciones)

    def test_05_cantidades_hasta_y_filtros_invalidos_sin_mutacion(self):
        for cantidad in (-1, True, 1.25, "1"):
            game = nueva()
            cartas = aliados(game, 2)
            antes = snapshot(game)
            with self.subTest(cantidad=cantidad), self.assertRaises(ErrorDeEfecto):
                poner_en_juego(game, 0, n=cantidad, desde="mano")
            self.assertEqual(snapshot(game), antes)
            self.assertTrue(all(c.zona is Zone.MANO for c in cartas))

        for valor in ("si", 1, None):
            game = nueva()
            cartas = aliados(game, 1)
            antes = snapshot(game)
            with self.subTest(hasta=valor), self.assertRaises(ErrorDeEfecto):
                poner_en_juego(game, 0, n=1, desde="mano", hasta=valor)
            self.assertEqual(snapshot(game), antes)

        game = nueva()
        cartas = aliados(game, 2)
        antes = snapshot(game)
        with self.assertRaises(ErrorDeEfecto):
            poner_en_juego(game, 0, n=0, desde="mano", seleccion=(cartas[0].uid,))
        self.assertEqual(snapshot(game), antes)

        game = nueva()
        cartas = aliados(game, 1)
        antes = snapshot(game)
        with self.assertRaises(ErrorDeEfecto):
            poner_en_juego(
                game, 0, n=0, desde="mano",
                filtro={"clave_desconocida": True},
            )
        self.assertEqual(snapshot(game), antes)

    def test_06_rechaza_selecciones_invalidas_sin_revelar_ni_mover(self):
        casos = ("vacia", "corta", "larga", "duplicada", "uid_bool",
                 "uid_float", "uid_texto", "inexistente", "fuera_origen",
                 "no_filtra")
        for caso in casos:
            with self.subTest(caso=caso):
                game = nueva()
                cartas = aliados(game, 3)
                otra = poner(
                    game, definicion(CardType.TOTEM, game, sin_habilidad=True),
                    0, Zone.CEMENTERIO,
                )
                seleccion = {
                    "vacia": (),
                    "corta": (cartas[0].uid,),
                    "larga": tuple(c.uid for c in cartas),
                    "duplicada": (cartas[0].uid, cartas[0].uid),
                    "uid_bool": (True, cartas[0].uid),
                    "uid_float": (float(cartas[0].uid), cartas[1].uid),
                    "uid_texto": (str(cartas[0].uid), cartas[1].uid),
                    "inexistente": (999999, cartas[0].uid),
                    "fuera_origen": (otra.uid, cartas[0].uid),
                    "no_filtra": (otra.uid, cartas[0].uid),
                }[caso]
                antes = snapshot(game)
                kwargs = {}
                if caso == "no_filtra":
                    kwargs["filtro"] = "Aliado"
                with self.assertRaises(ErrorDeEfecto):
                    poner_en_juego(
                        game, 0, n=2, desde="mano", seleccion=seleccion,
                        **kwargs,
                    )
                self.assertEqual(snapshot(game), antes)
                self.assertFalse(eventos(game, "mostrar_carta"))

    def test_07_cantidad_obligatoria_no_confunde_seleccion_corta_con_escasez(self):
        for seleccion in ((),):
            game = nueva()
            cartas = aliados(game, 3)
            antes = snapshot(game)
            with self.assertRaisesRegex(ErrorDeEfecto, "exactamente 2"):
                poner_en_juego(game, 0, n=2, desde="mano", seleccion=seleccion)
            self.assertEqual(snapshot(game), antes)
            self.assertFalse(eventos(game, "mostrar_carta"))

        game = nueva()
        cartas = aliados(game, 3)
        antes = snapshot(game)
        with self.assertRaisesRegex(ErrorDeEfecto, "exactamente 2"):
            poner_en_juego(
                game, 0, n=2, desde="mano", seleccion=(cartas[0].uid,),
            )
        self.assertEqual(snapshot(game), antes)

        game = nueva()
        cartas = aliados(game, 3)
        antes = snapshot(game)
        with self.assertRaisesRegex(ErrorDeEfecto, "exactamente 2"):
            poner_en_juego(
                game, 0, n=2, desde="mano",
                seleccion=tuple(c.uid for c in cartas),
            )
        self.assertEqual(snapshot(game), antes)
        self.assertFalse(eventos(game, "mostrar_carta"))

        game = nueva()
        cartas = aliados(game, 3)
        resultado = poner_en_juego(
            game, 0, n=2, desde="mano",
            seleccion=(cartas[0].uid, cartas[2].uid),
        )
        self.assertEqual(set(resultado["movidas"]),
                         {cartas[0].uid, cartas[2].uid})
        self.assertIs(cartas[1].zona, Zone.MANO)
        self.assertFalse(eventos(game, "mostrar_carta"))

    def test_08_escasez_real_filtrada_muestra_mano_completa_antes_del_movimiento(self):
        game = nueva()
        aliado = poner(game, definicion(CardType.ALIADO, game), 0, Zone.MANO)
        irrelevantes = [
            poner(game, definicion(CardType.ORO, game, sin_habilidad=True),
                  0, Zone.MANO),
            poner(game, definicion(CardType.TOTEM, game, sin_habilidad=True),
                  0, Zone.MANO),
        ]
        resultado = poner_en_juego(
            game, 0, n=2, desde="mano", filtro="Aliado",
        )
        self.assertEqual(resultado["movidas"], [aliado.uid])
        reveladas = {e.datos.get("uid") for e in eventos(game, "mostrar_carta")}
        self.assertEqual(reveladas, {aliado.uid, *(c.uid for c in irrelevantes)})
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(all(c.zona is Zone.MANO for c in irrelevantes))

    def test_08b_cero_candidatas_obligatorias_demuestra_escasez_y_no_abre_eleccion(self):
        game = nueva()
        irrelevantes = [
            poner(game, definicion(CardType.ORO, game, sin_habilidad=True),
                  0, Zone.MANO),
            poner(game, definicion(CardType.TOTEM, game, sin_habilidad=True),
                  0, Zone.MANO),
        ]
        rng = game.rng.getstate()
        resultado = poner_en_juego(
            game, 0, n=2, desde="mano", filtro="Aliado",
        )

        self.assertEqual(resultado["movidas"], [])
        self.assertEqual(resultado["bloqueadas"], [])
        self.assertEqual(resultado["seleccionadas"], [])
        self.assertFalse(game.elecciones)
        reveladas = {e.datos.get("uid") for e in eventos(game, "mostrar_carta")}
        self.assertEqual(reveladas, {c.uid for c in irrelevantes})
        self.assertTrue(all(c.zona is Zone.MANO for c in irrelevantes))
        self.assertEqual(game.rng.getstate(), rng)

    def test_09_hasta_cero_una_maximo_y_sin_candidatas_no_demuestra_escasez(self):
        for elegidas in ((),):
            game = nueva()
            cartas = aliados(game, 2)
            poner_en_juego(game, 0, n=2, desde="mano", hasta=True)
            self.assertEqual(game.elecciones[0].minimo, 0)
            confirmar_hasta(game, elegidas)
            self.assertTrue(all(c.zona is Zone.MANO for c in cartas))
            self.assertFalse(eventos(game, "mostrar_carta"))

        for cantidad in (1, 2):
            game = nueva()
            cartas = aliados(game, 2)
            poner_en_juego(game, 0, n=2, desde="mano", hasta=True)
            confirmar_hasta(game, tuple(c.uid for c in cartas[:cantidad]))
            self.assertEqual(sum(c.zona is Zone.LINEA_DEFENSA for c in cartas),
                             cantidad)

        game = nueva()
        poner(game, definicion(CardType.TOTEM, game, sin_habilidad=True),
              0, Zone.MANO)
        rng = game.rng.getstate()
        antes = snapshot(game)
        resultado = poner_en_juego(
            game, 0, n=2, desde="mano", filtro="Aliado", hasta=True,
        )
        self.assertEqual(resultado["estado"], "sin_candidatas")
        self.assertFalse(game.elecciones)
        self.assertFalse(eventos(game, "mostrar_carta"))
        self.assertEqual(game.rng.getstate(), rng)

    def test_10_filtros_de_tipo_coste_y_combinacion_and(self):
        d1 = next(d for d in DB.all()
                  if d.tipo is CardType.ALIADO and d.coste_oro is not None)
        d2 = next(d for d in DB.all()
                  if d.tipo is CardType.ALIADO and d.coste_oro is not None
                  and d.coste_oro > d1.coste_oro)
        game = nueva()
        uno = poner(game, d1, 0, Zone.MANO)
        dos = poner(game, d2, 0, Zone.MANO)
        totem = poner(game, definicion(CardType.TOTEM, game, sin_habilidad=True),
                      0, Zone.MANO)
        umbral = d2.coste_oro
        resultado = poner_en_juego(
            game, 0, n=1, desde="mano",
            filtro={"tipo": "Aliados", "coste_min": umbral,
                    "coste_max": umbral},
        )
        self.assertEqual(resultado["movidas"], [dos.uid])
        self.assertIs(uno.zona, Zone.MANO)
        self.assertIs(totem.zona, Zone.MANO)

        game = nueva()
        carta = aliados(game, 1)[0]
        antes = snapshot(game)
        with self.assertRaises(ErrorDeEfecto):
            poner_en_juego(
                game, 0, n=1, desde="mano",
                filtro={"tipo": "Aliado", "coste_min": 3,
                        "coste_max": 2},
            )
        self.assertEqual(snapshot(game), antes)

    def test_11_selector_con_fuente_no_la_prioriza_y_admite_copia_actual(self):
        game = nueva()
        fuente = aliados(game, 1)[0]
        otra = aliados(game, 1)[0]
        identidad = game.state.identidad_copia(fuente)
        aplicar_programa(game, [
            {"v": "poner_en_juego", "params": {
                "n": 1, "desde": "mano",
            }},
            {"v": "generar_oro", "params": {"n": 1}},
        ], 0, fuente=fuente, identidad_copia_fuente=identidad)
        self.assertEqual(set(game.elecciones[0].candidatos),
                         {fuente.uid, otra.uid})
        self.assertTrue(all(c.zona is Zone.MANO for c in (fuente, otra)))
        game.aplicar(Action.elegir_cartas((otra.uid,)))
        self.assertIs(otra.zona, Zone.LINEA_DEFENSA)
        self.assertIs(fuente.zona, Zone.MANO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)

        game = nueva()
        fuente = aliados(game, 1)[0]
        identidad = game.state.identidad_copia(fuente)
        resultado = poner_en_juego(
            game, 0, n=1, desde="mano", seleccion=(fuente.uid,),
            fuente=fuente, identidad_copia_fuente=identidad,
        )
        self.assertEqual(resultado["movidas"], [fuente.uid])

    def test_12_mano_rival_exige_elector_y_eleccion_privada_del_tenedor(self):
        game = nueva()
        rivales = aliados(game, 2, owner=1)
        antes = snapshot(game)
        with self.assertRaisesRegex(ErrorDeEfecto, "tenedor físico"):
            poner_en_juego(game, 0, n=1, desde="mano_rival")
        self.assertEqual(snapshot(game), antes)

        game = nueva()
        rivales = aliados(game, 2, owner=1)
        resultado = aplicar_programa(game, [
            {"v": "poner_en_juego", "params": {
                "n": 1, "desde": "mano_rival", "quien_elige": "tenedor",
            }},
            {"v": "generar_oro", "params": {"n": 1}},
        ], 0)
        pendiente = game.elecciones[0]
        self.assertTrue(pendiente.privada)
        self.assertEqual((pendiente.jugador, pendiente.jugador_programa), (1, 0))
        self.assertFalse(eventos(game, "mostrar_carta"))
        self.assertTrue(all(c.zona is Zone.MANO for c in rivales))
        game.aplicar(Action.elegir_cartas((rivales[1].uid,)))
        self.assertIs(rivales[1].zona, Zone.LINEA_DEFENSA)
        self.assertEqual((rivales[1].owner, rivales[1].controller), (1, 0))
        self.assertIs(rivales[0].zona, Zone.MANO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)

    def test_13_ambas_manos_no_comparten_un_elector_y_aliases_no_se_contradicen(self):
        game = nueva()
        aliados(game, 1, owner=0)
        aliados(game, 1, owner=1)
        antes = snapshot(game)
        with self.assertRaises(ErrorDeEfecto):
            poner_en_juego(game, 0, n=1, desde="mano", alcance="ambos",
                           quien_elige=1)
        self.assertEqual(snapshot(game), antes)
        with self.assertRaises(ErrorDeEfecto):
            poner_en_juego(game, 0, n=1, desde="mano_rival", alcance="propio")
        self.assertEqual(snapshot(game), antes)

    def test_14_castillo_no_admite_selector_libre_y_uids_autorizadas_no_inspeccionan(self):
        game = nueva()
        cartas = aliados(game, 3, zona=Zone.CASTILLO)
        antes = snapshot(game)
        with self.assertRaisesRegex(ErrorDeEfecto, "selector libre del Castillo"):
            poner_en_juego(game, 0, n=1, desde="castillo")
        self.assertEqual(snapshot(game), antes)
        rng = game.rng.getstate()
        resultado = poner_en_juego(
            game, 0, n=2, desde="castillo",
            seleccion=(cartas[1].uid, cartas[0].uid),
        )
        self.assertEqual(set(resultado["movidas"]),
                         {cartas[0].uid, cartas[1].uid})
        self.assertIs(cartas[2].zona, Zone.CASTILLO)
        self.assertEqual(game.rng.getstate(), rng)
        self.assertFalse(eventos(game, "mostrar_carta"))

    def test_15_seleccion_castillo_corta_no_prueba_escasez(self):
        game = nueva()
        cartas = aliados(game, 3, zona=Zone.CASTILLO)
        antes = snapshot(game)
        with self.assertRaisesRegex(ErrorDeEfecto, "no se puede inferir escasez"):
            poner_en_juego(
                game, 0, n=2, desde="castillo", seleccion=(cartas[0].uid,),
            )
        self.assertEqual(snapshot(game), antes)
        self.assertTrue(all(c.zona is Zone.CASTILLO for c in cartas))

    def test_16_rechazo_tecnico_de_referencia_duplicada_y_zona_incoherente(self):
        game = nueva()
        carta = aliados(game, 1)[0]
        referencia_falsa = CardInst(
            uid=carta.uid, def_id=carta.def_id, owner=carta.owner,
            controller=None, zona=Zone.MANO,
        )
        antes = snapshot(game)
        with self.assertRaises(ErrorDeEfecto):
            poner_en_juego(game, 0, carta=referencia_falsa, desde="mano")
        self.assertEqual(snapshot(game), antes)

        game.state.jugadores[0].cementerio.append(carta)
        antes = snapshot(game)
        with self.assertRaisesRegex(ErrorDeEfecto, "exactamente una presencia"):
            poner_en_juego(game, 0, n=1, desde="mano")
        self.assertEqual(snapshot(game), antes)

        game.state.jugadores[0].cementerio.remove(carta)
        carta.zona = Zone.CEMENTERIO
        antes = snapshot(game)
        with self.assertRaises(ErrorDeEfecto):
            poner_en_juego(game, 0, n=1, desde="mano")
        self.assertEqual(snapshot(game), antes)

    def test_17_identidad_reentrada_y_fuente_obsoleta_no_sustituye_objetivo(self):
        game = nueva()
        fuente, otra = aliados(game, 2)
        identidad = game.state.identidad_copia(fuente)
        aplicar_programa(game, [
            {"v": "poner_en_juego", "params": {"n": 1, "desde": "mano"}},
            {"v": "generar_oro", "params": {"n": 4}},
        ], 0, fuente=fuente, identidad_copia_fuente=identidad)
        game.state.mover(fuente, Zone.CEMENTERIO, razon="fixture_sale")
        game.state.mover(fuente, Zone.MANO, razon="fixture_reingresa")
        nueva_identidad = fuente.identidad_copia
        with self.assertRaisesRegex(ErrorDeEfecto, "copia.*cambió"):
            game.aplicar(Action.elegir_cartas((fuente.uid,)))
        self.assertEqual(fuente.identidad_copia, nueva_identidad)
        self.assertIs(fuente.zona, Zone.MANO)
        self.assertIs(otra.zona, Zone.MANO)
        self.assertFalse(eventos(game, "etb_dispara"))
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)

    def test_18_filtro_y_origen_se_revalidan_antes_de_mover_el_paquete(self):
        game = nueva()
        cartas = aliados(game, 3)
        for carta in cartas:
            carta.extra["seleccionable"] = True
        filtro = lambda inst: bool(inst.extra.get("seleccionable"))
        poner_en_juego(game, 0, n=2, desde="mano", filtro=filtro)
        elegidas = (cartas[0], cartas[1])
        elegidas[0].extra["seleccionable"] = False
        antes_mover = len(eventos(game, "mover"))
        with self.assertRaisesRegex(ErrorDeEfecto, "dejó de cumplir el filtro"):
            game.aplicar(Action.elegir_cartas(tuple(c.uid for c in elegidas)))
        self.assertTrue(all(c.zona is Zone.MANO for c in elegidas))
        self.assertEqual(len(eventos(game, "mover")), antes_mover)

        game = nueva()
        cartas = aliados(game, 3)
        poner_en_juego(game, 0, n=2, desde="mano")
        elegidas = (cartas[0], cartas[1])
        game.state.mover(elegidas[0], Zone.CEMENTERIO, razon="fixture_cambia_origen")
        with self.assertRaises(ErrorDeEfecto):
            game.aplicar(Action.elegir_cartas(tuple(c.uid for c in elegidas)))
        self.assertTrue(all(c.zona is not Zone.LINEA_DEFENSA for c in elegidas))
        self.assertIs(elegidas[1].zona, Zone.MANO)

    def test_19_proteccion_sobrevenida_bloquea_solo_esa_carta(self):
        game = nueva()
        cartas = aliados(game, 3)
        aplicar_programa(game, [
            {"v": "poner_en_juego", "params": {"n": 2, "desde": "mano"}},
            {"v": "generar_oro", "params": {"n": 1}},
        ], 0)
        elegidas = (cartas[0], cartas[1])
        cartas[0].jugandose = True
        game.aplicar(Action.elegir_cartas(tuple(c.uid for c in elegidas)))
        self.assertIs(cartas[0].zona, Zone.MANO)
        self.assertIs(cartas[1].zona, Zone.LINEA_DEFENSA)
        self.assertIs(cartas[2].zona, Zone.MANO)
        bloqueos = eventos(game, "poner_en_juego_bloqueado")
        self.assertEqual(len(bloqueos), 1)
        self.assertEqual(bloqueos[0].datos["carta"], cartas[0].uid)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)

        game = nueva()
        cartas = aliados(game, 3)
        cartas[0].jugandose = True
        poner_en_juego(game, 0, n=1, desde="mano")
        self.assertNotIn(cartas[0].uid, game.elecciones[0].candidatos)
        self.assertIn(cartas[1].uid, game.elecciones[0].candidatos)

    def test_20_error_tecnico_de_un_objetivo_impide_movimientos_parciales(self):
        game = nueva()
        cartas = aliados(game, 3)
        poner_en_juego(game, 0, n=2, desde="mano")
        seleccionadas = (cartas[0], cartas[1])
        game.state.mover(seleccionadas[1], Zone.CEMENTERIO,
                         razon="fixture_cambio_de_copia")
        antes = len(eventos(game, "poner_en_juego_bloqueado"))
        with self.assertRaises(ErrorDeEfecto):
            game.aplicar(Action.elegir_cartas(tuple(c.uid for c in seleccionadas)))
        self.assertIs(seleccionadas[0].zona, Zone.MANO)
        self.assertIs(seleccionadas[1].zona, Zone.CEMENTERIO)
        self.assertFalse(eventos(game, "poner_en_juego_bloqueado")[antes:])

    def test_21_continua_nueva_no_bloquea_companero_en_ningun_orden(self):
        for orden in ((0, 1), (1, 0)):
            with self.subTest(orden=orden):
                game = nueva(seed=62121 + orden[0])
                a = poner(game, definicion(CardType.ALIADO, game), 0, Zone.MANO)
                b = poner(game, definicion(CardType.TOTEM, game, sin_habilidad=True),
                          0, Zone.MANO)
                game.restricciones_declaradas[a.def_id] = [_Declaracion(
                    clave="fixture:continua_lote_pj",
                    texto="No se pueden poner cartas en juego por efectos.",
                    objetivo="poner_en_juego_por_efectos",
                    prohibe="poner_en_juego_por_efectos",
                )]
                seleccion = (a.uid, b.uid) if orden == (0, 1) else (b.uid, a.uid)
                resultado = poner_en_juego(
                    game, 0, n=2, desde="mano", seleccion=seleccion,
                )
                self.assertEqual(set(resultado["movidas"]), {a.uid, b.uid})
                self.assertEqual(a.zona, Zone.LINEA_DEFENSA)
                self.assertEqual(b.zona, Zone.LINEA_APOYO)

    def test_22_continua_del_lote_bloquea_una_entrada_posterior(self):
        game = nueva()
        a = poner(game, definicion(CardType.ALIADO, game), 0, Zone.MANO)
        b = poner(game, definicion(CardType.TOTEM, game, sin_habilidad=True),
                  0, Zone.MANO)
        c = poner(game, definicion(CardType.ALIADO, game, sin_habilidad=True),
                  0, Zone.MANO)
        agregar_etb(game, a, [{
            "v": "poner_en_juego", "params": {
                "carta": c.uid, "desde": "mano",
            },
        }])
        game.restricciones_declaradas[a.def_id] = [_Declaracion(
            clave="fixture:continua_lote_pj_posterior",
            texto="No se pueden poner cartas en juego por efectos.",
            objetivo="poner_en_juego_por_efectos",
            prohibe="poner_en_juego_por_efectos",
        )]
        poner_en_juego(
            game, 0, n=2, desde="mano", seleccion=(a.uid, b.uid),
        )
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertIs(b.zona, Zone.LINEA_APOYO)
        # La continua de A ya está activa dentro de su ETB; bloquea la tercera
        # entrada posterior, aunque A y B sí entraron en el mismo lote.
        self.assertIs(c.zona, Zone.MANO)
        self.assertTrue(eventos(game, "poner_en_juego_bloqueado"))
        resultado = poner_en_juego(game, 0, carta=c.uid, desde="mano")
        self.assertEqual(resultado["bloqueadas"], [c.uid])
        self.assertIs(c.zona, Zone.MANO)

    def test_23_entrantes_estan_presentes_antes_del_primer_etb_y_fuente_posterior_sigue(self):
        game = nueva()
        d_a = definicion(CardType.ALIADO, game)
        d_b = definicion_distinta(game, CardType.ALIADO, d_a.id)
        a = poner(game, d_a, 0, Zone.MANO)
        b = poner(game, d_b, 0, Zone.MANO)
        agregar_etb(game, a, [{
            "v": "subir", "params": {
                "n": 1, "origen": "linea_defensa", "a": "propio",
                "seleccion": [b.uid],
            },
        }])
        agregar_etb(game, b, [{"v": "generar_oro", "n": 3}])
        aplicar_programa(game, [
            {"v": "poner_en_juego", "params": {
                "n": 2, "desde": "mano", "seleccion": [a.uid, b.uid],
            }},
            {"v": "generar_oro", "params": {"n": 1}},
        ], 0)
        self.assertEqual(len(game.elecciones), 1)
        pendiente = declarar_todas_habilidades(game)
        token_a = next(token for token, text in pendiente.orden_etiquetas.items()
                       if f"UID {a.uid} " in text)
        token_b = next(token for token, text in pendiente.orden_etiquetas.items()
                       if f"UID {b.uid} " in text)
        self.assertEqual(pendiente.tipo, TipoEleccion.ORDEN)
        self.assertEqual(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(b.zona, Zone.LINEA_DEFENSA)
        game.aplicar(Action.elegir_orden(token_a))
        game.aplicar(Action.elegir_orden(token_b))
        # El primer ETB solo pudo subir B si B ya estaba presente. Su ETB
        # capturado aún se resuelve desde su controlador/copia originales.
        self.assertIs(b.zona, Zone.MANO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 4)
        self.assertEqual([e.datos["carta"] for e in eventos(game, "etb_dispara")],
                         [a.uid, b.uid])
        self.assertFalse(game.elecciones)

    def test_24_orden_etb_se_elige_y_no_sigue_el_orden_de_seleccion(self):
        game = nueva()
        d_a = definicion(CardType.ALIADO, game)
        d_b = definicion_distinta(game, CardType.ALIADO, d_a.id)
        a = poner(game, d_a, 0, Zone.MANO)
        b = poner(game, d_b, 0, Zone.MANO)
        c = aliados(game, 1)[0]
        agregar_etb(game, a, [{"v": "generar_oro", "n": 2}])
        agregar_etb(game, b, [{"v": "generar_oro", "n": 1}])
        poner_en_juego(
            game, 0, n=2, desde="mano", seleccion=(b.uid, a.uid),
        )
        self.assertEqual(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(b.zona, Zone.LINEA_DEFENSA)
        self.assertIs(c.zona, Zone.MANO)
        pendiente = declarar_todas_habilidades(game)
        self.assertEqual(pendiente.tipo, TipoEleccion.ORDEN)
        ordenar_por_carta(game, b, a)
        self.assertEqual([e.datos["carta"] for e in eventos(game, "etb_dispara")],
                         [b.uid, a.uid])
        self.assertEqual(game.state.jugadores[0].oro_virtual, 3)

    def test_25_y_26_elecciones_anidadas_suspenden_etb_restantes_y_exterior(self):
        game = nueva()
        d_a = definicion(CardType.ALIADO, game)
        d_b = definicion_distinta(game, CardType.ALIADO, d_a.id)
        a = poner(game, d_a, 0, Zone.MANO)
        b = poner(game, d_b, 0, Zone.MANO)
        descartes = [
            poner(game, definicion(CardType.ORO, game, sin_habilidad=True),
                  0, Zone.MANO)
            for _ in range(3)
        ]
        agregar_etb(game, a, [{"v": "descartar", "n": 1}])
        agregar_etb(game, b, [{"v": "descartar", "n": 1}])
        aplicar_programa(game, [
            {"v": "poner_en_juego", "params": {
                "n": 2, "desde": "mano", "seleccion": [a.uid, b.uid],
            }},
            {"v": "generar_oro", "params": {"n": 1}},
        ], 0)
        self.assertEqual(len(game.elecciones), 1)
        ordenar_por_carta(game, a, b)
        self.assertEqual([e.datos["carta"] for e in eventos(game, "etb_dispara")],
                         [a.uid])
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)  # ECL-017 Q1: el exterior corre antes que el ETB
        game.aplicar(Action.elegir_cartas((descartes[0].uid,)))
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual([e.datos["carta"] for e in eventos(game, "etb_dispara")],
                         [a.uid, b.uid])
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)  # ECL-017 Q1: el exterior corre antes que el ETB
        game.aplicar(Action.elegir_cartas((descartes[1].uid,)))
        self.assertFalse(game.elecciones)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)
        self.assertEqual(len(eventos(game, "etb_dispara")), 2)

    def test_27_errores_de_predicado_no_se_reintentan_y_no_mutan(self):
        game = nueva()
        aliados(game, 2)
        llamadas = []

        def predicado(inst):
            llamadas.append(inst.uid)
            raise TypeError("fallo interno del predicado")

        antes = snapshot(game)
        with self.assertRaisesRegex(RuntimeError, "predicado de Subir"):
            poner_en_juego(game, 0, n=1, desde="mano", filtro=predicado)
        self.assertEqual(len(llamadas), 1)
        self.assertEqual(snapshot(game), antes)

    def test_28_error_y_aborto_etb_conservan_movimientos_sin_ejecutar_exterior(self):
        game = nueva()
        d_a = definicion(CardType.ALIADO, game)
        d_b = definicion_distinta(game, CardType.ALIADO, d_a.id)
        a = poner(game, d_a, 0, Zone.MANO)
        b = poner(game, d_b, 0, Zone.MANO)
        agregar_etb(game, a, [{"v": "generar_oro", "n": -1}])
        agregar_etb(game, b, [{"v": "generar_oro", "n": 3}])
        aplicar_programa(game, [
            {"v": "poner_en_juego", "params": {
                "n": 2, "desde": "mano", "seleccion": [a.uid, b.uid],
            }},
            {"v": "generar_oro", "params": {"n": 5}},
        ], 0)
        ordenar_por_carta(game, a, b)
        self.assertEqual(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(b.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(eventos(game, "etb_efecto"))
        self.assertEqual(game.state.jugadores[0].oro_virtual, 5)  # ECL-017 Q1: el exterior corre antes que el ETB
        self.assertFalse(game.elecciones)

    def test_29_derrota_al_vaciar_castillo_corta_resto_de_movimientos_etb_y_exterior(self):
        game = nueva()
        en_castillo = aliados(game, 2, zona=Zone.CASTILLO)
        en_mano = aliados(game, 1, zona=Zone.MANO)[0]
        for carta in (*en_castillo, en_mano):
            agregar_etb(game, carta, [{"v": "generar_oro", "n": 5}])
        resultado = aplicar_programa(game, [
            {"v": "poner_en_juego", "params": {
                "n": 3, "desde": ["castillo", "mano"],
                "seleccion": [en_castillo[0].uid, en_castillo[1].uid,
                              en_mano.uid],
            }},
            {"v": "generar_oro", "params": {"n": 7}},
        ], 0)
        self.assertEqual(game.state.ganador, 1)
        self.assertTrue(all(c.zona in (Zone.LINEA_DEFENSA, Zone.LINEA_APOYO)
                            for c in en_castillo))
        self.assertIs(en_mano.zona, Zone.MANO)
        self.assertFalse(eventos(game, "etb_dispara"))
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        self.assertTrue(resultado.get("hechos"))

    def test_30_resultado_y_movimientos_no_cobran_jugada_barajado_ni_rng(self):
        game = nueva()
        cartas = [*aliados(game, 1), *totens(game, 1)]
        rng = game.rng.getstate()
        resultado = poner_en_juego(
            game, 0, n=2, desde="mano", seleccion=tuple(c.uid for c in cartas),
        )
        self.assertEqual(set(resultado["movidas"]), {c.uid for c in cartas})
        self.assertEqual(resultado["bloqueadas"], [])
        self.assertEqual(resultado["sin_resolver"], [])
        self.assertEqual(resultado["seleccionadas"], [c.uid for c in cartas])
        self.assertEqual(game.rng.getstate(), rng)
        self.assertFalse(eventos(game, "coste_pagado"))
        self.assertFalse(eventos(game, "jugar_carta"))
        self.assertFalse(eventos(game, "barajar"))
        self.assertFalse(game.state.jugadores[0].oro_puesto_este_turno)

    def test_31_cero_y_rechazos_no_inicializan_identidades_perezosas(self):
        game = nueva()
        carta = aliados(game, 1)[0]
        self.assertIsNone(carta.identidad_copia)
        contador = game.state._siguiente_identidad_copia
        resultado = poner_en_juego(game, 0, n=0, desde="mano", filtro="Aliado")
        self.assertEqual(resultado["estado"], "sin_efecto")
        self.assertIsNone(carta.identidad_copia)
        self.assertEqual(game.state._siguiente_identidad_copia, contador)

        antes = snapshot(game)
        with self.assertRaises(ErrorDeEfecto):
            poner_en_juego(
                game, 0, n=1, desde="mano", seleccion=(999999,),
            )
        self.assertEqual(snapshot(game), antes)

    def test_32_api_unitaria_y_proteccion_de_copia_por_uid_siguen_iguales(self):
        game = nueva()
        fuente = aliados(game, 1)[0]
        identidad = game.state.identidad_copia(fuente)
        game.state.mover(fuente, Zone.CEMENTERIO, razon="fixture_sale")
        game.state.mover(fuente, Zone.MANO, razon="fixture_reingresa")
        antes = snapshot(game)
        with self.assertRaisesRegex(ErrorDeEfecto, "copia nueva de la fuente"):
            poner_en_juego(
                game, 0, carta=fuente.uid, desde="mano", fuente=fuente,
                identidad_copia_fuente=identidad,
            )
        self.assertEqual(snapshot(game), antes)

    def test_33_fuente_causal_reingresada_no_cancela_objetivo_distinto_pendiente(self):
        game = nueva()
        fuente = poner(
            game, definicion(CardType.TOTEM, game, sin_habilidad=True),
            0, Zone.LINEA_APOYO,
        )
        objetivo, alternativa = aliados(game, 2)
        identidad_original = game.state.identidad_copia(fuente)
        aplicar_programa(game, [
            {"v": "poner_en_juego", "params": {
                "n": 1, "desde": "mano",
            }},
            {"v": "generar_oro", "params": {"n": 2}},
        ], 0, fuente=fuente, identidad_copia_fuente=identidad_original)
        self.assertEqual(len(game.elecciones), 1)
        game.state.mover(fuente, Zone.CEMENTERIO, razon="fixture_fuente_sale")
        game.state.mover(fuente, Zone.LINEA_APOYO,
                         razon="fixture_fuente_reingresa")
        self.assertNotEqual(fuente.identidad_copia, identidad_original)
        game.aplicar(Action.elegir_cartas((objetivo.uid,)))
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)
        self.assertIs(alternativa.zona, Zone.MANO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 2)
        self.assertFalse(game.elecciones)

    def test_34_aborto_y_derrota_durante_etb_lote_cortan_restantes_y_exterior(self):
        # Un aborto dentro del primer ETB detiene el segundo ETB y el programa
        # exterior, pero conserva todo el lote movido.
        game = nueva()
        d_a = definicion(CardType.ALIADO, game)
        d_b = definicion_distinta(game, CardType.ALIADO, d_a.id)
        a = poner(game, d_a, 0, Zone.MANO)
        b = poner(game, d_b, 0, Zone.MANO)
        clave_aborto = "_test_poner_en_juego_abortar"
        previo = EFECTOS.get(clave_aborto)
        EFECTOS[clave_aborto] = lambda _g, _j, **_p: {"abortar": True}
        try:
            agregar_etb(game, a, [{"v": clave_aborto}])
            agregar_etb(game, b, [{"v": "generar_oro", "n": 3}])
            aplicar_programa(game, [{
                "v": "poner_en_juego", "params": {
                    "n": 2, "desde": "mano", "seleccion": [a.uid, b.uid],
                },
            }, {"v": "generar_oro", "params": {"n": 5}}], 0)
            self.assertEqual(len(game.elecciones), 1)
            ordenar_por_carta(game, a, b)
            self.assertIs(a.zona, Zone.LINEA_DEFENSA)
            self.assertIs(b.zona, Zone.LINEA_DEFENSA)
            self.assertEqual(game.state.jugadores[0].oro_virtual, 5)  # ECL-017 Q1: el exterior corre antes que el ETB
            self.assertEqual(
                [e.datos["carta"] for e in eventos(game, "etb_dispara")],
                [a.uid],
            )
        finally:
            if previo is None:
                EFECTOS.pop(clave_aborto, None)
            else:
                EFECTOS[clave_aborto] = previo

        # La derrota causada por el primer ETB corta los demás disparos capturados.
        game = nueva()
        d_a = definicion(CardType.ALIADO, game)
        d_b = definicion_distinta(game, CardType.ALIADO, d_a.id)
        a = poner(game, d_a, 0, Zone.MANO)
        b = poner(game, d_b, 0, Zone.MANO)
        agregar_etb(game, a, [
            {"v": "robar", "params": {"n": 1}},
            {"v": "generar_oro", "n": 7},
        ])
        agregar_etb(game, b, [{"v": "generar_oro", "n": 3}])
        resultado = aplicar_programa(game, [{
            "v": "poner_en_juego", "params": {
                "n": 2, "desde": "mano", "seleccion": [a.uid, b.uid],
            },
        }, {"v": "generar_oro", "params": {"n": 5}}], 0)
        self.assertEqual(len(game.elecciones), 1)
        ordenar_por_carta(game, a, b)
        self.assertEqual(game.state.ganador, 1)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertIs(b.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 5)  # ECL-017 Q1: el exterior corre antes que el ETB
        self.assertEqual([e.datos["carta"] for e in eventos(game, "etb_dispara")],
                         [a.uid])

    def test_35_eleccion_parcial_de_mano_rival_solo_se_revela_al_tenedor(self):
        game = nueva()
        rivales = aliados(game, 3, owner=1)
        resultado = aplicar_programa(game, [{
            "v": "poner_en_juego", "params": {
                "n": 2, "desde": "mano_rival", "quien_elige": "tenedor",
            },
        }, {"v": "generar_oro", "params": {"n": 1}}], 0)
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(game.elecciones[0].jugador, 1)
        uid_secreta = rivales[0].uid
        self.assertNotIn(str(uid_secreta), repr(game.eventos_publicos()))
        self.assertNotIn(str(uid_secreta), repr(game.eventos_para(0)))
        game.aplicar(Action.elegir_cartas((uid_secreta,)))
        self.assertTrue(game.elecciones)
        self.assertNotIn(str(uid_secreta), repr(game.eventos_publicos()))
        self.assertNotIn(str(uid_secreta), repr(game.eventos_para(0)))
        self.assertIn(str(uid_secreta), repr(game.eventos_para(1)))
        game.aplicar(Action.elegir_cartas((uid_secreta, rivales[1].uid)))
        self.assertFalse(game.elecciones)
        self.assertEqual(sum(c.zona is Zone.LINEA_DEFENSA for c in rivales), 2)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)
        self.assertTrue(resultado["pendientes"])

    def test_36_reentrada_reconstruye_un_solo_registro_declarativo(self):
        game = nueva()
        carta = aliados(game, 1)[0]
        agregar_etb(game, carta, [{"v": "generar_oro", "n": 1}])

        primer_resultado = poner_en_juego(
            game, 0, n=1, desde="mano", seleccion=(carta.uid,),
        )
        registros = game.registro.de(carta.uid)
        self.assertEqual(primer_resultado["movidas"], [carta.uid])
        self.assertEqual(sum(d.evento == "etb" for d in registros), 1)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)
        identidad_primera = carta.identidad_copia

        game.state.mover(carta, Zone.CEMENTERIO, razon="fixture_sale")
        game.state.mover(carta, Zone.MANO, razon="fixture_reingresa")
        self.assertNotEqual(carta.identidad_copia, identidad_primera)

        segundo_resultado = poner_en_juego(
            game, 0, n=1, desde="mano", seleccion=(carta.uid,),
        )
        registros = game.registro.de(carta.uid)
        self.assertEqual(segundo_resultado["movidas"], [carta.uid])
        self.assertEqual(sum(d.evento == "etb" for d in registros), 1)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 2)
        self.assertEqual(len(eventos(game, "etb_dispara")), 2)

    def test_37_fuente_obsoleta_se_rechaza_antes_de_demostrar_escasez(self):
        for actor in (0, 1):
            with self.subTest(actor=actor):
                game = nueva(seed=62137 + actor)
                fuente = poner(
                    game, definicion(CardType.ALIADO, game, sin_habilidad=True),
                    actor, Zone.CEMENTERIO,
                )
                identidad_original = game.state.identidad_copia(fuente)
                game.state.mover(
                    fuente, Zone.MANO, razon="fixture_fuente_reingresa"
                )
                no_coincide = poner(
                    game, definicion(CardType.TOTEM, game, sin_habilidad=True),
                    actor, Zone.MANO,
                )
                antes = snapshot(game)
                with self.assertRaisesRegex(ErrorDeEfecto, "copia nueva"):
                    poner_en_juego(
                        game, actor, n=2, desde="mano", filtro="Aliado",
                        seleccion=(fuente.uid,), fuente=fuente,
                        identidad_copia_fuente=identidad_original,
                    )
                self.assertEqual(snapshot(game), antes)
                self.assertIs(fuente.zona, Zone.MANO)
                self.assertIs(no_coincide.zona, Zone.MANO)
                self.assertFalse(eventos(game, "mostrar_carta"))

    def test_38_fuente_vigente_con_escasez_real_conserva_demostracion(self):
        game = nueva()
        fuente = poner(
            game, definicion(CardType.ALIADO, game, sin_habilidad=True),
            0, Zone.CEMENTERIO,
        )
        game.state.mover(fuente, Zone.MANO, razon="fixture_fuente_actual")
        identidad_actual = fuente.identidad_copia
        no_coincide = poner(
            game, definicion(CardType.TOTEM, game, sin_habilidad=True),
            0, Zone.MANO,
        )
        resultado = poner_en_juego(
            game, 0, n=2, desde="mano", filtro="Aliado",
            seleccion=(fuente.uid,), fuente=fuente,
            identidad_copia_fuente=identidad_actual,
        )
        self.assertEqual(resultado["movidas"], [fuente.uid])
        self.assertIs(fuente.zona, Zone.LINEA_DEFENSA)
        reveladas = {e.datos.get("uid") for e in eventos(game, "mostrar_carta")}
        self.assertIn(no_coincide.uid, reveladas)

    def test_39_proteccion_sobrevenida_en_mano_rival_no_se_revela(self):
        for actor in (0, 1):
            with self.subTest(actor=actor):
                rival = 1 - actor
                game = nueva(seed=62139 + actor)
                protegida, legal, restante = aliados(game, 3, owner=rival)
                agregar_etb(game, legal, [{"v": "generar_oro", "n": 2}])
                aplicar_programa(game, [
                    {"v": "poner_en_juego", "params": {
                        "n": 2, "desde": "mano_rival", "filtro": "Aliado",
                        "quien_elige": "tenedor",
                    }},
                    {"v": "generar_oro", "params": {"n": 1}},
                ], actor)
                self.assertEqual(game.elecciones[0].jugador, rival)
                protegida.jugandose = True
                game.aplicar(Action.elegir_cartas((protegida.uid, legal.uid)))

                self.assertIs(protegida.zona, Zone.MANO)
                self.assertIs(legal.zona, Zone.LINEA_DEFENSA)
                self.assertIs(restante.zona, Zone.MANO)
                publicos = repr(game.eventos_publicos())
                actor_view = repr(game.eventos_para(actor))
                tenedor_view = repr(game.eventos_para(rival))
                self.assertNotIn(str(protegida.uid), publicos)
                self.assertNotIn(str(protegida.uid), actor_view)
                self.assertIn(str(protegida.uid), tenedor_view)
                self.assertIn(str(legal.uid), publicos)
                self.assertEqual(
                    [e.datos["carta"] for e in eventos(game, "etb_dispara")],
                    [legal.uid],
                )
                self.assertEqual(game.state.jugadores[actor].oro_virtual, 3)
                self.assertFalse(game.elecciones)

    def test_40_todos_los_seleccionados_protegidos_no_se_revelan_ni_reemplazan(self):
        game = nueva()
        protegidas = aliados(game, 2, owner=1)
        restante = aliados(game, 1, owner=1)[0]
        aplicar_programa(game, [
            {"v": "poner_en_juego", "params": {
                "n": 2, "desde": "mano_rival", "filtro": "Aliado",
                "quien_elige": "tenedor",
            }},
            {"v": "generar_oro", "params": {"n": 1}},
        ], 0)
        for carta in protegidas:
            carta.jugandose = True
        game.aplicar(Action.elegir_cartas(tuple(c.uid for c in protegidas)))

        self.assertTrue(all(c.zona is Zone.MANO for c in protegidas))
        self.assertIs(restante.zona, Zone.MANO)
        self.assertFalse(eventos(game, "mostrar_carta"))
        self.assertEqual(
            {e.datos["carta"] for e in eventos(game, "poner_en_juego_bloqueado")},
            {c.uid for c in protegidas},
        )
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)
        self.assertFalse(game.elecciones)

    def test_41_controlador_incoherente_rechazado_en_todos_los_origenes(self):
        origenes = (
            (Zone.MANO, "mano"),
            (Zone.CEMENTERIO, "cementerio"),
            (Zone.DESTIERRO, "destierro"),
            (Zone.CASTILLO, "castillo"),
        )
        for actor in (0, 1):
            for zona, desde in origenes:
                with self.subTest(actor=actor, zona=zona.value):
                    game = nueva(seed=62141 + actor * 10 + len(zona.value))
                    carta = poner(
                        game,
                        definicion(CardType.ALIADO, game, sin_habilidad=True),
                        actor, zona,
                    )
                    carta.controller = 1 - actor
                    antes = snapshot(game)
                    with self.assertRaisesRegex(
                            ErrorDeEfecto, "controlador incoherente"):
                        poner_en_juego(
                            game, actor, n=1, desde=desde,
                            seleccion=(carta.uid,),
                        )
                    self.assertEqual(snapshot(game), antes)

        # La API unitaria y el selector comparten la misma comprobación estricta.
        for actor in (0, 1):
            with self.subTest(actor=actor, modo="unitario"):
                game = nueva(seed=62149 + actor)
                carta = aliados(game, 1, owner=actor)[0]
                carta.controller = 1 - actor
                antes = snapshot(game)
                with self.assertRaisesRegex(
                        ErrorDeEfecto, "controlador incoherente"):
                    poner_en_juego(
                        game, actor, carta=carta.uid, desde="mano",
                    )
                self.assertEqual(snapshot(game), antes)

    def test_42_controlador_incoherente_durante_espera_rechaza_paquete_completo(self):
        for actor in (0, 1):
            with self.subTest(actor=actor):
                game = nueva(seed=62142 + actor)
                invalida, valida, alternativa = aliados(game, 3, owner=actor)
                poner_en_juego(
                    game, actor, n=2, desde="mano", filtro="Aliado",
                )
                invalida.controller = 1 - actor
                antes_movimientos = len(eventos(game, "mover"))
                with self.assertRaisesRegex(
                        ErrorDeEfecto, "controlador incoherente"):
                    game.aplicar(
                        Action.elegir_cartas((invalida.uid, valida.uid))
                    )
                self.assertIs(invalida.zona, Zone.MANO)
                self.assertIs(valida.zona, Zone.MANO)
                self.assertIs(alternativa.zona, Zone.MANO)
                self.assertEqual(len(eventos(game, "mover")), antes_movimientos)
                self.assertFalse(eventos(game, "mostrar_carta"))
                self.assertFalse(eventos(game, "poner_en_juego_bloqueado"))

    def test_43_cero_no_inspecciona_controladores_incoherentes(self):
        game = nueva()
        carta = aliados(game, 1)[0]
        carta.controller = 1
        antes = snapshot(game)
        resultado = poner_en_juego(
            game, 0, n=0, desde="mano", filtro="Aliado",
        )
        self.assertEqual(resultado["estado"], "sin_efecto")
        self.assertEqual(snapshot(game), antes)

    def test_44_buscar_mano_y_poner_no_duplica_el_barajado_de_buscar(self):
        game = nueva()
        objetivo = aliados(game, 1, zona=Zone.CASTILLO)[0]
        resto = totens(game, 1, zona=Zone.CASTILLO)[0]
        resultado_buscar = buscar_castillo(
            game, 0, n=1, destino="mano", seleccion=(objetivo.uid,),
        )
        self.assertEqual(resultado_buscar["movidas"], [objetivo.uid])
        self.assertIs(objetivo.zona, Zone.MANO)
        self.assertIs(resto.zona, Zone.CASTILLO)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
        rng_tras_buscar = game.rng.getstate()

        resultado_poner = poner_en_juego(
            game, 0, n=1, desde="mano", seleccion=(objetivo.uid,),
        )
        self.assertEqual(resultado_poner["movidas"], [objetivo.uid])
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)
        self.assertIs(resto.zona, Zone.CASTILLO)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
        self.assertEqual(game.rng.getstate(), rng_tras_buscar)

    def test_45_mostrar_y_mirar_autorizan_solo_su_contexto_de_castillo_a_poner(self):
        game = nueva()
        mostrado = aliados(game, 1, zona=Zone.CASTILLO)[0]
        resto_mostrar = totens(game, 1, zona=Zone.CASTILLO)[0]
        resultado_mostrar = mostrar(
            game, 0, n=1, objetivo="castillo_propio", destino="mano",
        )
        self.assertEqual(resultado_mostrar["movidas"], [mostrado.uid])
        self.assertIs(mostrado.zona, Zone.MANO)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
        rng_tras_mostrar = game.rng.getstate()
        poner_en_juego(
            game, 0, n=1, desde="mano", seleccion=(mostrado.uid,),
        )
        self.assertIs(mostrado.zona, Zone.LINEA_DEFENSA)
        self.assertIs(resto_mostrar.zona, Zone.CASTILLO)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
        self.assertEqual(game.rng.getstate(), rng_tras_mostrar)

        game = nueva()
        mirado = aliados(game, 1, zona=Zone.CASTILLO)[0]
        resto_mirar = totens(game, 1, zona=Zone.CASTILLO)[0]
        resultado_mirar = mirar(game, 0, n=1, de="propio")
        self.assertEqual(resultado_mirar["cantidad"], 1)
        resuelto = [e for e in game.eventos_para(0)
                    if e["tipo"] == "mirar_resuelto"]
        self.assertEqual(resuelto[-1]["uids"], [mirado.uid])
        self.assertFalse(any(e["tipo"] == "mirar_resuelto"
                             for e in game.eventos_publicos()))
        rng_tras_mirar = game.rng.getstate()
        resultado_poner = poner_en_juego(
            game, 0, n=1, desde="castillo_propio",
            seleccion=(mirado.uid,),
        )
        self.assertEqual(resultado_poner["movidas"], [mirado.uid])
        self.assertIs(mirado.zona, Zone.LINEA_DEFENSA)
        self.assertIs(resto_mirar.zona, Zone.CASTILLO)
        self.assertEqual(game.rng.getstate(), rng_tras_mirar)
        self.assertFalse(eventos(game, "barajar_castillo"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
