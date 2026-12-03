"""Auditoría de cantidad, destinatarios, costes y disparadores de Descartar."""

from __future__ import annotations

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo
from myl.engine import Action, CardDb, CardInst, CardType, Game, Zone
from myl.engine.costes import Coste, CosteNoPagable, pagar_accion, puede_pagar_accion
from myl.engine.efectos import aplicar_programa, descartar
from myl.engine.game import GameError
from myl.engine.timing import TP


DB = CardDb.load()


def nueva(seed: int = 9137) -> Game:
    g = Game(
        [construir_mazo(DB, seed=seed, nombre="A"),
         construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 13, nombres=("A", "B"),
    )
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    # Cada caso construye su propia Mano. Conservamos esas cartas en el
    # Cementerio de prueba para no dejarlas huérfanas al reiniciar el tablero.
    for jugador in range(2):
        for carta in list(g.state.jugadores[jugador].mano):
            g.state.mover(carta, Zone.CEMENTERIO, razon="limpieza_tablero_prueba")
    g.state.turno = max(2, g.state.turno)
    g.state.turno_de = g.state.activo
    g.state.inactivo = g.rival(g.state.activo)
    g.state.tp = TP.VIGILIA_LIBRE
    return g


def definicion(numero: str):
    normalizado = numero.lstrip("0")
    return next(d for d in DB.all() if d.numero.lstrip("0") == normalizado)


def poner(g: Game, jugador: int, numero: str, zona: Zone,
          *, controlador: int | None = None) -> CardInst:
    d = definicion(numero)
    c = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
        controller=controlador if zona.en_juego else None,
        zona=zona, texto_flags=d.texto_flags,
    )
    tenedor = c.controller if zona.en_juego and c.controller is not None else jugador
    g.state.jugadores[tenedor].zona(zona).append(c)
    return c


def poner_castillo(g: Game, jugador: int, cantidad: int = 10) -> list[CardInst]:
    p = g.state.jugadores[jugador]
    p.castillo.clear()
    d = definicion("011")
    cartas = [CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador, controller=None,
        zona=Zone.CASTILLO, texto_flags=d.texto_flags,
    ) for _ in range(cantidad)]
    p.castillo.extend(cartas)
    return cartas


def ally_source(g: Game, jugador: int = 0) -> CardInst:
    d = next(d for d in DB.by_type(CardType.ALIADO)
             if d.numero.lstrip("0") not in {"9", "27"})
    c = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
        controller=jugador, zona=Zone.LINEA_DEFENSA,
        texto_flags=d.texto_flags,
    )
    g.state.jugadores[jugador].linea_defensa.append(c)
    return c


def zone_uids(g: Game) -> tuple[tuple[int, ...], ...]:
    return tuple(tuple(c.uid for c in j.todas()) for j in g.state.jugadores)


def eventos(g: Game, tipo: str):
    return [e for e in g.state.log.events if e.tipo == tipo]


class AuditoriaDescartar(unittest.TestCase):
    def test_cero_es_no_op_sin_azar_eleccion_log_o_rng(self):
        for al_azar in (False, True):
            with self.subTest(al_azar=al_azar):
                g = nueva()
                cartas = [poner(g, 0, "009", Zone.MANO),
                          poner(g, 0, "027", Zone.MANO)]
                zonas_antes = zone_uids(g)
                log_antes = len(g.state.log.events)
                rng_antes = g.rng.getstate()

                self.assertEqual(descartar(g, 0, n=0, al_azar=al_azar), [])

                self.assertEqual(zone_uids(g), zonas_antes)
                self.assertFalse(g.elecciones)
                self.assertEqual(len(g.state.log.events), log_antes)
                self.assertEqual(g.rng.getstate(), rng_antes)
                self.assertFalse(eventos(g, "carta_descartada"))
                self.assertTrue(all(c.zona is Zone.MANO for c in cartas))

    def test_cantidades_invalidas_no_mutan_estado_log_ni_rng(self):
        for n, error in ((-1, ValueError), (True, TypeError), (False, TypeError),
                         (1.0, TypeError), ("1", TypeError)):
            with self.subTest(n=n):
                g = nueva()
                poner(g, 0, "009", Zone.MANO)
                zonas_antes = zone_uids(g)
                log_antes = len(g.state.log.events)
                rng_antes = g.rng.getstate()
                with self.assertRaises(error):
                    descartar(g, 0, n=n, al_azar=True)
                self.assertEqual(zone_uids(g), zonas_antes)
                self.assertEqual(len(g.state.log.events), log_antes)
                self.assertEqual(g.rng.getstate(), rng_antes)
                self.assertFalse(g.elecciones)

    def test_destinatario_rival_usa_su_mano_y_privacidad_de_eleccion(self):
        g = nueva()
        propias = [poner(g, 0, "009", Zone.MANO),
                   poner(g, 0, "027", Zone.MANO)]
        rivales = [poner(g, 1, "009", Zone.MANO),
                   poner(g, 1, "027", Zone.MANO)]

        resultado = aplicar_programa(g, [{"v": "descartar", "params": {
            "n": 1, "a": "rival",
        }}], 0)

        self.assertTrue(resultado["pendientes"])
        self.assertEqual(g.elecciones[0].jugador, 1)
        self.assertEqual(g.elecciones[0].jugador_programa, 0)
        g.aplicar(Action.elegir_cartas([rivales[1].uid]))
        self.assertEqual(rivales[1].zona, Zone.CEMENTERIO)
        self.assertEqual(rivales[0].zona, Zone.MANO)
        self.assertTrue(all(c.zona is Zone.MANO for c in propias))
        self.assertEqual(eventos(g, "carta_descartada")[-1].jugador, 1)


    def test_cada_jugador_respeta_d17_y_reanuda_con_controlador_original(self):
        g = nueva()
        g.state.turno_de = 1
        g.state.activo = 1
        g.state.inactivo = 0
        manos = {
            j: [poner(g, j, "009", Zone.MANO),
                poner(g, j, "027", Zone.MANO)]
            for j in (0, 1)
        }
        castillo_p0 = poner_castillo(g, 0)
        robos_antes = len(eventos(g, "robar"))
        programa = [
            {"v": "descartar", "params": {"n": 1, "a": "cada_jugador"}},
            {"v": "robar", "params": {"n": 1}},
        ]

        aplicar_programa(g, programa, 0)
        self.assertEqual(g.elecciones[0].jugador, 1)
        self.assertEqual(g.elecciones[0].jugador_programa, 0)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)
        self.assertEqual(len(g.state.jugadores[1].mano), 2)
        self.assertEqual(len(g.state.jugadores[0].castillo), len(castillo_p0))

        g.aplicar(Action.elegir_cartas([manos[1][0].uid]))
        self.assertEqual(g.elecciones[0].jugador, 0)
        self.assertEqual(g.elecciones[0].jugador_programa, 0)
        self.assertEqual(len(eventos(g, "carta_descartada")), 1)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)
        self.assertEqual(len(g.state.jugadores[0].castillo), len(castillo_p0))

        g.aplicar(Action.elegir_cartas([manos[0][1].uid]))
        self.assertFalse(g.elecciones)
        self.assertEqual([c for c in g.state.jugadores[0].mano
                          if c.uid == castillo_p0[0].uid], [castillo_p0[0]])
        self.assertEqual(castillo_p0[0].zona, Zone.MANO)
        self.assertEqual(castillo_p0[0].owner, 0)
        self.assertEqual(len(eventos(g, "carta_descartada")), 2)
        self.assertEqual(len(eventos(g, "robar")) - robos_antes, 1)

    def test_cada_jugador_espera_eleccion_abierta_por_un_disparador(self):
        from myl.engine.triggers import Disparador

        g = nueva()
        g.state.turno_de = g.state.activo = 1
        g.state.inactivo = 0
        manos = {
            j: [poner(g, j, "025", Zone.MANO),
                poner(g, j, "045", Zone.MANO)]
            for j in (0, 1)
        }
        fuente = ally_source(g, 0)
        otro_permanente = ally_source(g, 0)
        g.registro.registrar(fuente.uid, Disparador(
            evento="descarte", clave="prueba:eleccion_en_disparador", verbos=[],
            # ECL-011 P2: el fixture se dispara por cada descarte; sin el
            # marcador explicito el defecto de DAR 7.5 lo limitaria a uno.
            params={"una_vez_por_turno": False, "programa": [{
                "v": "barajar", "params": {"n": 1, "objetivo": "en_juego"},
            }]},
        ))
        castillo_p0 = poner_castillo(g, 0)
        robos_antes = len(eventos(g, "robar"))
        aplicar_programa(g, [
            {"v": "descartar", "params": {
                "n": 1, "a": "cada_jugador",
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0, fuente=fuente)

        self.assertEqual(g.elecciones[0].jugador, 1)
        g.aplicar(Action.elegir_cartas([manos[1][0].uid]))
        # ECL-017 Q1: las observadoras nacidas de los descartes se declaran al
        # terminar el efecto completo (ambos descartes y el Robar exterior),
        # no al terminar el descarte de cada destinatario.
        self.assertEqual(g.elecciones[0].jugador, 0)
        self.assertEqual(g.elecciones[0].clave, "descartar:0")
        self.assertTrue(all(c.zona is Zone.MANO for c in manos[0]))
        self.assertEqual(len(eventos(g, "robar")) - robos_antes, 0)
        self.assertTrue(all(c.zona is Zone.CASTILLO for c in castillo_p0))

        g.aplicar(Action.elegir_cartas([manos[0][1].uid]))
        # El efecto ya terminó (el Robar corrió) y recién ahora se declara la
        # observadora, que abre su propia decisión por el primer descarte.
        self.assertEqual(len(eventos(g, "robar")) - robos_antes, 1)
        # Bloque único (F3_bloque_unico): las dos observadoras nacidas del
        # mismo efecto son del mismo jugador y piden una sola ORDEN.
        self.assertEqual(g.elecciones[0].jugador, 0)
        self.assertEqual(g.elecciones[0].clave, "descarte:orden_entrada:P0")
        while g.elecciones[0].clave == "descarte:orden_entrada:P0":
            e = g.elecciones[0]
            g.aplicar(Action.elegir_orden(
                next(u for u in e.candidatos if u not in e.eleccion_uids)))
        self.assertEqual(g.elecciones[0].jugador, 0)
        self.assertEqual(g.elecciones[0].clave, "barajar_en_juego:0")

        g.aplicar(Action.elegir_cartas([otro_permanente.uid]))
        # El mismo observador vuelve a dispararse por el segundo descarte y
        # abre otra elección.
        self.assertEqual(g.elecciones[0].clave, "barajar_en_juego:0")
        segundo_objetivo = next(
            uid for uid in g.elecciones[0].candidatos
            if uid != otro_permanente.uid
        )
        g.aplicar(Action.elegir_cartas([segundo_objetivo]))
        self.assertFalse(g.elecciones)
        self.assertEqual(manos[1][0].zona, Zone.CEMENTERIO)
        self.assertEqual(manos[0][1].zona, Zone.CEMENTERIO)
        self.assertEqual(len(eventos(g, "robar")) - robos_antes, 1)
        robada_uid = eventos(g, "robar")[-1].datos["cartas"][-1]
        robada = next(c for p in g.state.jugadores for c in p.todas()
                      if c.uid == robada_uid)
        self.assertEqual(robada.owner, 0)
        self.assertIs(robada.zona, Zone.MANO)

    def test_derrota_durante_disparador_detiene_destinatarios_y_pasos_posteriores(self):
        g = nueva()
        g.state.turno_de = g.state.activo = 1
        g.state.inactivo = 0
        satanas = poner(g, 1, "009", Zone.MANO)
        otra_p1 = poner(g, 1, "027", Zone.MANO)
        manos_p0 = [poner(g, 0, "009", Zone.MANO),
                    poner(g, 0, "027", Zone.MANO)]
        fuente = ally_source(g, 0)
        poner_castillo(g, 1, 3)
        castillo_p0 = poner_castillo(g, 0, 10)
        robos_antes = len(eventos(g, "robar"))

        aplicar_programa(g, [
            {"v": "descartar", "params": {
                "n": 1, "a": "cada_jugador",
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0, fuente=fuente)
        self.assertEqual(g.elecciones[0].jugador, 1)
        g.aplicar(Action.elegir_cartas([satanas.uid]))

        # ECL-017 Q1: Satanás se declara al terminar el efecto completo, así
        # que P0 aún descarta y el Robar exterior corre antes de la derrota.
        self.assertIsNone(g.state.ganador)
        self.assertEqual(g.elecciones[0].jugador, 0)
        g.aplicar(Action.elegir_cartas([manos_p0[1].uid]))

        self.assertEqual(g.state.ganador, 0)
        self.assertEqual(satanas.zona, Zone.CEMENTERIO)
        self.assertIs(otra_p1.zona, Zone.MANO)
        self.assertEqual(manos_p0[1].zona, Zone.CEMENTERIO)
        self.assertEqual(len(eventos(g, "robar")) - robos_antes, 1)
        self.assertFalse(g.elecciones)

    def test_hasta_aliases_y_destinatario_desconocido(self):
        aliases = ("controlador", "propio", "tu", "rival", "oponente",
                   "cada_jugador", "ambos")
        for destino in aliases:
            with self.subTest(destino=destino):
                g = nueva()
                for j in (0, 1):
                    poner(g, j, "009", Zone.MANO)
                    poner(g, j, "027", Zone.MANO)
                descartar(g, 0, 1, a=destino)
                self.assertTrue(g.elecciones)
                selector = g.elecciones[0].jugador
                self.assertIn(selector, (0, 1))

        g = nueva()
        poner(g, 0, "009", Zone.MANO)
        antes = (zone_uids(g), len(g.state.log.events), g.rng.getstate())
        with self.assertRaises(ValueError):
            descartar(g, 0, 1, a="inexistente")
        self.assertEqual((zone_uids(g), len(g.state.log.events), g.rng.getstate()), antes)

    def test_filtro_y_escasez_se_demuestran_por_cada_mano(self):
        g = nueva()
        manos = {}
        for jugador in (0, 1):
            manos[jugador] = [poner(g, jugador, "009", Zone.MANO),
                              poner(g, jugador, "025", Zone.MANO)]

        descartar(g, 0, 2, filtro="aliado", a="cada_jugador")

        demostraciones = eventos(g, "mostrar_carta")
        self.assertEqual({e.datos["uid"] for e in demostraciones},
                         {c.uid for cartas in manos.values() for c in cartas})
        self.assertEqual(len(eventos(g, "carta_descartada")), 2)
        for jugador in (0, 1):
            self.assertEqual(sum(c.zona is Zone.CEMENTERIO
                                 for c in manos[jugador]), 1)

    def test_al_azar_no_repite_y_no_abre_eleccion(self):
        g = nueva()
        cartas = [poner(g, 0, "009", Zone.MANO) for _ in range(5)]
        resultado = descartar(g, 0, 3, al_azar=True)
        self.assertEqual(len(resultado), 3)
        self.assertEqual(len(set(resultado)), 3)
        self.assertFalse(g.elecciones)
        self.assertEqual({c.uid for c in cartas if c.zona is Zone.CEMENTERIO},
                         set(resultado))

    def test_coste_respeta_uid_y_rechaza_ambiguedad_sin_rng(self):
        g = nueva()
        propias = [poner(g, 0, "009", Zone.MANO),
                   poner(g, 0, "027", Zone.MANO)]
        coste = Coste(accion="descartar", n=1, seleccion=(propias[1].uid,))
        resultado = pagar_accion(g, 0, coste)
        self.assertEqual(resultado.cartas, [propias[1].uid])
        self.assertEqual(propias[0].zona, Zone.MANO)
        self.assertEqual(propias[1].zona, Zone.CEMENTERIO)

        g = nueva()
        cartas = [poner(g, 0, "009", Zone.MANO),
                  poner(g, 0, "027", Zone.MANO)]
        rng_antes = g.rng.getstate()
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, 0, Coste(oro=1, accion="descartar", n=1))
        self.assertEqual(g.rng.getstate(), rng_antes)
        self.assertEqual([c.zona for c in cartas], [Zone.MANO, Zone.MANO])
        self.assertFalse(eventos(g, "coste_accion"))

    def test_coste_rechaza_uid_ausente_duplicados_y_filtro_invalido_sin_cobrar(self):
        g = nueva()
        oro = g.state.oro_de_prueba(0)
        cartas = [poner(g, 0, "009", Zone.MANO),
                  poner(g, 0, "027", Zone.MANO)]
        casos = (
            Coste(oro=1, accion="descartar", n=1, seleccion=(999999,)),
            Coste(oro=1, accion="descartar", n=2,
                  seleccion=(cartas[0].uid, cartas[0].uid)),
            Coste(oro=1, accion="descartar", n=1,
                  seleccion=(cartas[0].uid,), filtro="filtro_inexistente"),
        )
        for coste in casos:
            with self.subTest(coste=coste):
                snapshot = (zone_uids(g), len(g.state.log.events), g.rng.getstate())
                with self.assertRaises(CosteNoPagable):
                    pagar_accion(g, 0, coste)
                self.assertEqual(oro.zona, Zone.RESERVA_ORO)
                self.assertEqual((zone_uids(g), len(g.state.log.events),
                                  g.rng.getstate()), snapshot)

    def test_coste_filtro_rechaza_uid_que_no_lo_cumple_sin_cobrar(self):
        g = nueva()
        oro = g.state.oro_de_prueba(0)
        aliado = poner(g, 0, "009", Zone.MANO)
        oro_mano = poner(g, 0, "025", Zone.MANO)
        coste = Coste(oro=1, accion="descartar", n=1, filtro="oro",
                      seleccion=(aliado.uid,))
        antes = (zone_uids(g), len(g.state.log.events), g.rng.getstate())

        self.assertFalse(puede_pagar_accion(g, 0, coste)[0])
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, 0, coste)

        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertIs(oro_mano.zona, Zone.MANO)
        self.assertEqual((zone_uids(g), len(g.state.log.events), g.rng.getstate()), antes)

    def test_coste_descartar_restringe_zona_en_consulta_y_pago(self):
        g = nueva()
        mesa = poner(g, 0, "009", Zone.LINEA_DEFENSA, controlador=0)
        coste = Coste(oro=1, accion="descartar", n=1,
                      zona=Zone.LINEA_DEFENSA, seleccion=(mesa.uid,))
        self.assertFalse(puede_pagar_accion(g, 0, coste)[0])
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, 0, coste)
        self.assertEqual(mesa.zona, Zone.LINEA_DEFENSA)
        self.assertFalse(eventos(g, "coste_accion"))

    def test_consulta_coste_es_pura_y_requiere_seleccion_legal(self):
        g = nueva()
        cartas = [poner(g, 0, "009", Zone.MANO),
                  poner(g, 0, "011", Zone.MANO)]
        coste = Coste(accion="descartar", n=1)
        antes = (zone_uids(g), len(g.state.log.events), g.rng.getstate(),
                 len(g.elecciones))
        respuestas = [puede_pagar_accion(g, 0, coste) for _ in range(5)]
        self.assertTrue(all(r[0] for r in respuestas))
        self.assertEqual((zone_uids(g), len(g.state.log.events), g.rng.getstate(),
                          len(g.elecciones)), antes)

        mala = Coste(accion="descartar", n=1, seleccion=(999999,))
        self.assertFalse(puede_pagar_accion(g, 0, mala)[0])
        exacta = Coste(accion="descartar", n=2,
                       seleccion=(cartas[0].uid, cartas[1].uid))
        self.assertTrue(puede_pagar_accion(g, 0, exacta)[0])

    def test_seleccion_parcial_de_mano_no_se_publica_antes_del_movimiento(self):
        g = nueva()
        cartas = [poner(g, 0, "009", Zone.MANO) for _ in range(3)]
        cantidad_eventos_antes = len(g.state.log.events)
        aplicar_programa(g, [{"v": "descartar", "params": {"n": 2}}], 0)
        self.assertTrue(g.elecciones[0].privada)
        g.aplicar(Action.elegir_cartas([cartas[0].uid]))

        parcial = eventos(g, "eleccion_parcial")[-1]
        self.assertIn(cartas[0].uid, parcial.datos["elegidas"])
        import json

        parcial_publico = json.loads(g.state.log.to_json_publico())
        parcial_p1 = json.loads(g.state.log.to_json_para(1))
        parcial_p0 = json.loads(g.state.log.to_json_para(0))
        self.assertFalse(any(e["tipo"] == "eleccion_parcial"
                             for e in parcial_publico + parcial_p1))
        parcial_propio = next(e for e in parcial_p0
                              if e["tipo"] == "eleccion_parcial")
        self.assertEqual(parcial_propio["elegidas"], [cartas[0].uid])
        self.assertEqual(cartas[0].zona, Zone.MANO)

        g.aplicar(Action.elegir_cartas([cartas[0].uid, cartas[1].uid]))
        self.assertEqual(cartas[0].zona, Zone.CEMENTERIO)
        self.assertEqual(cartas[1].zona, Zone.CEMENTERIO)
        nuevos_publicos = json.loads(g.state.log.to_json_publico())
        desde = nuevos_publicos[-(len(g.state.log.events) - cantidad_eventos_antes):]
        nuevas_identidades = {
            e.get("carta") for e in desde if e["tipo"] == "mover"
        }
        self.assertTrue({cartas[0].uid, cartas[1].uid}.issubset(nuevas_identidades))
        self.assertEqual(len(eventos(g, "carta_descartada")), 1)

    def test_satanas_se_activa_al_descartarse_a_si_mismo_por_aliado(self):
        g = nueva()
        satanas = poner(g, 0, "009", Zone.MANO)
        fuente = ally_source(g, 0)
        poner_castillo(g, 0)
        poner_castillo(g, 1)

        descartadas = descartar(g, 0, 1, fuente=fuente)

        self.assertEqual(descartadas, [satanas.uid])
        self.assertEqual(satanas.zona, Zone.CEMENTERIO)
        disparos = [e for e in eventos(g, "descarte_dispara")
                    if e.datos.get("carta") == satanas.uid]
        self.assertEqual(len(disparos), 1)
        self.assertEqual(disparos[0].datos["fuente_tipo"], CardType.ALIADO.value)
        self.assertEqual([len(g.state.jugadores[j].castillo) for j in (0, 1)],
                         [7, 7])

    def test_satanas_no_se_activa_al_descartar_otra_carta_de_la_mano(self):
        g = nueva()
        satanas = poner(g, 0, "009", Zone.MANO)
        otra = poner(g, 0, "011", Zone.MANO)
        fuente = ally_source(g, 0)
        castillos = [poner_castillo(g, j) for j in (0, 1)]

        descartar(g, 0, 1, fuente=fuente)
        g.aplicar(Action.elegir_cartas([otra.uid]))

        self.assertEqual(otra.zona, Zone.CEMENTERIO)
        self.assertEqual(satanas.zona, Zone.MANO)
        self.assertFalse(eventos(g, "descarte_dispara"))
        self.assertEqual([len(g.state.jugadores[j].castillo) for j in (0, 1)],
                         [len(castillos[j]) for j in (0, 1)])

    def test_satanas_no_se_activa_por_causa_coste_sin_fuente_aliado(self):
        g = nueva()
        satanas = poner(g, 0, "009", Zone.MANO)
        carta = poner(g, 0, "011", Zone.MANO)
        castillos = [poner_castillo(g, j) for j in (0, 1)]

        descartar(g, 0, 1, origen="coste")
        g.aplicar(Action.elegir_cartas([satanas.uid]))

        self.assertEqual(satanas.zona, Zone.CEMENTERIO)
        self.assertEqual(carta.zona, Zone.MANO)
        self.assertFalse(eventos(g, "descarte_dispara"))
        self.assertEqual([len(g.state.jugadores[j].castillo) for j in (0, 1)],
                         [len(castillos[j]) for j in (0, 1)])

    def test_satanas_no_se_activa_por_descartar_otra_carta_con_fuente_no_aliado(self):
        g = nueva()
        satanas = poner(g, 0, "009", Zone.MANO)
        otra = poner(g, 0, "011", Zone.MANO)
        fuente = poner(g, 0, "011", Zone.RESERVA_ORO, controlador=0)
        castillos = [poner_castillo(g, j) for j in (0, 1)]

        descartar(g, 0, 1, fuente=fuente)
        g.aplicar(Action.elegir_cartas([otra.uid]))

        self.assertEqual(otra.zona, Zone.CEMENTERIO)
        self.assertEqual(satanas.zona, Zone.MANO)
        self.assertFalse(eventos(g, "descarte_dispara"))
        self.assertEqual([len(g.state.jugadores[j].castillo) for j in (0, 1)],
                         [len(castillos[j]) for j in (0, 1)])

    def test_satanas_no_se_activa_por_limite_de_mano(self):
        g = nueva()
        g.state.turno_de = g.state.activo = 0
        g.state.inactivo = 1
        g.state.tp = TP.DESCARTE_POR_LIMITE
        satanas = poner(g, 0, "009", Zone.MANO)
        relleno = [poner(g, 0, "011", Zone.MANO) for _ in range(8)]
        castillos = [poner_castillo(g, j) for j in (0, 1)]

        g.aplicar(Action.descartar([satanas.uid]))

        self.assertEqual(satanas.zona, Zone.CEMENTERIO)
        self.assertTrue(all(c.zona is Zone.MANO for c in relleno))
        self.assertEqual(eventos(g, "carta_descartada")[-1].datos["origen"],
                         "exceso_mano")
        self.assertFalse(eventos(g, "descarte_dispara"))
        self.assertEqual([len(g.state.jugadores[j].castillo) for j in (0, 1)],
                         [len(castillos[j]) for j in (0, 1)])

    def test_pago_de_coste_notifica_con_fuente_causal_real(self):
        g = nueva()
        satanas = poner(g, 0, "009", Zone.MANO)
        fuente = ally_source(g, 0)
        poner_castillo(g, 0)
        poner_castillo(g, 1)

        pagar_accion(g, 0, Coste(accion="descartar", n=1,
                                 seleccion=(satanas.uid,)), fuente=fuente)

        self.assertEqual(satanas.zona, Zone.CEMENTERIO)
        self.assertEqual(eventos(g, "carta_descartada")[-1].datos["origen"], "coste")
        self.assertEqual(eventos(g, "carta_descartada")[-1].datos["fuente_uid"],
                         fuente.uid)
        self.assertEqual(len([e for e in eventos(g, "descarte_dispara")
                              if e.datos.get("carta") == satanas.uid]), 1)

    def test_evento_de_descartar_vacio_no_dispara_ni_publica_uid(self):
        g = nueva()
        satanas = poner(g, 0, "009", Zone.MANO)
        fuente = ally_source(g, 0)
        antes = (len(g.state.log.events), g.state.log.to_json_publico())

        descartar(g, 0, 0, fuente=fuente)

        self.assertEqual(satanas.zona, Zone.MANO)
        self.assertFalse(eventos(g, "carta_descartada"))
        self.assertFalse(eventos(g, "descarte_dispara"))
        self.assertEqual((len(g.state.log.events), g.state.log.to_json_publico()), antes)

    def test_limite_exige_fase_jugador_cantidad_y_uids_validos_antes_de_mover(self):
        casos = (
            (TP.VIGILIA_LIBRE, 0, (1,)),
            (TP.DESCARTE_POR_LIMITE, 1, (1,)),
            (TP.DESCARTE_POR_LIMITE, 0, (1, 2, 3)),
            (TP.DESCARTE_POR_LIMITE, 0, (1, 1)),
            (TP.DESCARTE_POR_LIMITE, 0, (1, 999999)),
        )
        for fase, activo, seleccion in casos:
            with self.subTest(fase=fase, activo=activo, seleccion=seleccion):
                g = nueva()
                g.state.turno_de = 0
                g.state.activo = activo
                g.state.inactivo = 1 - activo
                g.state.tp = fase
                cartas = [poner(g, 0, "009", Zone.MANO) for _ in range(9)]
                g.state.jugadores[1].mano.clear()
                antes = (zone_uids(g), len(g.state.log.events))
                with self.assertRaises(GameError):
                    g.aplicar(Action.descartar(seleccion))
                self.assertEqual((zone_uids(g), len(g.state.log.events)), antes)
                self.assertTrue(all(c.zona is Zone.MANO for c in cartas))

    def test_descartar_por_limite_valida_antes_la_lista_y_notifica_una_vez(self):
        g = nueva()
        g.state.turno_de = g.state.activo = 0
        g.state.inactivo = 1
        g.state.tp = TP.DESCARTE_POR_LIMITE
        cartas = [poner(g, 0, "009", Zone.MANO) for _ in range(9)]
        antes = len(eventos(g, "carta_descartada"))

        g.aplicar(Action.descartar([cartas[0].uid]))

        nuevos = eventos(g, "carta_descartada")[antes:]
        self.assertEqual(len(nuevos), 1)
        self.assertEqual(nuevos[0].datos["cartas"], [cartas[0].uid])
        self.assertEqual(nuevos[0].datos["origen"], "exceso_mano")
        self.assertEqual(cartas[0].zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[0].mano), 8)

    def test_limite_valida_todos_los_uid_antes_del_primer_movimiento(self):
        g = nueva()
        g.state.turno_de = g.state.activo = 0
        g.state.inactivo = 1
        g.state.tp = TP.DESCARTE_POR_LIMITE
        cartas = [poner(g, 0, "009", Zone.MANO) for _ in range(10)]
        antes = (zone_uids(g), len(g.state.log.events))

        with self.assertRaises(GameError):
            g.aplicar(Action.descartar([cartas[0].uid, 999999]))

        self.assertEqual((zone_uids(g), len(g.state.log.events)), antes)
        self.assertTrue(all(c.zona is Zone.MANO for c in cartas))


if __name__ == "__main__":
    unittest.main(verbosity=2)
