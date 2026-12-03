"""Selector genérico de la segunda etapa de poner_en_castillo."""

from __future__ import annotations

import copy
import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo
from myl.engine import Action, CardDb, CardInst, CardType, Game, Zone
from myl.engine.efectos import (
    EFECTOS, ErrorDeEfecto, aplicar_programa, poner_en_castillo,
)
from myl.engine.elecciones import TipoEleccion
from myl.engine.timing import TP
from myl.engine.triggers import Disparador


DB = CardDb.load()


def nueva(seed: int = 8101) -> Game:
    g = Game(
        [construir_mazo(DB, seed=seed, nombre="A"),
         construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 13, nombres=("A", "B"),
    )
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    g.state.turno_de = 0
    g.state.activo = 0
    g.state.inactivo = 1
    g.state.turno = max(2, g.state.turno)
    g.state.tp = TP.VIGILIA_LIBRE
    for jugador in g.state.jugadores:
        for zona in Zone:
            jugador.zona(zona).clear()
    g.elecciones.clear()
    g.state.log.clear()
    return g


def por_tipo(tipo: CardType, coste: int | None = None) -> int:
    return next(
        carta.id for carta in DB.by_type(tipo)
        if coste is None or carta.coste_oro == coste
    )


def carta(
    g: Game, tipo: CardType = CardType.ALIADO, *,
    zona: Zone = Zone.MANO, owner: int = 0,
    controlador: int | None = None, tenedor: int | None = None,
    coste: int | None = None,
) -> CardInst:
    if zona in (Zone.RESERVA_ORO, Zone.ORO_PAGADO):
        tipo = CardType.ORO
    elif zona is Zone.LINEA_APOYO:
        tipo = CardType.TOTEM
    ctrl = (owner if zona.en_juego and controlador is None
            else controlador)
    c = CardInst(
        uid=g.state.nuevo_uid(), def_id=por_tipo(tipo, coste), owner=owner,
        controller=ctrl, zona=zona,
        texto_flags=DB.get(por_tipo(tipo, coste)).texto_flags,
    )
    fisico = (ctrl if zona.en_juego and ctrl is not None else
              owner if tenedor is None else tenedor)
    g.state.jugadores[fisico].zona(zona).append(c)
    return c


def snapshot(g: Game):
    zonas_cartas = tuple(
        tuple((c.uid, c.owner, c.controller, c.zona, tuple(c.armas),
               c.identidad_copia, tuple(c.habilidades_usadas.items()))
              for c in jugador.zona(zona))
        for jugador in g.state.jugadores for zona in Zone
    )
    recursos_oro = tuple(
        (j.indice, j.oro_virtual,
         tuple((c.identificador, c.cantidad)
               for c in j.creditos_oro_virtual))
        for j in g.state.jugadores
    )
    zonas = (zonas_cartas, recursos_oro)
    elecciones = tuple(
        (e.clave, e.jugador, e.tipo, e.candidatos, e.minimo, e.maximo,
         e.eleccion_uids)
        for e in g.elecciones
    )
    return zonas, copy.deepcopy(g.state.log.events), elecciones, g.rng.getstate()


class TestSelectorPonerEnCastillo(unittest.TestCase):
    def test_cantidades_invalidas_y_cero_sin_mutaciones(self) -> None:
        g = nueva()
        objetivo = carta(g)
        antes = snapshot(g)

        for n in (True, False, 1.5, "1"):
            with self.subTest(n=n), self.assertRaises((TypeError, ValueError)):
                poner_en_castillo(g, 0, n=n, posicion="tope")
            self.assertEqual(snapshot(g), antes)
        with self.assertRaises((TypeError, ValueError)):
            poner_en_castillo(g, 0, n=-1, posicion="tope")
        self.assertEqual(snapshot(g), antes)

        res = poner_en_castillo(g, 0, n=0, posicion="tope")
        self.assertEqual(res["estado"], "sin_efecto")
        self.assertEqual(snapshot(g), antes)
        with self.assertRaises((TypeError, ValueError)):
            poner_en_castillo(
                g, 0, n=0, posicion="tope", seleccion=[objetivo.uid],
            )
        self.assertEqual(snapshot(g), antes)

    def test_validacion_completa_de_origen_alcance_posicion_y_filtro(self) -> None:
        g = nueva()
        carta(g)
        antes = snapshot(g)
        casos = (
            ({"origen": "castillo"}, (TypeError, ValueError)),
            ({"origen": "destierro"}, (TypeError, ValueError)),
            ({"a": "cada_jugador"}, (TypeError, ValueError)),
            ({"posicion": "medio"}, (ErrorDeEfecto,)),
            ({"filtro": {"clave_desconocida": True}}, (TypeError, ValueError)),
            ({"hasta": "si"}, (TypeError, ValueError)),
        )
        for params, errores in casos:
            llamada = {"n": 1, "posicion": "tope", **params}
            with self.subTest(params=params), self.assertRaises(errores):
                poner_en_castillo(g, 0, **llamada)
            self.assertEqual(snapshot(g), antes)

    def test_obligatorio_resuelve_cantidad_alcanzable_y_hasta_admite_cero(self) -> None:
        g = nueva()
        unica = carta(g)
        res = poner_en_castillo(g, 0, n=2, posicion="fondo")
        self.assertEqual(res["movidas"], [unica.uid])
        self.assertIn(unica, g.state.jugadores[0].castillo)

        g2 = nueva()
        primera = carta(g2)
        segunda = carta(g2)
        res = poner_en_castillo(g2, 0, n=2, hasta=True, posicion="tope")
        self.assertEqual(len(res["pendientes"]), 1)
        pendiente = g2.elecciones[0]
        self.assertEqual(pendiente.minimo, 0)
        self.assertEqual(pendiente.maximo, 2)
        g2.aplicar(Action.elegir_cartas(()))
        self.assertFalse(g2.elecciones)
        self.assertIn(primera, g2.state.jugadores[0].mano)
        self.assertIn(segunda, g2.state.jugadores[0].mano)

    def test_cantidad_exacta_y_hasta_admite_una_o_el_maximo(self) -> None:
        g = nueva()
        propia = carta(g, zona=Zone.LINEA_DEFENSA, owner=0)
        rival = carta(g, zona=Zone.LINEA_DEFENSA, owner=1)
        rng_antes = g.rng.getstate()
        res = poner_en_castillo(
            g, 0, n=2, origen="linea_defensa", a="ambos",
            posicion="tope",
        )
        self.assertEqual(set(res["movidas"]), {propia.uid, rival.uid})
        self.assertEqual(res["estado"], "resuelto")
        self.assertFalse(g.elecciones)
        self.assertEqual(g.rng.getstate(), rng_antes)
        self.assertIn(propia, g.state.jugadores[0].castillo)
        self.assertIn(rival, g.state.jugadores[1].castillo)

        g_una = nueva()
        una = carta(g_una, zona=Zone.LINEA_DEFENSA, owner=0)
        no_elegida_1 = carta(g_una, zona=Zone.LINEA_DEFENSA, owner=1)
        no_elegida_2 = carta(g_una, zona=Zone.LINEA_DEFENSA, owner=0)
        res_una = poner_en_castillo(
            g_una, 0, n=2, origen="linea_defensa", a="ambos",
            hasta=True, posicion="fondo",
        )
        self.assertEqual(res_una["estado"], "pendiente_seleccion")
        self.assertEqual((g_una.elecciones[0].minimo,
                          g_una.elecciones[0].maximo), (0, 2))
        rng_una = g_una.rng.getstate()
        g_una.aplicar(Action.elegir_cartas((una.uid,)))
        self.assertTrue(g_una.elecciones)
        g_una.aplicar(Action.elegir_cartas((una.uid,)))
        self.assertIn(una, g_una.state.jugadores[0].castillo)
        self.assertIn(no_elegida_1, g_una.state.jugadores[1].linea_defensa)
        self.assertIn(no_elegida_2, g_una.state.jugadores[0].linea_defensa)
        self.assertFalse(g_una.elecciones)
        self.assertEqual(g_una.rng.getstate(), rng_una)

        g_max = nueva()
        primera = carta(g_max, zona=Zone.LINEA_DEFENSA, owner=0)
        segunda = carta(g_max, zona=Zone.LINEA_DEFENSA, owner=1)
        resto = carta(g_max, zona=Zone.LINEA_DEFENSA, owner=0)
        res_max = poner_en_castillo(
            g_max, 0, n=2, origen="linea_defensa", a="ambos",
            hasta=True, posicion="tope",
        )
        self.assertEqual(res_max["estado"], "pendiente_seleccion")
        rng_max = g_max.rng.getstate()
        g_max.aplicar(Action.elegir_cartas((primera.uid, segunda.uid)))
        self.assertIn(primera, g_max.state.jugadores[0].castillo)
        self.assertIn(segunda, g_max.state.jugadores[1].castillo)
        self.assertIn(resto, g_max.state.jugadores[0].linea_defensa)
        self.assertFalse(g_max.elecciones)
        self.assertEqual(g_max.rng.getstate(), rng_max)

    def test_seleccion_ausente_vacia_y_explicita_se_distinguen(self) -> None:
        g = nueva()
        primera = carta(g, zona=Zone.LINEA_DEFENSA)
        segunda = carta(g, zona=Zone.LINEA_ATAQUE)
        rng_antes = g.rng.getstate()
        res = poner_en_castillo(
            g, 0, n=1, origen="en_juego", a="propio", posicion="tope",
        )
        self.assertEqual(res["estado"], "pendiente_seleccion")
        self.assertEqual(set(g.elecciones[0].candidatos),
                         {primera.uid, segunda.uid})
        self.assertEqual(g.rng.getstate(), rng_antes)
        self.assertIn(primera, g.state.jugadores[0].linea_defensa)
        self.assertIn(segunda, g.state.jugadores[0].linea_ataque)

        g2 = nueva()
        primera = carta(g2, zona=Zone.LINEA_DEFENSA)
        segunda = carta(g2, zona=Zone.LINEA_ATAQUE)
        with self.assertRaises((TypeError, ValueError)):
            poner_en_castillo(
                g2, 0, n=1, origen="en_juego", a="propio",
                seleccion=(), posicion="tope",
            )
        self.assertIn(primera, g2.state.jugadores[0].linea_defensa)
        self.assertIn(segunda, g2.state.jugadores[0].linea_ataque)
        self.assertFalse(g2.elecciones)

        res = poner_en_castillo(
            g2, 0, n=1, origen="en_juego", a="propio",
            seleccion=[segunda.uid], posicion="tope",
        )
        self.assertEqual(res["movidas"], [segunda.uid])
        self.assertIn(segunda, g2.state.jugadores[0].castillo)
        self.assertIn(primera, g2.state.jugadores[0].linea_defensa)

    def test_seleccion_estricta_unica_y_dentro_del_alcance(self) -> None:
        g = nueva()
        propia = carta(g, zona=Zone.LINEA_DEFENSA, owner=0)
        rival = carta(g, zona=Zone.LINEA_DEFENSA, owner=1)
        antes = snapshot(g)
        for seleccion, error in (
            ([True], TypeError), ([1.5], TypeError), (["1"], TypeError),
            ([propia.uid, propia.uid], ValueError),
            ([rival.uid], ValueError), ([999999], ValueError),
        ):
            with self.subTest(seleccion=seleccion), self.assertRaises(error):
                poner_en_castillo(
                    g, 0, n=1, origen="linea_defensa", a="propio",
                    seleccion=seleccion, posicion="tope",
                )
            self.assertEqual(snapshot(g), antes)

    def test_combinaciones_historicas_y_selector_se_rechazan_sin_mutaciones(self) -> None:
        g = nueva()
        objetivo = carta(g, zona=Zone.LINEA_DEFENSA)
        antes = snapshot(g)
        casos = (
            {"carta": objetivo.uid, "n": 1},
            {"carta": objetivo.uid, "seleccion": [objetivo.uid]},
            {"carta": objetivo.uid, "uid": objetivo.uid},
            {"a": "propio", "alcance": "propio", "n": 1},
            {"posicion": "tope", "extremo": "fondo", "n": 1},
            {"n": 1, "parametro_desconocido": True},
        )
        for params in casos:
            llamada = {"posicion": "tope", **params}
            with self.subTest(params=params), self.assertRaises(
                (ErrorDeEfecto, TypeError, ValueError),
            ):
                poner_en_castillo(g, 0, **llamada)
            self.assertEqual(snapshot(g), antes)

    def test_origenes_incluyen_linea_de_ataque_y_cementerio(self) -> None:
        g = nueva()
        ataque = carta(g, zona=Zone.LINEA_ATAQUE, owner=0)
        cementerio = carta(g, zona=Zone.CEMENTERIO, owner=1)
        res = poner_en_castillo(
            g, 0, n=2, origen=(Zone.LINEA_ATAQUE, Zone.CEMENTERIO),
            a="ambos", posicion="fondo",
        )
        self.assertEqual(set(res["movidas"]), {ataque.uid, cementerio.uid})
        self.assertIn(ataque, g.state.jugadores[0].castillo)
        self.assertIn(cementerio, g.state.jugadores[1].castillo)

    def test_alcance_de_mesa_usa_control_y_destino_usa_dueno(self) -> None:
        g = nueva()
        robada = carta(
            g, zona=Zone.LINEA_DEFENSA, owner=1, controlador=0,
        )
        rival = carta(g, zona=Zone.LINEA_DEFENSA, owner=1)
        res = poner_en_castillo(
            g, 0, n=1, origen="linea_defensa", a="propio",
            seleccion=[robada.uid], posicion="tope",
        )
        self.assertEqual(res["movidas"], [robada.uid])
        self.assertIn(robada, g.state.jugadores[1].castillo)
        self.assertIn(rival, g.state.jugadores[1].linea_defensa)

    def test_mano_usa_coleccion_fisica_no_owner(self) -> None:
        g = nueva()
        carta_ajena = carta(g, zona=Zone.MANO, owner=1, tenedor=0)
        res = poner_en_castillo(
            g, 0, n=1, origen="mano", a="propio", posicion="tope",
        )
        self.assertEqual(res["movidas"], [carta_ajena.uid])
        self.assertIn(carta_ajena, g.state.jugadores[1].castillo)
        self.assertNotIn(carta_ajena, g.state.jugadores[0].castillo)

    def test_filtros_tipo_y_rango_se_combinan_con_and(self) -> None:
        g = nueva()
        aliado_1 = carta(g, zona=Zone.LINEA_DEFENSA, coste=1)
        aliado_2 = carta(g, zona=Zone.LINEA_DEFENSA, coste=2)
        arma_3 = carta(g, CardType.ARMA, zona=Zone.LINEA_ATAQUE, coste=3)
        res = poner_en_castillo(
            g, 0, n=1, origen="en_juego", a="propio",
            filtro={"tipo": CardType.ALIADO, "coste_min": 2,
                    "coste_max": 3},
            posicion="fondo",
        )
        self.assertEqual(res["movidas"], [aliado_2.uid])
        self.assertIn(aliado_1, g.state.jugadores[0].linea_defensa)
        self.assertIn(arma_3, g.state.jugadores[0].linea_ataque)

    def test_filtros_registrados_tipo_callable_y_error_interno(self) -> None:
        g = nueva()
        aliado = carta(g, zona=Zone.LINEA_DEFENSA, coste=1)
        totem = carta(g, CardType.TOTEM, zona=Zone.LINEA_APOYO)
        res = poner_en_castillo(
            g, 0, n=1, origen="en_juego", a="propio", filtro="aliado",
            posicion="tope",
        )
        self.assertEqual(res["movidas"], [aliado.uid])
        self.assertIn(totem, g.state.jugadores[0].linea_apoyo)

        g2 = nueva()
        coste_1 = carta(g2, zona=Zone.LINEA_DEFENSA, coste=1)
        coste_3 = carta(g2, zona=Zone.LINEA_DEFENSA, coste=3)
        res = poner_en_castillo(
            g2, 0, n=1, origen="en_juego", a="propio",
            filtro=lambda definicion, contexto: definicion.coste_oro >= 3,
            posicion="tope",
        )
        self.assertEqual(res["movidas"], [coste_3.uid])
        self.assertIn(coste_1, g2.state.jugadores[0].linea_defensa)

        g3 = nueva()
        fallida = carta(g3, zona=Zone.LINEA_DEFENSA)

        def predicado_roto(definicion, contexto):
            raise TypeError("fallo interno del predicado")

        with self.assertRaisesRegex(RuntimeError, str(fallida.uid)):
            poner_en_castillo(
                g3, 0, n=1, origen="en_juego", a="propio",
                filtro=predicado_roto, posicion="tope",
            )
        self.assertIn(fallida, g3.state.jugadores[0].linea_defensa)

    def test_cartas_jugandose_no_son_candidatas_ordinarias(self) -> None:
        g = nueva()
        protegida = carta(g, zona=Zone.LINEA_DEFENSA)
        disponible = carta(g, zona=Zone.LINEA_ATAQUE)
        protegida.jugandose = True
        res = poner_en_castillo(
            g, 0, n=1, origen="en_juego", a="propio", posicion="tope",
        )
        self.assertEqual(res["movidas"], [disponible.uid])
        self.assertIn(protegida, g.state.jugadores[0].linea_defensa)

        g2 = nueva()
        protegida = carta(g2, zona=Zone.LINEA_DEFENSA)
        protegida.jugandose = True
        antes = snapshot(g2)
        res = poner_en_castillo(
            g2, 0, n=1, origen="en_juego", a="propio", posicion="tope",
        )
        self.assertEqual(res["estado"], "sin_candidatas")
        self.assertEqual(snapshot(g2), antes)

    def test_proteccion_de_movimiento_no_se_confunde_con_interaccion(self) -> None:
        g = nueva()
        protegida = carta(g, zona=Zone.LINEA_DEFENSA)
        protegida.no_puede_salir_hasta_turno = g.state.turno + 1
        res = poner_en_castillo(
            g, 0, n=1, origen="en_juego", a="propio", posicion="tope",
        )
        self.assertIn(protegida.uid, {b["uid"] for b in res["bloqueadas"]})
        self.assertIn(protegida, g.state.jugadores[0].linea_defensa)
        self.assertFalse(g.elecciones)

    def test_eleccion_de_mano_es_privada_y_filtro_muestra_la_elegida(self) -> None:
        g = nueva()
        primera = carta(g)
        segunda = carta(g)
        nombre_primera = g.state.nombre_de(primera)
        res = poner_en_castillo(
            g, 0, n=1, origen="mano", a="propio", posicion="tope",
        )
        self.assertEqual(res["estado"], "pendiente_seleccion")
        self.assertTrue(g.elecciones[0].privada)
        g.aplicar(Action.elegir_cartas((primera.uid,)))
        self.assertFalse(g.elecciones)
        self.assertNotIn(str(primera.uid), repr(g.eventos_publicos()))
        self.assertNotIn(nombre_primera, repr(g.eventos_publicos()))
        self.assertIn(segunda, g.state.jugadores[0].mano)

        g2 = nueva()
        primera = carta(g2)
        segunda = carta(g2)
        res = poner_en_castillo(
            g2, 0, n=1, origen="mano", a="propio", filtro="aliado",
            posicion="tope",
        )
        self.assertEqual(res["estado"], "pendiente_seleccion")
        g2.aplicar(Action.elegir_cartas((primera.uid,)))
        mostrada = [e for e in g2.state.log.of_type("mostrar_carta")
                    if e.datos.get("uid") == primera.uid]
        self.assertEqual(len(mostrada), 1)
        self.assertEqual(mostrada[0].datos.get("motivo"),
                         "demostrar_filtro_poner_en_castillo")
        self.assertIn(segunda, g2.state.jugadores[0].mano)

    def test_escasez_filtrada_de_mano_demuestra_la_mano_completa(self) -> None:
        g = nueva()
        aliada = carta(g, CardType.ALIADO)
        no_aliada = carta(g, CardType.ARMA)
        res = poner_en_castillo(
            g, 0, n=2, origen="mano", a="propio", filtro="aliado",
            posicion="fondo",
        )
        self.assertEqual(res["movidas"], [aliada.uid])
        mostradas = {e.datos.get("uid") for e in g.state.log.of_type("mostrar_carta")}
        self.assertEqual(mostradas, {aliada.uid, no_aliada.uid})

    def test_hasta_cero_sin_candidatas_no_demuestra_la_mano(self) -> None:
        casos = ("protegida", "sin_coincidencias", "seleccion_vacia")
        for caso in casos:
            with self.subTest(caso=caso):
                g = nueva()
                totem = carta(g, CardType.TOTEM)
                if caso == "protegida":
                    totem.jugandose = True
                antes = snapshot(g)
                kwargs = {"filtro": "aliado"} if caso != "protegida" else {}
                if caso == "seleccion_vacia":
                    kwargs["seleccion"] = ()
                resultado = poner_en_castillo(
                    g, 0, n=2, origen="mano", a="propio", hasta=True,
                    posicion="fondo", **kwargs,
                )
                self.assertEqual(resultado["estado"], "sin_candidatas")
                self.assertEqual(tuple(g.state.jugadores[0].mano), (totem,))
                self.assertEqual(g.rng.getstate(), antes[3])
                self.assertFalse(g.elecciones)
                self.assertFalse(g.state.log.of_type("mostrar_carta"))
                self.assertFalse(g.state.log.of_type("mover"))
                for vista in (g.eventos_publicos(), g.eventos_para(0),
                              g.eventos_para(1)):
                    self.assertNotIn(str(totem.uid), repr(vista))
                    self.assertNotIn(g.state.nombre_de(totem), repr(vista))

    def test_hasta_interactivo_cerrado_con_cero_no_revela(self) -> None:
        g = nueva()
        oculta = carta(g, CardType.TOTEM)
        res = poner_en_castillo(
            g, 0, n=1, origen="mano", a="propio", hasta=True,
            posicion="tope",
        )
        self.assertEqual(res["estado"], "pendiente_seleccion")
        rng_antes = g.rng.getstate()
        g.aplicar(Action.elegir_cartas(()))
        self.assertFalse(g.elecciones)
        self.assertIn(oculta, g.state.jugadores[0].mano)
        self.assertFalse(g.state.log.of_type("mostrar_carta"))
        self.assertFalse(g.state.log.of_type("mover"))
        self.assertEqual(g.rng.getstate(), rng_antes)
        self.assertNotIn(str(oculta.uid), repr(g.eventos_publicos()))
        self.assertNotIn(str(oculta.uid), repr(g.eventos_para(1)))

    def test_hasta_filtrado_muestra_solo_las_cartas_seleccionadas(self) -> None:
        g = nueva()
        aliada = carta(g, CardType.ALIADO)
        totem = carta(g, CardType.TOTEM)
        res = poner_en_castillo(
            g, 0, n=2, origen="mano", a="propio", filtro="aliado",
            hasta=True, seleccion=[aliada.uid], posicion="fondo",
        )
        self.assertEqual(res["movidas"], [aliada.uid])
        mostradas = {e.datos.get("uid")
                     for e in g.state.log.of_type("mostrar_carta")}
        self.assertEqual(mostradas, {aliada.uid})
        self.assertNotIn(str(totem.uid), repr(g.eventos_publicos()))
        self.assertIn(aliada, g.state.jugadores[0].castillo)
        self.assertIn(totem, g.state.jugadores[0].mano)

    def test_proteccion_de_movimiento_en_paquete_resuelve_lo_legal(self) -> None:
        g = nueva()
        protegida = carta(g, zona=Zone.LINEA_DEFENSA, owner=0)
        disponible = carta(g, zona=Zone.LINEA_DEFENSA, owner=1)
        protegida.no_puede_salir_hasta_turno = g.state.turno + 1
        res = poner_en_castillo(
            g, 0, n=2, origen="en_juego", a="ambos", posicion="tope",
            seleccion=[protegida.uid, disponible.uid],
        )
        self.assertEqual(res["movidas"], [disponible.uid])
        self.assertEqual(res["arrastradas"], [])
        self.assertEqual([b["uid"] for b in res["bloqueadas"]],
                         [protegida.uid])
        self.assertIn(protegida, g.state.jugadores[0].linea_defensa)
        self.assertIn(disponible, g.state.jugadores[1].castillo)
        movimientos = [e for e in g.state.log.of_type("mover")
                       if e.datos.get("carta") in
                       {protegida.uid, disponible.uid}]
        self.assertEqual([e.datos["carta"] for e in movimientos],
                         [disponible.uid])

    def test_solo_los_movimientos_efectivos_despachan_salidas(self) -> None:
        g = nueva()
        protegida = carta(g, zona=Zone.LINEA_DEFENSA, owner=0)
        disponible = carta(g, zona=Zone.LINEA_DEFENSA, owner=1)
        for inst in (protegida, disponible):
            g.registro.registrar(
                inst.uid, Disparador("salida", "salida_poner_castillo", [],
                                     params={}),
            )
        protegida.no_puede_salir_hasta_turno = g.state.turno + 1
        res = poner_en_castillo(
            g, 0, n=2, origen="en_juego", a="ambos", posicion="tope",
            seleccion=[protegida.uid, disponible.uid],
        )
        disparadas = g.state.log.of_type("salida_dispara")
        self.assertEqual(res["movidas"], [disponible.uid])
        self.assertEqual([e.datos.get("carta") for e in disparadas],
                         [disponible.uid])
        self.assertEqual(res["despachadas"], 1)

    def test_paquete_totalmente_bloqueado_no_mueve_ni_notifica(self) -> None:
        g = nueva()
        cartas = [
            carta(g, zona=Zone.LINEA_DEFENSA, owner=dueno)
            for dueno in (0, 1)
        ]
        for inst in cartas:
            inst.no_puede_salir_hasta_turno = g.state.turno + 1
        res = poner_en_castillo(
            g, 0, n=2, origen="en_juego", a="ambos", posicion="fondo",
            seleccion=[inst.uid for inst in cartas],
        )
        self.assertEqual(res["estado"], "bloqueado")
        self.assertEqual(set(b["uid"] for b in res["bloqueadas"]),
                         {inst.uid for inst in cartas})
        self.assertFalse(res["movidas"])
        self.assertFalse(g.state.log.of_type("salida_dispara"))
        self.assertFalse(g.state.log.of_type("mover"))
        for inst in cartas:
            self.assertIn(inst, g.state.jugadores[inst.owner].linea_defensa)
        self.assertFalse(g.elecciones)

    def test_paquete_parcial_termina_antes_del_programa_exterior(self) -> None:
        g = nueva()
        bloqueada = carta(g, zona=Zone.LINEA_DEFENSA, owner=0)
        movible = carta(g, zona=Zone.LINEA_DEFENSA, owner=1)
        bloqueada.no_puede_salir_hasta_turno = g.state.turno + 1
        llamadas: list[int] = []

        def contar(game, jugador, **params):
            llamadas.append(jugador)
            return {"hecho": True}

        clave = "_test_poner_castillo_continuar_tras_parcial"
        EFECTOS[clave] = contar
        try:
            resultado = aplicar_programa(
                g,
                [
                    {"v": "poner_en_castillo", "params": {
                        "n": 2, "origen": "en_juego", "a": "ambos",
                        "seleccion": [bloqueada.uid, movible.uid],
                        "posicion": "fondo",
                    }},
                    {"v": clave, "params": {}},
                ], 0,
            )
            self.assertEqual(llamadas, [0])
            self.assertIn(bloqueada, g.state.jugadores[0].linea_defensa)
            self.assertIn(movible, g.state.jugadores[1].castillo)
            self.assertFalse(resultado.get("pendientes"))
        finally:
            EFECTOS.pop(clave, None)

    def test_proteccion_adquirida_durante_seleccion_bloquea_solo_esa_carta(self) -> None:
        g = nueva()
        objetivo_0 = carta(g, zona=Zone.LINEA_DEFENSA, owner=0)
        objetivo_1 = carta(g, zona=Zone.LINEA_DEFENSA, owner=1)
        alternativa_1 = carta(g, zona=Zone.LINEA_ATAQUE, owner=1)
        poner_en_castillo(
            g, 0, n=2, origen="en_juego", a="ambos", posicion="tope",
        )
        self.assertEqual(len(g.elecciones), 1)
        objetivo_0.no_puede_salir_hasta_turno = g.state.turno + 1
        g.aplicar(Action.elegir_cartas((objetivo_0.uid, objetivo_1.uid)))
        self.assertFalse(g.elecciones)
        self.assertIn(objetivo_0, g.state.jugadores[0].linea_defensa)
        self.assertIn(objetivo_1, g.state.jugadores[1].castillo)
        self.assertIn(alternativa_1, g.state.jugadores[1].linea_ataque)

    def test_proteccion_adquirida_durante_orden_bloquea_solo_su_bloque(self) -> None:
        g = nueva()
        protegido = carta(g, zona=Zone.LINEA_DEFENSA, owner=0)
        arma_protegida = carta(
            g, CardType.ARMA, zona=Zone.LINEA_DEFENSA, owner=0,
        )
        legal = carta(g, zona=Zone.LINEA_DEFENSA, owner=1)
        arma_legal = carta(g, CardType.ARMA, zona=Zone.LINEA_DEFENSA, owner=1)
        protegido.armas.append(arma_protegida.uid)
        legal.armas.append(arma_legal.uid)
        res = poner_en_castillo(
            g, 0, n=2, origen="en_juego", a="ambos", posicion="tope",
            seleccion=[protegido.uid, legal.uid],
        )
        self.assertEqual(res["estado"], "pendiente_orden")
        self.assertEqual(g.elecciones[0].jugador, 0)
        g.aplicar(Action.elegir_orden(arma_protegida.uid))
        g.aplicar(Action.elegir_orden(protegido.uid))
        self.assertEqual(g.elecciones[0].jugador, 1)
        legal.no_puede_salir_hasta_turno = g.state.turno + 1
        g.aplicar(Action.elegir_orden(arma_legal.uid))
        g.aplicar(Action.elegir_orden(legal.uid))
        self.assertFalse(g.elecciones)
        self.assertIn(protegido, g.state.jugadores[0].castillo)
        self.assertIn(arma_protegida, g.state.jugadores[0].castillo)
        self.assertIn(legal, g.state.jugadores[1].linea_defensa)
        self.assertIn(arma_legal, g.state.jugadores[1].linea_defensa)

    def test_portador_bloqueado_no_arrastra_y_otro_portador_si(self) -> None:
        g = nueva()
        quieto = carta(g, zona=Zone.LINEA_DEFENSA, owner=0)
        arma_quieta = carta(
            g, CardType.ARMA, zona=Zone.LINEA_DEFENSA, owner=0,
        )
        movil = carta(g, zona=Zone.LINEA_DEFENSA, owner=1)
        arma_movil = carta(
            g, CardType.ARMA, zona=Zone.LINEA_DEFENSA, owner=1,
        )
        quieto.armas.append(arma_quieta.uid)
        movil.armas.append(arma_movil.uid)
        quieto.no_puede_salir_hasta_turno = g.state.turno + 1
        res = poner_en_castillo(
            g, 0, n=2, origen="en_juego", a="ambos", posicion="tope",
            seleccion=[quieto.uid, movil.uid],
        )
        self.assertEqual(res["estado"], "pendiente_orden")
        self.assertEqual(res["arrastradas"], [arma_movil.uid])
        self.assertEqual([b["uid"] for b in res["bloqueadas"]], [quieto.uid])
        g.aplicar(Action.elegir_orden(arma_movil.uid))
        g.aplicar(Action.elegir_orden(movil.uid))
        self.assertIn(quieto, g.state.jugadores[0].linea_defensa)
        self.assertIn(arma_quieta, g.state.jugadores[0].linea_defensa)
        self.assertEqual(quieto.armas, [arma_quieta.uid])
        self.assertIn(movil, g.state.jugadores[1].castillo)
        self.assertIn(arma_movil, g.state.jugadores[1].castillo)
        self.assertFalse(movil.armas)

    def test_invariantes_en_combinaciones_pequenas_de_duenos_armas_y_bloqueos(self) -> None:
        def terminar_orden(g: Game) -> None:
            for _ in range(8):
                if not g.elecciones:
                    return
                eleccion = g.elecciones[0]
                self.assertEqual(eleccion.tipo, TipoEleccion.ORDEN)
                ya = set(eleccion.eleccion_uids)
                siguiente = next(
                    (uid for uid in eleccion.candidatos if uid not in ya), None,
                )
                self.assertIsNotNone(siguiente)
                g.aplicar(Action.elegir_orden(siguiente))
            self.fail("la secuencia de orden no terminó")

        def assert_presencia_unica(
            g: Game, instancias: tuple[CardInst, ...],
            duenos_originales: dict[int, int],
        ) -> None:
            for inst in instancias:
                ubicaciones = [
                    (zona, carta)
                    for jugador in g.state.jugadores for zona in Zone
                    for carta in jugador.zona(zona) if carta.uid == inst.uid
                ]
                self.assertEqual(len(ubicaciones), 1, inst.uid)
                self.assertIs(ubicaciones[0][1], inst, inst.uid)
                self.assertIs(ubicaciones[0][0], inst.zona, inst.uid)
                self.assertEqual(inst.owner, duenos_originales[inst.uid])

        # El controlador selecciona al portador; cada objeto termina en el
        # Castillo de su propio dueño aunque el Arma pertenezca al otro.
        g = nueva()
        portador = carta(
            g, zona=Zone.LINEA_DEFENSA, owner=1, controlador=0,
        )
        arma = carta(
            g, CardType.ARMA, zona=Zone.LINEA_ATAQUE,
            owner=0, controlador=0,
        )
        portador.armas.append(arma.uid)
        conocidas = (portador, arma)
        duenos = {inst.uid: inst.owner for inst in conocidas}
        rng_antes = g.rng.getstate()
        resultado = poner_en_castillo(
            g, 0, n=1, origen="en_juego", a="propio", posicion="tope",
            seleccion=[portador.uid],
        )
        if g.elecciones:
            terminar_orden(g)
        self.assertEqual(portador.zona, Zone.CASTILLO)
        self.assertEqual(arma.zona, Zone.CASTILLO)
        self.assertIn(portador, g.state.jugadores[1].castillo)
        self.assertIn(arma, g.state.jugadores[0].castillo)
        self.assertIsNone(portador.controller)
        self.assertIsNone(arma.controller)
        self.assertNotIn(arma.uid, portador.armas)
        assert_presencia_unica(g, conocidas, duenos)
        self.assertEqual(g.rng.getstate(), rng_antes)
        self.assertEqual(set(resultado["movidas"]), {portador.uid})
        self.assertEqual(set(resultado["arrastradas"]), {arma.uid})

        # Si un portador seleccionado no puede salir, su Arma no acompaña;
        # otro objetivo legal del otro dueño se resuelve en la misma llamada.
        g = nueva()
        quieto = carta(g, zona=Zone.LINEA_DEFENSA, owner=0)
        arma_quieta = carta(
            g, CardType.ARMA, zona=Zone.LINEA_ATAQUE, owner=0,
        )
        legal = carta(g, zona=Zone.LINEA_DEFENSA, owner=1)
        quieto.armas.append(arma_quieta.uid)
        quieto.no_puede_salir_hasta_turno = g.state.turno + 1
        conocidas = (quieto, arma_quieta, legal)
        duenos = {inst.uid: inst.owner for inst in conocidas}
        rng_antes = g.rng.getstate()
        resultado = poner_en_castillo(
            g, 0, n=2, origen="en_juego", a="ambos", posicion="fondo",
            seleccion=[quieto.uid, legal.uid],
        )
        if g.elecciones:
            terminar_orden(g)
        self.assertEqual(quieto.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(arma_quieta.zona, Zone.LINEA_ATAQUE)
        self.assertEqual(quieto.armas, [arma_quieta.uid])
        self.assertEqual(legal.zona, Zone.CASTILLO)
        self.assertIn(legal, g.state.jugadores[1].castillo)
        self.assertEqual(set(resultado["movidas"]), {legal.uid})
        self.assertEqual({b["uid"] for b in resultado["bloqueadas"]},
                         {quieto.uid})
        assert_presencia_unica(g, conocidas, duenos)
        self.assertEqual(g.rng.getstate(), rng_antes)

    def test_filtro_directo_se_revalida_al_completar_orden_pendiente(self) -> None:
        g = nueva()
        portador = carta(g, zona=Zone.LINEA_DEFENSA)
        arma = carta(g, CardType.ARMA, zona=Zone.LINEA_DEFENSA)
        portador.armas.append(arma.uid)
        condicion = {"valida": True}
        llamadas: list[int] = []

        def filtro(definicion, contexto):
            return condicion["valida"] and definicion.tipo is CardType.ALIADO

        def contar(game, jugador, **params):
            llamadas.append(jugador)
            return {"hecho": True}

        EFECTOS["_test_poner_castillo_filtro_exterior"] = contar
        try:
            res = aplicar_programa(
                g,
                [
                    {"v": "poner_en_castillo", "params": {
                        "n": 1, "origen": "en_juego", "a": "propio",
                        "filtro": filtro, "posicion": "tope",
                    }},
                    {"v": "_test_poner_castillo_filtro_exterior", "params": {}},
                ], 0,
            )
            self.assertTrue(res["pendientes"])
            self.assertEqual(g.elecciones[0].tipo, TipoEleccion.ORDEN)
            condicion["valida"] = False
            g.aplicar(Action.elegir_orden(arma.uid))
            g.aplicar(Action.elegir_orden(portador.uid))
            self.assertIn(portador, g.state.jugadores[0].linea_defensa)
            self.assertIn(arma, g.state.jugadores[0].linea_defensa)
            self.assertEqual(llamadas, [])
            self.assertFalse(g.state.log.of_type("mover"))
        finally:
            EFECTOS.pop("_test_poner_castillo_filtro_exterior", None)

    def test_filtro_valido_y_error_interno_se_conservan_al_reanudar_orden(self) -> None:
        for falla in (False, True):
            with self.subTest(falla=falla):
                g = nueva()
                portador = carta(g, zona=Zone.LINEA_DEFENSA)
                arma = carta(g, CardType.ARMA, zona=Zone.LINEA_DEFENSA)
                portador.armas.append(arma.uid)
                estado = {"fallar": False}
                llamadas: list[int] = []

                def filtro(definicion, contexto):
                    if estado["fallar"]:
                        raise ValueError("predicado fallo al reanudar")
                    return definicion.tipo is CardType.ALIADO

                def contar(game, jugador, **params):
                    llamadas.append(jugador)
                    return {"hecho": True}

                clave = "_test_poner_castillo_filtro_orden_ok"
                EFECTOS[clave] = contar
                try:
                    aplicar_programa(
                        g,
                        [
                            {"v": "poner_en_castillo", "params": {
                                "n": 1, "origen": "en_juego", "a": "propio",
                                "filtro": filtro, "posicion": "fondo",
                            }},
                            {"v": clave, "params": {}},
                        ], 0,
                    )
                    estado["fallar"] = falla
                    g.aplicar(Action.elegir_orden(arma.uid))
                    if falla:
                        with self.assertRaisesRegex(RuntimeError,
                                                    str(portador.uid)):
                            g.aplicar(Action.elegir_orden(portador.uid))
                        self.assertIn(portador, g.state.jugadores[0].linea_defensa)
                        self.assertIn(arma, g.state.jugadores[0].linea_defensa)
                        self.assertEqual(llamadas, [])
                        self.assertFalse(g.elecciones)
                    else:
                        g.aplicar(Action.elegir_orden(portador.uid))
                        self.assertIn(portador, g.state.jugadores[0].castillo)
                        self.assertIn(arma, g.state.jugadores[0].castillo)
                        self.assertEqual(llamadas, [0])
                finally:
                    EFECTOS.pop(clave, None)

    def test_filtro_se_conserva_entre_varias_elecciones_de_orden(self) -> None:
        g = nueva()
        portador_0 = carta(g, zona=Zone.LINEA_DEFENSA, owner=0)
        arma_0 = carta(g, CardType.ARMA, zona=Zone.LINEA_DEFENSA, owner=0)
        portador_1 = carta(g, zona=Zone.LINEA_DEFENSA, owner=1)
        arma_1 = carta(g, CardType.ARMA, zona=Zone.LINEA_DEFENSA, owner=1)
        portador_0.armas.append(arma_0.uid)
        portador_1.armas.append(arma_1.uid)
        llamadas: list[int] = []

        def filtro(definicion, contexto):
            return definicion.tipo is CardType.ALIADO

        def contar(game, jugador, **params):
            llamadas.append(jugador)
            return {"hecho": True}

        clave = "_test_poner_castillo_varias_elecciones"
        EFECTOS[clave] = contar
        try:
            aplicar_programa(
                g,
                [
                    {"v": "poner_en_castillo", "params": {
                        "n": 2, "origen": "en_juego", "a": "ambos",
                        "filtro": filtro, "posicion": "tope",
                    }},
                    {"v": clave, "params": {}},
                ], 0,
            )
            g.aplicar(Action.elegir_orden(arma_0.uid))
            g.aplicar(Action.elegir_orden(portador_0.uid))
            self.assertEqual(len(g.elecciones), 1)
            self.assertEqual(llamadas, [])
            g.aplicar(Action.elegir_orden(arma_1.uid))
            g.aplicar(Action.elegir_orden(portador_1.uid))
            self.assertIn(portador_0, g.state.jugadores[0].castillo)
            self.assertIn(arma_0, g.state.jugadores[0].castillo)
            self.assertIn(portador_1, g.state.jugadores[1].castillo)
            self.assertIn(arma_1, g.state.jugadores[1].castillo)
            self.assertEqual(llamadas, [0])
        finally:
            EFECTOS.pop(clave, None)

    def test_filtro_que_cambia_entre_elecciones_rechaza_todo_el_plan(self) -> None:
        g = nueva()
        portador_0 = carta(g, zona=Zone.LINEA_DEFENSA, owner=0)
        arma_0 = carta(g, CardType.ARMA, zona=Zone.LINEA_DEFENSA, owner=0)
        portador_1 = carta(g, zona=Zone.LINEA_DEFENSA, owner=1)
        arma_1 = carta(g, CardType.ARMA, zona=Zone.LINEA_DEFENSA, owner=1)
        portador_0.armas.append(arma_0.uid)
        portador_1.armas.append(arma_1.uid)
        condicion = {"valida": True}
        llamadas: list[int] = []

        def filtro(definicion, contexto):
            return (condicion["valida"]
                    and definicion.tipo is CardType.ALIADO)

        def contar(game, jugador, **params):
            llamadas.append(jugador)
            return {"hecho": True}

        clave = "_test_poner_castillo_filtro_revalidar_entre_ordenes"
        EFECTOS[clave] = contar
        try:
            aplicar_programa(
                g,
                [
                    {"v": "poner_en_castillo", "params": {
                        "n": 2, "origen": "en_juego", "a": "ambos",
                        "filtro": filtro, "posicion": "tope",
                    }},
                    {"v": clave, "params": {}},
                ], 0,
            )
            g.aplicar(Action.elegir_orden(arma_0.uid))
            g.aplicar(Action.elegir_orden(portador_0.uid))
            self.assertEqual(len(g.elecciones), 1)
            condicion["valida"] = False
            g.aplicar(Action.elegir_orden(arma_1.uid))
            g.aplicar(Action.elegir_orden(portador_1.uid))
            for inst in (portador_0, arma_0, portador_1, arma_1):
                self.assertIn(inst, g.state.jugadores[inst.owner].linea_defensa)
            self.assertEqual(llamadas, [])
            self.assertFalse(g.state.log.of_type("mover"))
            self.assertFalse(g.elecciones)
        finally:
            EFECTOS.pop(clave, None)

    def test_actor_delegado_decide_y_controlador_se_conserva(self) -> None:
        g = nueva()
        primera = carta(g, owner=0, tenedor=1)
        segunda = carta(g, owner=0, tenedor=1)
        res = poner_en_castillo(
            g, 0, n=1, origen="mano", a="rival", actor=1,
            posicion="tope",
        )
        pendiente = g.elecciones[0]
        self.assertEqual(res["estado"], "pendiente_seleccion")
        self.assertEqual(pendiente.jugador, 1)
        self.assertEqual(pendiente.jugador_programa, 0)
        g.aplicar(Action.elegir_cartas((segunda.uid,)))
        self.assertIn(segunda, g.state.jugadores[0].castillo)
        self.assertIn(primera, g.state.jugadores[1].mano)

    def test_dos_objetivos_en_castillos_distintos_se_resuelven_en_un_plan(self) -> None:
        g = nueva()
        vieja_0 = carta(g, zona=Zone.CASTILLO, owner=0)
        vieja_1 = carta(g, zona=Zone.CASTILLO, owner=1)
        directo_0 = carta(g, zona=Zone.LINEA_DEFENSA, owner=0)
        directo_1 = carta(g, zona=Zone.LINEA_DEFENSA, owner=1)
        res = poner_en_castillo(
            g, 0, n=2, origen="en_juego", a="ambos", posicion="tope",
            seleccion=[directo_0.uid, directo_1.uid],
        )
        self.assertEqual(set(res["movidas"]), {directo_0.uid, directo_1.uid})
        self.assertEqual(list(g.state.jugadores[0].castillo),
                         [directo_0, vieja_0])
        self.assertEqual(list(g.state.jugadores[1].castillo),
                         [directo_1, vieja_1])
        self.assertFalse(g.state.log.of_type("barajar_castillo"))

    def test_arma_directa_y_arrastrada_no_se_mueve_dos_veces(self) -> None:
        g = nueva()
        portador = carta(
            g, CardType.ALIADO, zona=Zone.LINEA_DEFENSA, owner=0,
            controlador=0,
        )
        arma = carta(
            g, CardType.ARMA, zona=Zone.LINEA_DEFENSA, owner=1,
            controlador=0,
        )
        portador.armas.append(arma.uid)
        res = poner_en_castillo(
            g, 0, n=2, origen="en_juego", a="propio", posicion="fondo",
            seleccion=[portador.uid, arma.uid],
        )
        self.assertEqual(set(res["movidas"]), {portador.uid, arma.uid})
        self.assertEqual(res["arrastradas"], [])
        movimientos = [e for e in g.state.log.of_type("mover")
                       if e.datos.get("carta") in {portador.uid, arma.uid}]
        self.assertEqual(len(movimientos), 2)
        self.assertIn(portador, g.state.jugadores[0].castillo)
        self.assertIn(arma, g.state.jugadores[1].castillo)

    def test_varios_directos_del_mismo_castillo_abren_orden_privado(self) -> None:
        g = nueva()
        primero = carta(g, zona=Zone.MANO, owner=0)
        segundo = carta(g, zona=Zone.MANO, owner=0)
        res = poner_en_castillo(
            g, 0, n=2, origen="mano", a="propio", filtro="aliado",
            seleccion=[primero.uid, segundo.uid], posicion="tope",
        )
        self.assertEqual(res["estado"], "pendiente_orden")
        self.assertEqual(g.elecciones[0].jugador, 0)
        self.assertEqual(set(g.elecciones[0].candidatos),
                         {primero.uid, segundo.uid})
        self.assertEqual(len(g.state.log.of_type("mostrar_carta")), 2)
        self.assertIn(primero, g.state.jugadores[0].mano)
        self.assertIn(segundo, g.state.jugadores[0].mano)
        self.assertFalse(g.state.log.of_type("mover"))

    def test_tercera_etapa_confirma_orden_directo_antes_de_intercalar_armas(self) -> None:
        g = nueva()
        x = carta(g, CardType.ALIADO, zona=Zone.LINEA_DEFENSA,
                  owner=1, controlador=1)
        y = carta(g, CardType.ALIADO, zona=Zone.LINEA_ATAQUE,
                  owner=1, controlador=1)
        w = carta(g, CardType.ARMA, zona=Zone.LINEA_DEFENSA,
                  owner=1, controlador=1)
        x.armas.append(w.uid)

        res = poner_en_castillo(
            g, 0, n=2, origen="en_juego", a="rival", posicion="tope",
            seleccion=[x.uid, y.uid], actor=0,
        )

        self.assertEqual(res["estado"], "pendiente_orden")
        self.assertEqual(len(g.elecciones), 1)
        self.assertEqual(g.elecciones[0].jugador, 0)
        self.assertEqual(set(g.elecciones[0].candidatos), {x.uid, y.uid})

    def test_cambio_de_copia_durante_eleccion_no_se_reemplaza(self) -> None:
        g = nueva()
        elegida = carta(g, zona=Zone.LINEA_DEFENSA)
        alternativa = carta(g, zona=Zone.LINEA_ATAQUE)
        res = poner_en_castillo(
            g, 0, n=1, origen="en_juego", a="propio", posicion="tope",
        )
        self.assertEqual(res["estado"], "pendiente_seleccion")
        g.state.mover(elegida, Zone.MANO, razon="prueba_cambio_copia")
        g.state.mover(elegida, Zone.LINEA_DEFENSA, controlador=0,
                      razon="prueba_reentrada_copia")
        g.aplicar(Action.elegir_cartas((elegida.uid,)))
        self.assertFalse(g.elecciones)
        self.assertIn(elegida, g.state.jugadores[0].linea_defensa)
        self.assertIn(alternativa, g.state.jugadores[0].linea_ataque)
        self.assertNotIn(elegida, g.state.jugadores[0].castillo)
        self.assertNotIn(alternativa, g.state.jugadores[0].castillo)

    def test_cambio_de_copia_del_arma_arrastrada_durante_seleccion(self) -> None:
        g = nueva()
        portador = carta(g, CardType.ALIADO, zona=Zone.LINEA_DEFENSA)
        arma = carta(g, CardType.ARMA, zona=Zone.LINEA_DEFENSA)
        alternativa = carta(g, zona=Zone.LINEA_ATAQUE)
        portador.armas.append(arma.uid)
        identidad_arma = g.state.identidad_copia(arma)
        res = poner_en_castillo(
            g, 0, n=1, origen="en_juego", a="propio", posicion="tope",
        )
        self.assertEqual(res["estado"], "pendiente_seleccion")
        g.state.mover(arma, Zone.MANO, razon="prueba_cambio_copia_arma")
        g.state.mover(arma, Zone.LINEA_DEFENSA, controlador=0,
                      razon="prueba_reentrada_copia_arma")
        portador.armas.append(arma.uid)
        self.assertNotEqual(arma.identidad_copia, identidad_arma)
        g.aplicar(Action.elegir_cartas((portador.uid,)))
        self.assertFalse(g.elecciones)
        self.assertIn(portador, g.state.jugadores[0].linea_defensa)
        self.assertIn(arma, g.state.jugadores[0].linea_defensa)
        self.assertIn(alternativa, g.state.jugadores[0].linea_ataque)
        self.assertNotIn(portador, g.state.jugadores[0].castillo)
        self.assertNotIn(arma, g.state.jugadores[0].castillo)

    def test_proteccion_adquirida_durante_eleccion_no_mueve_ni_sustituye(self) -> None:
        g = nueva()
        protegida = carta(g, zona=Zone.LINEA_DEFENSA)
        alternativa = carta(g, zona=Zone.LINEA_ATAQUE)
        poner_en_castillo(
            g, 0, n=1, origen="en_juego", a="propio", posicion="tope",
        )
        protegida.jugandose = True
        g.aplicar(Action.elegir_cartas((protegida.uid,)))
        self.assertFalse(g.elecciones)
        self.assertIn(protegida, g.state.jugadores[0].linea_defensa)
        self.assertIn(alternativa, g.state.jugadores[0].linea_ataque)
        self.assertNotIn(alternativa, g.state.jugadores[0].castillo)

    def test_programa_exterior_espera_la_eleccion_y_se_ejecuta_una_vez(self) -> None:
        g = nueva()
        primera = carta(g, zona=Zone.LINEA_DEFENSA)
        segunda = carta(g, zona=Zone.LINEA_ATAQUE)
        llamadas: list[int] = []

        def contar(game, jugador, **params):
            llamadas.append(jugador)
            return {"hecho": True}

        EFECTOS["_test_poner_castillo_contar"] = contar
        try:
            res = aplicar_programa(
                g,
                [
                    {"v": "poner_en_castillo", "params": {
                        "n": 1, "origen": "en_juego", "a": "propio",
                        "posicion": "fondo",
                    }},
                    {"v": "_test_poner_castillo_contar", "params": {}},
                ], 0,
            )
            self.assertTrue(res["pendientes"])
            self.assertEqual(llamadas, [])
            g.aplicar(Action.elegir_cartas((segunda.uid,)))
            self.assertEqual(llamadas, [0])
            self.assertIn(segunda, g.state.jugadores[0].castillo)
            self.assertIn(primera, g.state.jugadores[0].linea_defensa)
        finally:
            EFECTOS.pop("_test_poner_castillo_contar", None)


if __name__ == "__main__":
    unittest.main(verbosity=2)
