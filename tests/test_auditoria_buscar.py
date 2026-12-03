"""Regresiones del contrato generico de Buscar (sin ampliar el catalogo)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, CardDb, CardType, Game, Zone  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402
from myl.engine.continuas import _Declaracion  # noqa: E402
from myl.engine.efectos import (  # noqa: E402
    ErrorDeEfecto, aplicar_programa, buscar_castillo,
)
from myl.engine.game import GameError  # noqa: E402
from myl.engine import filtros as F  # noqa: E402


DB = CardDb.load()


def nueva(seed: int = 20601) -> Game:
    game = Game(
        [construir_mazo(DB, seed=seed, nombre="A"),
         construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 19, nombres=("A", "B"),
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


def poner_copia(game: Game, definicion, jugador: int, zona: Zone) -> CardInst:
    inst = CardInst(
        uid=game.state.nuevo_uid(), def_id=definicion.id, owner=jugador,
        controller=jugador if zona.en_juego else None, zona=zona,
        texto_flags=definicion.texto_flags,
    )
    game.state.jugadores[jugador].zona(zona).append(inst)
    return inst


def snapshot(game: Game) -> tuple:
    zonas = tuple(
        tuple(c.uid for c in player.zona(zone))
        for player in game.state.jugadores for zone in Zone
    )
    return (
        zonas, len(game.state.log), hash(repr(game.rng.getstate())),
        hash(repr(game.state.rng.getstate())), len(game.elecciones),
    )


class AuditoriaBuscar(unittest.TestCase):
    def test_cantidad_negativa_se_rechaza_sin_intervenir(self):
        game = nueva()
        castillo = [poner(game, "53", 0, Zone.CASTILLO) for _ in range(8)]
        antes = snapshot(game)

        with self.assertRaises(ErrorDeEfecto):
            buscar_castillo(game, 0, -1)

        self.assertEqual(snapshot(game), antes)
        self.assertEqual(len(game.state.jugadores[0].castillo), len(castillo))

    def test_cero_no_inicia_busqueda_ni_baraja(self):
        game = nueva()
        poner(game, "53", 0, Zone.CASTILLO)
        antes = snapshot(game)

        resultado = buscar_castillo(game, 0, 0)

        self.assertEqual(resultado["movidas"], [])
        self.assertEqual(resultado["pendientes"], [])
        self.assertEqual(snapshot(game), antes)
        self.assertEqual(game.state.log.of_type("barajar_castillo"), [])

    def test_fallo_voluntario_privado_con_una_candidata(self):
        game = nueva()
        candidata = poner(game, "53", 0, Zone.CASTILLO)

        resultado = buscar_castillo(game, 0, 1)

        self.assertEqual(resultado["movidas"], [])
        self.assertEqual(len(resultado["pendientes"]), 1)
        self.assertIs(candidata.zona, Zone.CASTILLO)
        self.assertEqual(game.state.log.of_type("barajar_castillo"), [])

        game.aplicar(Action.elegir_cartas(()))

        self.assertIs(candidata.zona, Zone.CASTILLO)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)

    def test_cero_uids_expresa_fallo_y_no_se_confunde_con_sin_decision(self):
        game = nueva()
        candidata = poner(game, "53", 0, Zone.CASTILLO)
        antes = [c.uid for c in game.state.jugadores[0].castillo]

        resultado = buscar_castillo(game, 0, 1, seleccion=())

        self.assertEqual(resultado["movidas"], [])
        self.assertEqual([c.uid for c in game.state.jugadores[0].castillo], antes)
        self.assertIs(candidata.zona, Zone.CASTILLO)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)

    def test_fallo_voluntario_con_varias_candidatas_no_revela_ni_mueve(self):
        game = nueva()
        cartas = [poner(game, numero, 0, Zone.CASTILLO)
                  for numero in ("53", "56", "57", "58")]
        resultado = buscar_castillo(game, 0, 3)

        self.assertEqual(resultado["movidas"], [])
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 0)
        self.assertEqual(game.state.log.of_type("mostrar_carta"), [])
        game.aplicar(Action.elegir_cartas(()))

        self.assertEqual([c.zona for c in cartas], [Zone.CASTILLO] * 4)
        self.assertEqual(len(game.state.log.of_type("mostrar_carta")), 0)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)

    def test_busqueda_sin_candidatas_cierra_sin_mostrar_y_baraja_castillo(self):
        game = nueva()
        cartas = [poner(game, numero, 0, Zone.CASTILLO)
                  for numero in ("53", "56")]

        resultado = buscar_castillo(
            game, 0, 1, filtro=F.coste_exacto(999),
        )

        self.assertEqual(resultado["movidas"], [])
        self.assertEqual(resultado["pendientes"], [])
        self.assertTrue(all(c.zona is Zone.CASTILLO for c in cartas))
        self.assertEqual(game.state.log.of_type("mostrar_carta"), [])
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)

    def test_eleccion_privada_parcial_espera_confirmacion_y_baraja_una_vez(self):
        game = nueva()
        cartas = [poner(game, numero, 0, Zone.CASTILLO)
                  for numero in ("53", "56", "57")]
        buscar_castillo(game, 0, 2, destino="cementerio")
        uid = cartas[1].uid

        game.aplicar(Action.elegir_cartas((uid,)))

        self.assertEqual(len(game.elecciones), 1)
        self.assertIs(cartas[1].zona, Zone.CASTILLO)
        self.assertEqual(game.state.log.of_type("barajar_castillo"), [])

        game.aplicar(Action.elegir_cartas((uid,)))

        self.assertFalse(game.elecciones)
        self.assertIs(cartas[1].zona, Zone.CEMENTERIO)
        self.assertEqual(len(game.state.log.of_type("buscar_resuelto")), 1)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)

    def test_busqueda_filtrada_sin_hallazgo_baraja_sin_demostrar_escasez(self):
        game = nueva()
        cartas = [poner(game, numero, 0, Zone.CASTILLO)
                  for numero in ("53", "56", "57")]
        resultado = buscar_castillo(
            game, 0, 2, filtro=F.coste_exacto(999),
        )

        self.assertEqual(resultado["movidas"], [])
        self.assertEqual(resultado["pendientes"], [])
        self.assertEqual(game.state.log.of_type("mostrar_carta"), [])
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)
        self.assertTrue(all(c.zona is Zone.CASTILLO for c in cartas))

    def test_seleccion_parcial_explicita_mueve_solo_lo_elegido_y_baraja(self):
        game = nueva()
        cartas = [poner(game, numero, 0, Zone.CASTILLO)
                  for numero in ("53", "56", "57")]

        resultado = buscar_castillo(
            game, 0, 2, destino="cementerio", seleccion=(cartas[1].uid,),
        )

        self.assertEqual(resultado["movidas"], [cartas[1].uid])
        self.assertIs(cartas[1].zona, Zone.CEMENTERIO)
        self.assertIs(cartas[0].zona, Zone.CASTILLO)
        self.assertIs(cartas[2].zona, Zone.CASTILLO)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)

    def test_exceso_y_uids_duplicadas_se_validan_antes_de_mover(self):
        for seleccion, cantidad in (((1, 2, 3), 1), ((1, 1), 2)):
            with self.subTest(seleccion=seleccion):
                game = nueva()
                cartas = [poner(game, "53", 0, Zone.CASTILLO)
                          for _ in range(3)]
                uids = tuple(cartas[uid - 1].uid for uid in seleccion)
                antes = snapshot(game)

                with self.assertRaises(ErrorDeEfecto):
                    buscar_castillo(game, 0, cantidad, seleccion=uids)

                self.assertEqual(snapshot(game), antes)
                self.assertTrue(all(c.zona is Zone.CASTILLO for c in cartas))

    def test_cantidades_uid_booleanos_decimales_y_uid_ausentes_son_invalidos(self):
        for cantidad in (-1, True, False, 1.0, 0.5):
            with self.subTest(cantidad=cantidad):
                game = nueva()
                carta = poner(game, "53", 0, Zone.CASTILLO)
                antes = snapshot(game)
                with self.assertRaises(ErrorDeEfecto):
                    buscar_castillo(game, 0, cantidad)
                self.assertEqual(snapshot(game), antes)
                self.assertIs(carta.zona, Zone.CASTILLO)

        game = nueva()
        carta = poner(game, "53", 0, Zone.CASTILLO)
        antes = snapshot(game)
        for seleccion in ((999999,), (True,), (1.5,)):
            with self.subTest(seleccion=seleccion):
                with self.assertRaises(ErrorDeEfecto):
                    buscar_castillo(game, 0, 1, seleccion=seleccion)
                self.assertEqual(snapshot(game), antes)
                self.assertIs(carta.zona, Zone.CASTILLO)

    def test_relacion_distinto_nombre_se_valida_en_el_conjunto_explicito(self):
        game = nueva()
        definicion = next(d for d in DB.all() if d.nombre == "Azazel")
        copias = [poner_copia(game, definicion, 0, Zone.CASTILLO)
                  for _ in range(2)]
        antes = snapshot(game)

        with self.assertRaises(ErrorDeEfecto):
            buscar_castillo(
                game, 0, 2, filtro=F.distinto_de_las_elegidas(),
                seleccion=tuple(c.uid for c in copias),
            )

        self.assertEqual(snapshot(game), antes)
        self.assertTrue(all(c.zona is Zone.CASTILLO for c in copias))

    def test_relaciones_mismo_nombre_mismo_tipo_y_distinto_tipo(self):
        mismo_nombre = next(d for d in DB.all() if d.nombre == "Azazel")
        aliado = next(d for d in DB.all() if d.tipo is CardType.ALIADO)
        oro = next(d for d in DB.all() if d.tipo is CardType.ORO)
        casos = (
            (F.mismo_nombre_entre_ellas(), (mismo_nombre, mismo_nombre), True),
            (F.mismo_tipo_entre_ellas(), (aliado, aliado), True),
            (F.distinto_tipo_de_las_elegidas(), (aliado, oro), True),
            (F.mismo_nombre_entre_ellas(), (aliado, oro), False),
            (F.mismo_tipo_entre_ellas(), (aliado, oro), False),
            (F.distinto_tipo_de_las_elegidas(), (aliado, aliado), False),
        )
        for indice, (filtro, definiciones, legal) in enumerate(casos):
            with self.subTest(indice=indice, legal=legal):
                game = nueva(20700 + indice)
                cartas = [poner_copia(game, d, 0, Zone.CASTILLO)
                          for d in definiciones]
                antes = snapshot(game)
                if legal:
                    resultado = buscar_castillo(
                        game, 0, 2, filtro=filtro,
                        seleccion=tuple(c.uid for c in cartas),
                    )
                    self.assertEqual(len(resultado["movidas"]), 2)
                    self.assertTrue(all(c.zona is Zone.MANO for c in cartas))
                else:
                    with self.assertRaises(ErrorDeEfecto):
                        buscar_castillo(
                            game, 0, 2, filtro=filtro,
                            seleccion=tuple(c.uid for c in cartas),
                        )
                    self.assertEqual(snapshot(game), antes)
                    self.assertTrue(all(c.zona is Zone.CASTILLO for c in cartas))

    def test_relacion_distinto_nombre_se_valida_al_elegir_interactivamente(self):
        game = nueva()
        definicion = next(d for d in DB.all() if d.nombre == "Azazel")
        otro_nombre = next(d for d in DB.all()
                           if d.nombre != definicion.nombre)
        copias = [poner_copia(game, d, 0, Zone.CASTILLO)
                  for d in (definicion, definicion, otro_nombre)]
        buscar_castillo(game, 0, 2, filtro=F.distinto_de_las_elegidas())
        game.aplicar(Action.elegir_cartas((copias[0].uid,)))
        antes = snapshot(game)

        with self.assertRaises(GameError):
            game.aplicar(Action.elegir_cartas(
                (copias[0].uid, copias[1].uid)
            ))

        self.assertEqual(snapshot(game), antes)
        self.assertNotIn(
            Action.elegir_cartas((copias[0].uid, copias[1].uid)),
            game.acciones_legales(),
        )

    def test_configuracion_de_destino_invalida_no_abre_eleccion_ni_baraja(self):
        game = nueva()
        cartas = [poner(game, numero, 0, Zone.CASTILLO)
                  for numero in ("53", "56", "57")]
        antes = snapshot(game)

        with self.assertRaises(ErrorDeEfecto):
            buscar_castillo(game, 0, 1, destino="inventado")

        self.assertEqual(snapshot(game), antes)
        self.assertTrue(all(c.zona is Zone.CASTILLO for c in cartas))

    def test_busqueda_privada_no_filtra_uids_en_vistas_publicas(self):
        game = nueva()
        cartas = [poner(game, numero, 0, Zone.CASTILLO)
                  for numero in ("53", "56", "57")]
        buscar_castillo(game, 0, 2)
        game.aplicar(Action.elegir_cartas((cartas[0].uid,)))

        publico = game.eventos_publicos()
        rival = game.eventos_para(1)
        propios = game.eventos_para(0)
        eventos_privados = {"accion", "eleccion_parcial", "eleccion_resuelta",
                            "busqueda_eleccion_jugador"}
        for vista in (publico, rival):
            for evento in vista:
                if evento["tipo"] in eventos_privados:
                    self.assertNotIn(str(cartas[0].uid), repr(evento))
                    self.assertNotIn(str(cartas[1].uid), repr(evento))
        self.assertTrue(any(
            e["tipo"] == "eleccion_parcial" and str(cartas[0].uid) in repr(e)
            for e in propios
        ))
        game.aplicar(Action.elegir_cartas((cartas[0].uid, cartas[1].uid)))
        publico = game.eventos_publicos()
        rival = game.eventos_para(1)
        propios = game.eventos_para(0)
        for vista in (publico, rival):
            for evento in vista:
                if evento["tipo"] in eventos_privados:
                    self.assertNotIn(str(cartas[0].uid), repr(evento))
                    self.assertNotIn(str(cartas[1].uid), repr(evento))
        self.assertTrue(any(
            e["tipo"] == "eleccion_resuelta"
            and str(cartas[0].uid) in repr(e)
            and str(cartas[1].uid) in repr(e)
            for e in propios
        ))

    def test_eleccion_de_origen_alternativo_no_combina_ni_toca_castillo(self):
        game = nueva()
        en_castillo = poner(game, "53", 0, Zone.CASTILLO)
        en_cementerio = poner(game, "56", 0, Zone.CEMENTERIO)
        resultado = buscar_castillo(
            game, 0, 1, destino="mano",
            origenes=("castillo_propio", "cementerio_propio"),
        )
        self.assertEqual(len(resultado["pendientes"]), 1)
        self.assertEqual(resultado["pendientes"][0].tipo.value, "opcion")
        game.aplicar(Action.elegir_opcion("cementerio_propio"))

        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(game.elecciones[0].candidatos, (en_cementerio.uid,))
        self.assertIs(en_castillo.zona, Zone.CASTILLO)
        self.assertIs(en_cementerio.zona, Zone.CEMENTERIO)
        self.assertEqual(game.state.log.of_type("barajar_castillo"), [])
        self.assertEqual(game.elecciones[0].jugador, 0)

        game.aplicar(Action.elegir_cartas((en_cementerio.uid,)))
        self.assertIs(en_cementerio.zona, Zone.MANO)
        self.assertIs(en_castillo.zona, Zone.CASTILLO)
        self.assertEqual(game.state.log.of_type("barajar_castillo"), [])

    def test_zonas_extra_legado_es_alternativa_y_no_pool(self):
        game = nueva()
        castillo = poner(game, "53", 0, Zone.CASTILLO)
        cementerio = poner(game, "56", 0, Zone.CEMENTERIO)

        buscar_castillo(
            game, 0, 1, destino="destierro", zonas_extra=(Zone.CEMENTERIO,),
        )
        self.assertEqual(game.elecciones[0].opciones,
                         ("castillo_propio", "cementerio_propio"))
        game.aplicar(Action.elegir_opcion("cementerio_propio"))
        self.assertEqual(game.elecciones[0].candidatos, (cementerio.uid,))
        self.assertIs(castillo.zona, Zone.CASTILLO)
        game.aplicar(Action.elegir_cartas((cementerio.uid,)))

        self.assertIs(cementerio.zona, Zone.DESTIERRO)
        self.assertIs(castillo.zona, Zone.CASTILLO)
        self.assertEqual(game.state.log.of_type("barajar_castillo"), [])

    def test_cementerio_publico_exige_objetivo_y_revela_al_mover(self):
        game = nueva()
        definicion = next(d for d in DB.all() if d.tipo is CardType.ALIADO)
        candidata = poner_copia(game, definicion, 0, Zone.CEMENTERIO)
        resultado = buscar_castillo(
            game, 0, 1, origen="cementerio_propio", destino="destierro",
            filtro="aliado",
        )
        self.assertEqual(len(resultado["pendientes"]), 1)
        pendiente = resultado["pendientes"][0]
        self.assertFalse(pendiente.privada)
        antes = snapshot(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.elegir_cartas(()))
        self.assertEqual(snapshot(game), antes)
        self.assertIn(Action.elegir_cartas((candidata.uid,)), game.acciones_legales())

        game.aplicar(Action.elegir_cartas((candidata.uid,)))
        self.assertIs(candidata.zona, Zone.DESTIERRO)
        reveals = game.state.log.of_type("mostrar_carta")
        self.assertEqual([e.datos["uid"] for e in reveals], [candidata.uid])
        self.assertIn(str(candidata.uid), repr(game.eventos_publicos()))
        self.assertEqual(game.state.log.of_type("barajar_castillo"), [])

    def test_filtro_en_castillo_revela_solo_la_carta_elegida(self):
        game = nueva()
        definicion_aliado = next(
            d for d in DB.all() if d.tipo is CardType.ALIADO
        )
        definicion_oro = next(d for d in DB.all() if d.tipo is CardType.ORO)
        aliada = poner_copia(game, definicion_aliado, 0, Zone.CASTILLO)
        oro = poner_copia(game, definicion_oro, 0, Zone.CASTILLO)

        buscar_castillo(game, 0, 1, destino="cementerio", filtro="aliado")
        game.aplicar(Action.elegir_cartas((aliada.uid,)))

        reveladas = game.state.log.of_type("mostrar_carta")
        self.assertEqual([evento.datos["uid"] for evento in reveladas],
                         [aliada.uid])
        self.assertIs(aliada.zona, Zone.CEMENTERIO)
        self.assertIs(oro.zona, Zone.CASTILLO)
        self.assertIn(str(aliada.uid), repr(game.eventos_publicos()))
        self.assertNotIn(oro.uid, [evento.datos["uid"] for evento in reveladas])

    def test_controlador_elige_castillo_rival_y_destino_sigue_dueno(self):
        game = nueva()
        elegible = poner(game, "227", 1, Zone.CASTILLO)
        cola = poner(game, "53", 1, Zone.CASTILLO)
        resultado = buscar_castillo(
            game, 0, 1, destino="cementerio", castillo="rival",
        )
        self.assertEqual(len(resultado["pendientes"]), 1)
        self.assertEqual(game.elecciones[0].jugador, 0)
        game.aplicar(Action.elegir_cartas((elegible.uid,)))
        self.assertIs(elegible.zona, Zone.CEMENTERIO)
        self.assertIs(elegible, game.state.jugadores[1].cementerio[0])
        self.assertIs(cola.zona, Zone.CASTILLO)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)
        self.assertEqual(game.state.log.of_type("barajar_castillo")[0].jugador, 1)

    def test_bloqueo_de_poner_en_mano_detiene_la_busqueda(self):
        game = nueva()
        fuente = poner(game, "266", 0, Zone.RESERVA_ORO)
        restriccion = _Declaracion(
            clave="restr:test_bloquea_mano", texto="no puede poner en mano",
            objetivo="oponente", prohibe="poner_en_mano",
        )
        restriccion.alcance = "oponente"
        game.restricciones_declaradas.setdefault(fuente.def_id, []).append(
            restriccion
        )
        candidata = poner(game, "53", 1, Zone.CASTILLO)
        mano_antes = list(game.state.jugadores[1].mano)

        resultado = buscar_castillo(
            game, 1, 1, destino="mano", seleccion=(candidata.uid,),
        )

        self.assertEqual(resultado["movidas"], [])
        self.assertIs(candidata.zona, Zone.CASTILLO)
        self.assertEqual(game.state.jugadores[1].mano, mano_antes)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)

    def test_bloqueo_de_poner_en_mano_tambien_se_aplica_al_reanudar(self):
        game = nueva()
        fuente = poner(game, "266", 0, Zone.RESERVA_ORO)
        restriccion = _Declaracion(
            clave="restr:test_bloquea_mano_pendiente",
            texto="no puede poner en mano", objetivo="oponente",
            prohibe="poner_en_mano",
        )
        restriccion.alcance = "oponente"
        game.restricciones_declaradas.setdefault(fuente.def_id, []).append(
            restriccion
        )
        candidata = poner(game, "53", 1, Zone.CASTILLO)
        cola = poner(game, "56", 1, Zone.CASTILLO)
        buscar_castillo(game, 1, 1, destino="mano")
        self.assertEqual(len(game.elecciones), 1)

        game.aplicar(Action.elegir_cartas((candidata.uid,)))

        self.assertIs(candidata.zona, Zone.CASTILLO)
        self.assertIs(cola.zona, Zone.CASTILLO)
        self.assertEqual(len(game.state.jugadores[1].mano), 0)
        self.assertEqual(len(game.state.log.of_type("busqueda_bloqueada")), 1)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)

    def test_origenes_alternativos_se_eligen_sin_combinar_las_zonas(self):
        game = nueva()
        en_castillo = poner(game, "53", 0, Zone.CASTILLO)
        en_cementerio = poner(game, "56", 0, Zone.CEMENTERIO)

        resultado = buscar_castillo(
            game, 0, 1, origenes=("castillo_propio", "cementerio_propio"),
        )

        self.assertEqual(resultado["movidas"], [])
        self.assertEqual(len(resultado["pendientes"]), 1)
        self.assertEqual(resultado["pendientes"][0].opciones,
                         ("castillo_propio", "cementerio_propio"))
        self.assertIs(en_castillo.zona, Zone.CASTILLO)
        self.assertIs(en_cementerio.zona, Zone.CEMENTERIO)

    def test_publica_exige_seleccion_objetivo_y_no_admite_fallo(self):
        game = nueva()
        publica = poner(game, "53", 0, Zone.CEMENTERIO)
        resultado = buscar_castillo(
            game, 0, 1, origen="cementerio_propio", destino="destierro",
        )
        self.assertEqual(len(resultado["pendientes"]), 1)
        pendiente = resultado["pendientes"][0]
        self.assertFalse(pendiente.privada)
        self.assertGreaterEqual(pendiente.minimo, 1)
        self.assertNotIn(Action.elegir_cartas(()), game.acciones_legales())
        self.assertIs(publica.zona, Zone.CEMENTERIO)

    def test_objetivo_publico_se_revalida_antes_de_aceptar_eleccion(self):
        game = nueva()
        candidata = poner(game, "53", 0, Zone.CEMENTERIO)
        buscar_castillo(game, 0, 1, origen="cementerio_propio")
        self.assertIn(Action.elegir_cartas((candidata.uid,)),
                      game.acciones_legales())

        # Simula un objetivo que dejó de ser legal entre la lista inicial y
        # la acción de elección; no se registra ni resuelve una elección obsoleta.
        game.state.mover(candidata, Zone.MANO, razon="objetivo_cambio_zona")
        antes = snapshot(game)
        accion = Action.elegir_cartas((candidata.uid,))
        self.assertNotIn(accion, game.acciones_legales())
        with self.assertRaises(GameError):
            game.aplicar(accion)

        self.assertEqual(snapshot(game), antes)
        self.assertEqual(len(game.elecciones), 1)
        self.assertIs(candidata.zona, Zone.MANO)

    def test_derrota_al_retirar_ultima_carta_detiene_busqueda_y_barajado(self):
        game = nueva()
        ultima = poner(game, "53", 0, Zone.CASTILLO)
        segunda_zona = poner(game, "56", 0, Zone.CEMENTERIO)
        from myl.engine.efectos import aplicar_programa

        aplicar_programa(game, [
            {"v": "buscar", "params": {"n": 1, "destino": "mano"}},
            {"v": "buscar", "params": {
                "n": 1, "destino": "destierro",
                "origen": "cementerio_propio",
                "seleccion": (segunda_zona.uid,),
            }},
        ], 0)
        self.assertTrue(game.elecciones)
        game.aplicar(Action.elegir_cartas((ultima.uid,)))

        self.assertEqual(game.state.ganador, 1)
        self.assertIs(ultima.zona, Zone.MANO)
        self.assertIs(segunda_zona.zona, Zone.CEMENTERIO)
        self.assertEqual(game.state.log.of_type("barajar_castillo"), [])

    def test_continuacion_exterior_espera_el_cierre_y_se_ejecuta_una_vez(self):
        game = nueva()
        objetivo = poner(game, "227", 0, Zone.CASTILLO)
        resto = [poner(game, n, 0, Zone.CASTILLO) for n in ("53", "56", "57")]
        from myl.engine.efectos import aplicar_programa

        aplicar_programa(game, [
            {"v": "buscar", "params": {"n": 1, "destino": "mano",
                                             "filtro": "oro"}},
            {"v": "robar", "params": {"n": 1}},
        ], 0)
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(game.state.log.of_type("robar"), [])
        game.aplicar(Action.elegir_cartas((objetivo.uid,)))

        self.assertFalse(game.elecciones)
        self.assertEqual(len(game.state.log.of_type("mostrar_carta")), 1)
        self.assertEqual(len(game.state.log.of_type("buscar_resuelto")), 1)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)
        self.assertEqual(len(game.state.log.of_type("robar")), 1)
        self.assertIs(objetivo.zona, Zone.MANO)
        self.assertEqual(len(game.state.jugadores[0].mano), 2)
        self.assertEqual(len(game.state.jugadores[0].castillo), len(resto) - 1)

    def test_continuacion_espera_eleccion_de_origen_y_objetivo(self):
        game = nueva()
        candidata_publica = poner(game, "56", 0, Zone.CEMENTERIO)
        castillo = [poner(game, numero, 0, Zone.CASTILLO)
                    for numero in ("53", "57")]
        from myl.engine.efectos import aplicar_programa

        aplicar_programa(game, [
            {"v": "buscar", "params": {
                "n": 1, "destino": "destierro",
                "origenes": ("castillo_propio", "cementerio_propio"),
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(game.state.log.of_type("robar"), [])

        game.aplicar(Action.elegir_opcion("cementerio_propio"))
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(game.elecciones[0].candidatos,
                         (candidata_publica.uid,))
        self.assertEqual(game.state.log.of_type("robar"), [])
        self.assertTrue(all(c.zona is Zone.CASTILLO for c in castillo))

        game.aplicar(Action.elegir_cartas((candidata_publica.uid,)))

        self.assertFalse(game.elecciones)
        self.assertIs(candidata_publica.zona, Zone.DESTIERRO)
        self.assertEqual(len(game.state.log.of_type("buscar_resuelto")), 1)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 0)
        self.assertEqual(len(game.state.log.of_type("robar")), 1)
        self.assertIs(castillo[0].zona, Zone.MANO)
        self.assertIs(castillo[1].zona, Zone.CASTILLO)

    def test_zona_o_destino_no_soportados_se_rechazan_sin_mutar(self):
        for kwargs in (
            {"origen": "mazo_soporte"},
            {"origen": {}},
            {"origenes": ("castillo_propio", {})},
            {"origenes": ("castillo_propio", "castillo_propio")},
            {"destino": "destino_invalido"},
            {"destino": "jugar"},
            {"permitir_mano_ajena": 1},
            {"destino": "cementerio", "permitir_mano_ajena": True},
        ):
            with self.subTest(kwargs=kwargs):
                game = nueva()
                poner(game, "53", 0, Zone.CASTILLO)
                antes = snapshot(game)
                with self.assertRaises(ErrorDeEfecto):
                    buscar_castillo(game, 0, 1, **kwargs)
                self.assertEqual(snapshot(game), antes)

    def test_mano_desde_origen_ajeno_sin_autorizacion_se_omite_sin_abortar(self):
        game = nueva()
        candidata = poner(game, "53", 1, Zone.CASTILLO)
        poner(game, "56", 1, Zone.CASTILLO)

        resultado = buscar_castillo(
            game, 0, 1, castillo="rival", seleccion=(candidata.uid,),
        )

        self.assertIs(candidata.zona, Zone.CASTILLO)
        self.assertEqual(resultado["movidas"], [])
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)

    def test_busqueda_publica_obligatoria_exige_dos_aunque_haya_tres(self):
        game = nueva()
        cartas = [poner(game, numero, 0, Zone.CEMENTERIO)
                  for numero in ("53", "56", "57")]
        antes = snapshot(game)

        with self.assertRaises(ErrorDeEfecto):
            buscar_castillo(
                game, 0, 2, origen="cementerio", destino="destierro",
                seleccion=(cartas[0].uid,),
            )

        self.assertEqual(snapshot(game), antes)
        self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in cartas))
        self.assertEqual(game.state.log.of_type("mostrar_carta"), [])

    def test_eleccion_publica_obligatoria_no_confirma_cantidad_corta(self):
        game = nueva()
        cartas = [poner(game, numero, 0, Zone.CEMENTERIO)
                  for numero in ("53", "56", "57")]
        buscar_castillo(
            game, 0, 2, origen="cementerio", destino="destierro",
        )
        self.assertEqual(game.elecciones[0].minimo, 2)
        primero = (cartas[0].uid,)
        game.aplicar(Action.elegir_cartas(primero))
        self.assertTrue(game.elecciones)
        self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in cartas))
        antes_confirmacion = snapshot(game)

        with self.assertRaises(GameError):
            game.aplicar(Action.elegir_cartas(primero))

        self.assertEqual(snapshot(game), antes_confirmacion)
        game.aplicar(Action.elegir_cartas((cartas[0].uid, cartas[1].uid)))
        self.assertFalse(game.elecciones)
        self.assertIs(cartas[0].zona, Zone.DESTIERRO)
        self.assertIs(cartas[1].zona, Zone.DESTIERRO)
        self.assertIs(cartas[2].zona, Zone.CEMENTERIO)

    def test_busqueda_publica_obligatoria_usa_cantidad_insuficiente_real(self):
        game = nueva()
        unica = poner(game, "53", 0, Zone.CEMENTERIO)
        resultado = buscar_castillo(
            game, 0, 2, origen="cementerio", destino="destierro",
            seleccion=(unica.uid,),
        )
        self.assertEqual(resultado["movidas"], [unica.uid])
        self.assertIs(unica.zona, Zone.DESTIERRO)

    def test_maximo_legal_distinto_nombre_obliga_a_completar_el_conjunto(self):
        azazel = next(d for d in DB.all() if d.nombre == "Azazel")
        otro = next(d for d in DB.all()
                    if d.nombre not in ("Azazel",) and d.tipo is azazel.tipo)

        # Dos copias iguales y otra carta: hay dos nombres posibles y el máximo
        # legal de dos cartas es dos, no una elegida voluntariamente.
        game = nueva()
        cartas = [poner_copia(game, d, 0, Zone.CEMENTERIO)
                  for d in (azazel, azazel, otro)]
        antes = snapshot(game)
        with self.assertRaises(ErrorDeEfecto):
            buscar_castillo(
                game, 0, 2, origen="cementerio", destino="destierro",
                filtro=F.distinto_de_las_elegidas(),
                seleccion=(cartas[0].uid,),
            )
        self.assertEqual(snapshot(game), antes)

        resultado = buscar_castillo(
            game, 0, 2, origen="cementerio", destino="destierro",
            filtro=F.distinto_de_las_elegidas(),
            seleccion=(cartas[0].uid, cartas[2].uid),
        )
        self.assertEqual(len(resultado["movidas"]), 2)

    def test_maximo_legal_distinto_nombre_unico_puede_ser_una_carta(self):
        azazel = next(d for d in DB.all() if d.nombre == "Azazel")
        game = nueva()
        cartas = [poner_copia(game, azazel, 0, Zone.CEMENTERIO)
                  for _ in range(2)]

        resultado = buscar_castillo(
            game, 0, 2, origen="cementerio", destino="destierro",
            filtro=F.distinto_de_las_elegidas(),
            seleccion=(cartas[0].uid,),
        )

        self.assertEqual(resultado["movidas"], [cartas[0].uid])
        self.assertIs(cartas[0].zona, Zone.DESTIERRO)
        self.assertIs(cartas[1].zona, Zone.CEMENTERIO)

    def test_maximo_legal_distinto_tipo_limita_un_conjunto_de_un_solo_tipo(self):
        aliados = [d for d in DB.all() if d.tipo is CardType.ALIADO]
        game = nueva()
        cartas = [poner_copia(game, d, 0, Zone.CEMENTERIO)
                  for d in aliados[:2]]

        resultado = buscar_castillo(
            game, 0, 2, origen="cementerio", destino="destierro",
            filtro=F.distinto_tipo_de_las_elegidas(),
            seleccion=(cartas[0].uid,),
        )

        self.assertEqual(resultado["movidas"], [cartas[0].uid])
        self.assertIs(cartas[0].zona, Zone.DESTIERRO)
        self.assertIs(cartas[1].zona, Zone.CEMENTERIO)

    def test_maximo_legal_distinto_tipo_con_opcion_compatible_exige_dos(self):
        aliado_a = next(d for d in DB.all() if d.tipo is CardType.ALIADO)
        aliado_b = next(d for d in DB.all()
                        if d.tipo is CardType.ALIADO
                        and d.nombre != aliado_a.nombre)
        oro = next(d for d in DB.all() if d.tipo is CardType.ORO)
        game = nueva()
        cartas = [poner_copia(game, d, 0, Zone.CEMENTERIO)
                  for d in (aliado_a, aliado_b, oro)]
        antes = snapshot(game)

        with self.assertRaises(ErrorDeEfecto):
            buscar_castillo(
                game, 0, 2, origen="cementerio", destino="destierro",
                filtro=F.distinto_tipo_de_las_elegidas(),
                seleccion=(cartas[0].uid,),
            )

        self.assertEqual(snapshot(game), antes)
        resultado = buscar_castillo(
            game, 0, 2, origen="cementerio", destino="destierro",
            filtro=F.distinto_tipo_de_las_elegidas(),
            seleccion=(cartas[0].uid, cartas[2].uid),
        )
        self.assertEqual(len(resultado["movidas"]), 2)

    def test_eleccion_relacional_rechaza_parcial_sin_extension_y_continua(self):
        azazel = next(d for d in DB.all() if d.nombre == "Azazel")
        otro = next(d for d in DB.all()
                    if d.nombre != "Azazel" and d.tipo is azazel.tipo)
        game = nueva()
        azazel_a, azazel_b, carta_b = [
            poner_copia(game, d, 0, Zone.CEMENTERIO)
            for d in (azazel, azazel, otro)
        ]
        tope = poner(game, "53", 0, Zone.CASTILLO)
        reserva = poner(game, "56", 0, Zone.CASTILLO)
        contexto = F.Contexto()

        aplicar_programa(game, [
            {"v": "buscar", "params": {
                "n": 2, "origen": "cementerio", "destino": "destierro",
                "filtro": F.mismo_nombre_entre_ellas(), "ctx": contexto,
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)
        pendiente = game.elecciones[0]
        self.assertEqual((pendiente.minimo, pendiente.maximo), (2, 2))
        self.assertEqual(game.state.log.of_type("robar"), [])
        antes = snapshot(game)
        log_antes = game.state.log.to_json()
        rng_antes = repr(game.rng.getstate())
        estado_rng_antes = repr(game.state.rng.getstate())
        contexto_antes = list(contexto.elegidas)
        eleccion_antes = pendiente.eleccion_uids

        # B satisface el filtro como selección aislada, pero no existe otra B
        # con la que formar el máximo obligatorio de dos.
        with self.assertRaises(GameError):
            game.aplicar(Action.elegir_cartas((carta_b.uid,)))

        self.assertEqual(snapshot(game), antes)
        self.assertEqual(game.state.log.to_json(), log_antes)
        self.assertEqual(repr(game.rng.getstate()), rng_antes)
        self.assertEqual(repr(game.state.rng.getstate()), estado_rng_antes)
        self.assertEqual(contexto.elegidas, contexto_antes)
        self.assertEqual(pendiente.eleccion_uids, eleccion_antes)
        self.assertTrue(all(c.zona is Zone.CEMENTERIO
                            for c in (azazel_a, azazel_b, carta_b)))
        self.assertEqual(game.state.log.of_type("mostrar_carta"), [])
        self.assertEqual(game.state.log.of_type("barajar_castillo"), [])
        self.assertEqual(contexto.elegidas, contexto_antes)

        # Una selección que sí puede completarse se acumula y termina en dos.
        game.aplicar(Action.elegir_cartas((azazel_a.uid,)))
        self.assertEqual(pendiente.eleccion_uids, (azazel_a.uid,))
        self.assertTrue(game.elecciones)
        self.assertEqual(game.state.log.of_type("robar"), [])
        self.assertEqual(game.state.log.of_type("buscar_resuelto"), [])
        self.assertEqual(game.state.log.of_type("mostrar_carta"), [])
        self.assertEqual(game.state.log.of_type("barajar_castillo"), [])
        self.assertEqual(len(game.state.jugadores[0].mano), 0)
        self.assertEqual(contexto.elegidas, contexto_antes)

        game.aplicar(Action.elegir_cartas((azazel_a.uid, azazel_b.uid)))

        self.assertFalse(game.elecciones)
        self.assertIs(azazel_a.zona, Zone.DESTIERRO)
        self.assertIs(azazel_b.zona, Zone.DESTIERRO)
        self.assertIs(carta_b.zona, Zone.CEMENTERIO)
        self.assertIs(tope.zona, Zone.MANO)
        self.assertIs(reserva.zona, Zone.CASTILLO)
        self.assertEqual(len(game.state.log.of_type("buscar_resuelto")), 1)
        self.assertEqual(len(game.state.log.of_type("mostrar_carta")), 2)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 0)
        self.assertEqual(len(game.state.log.of_type("robar")), 1)
        self.assertEqual(len(contexto.elegidas), len(contexto_antes) + 2)
        todas = [c for p in game.state.jugadores for z in Zone for c in p.zona(z)]
        self.assertEqual(len({c.uid for c in todas}), len(todas))

    def test_eleccion_mismo_tipo_solo_acepta_parciales_extensibles(self):
        aliados = [d for d in DB.all() if d.tipo is CardType.ALIADO]
        carta_oro = next(d for d in DB.all() if d.tipo is CardType.ORO)
        game = nueva()
        aliado_a, aliado_b, oro = [
            poner_copia(game, d, 0, Zone.CEMENTERIO)
            for d in (aliados[0], aliados[1], carta_oro)
        ]
        buscar_castillo(
            game, 0, 2, origen="cementerio", destino="destierro",
            filtro=F.mismo_tipo_entre_ellas(),
        )

        antes = snapshot(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.elegir_cartas((oro.uid,)))
        self.assertEqual(snapshot(game), antes)
        self.assertEqual(game.elecciones[0].eleccion_uids, ())

        game.aplicar(Action.elegir_cartas((aliado_a.uid,)))
        self.assertEqual(game.elecciones[0].eleccion_uids, (aliado_a.uid,))
        game.aplicar(Action.elegir_cartas((aliado_a.uid, aliado_b.uid)))
        self.assertFalse(game.elecciones)
        self.assertIs(aliado_a.zona, Zone.DESTIERRO)
        self.assertIs(aliado_b.zona, Zone.DESTIERRO)
        self.assertIs(oro.zona, Zone.CEMENTERIO)

    def test_filtro_compuesto_externo_rechaza_subconjunto_no_extensible(self):
        azazel = next(d for d in DB.all() if d.nombre == "Azazel")
        otro = next(d for d in DB.all()
                    if d.nombre != "Azazel" and d.tipo is azazel.tipo)
        game = nueva()
        a, b, carta_b = [
            poner_copia(game, d, 0, Zone.CEMENTERIO)
            for d in (azazel, azazel, otro)
        ]

        def coincide_con_la_primera(definicion, contexto):
            return (not contexto.elegidas
                    or definicion.nombre == contexto.elegidas[0].nombre)

        filtro = F.y(F.mismo_nombre_entre_ellas(), coincide_con_la_primera)
        buscar_castillo(
            game, 0, 2, origen="cementerio", destino="destierro",
            filtro=filtro,
        )
        antes = snapshot(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.elegir_cartas((carta_b.uid,)))
        self.assertEqual(snapshot(game), antes)
        self.assertEqual(game.elecciones[0].eleccion_uids, ())

        game.aplicar(Action.elegir_cartas((a.uid,)))
        game.aplicar(Action.elegir_cartas((a.uid, b.uid)))
        self.assertFalse(game.elecciones)
        self.assertIs(a.zona, Zone.DESTIERRO)
        self.assertIs(b.zona, Zone.DESTIERRO)
        self.assertIs(carta_b.zona, Zone.CEMENTERIO)

    def test_filtro_externo_que_no_certifica_extension_no_acumula(self):
        comun = next(d for d in DB.all() if d.numero.lstrip("0") == "53")
        distinto = next(d for d in DB.all() if d.nombre != comun.nombre)
        game = nueva()
        comunes = [poner_copia(game, comun, 0, Zone.CEMENTERIO)
                   for _ in range(320)]
        sin_pareja = poner_copia(game, distinto, 0, Zone.CEMENTERIO)

        def excluye_distinto_si_hay_contexto(definicion, contexto):
            return (not contexto.elegidas
                    or definicion.nombre != distinto.nombre)

        buscar_castillo(
            game, 0, 3, origen="cementerio", destino="destierro",
            filtro=excluye_distinto_si_hay_contexto,
        )
        self.assertEqual(game.elecciones[0].minimo, 3)
        antes = snapshot(game)
        log_antes = game.state.log.to_json()
        rng_antes = repr(game.rng.getstate())
        estado_rng_antes = repr(game.state.rng.getstate())
        pendiente = game.elecciones[0]

        # El predicado admite B sola, pero no hay una combinación que la
        # incluya y alcance tres; el límite de búsqueda debe fallar cerrado.
        with self.assertRaisesRegex(ErrorDeEfecto, "presupuesto de evaluación"):
            game.aplicar(Action.elegir_cartas((sin_pareja.uid,)))

        self.assertEqual(snapshot(game), antes)
        self.assertEqual(game.state.log.to_json(), log_antes)
        self.assertEqual(repr(game.rng.getstate()), rng_antes)
        self.assertEqual(repr(game.state.rng.getstate()), estado_rng_antes)
        self.assertEqual(pendiente.eleccion_uids, ())
        self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in comunes))
        self.assertIs(sin_pareja.zona, Zone.CEMENTERIO)

    def test_contexto_sembrado_se_conserva_y_permite_completar_relacion(self):
        azazel = next(d for d in DB.all() if d.nombre == "Azazel")
        otro = next(d for d in DB.all()
                    if d.nombre != "Azazel" and d.tipo is azazel.tipo)
        game = nueva()
        a, b, no_candidata = [
            poner_copia(game, d, 0, Zone.CEMENTERIO)
            for d in (azazel, azazel, otro)
        ]
        contexto = F.Contexto(elegidas=[azazel])
        antes_contexto = list(contexto.elegidas)
        buscar_castillo(
            game, 0, 2, origen="cementerio", destino="destierro",
            filtro=F.mismo_nombre_entre_ellas(), ctx=contexto,
        )
        self.assertEqual(set(game.elecciones[0].candidatos), {a.uid, b.uid})

        game.aplicar(Action.elegir_cartas((a.uid,)))
        self.assertTrue(game.elecciones)
        self.assertEqual(contexto.elegidas, antes_contexto)
        game.aplicar(Action.elegir_cartas((a.uid, b.uid)))

        self.assertFalse(game.elecciones)
        self.assertIs(a.zona, Zone.DESTIERRO)
        self.assertIs(b.zona, Zone.DESTIERRO)
        self.assertIs(no_candidata.zona, Zone.CEMENTERIO)
        self.assertEqual(len(contexto.elegidas), len(antes_contexto) + 2)

    def test_hasta_publico_y_busqueda_privada_permiten_cerrar_parcial_relacional(self):
        azazel = next(d for d in DB.all() if d.nombre == "Azazel")
        otro = next(d for d in DB.all()
                    if d.nombre != "Azazel" and d.tipo is azazel.tipo)

        # Hasta público no necesita completar el máximo: B puede elegirse y
        # confirmarse sola aunque no tenga una pareja del mismo nombre.
        game = nueva()
        a, b, carta_b = [
            poner_copia(game, d, 0, Zone.CEMENTERIO)
            for d in (azazel, azazel, otro)
        ]
        buscar_castillo(
            game, 0, 2, origen="cementerio", destino="destierro",
            filtro=F.mismo_nombre_entre_ellas(), hasta=True,
        )
        game.aplicar(Action.elegir_cartas((carta_b.uid,)))
        self.assertTrue(game.elecciones)
        game.aplicar(Action.elegir_cartas((carta_b.uid,)))
        self.assertFalse(game.elecciones)
        self.assertIs(carta_b.zona, Zone.DESTIERRO)
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertIs(b.zona, Zone.CEMENTERIO)

        # En Castillo privado también se conserva el cierre corto voluntario.
        game = nueva()
        a, b, carta_b = [
            poner_copia(game, d, 0, Zone.CASTILLO)
            for d in (azazel, azazel, otro)
        ]
        buscar_castillo(
            game, 0, 2, destino="destierro",
            filtro=F.mismo_nombre_entre_ellas(),
        )
        game.aplicar(Action.elegir_cartas((carta_b.uid,)))
        self.assertTrue(game.elecciones)
        game.aplicar(Action.elegir_cartas((carta_b.uid,)))
        self.assertFalse(game.elecciones)
        self.assertIs(carta_b.zona, Zone.DESTIERRO)
        self.assertIs(a.zona, Zone.CASTILLO)
        self.assertIs(b.zona, Zone.CASTILLO)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)

    def test_constructor_hasta_exige_cantidad_elegida_si_es_extensible(self):
        azazel = next(d for d in DB.all() if d.nombre == "Azazel")
        otro = next(d for d in DB.all()
                    if d.nombre != "Azazel" and d.tipo is azazel.tipo)
        game = nueva()
        a, b, carta_b = [
            poner_copia(game, d, 0, Zone.CEMENTERIO)
            for d in (azazel, azazel, otro)
        ]
        from myl.engine.efectos import _aplicar_paso

        _aplicar_paso(game, {
            "op": "hasta", "n": 2, "v": "buscar", "params": {
                "n": 2, "origen": "cementerio", "destino": "destierro",
                "filtro": F.mismo_nombre_entre_ellas(),
            },
        }, 0)
        game.aplicar(Action.elegir_opcion("2"))
        self.assertEqual((game.elecciones[0].minimo,
                          game.elecciones[0].maximo), (2, 2))

        antes = snapshot(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.elegir_cartas((carta_b.uid,)))
        self.assertEqual(snapshot(game), antes)
        self.assertEqual(game.elecciones[0].eleccion_uids, ())

        game.aplicar(Action.elegir_cartas((a.uid,)))
        game.aplicar(Action.elegir_cartas((a.uid, b.uid)))
        self.assertFalse(game.elecciones)
        self.assertIs(a.zona, Zone.DESTIERRO)
        self.assertIs(b.zona, Zone.DESTIERRO)
        self.assertIs(carta_b.zona, Zone.CEMENTERIO)

    def test_contexto_elegidas_reduce_maximo_legal_publico(self):
        azazel = next(d for d in DB.all() if d.nombre == "Azazel")
        otro = next(d for d in DB.all()
                    if d.nombre != "Azazel" and d.tipo is azazel.tipo)
        game = nueva()
        repetidas = [poner_copia(game, azazel, 0, Zone.CEMENTERIO)
                     for _ in range(2)]
        elegible = poner_copia(game, otro, 0, Zone.CEMENTERIO)
        contexto = F.Contexto(elegidas=[azazel])

        resultado = buscar_castillo(
            game, 0, 2, origen="cementerio", destino="destierro",
            filtro=F.distinto_de_las_elegidas(), ctx=contexto,
            seleccion=(elegible.uid,),
        )

        self.assertEqual(resultado["movidas"], [elegible.uid])
        self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in repetidas))

    def test_busqueda_publica_hasta_admite_cero_una_y_n(self):
        for cantidad in (0, 1, 2):
            with self.subTest(cantidad=cantidad):
                game = nueva(20750 + cantidad)
                cartas = [poner(game, numero, 0, Zone.CEMENTERIO)
                          for numero in ("53", "56", "57")]
                buscar_castillo(
                    game, 0, 2, origen="cementerio", destino="destierro",
                    hasta=True,
                )
                self.assertEqual(game.elecciones[0].minimo, 0)
                self.assertEqual(game.elecciones[0].maximo, 2)
                elegidas = tuple(c.uid for c in cartas[:cantidad])
                if cantidad == 1:
                    game.aplicar(Action.elegir_cartas(elegidas))
                    self.assertTrue(game.elecciones)
                    game.aplicar(Action.elegir_cartas(elegidas))
                else:
                    game.aplicar(Action.elegir_cartas(elegidas))

                self.assertFalse(game.elecciones)
                self.assertEqual(
                    sum(c.zona is Zone.DESTIERRO for c in cartas), cantidad,
                )
                self.assertEqual(
                    sum(c.zona is Zone.CEMENTERIO for c in cartas),
                    len(cartas) - cantidad,
                )

    def test_constructor_hasta_fija_la_cantidad_antes_de_elegir_cartas(self):
        game = nueva()
        cartas = [poner(game, numero, 0, Zone.CEMENTERIO)
                  for numero in ("53", "56", "57")]
        from myl.engine.efectos import _aplicar_paso

        _aplicar_paso(game, {
            "op": "hasta", "n": 2, "v": "buscar", "params": {
                "n": 2, "origen": "cementerio", "destino": "destierro",
            },
        }, 0)
        game.aplicar(Action.elegir_opcion("2"))
        # El constructor ya capturó la elección «hasta 2»; ahora se deben
        # elegir esas dos cartas, con la posibilidad de seleccionarlas una a
        # una antes de confirmar.
        self.assertEqual(game.elecciones[0].minimo, 2)
        self.assertEqual(game.elecciones[0].maximo, 2)
        una = (cartas[0].uid,)
        game.aplicar(Action.elegir_cartas(una))
        self.assertTrue(game.elecciones)
        antes = snapshot(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.elegir_cartas(una))
        self.assertEqual(snapshot(game), antes)
        game.aplicar(Action.elegir_cartas((cartas[0].uid, cartas[1].uid)))

        self.assertFalse(game.elecciones)
        self.assertIs(cartas[0].zona, Zone.DESTIERRO)
        self.assertIs(cartas[1].zona, Zone.DESTIERRO)
        self.assertIs(cartas[2].zona, Zone.CEMENTERIO)

    def test_filtro_externo_que_excede_presupuesto_falla_cerrado_sin_mutar(self):
        game = nueva()
        definicion = next(d for d in DB.all() if d.numero.lstrip("0") == "53")
        cartas = [poner_copia(game, definicion, 0, Zone.CEMENTERIO)
                  for _ in range(320)]

        def solo_primera(definicion, contexto):
            return not contexto.elegidas

        antes = snapshot(game)
        with self.assertRaisesRegex(ErrorDeEfecto, "presupuesto de evaluación"):
            buscar_castillo(
                game, 0, 2, origen="cementerio", destino="destierro",
                filtro=solo_primera,
            )

        self.assertEqual(snapshot(game), antes)
        self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in cartas))
        self.assertEqual(game.state.log.of_type("mostrar_carta"), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
