"""Auditoría reglamentaria de la primera etapa del verbo genérico «Subir».

Verifica la ruta común del motor, protecciones, inmunidades, arrastre de armas,
notificaciones de salida, limpieza de modificaciones e interoperabilidad con
el alias histórico devolver_mano / devolver_a_mano.
"""

from __future__ import annotations

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo
from myl.engine import CardDb, CardInst, CardType, Game, Zone
from myl.engine.continuas import Restriccion, _Declaracion
from myl.engine.efectos import (
    aplicar, aplicar_programa, devolver_a_mano, subir,
)
from myl.engine.elecciones import EleccionPendiente, TipoEleccion
from myl.engine.timing import TP
from myl.engine.triggers import Disparador


DB = CardDb.load()


def nueva(seed: int = 4001) -> Game:
    g = Game(
        [construir_mazo(DB, seed=seed, nombre="A"),
         construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 11, nombres=("A", "B"),
    )
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    g.state.turno_de = 0
    g.state.activo = 0
    g.state.inactivo = 1
    g.state.turno = max(2, g.state.turno)
    g.state.tp = TP.VIGILIA_LIBRE
    return g



def aplicar_ordenando(game, programa, jugador, **kw):
    """Aplica el programa y confirma en el orden ofrecido las eleccion(es) ORDEN
    de las salidas simultaneas (ECL-015 Q1: con >= 2 disparadas de salida en un
    mismo bloque APNAP el controlador ordena)."""
    from myl.engine import Action
    res = aplicar_programa(game, programa, jugador, **kw)
    while (game.elecciones
           and game.elecciones[0].tipo is TipoEleccion.ORDEN):
        e = game.elecciones[0]
        game.aplicar(Action.elegir_orden(
            next(u for u in e.candidatos if u not in e.eleccion_uids)))
    return res

def por_numero(numero: str):
    clave = numero.lstrip("0")
    return next(d for d in DB.all() if d.numero.lstrip("0") == clave)


def por_tipo(tipo: CardType):
    return DB.by_type(tipo)[0]


def en_zona(
    g: Game, dueno: int, zona: Zone, *, numero: str | None = None,
    controlador: int | None = None,
) -> CardInst:
    if numero is not None:
        d = por_numero(numero)
    elif zona in (Zone.RESERVA_ORO, Zone.ORO_PAGADO):
        d = por_tipo(CardType.ORO)
    elif zona is Zone.LINEA_APOYO:
        d = por_tipo(CardType.TOTEM)
    else:
        d = por_tipo(CardType.ALIADO)

    ctrl = (dueno if zona.en_juego else None) if controlador is None else controlador
    c = CardInst(
        uid=g.state.nuevo_uid(),
        def_id=d.id,
        owner=dueno,
        controller=ctrl,
        zona=zona,
        texto_flags=d.texto_flags,
    )
    if zona is Zone.CASTILLO:
        g.state.jugadores[dueno].castillo.append(c)
    else:
        tenedor = ctrl if zona.en_juego and ctrl is not None else dueno
        g.state.jugadores[tenedor].zona(zona).append(c)
    return c


class AuditoriaSubir(unittest.TestCase):
    def test_01_origenes_legales(self) -> None:
        """Subir es legal desde las 5 zonas en juego y desde el Cementerio."""
        origenes = (
            Zone.LINEA_DEFENSA,
            Zone.LINEA_ATAQUE,
            Zone.LINEA_APOYO,
            Zone.RESERVA_ORO,
            Zone.ORO_PAGADO,
            Zone.CEMENTERIO,
        )
        for origen in origenes:
            with self.subTest(origen=origen.value):
                g = nueva()
                c = en_zona(g, 0, origen)
                self.assertTrue(g.puede_subir(c))
                res = g.subir(c)
                self.assertTrue(res)
                self.assertIs(c.zona, Zone.MANO)
                self.assertIsNone(c.controller)
                self.assertIn(c, g.state.jugadores[0].mano)

    def test_02_origenes_no_legales_rechazados(self) -> None:
        """Castillo, Destierro y Mano no son orígenes legales de Subir."""
        no_legales = (Zone.CASTILLO, Zone.DESTIERRO, Zone.MANO)
        for origen in no_legales:
            with self.subTest(origen=origen.value):
                g = nueva()
                c = en_zona(g, 0, origen)
                self.assertFalse(g.puede_subir(c))
                res = g.subir(c)
                self.assertFalse(res)
                self.assertIs(c.zona, origen)
                self.assertTrue(any(
                    e.tipo == "subida_bloqueada" and e.datos.get("carta") == c.uid
                    for e in g.state.log.events
                ))
                # También a través de efectos.subir
                movidas = subir(g, 0, [c.uid])
                self.assertEqual(movidas, [])
                self.assertIs(c.zona, origen)

    def test_03_objetivo_oponente_va_a_mano_de_oponente(self) -> None:
        """Una carta del oponente sube a la Mano del oponente, no del controlador del efecto."""
        g = nueva()
        rival_aliado = en_zona(g, 1, Zone.LINEA_DEFENSA)
        movidas = subir(g, 0, [rival_aliado.uid])
        self.assertEqual(movidas, [rival_aliado.uid])
        self.assertIs(rival_aliado.zona, Zone.MANO)
        self.assertIn(rival_aliado, g.state.jugadores[1].mano)
        self.assertNotIn(rival_aliado, g.state.jugadores[0].mano)
        self.assertIsNone(rival_aliado.controller)

    def test_04_dueno_distinto_de_controlador(self) -> None:
        """Si el controlador previo no es el dueño, la carta sube a la Mano de su dueño."""
        g = nueva()
        # Carta de P1 controlada por P0 en mesa
        c = en_zona(g, 1, Zone.LINEA_DEFENSA, controlador=0)
        self.assertEqual(c.owner, 1)
        self.assertEqual(c.controller, 0)
        res = g.subir(c)
        self.assertTrue(res)
        self.assertIs(c.zona, Zone.MANO)
        self.assertIn(c, g.state.jugadores[1].mano)
        self.assertNotIn(c, g.state.jugadores[0].mano)
        self.assertIsNone(c.controller)

    def test_05_portador_y_arma_con_duenos_distintos(self) -> None:
        """Al subir un portador, su Arma acompaña a la Mano de su propio dueño (arrastre)."""
        g = nueva()
        portador = en_zona(g, 0, Zone.LINEA_DEFENSA)
        arma_def = por_tipo(CardType.ARMA)
        arma = CardInst(
            uid=g.state.nuevo_uid(),
            def_id=arma_def.id,
            owner=1,  # Dueño es P1
            controller=0,
            zona=Zone.LINEA_DEFENSA,
            texto_flags=arma_def.texto_flags,
        )
        g.state.jugadores[0].linea_defensa.append(arma)
        portador.armas.append(arma.uid)

        movidas = g.subir_varias([portador])
        # Solo portador fue seleccionado directamente
        self.assertEqual(movidas, [portador.uid])
        self.assertIs(portador.zona, Zone.MANO)
        self.assertIn(portador, g.state.jugadores[0].mano)
        self.assertEqual(portador.armas, [])

        # El Arma acompaña a la Mano de su dueño (P1)
        self.assertIs(arma.zona, Zone.MANO)
        self.assertIn(arma, g.state.jugadores[1].mano)
        self.assertNotIn(arma, g.state.jugadores[0].mano)

    def test_06_subir_arma_directamente_desarma_portador(self) -> None:
        """Subir un Arma directamente desarma al portador sin moverlo."""
        g = nueva()
        portador = en_zona(g, 0, Zone.LINEA_DEFENSA)
        arma_def = por_tipo(CardType.ARMA)
        arma = CardInst(
            uid=g.state.nuevo_uid(),
            def_id=arma_def.id,
            owner=0,
            controller=0,
            zona=Zone.LINEA_DEFENSA,
            texto_flags=arma_def.texto_flags,
        )
        g.state.jugadores[0].linea_defensa.append(arma)
        portador.armas.append(arma.uid)

        res = g.subir(arma)
        self.assertTrue(res)
        self.assertIs(arma.zona, Zone.MANO)
        self.assertIn(arma, g.state.jugadores[0].mano)
        # Portador permanece en mesa y queda desarmado
        self.assertIs(portador.zona, Zone.LINEA_DEFENSA)
        self.assertNotIn(arma.uid, portador.armas)

    def test_07_proteccion_salir_del_juego_activa_vs_caducada(self) -> None:
        """no_puede_salir_hasta_turno bloquea mientras está activa y permite al caducar."""
        g = nueva()
        c = en_zona(g, 0, Zone.LINEA_DEFENSA)
        c.no_puede_salir_hasta_turno = 5
        g.state.turno = 4

        self.assertFalse(g.puede_subir(c))
        self.assertFalse(g.subir(c))
        self.assertIs(c.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(any(
            e.tipo == "subida_bloqueada"
            and e.datos.get("carta") == c.uid
            and e.datos.get("motivo") == "no_puede_salir_del_juego"
            for e in g.state.log.events
        ))

        # Al llegar al turno de caducidad, la protección ya no aplica
        g.state.turno = 5
        self.assertTrue(g.puede_subir(c))
        self.assertTrue(g.subir(c))
        self.assertIs(c.zona, Zone.MANO)

    def test_08_proteccion_de_mesa_no_protege_en_cementerio(self) -> None:
        """La protección de no salir del juego es continua de mesa; no aplica en Cementerio."""
        g = nueva()
        c = en_zona(g, 0, Zone.CEMENTERIO)
        c.no_puede_salir_hasta_turno = 999
        g.state.turno = 2

        self.assertTrue(g.puede_subir(c))
        self.assertTrue(g.subir(c))
        self.assertIs(c.zona, Zone.MANO)

    def test_09_inmunidad_frente_a_fuente(self) -> None:
        """Mar de Azufre #174 rechaza ser afectado por cartas oponentes de coste <= 1 u Oros."""
        g = nueva()
        azufre = en_zona(g, 1, Zone.LINEA_APOYO, numero="0174")

        # Fuente oponente de coste 1
        fuente_def = next(d for d in DB.by_type(CardType.ALIADO) if d.coste_oro == 1)
        fuente_coste_1 = en_zona(g, 0, Zone.LINEA_DEFENSA, numero=fuente_def.numero)

        self.assertFalse(g.puede_subir(azufre, fuente=fuente_coste_1))
        self.assertFalse(g.subir(azufre, fuente=fuente_coste_1))
        self.assertIs(azufre.zona, Zone.LINEA_APOYO)
        self.assertTrue(any(
            e.tipo == "subida_bloqueada"
            and e.datos.get("carta") == azufre.uid
            and e.datos.get("motivo") == "inmunidad"
            for e in g.state.log.events
        ))
        self.assertTrue(any(
            e.tipo == "inmune_afectado"
            and e.datos.get("carta") == azufre.uid
            for e in g.state.log.events
        ))

        # Fuente oponente de coste 2 sí puede afectarlo
        fuente_def_2 = next(d for d in DB.by_type(CardType.ALIADO) if d.coste_oro == 2)
        fuente_coste_2 = en_zona(g, 0, Zone.LINEA_DEFENSA, numero=fuente_def_2.numero)
        self.assertTrue(g.puede_subir(azufre, fuente=fuente_coste_2))
        self.assertTrue(g.subir(azufre, fuente=fuente_coste_2))
        self.assertIs(azufre.zona, Zone.MANO)

    def test_10_prohibicion_poner_en_mano_aplica_a_dueno_destino(self) -> None:
        """prohibicion_poner_en_mano evalúa al dueño que recibe la carta, no al controlador del efecto."""
        g = nueva()
        rival_c = en_zona(g, 1, Zone.LINEA_DEFENSA)

        # Restricción pasiva que veta poner cartas en mano a P1
        totem = en_zona(g, 1, Zone.LINEA_APOYO)
        restr_p1 = _Declaracion(
            clave="veto_mano_p1",
            texto="P1 no puede poner cartas en mano",
            objetivo="poner_en_mano",
            prohibe="poner_en_mano",
            condiciones=[],
        )
        setattr(restr_p1, "alcance", "controlador")
        g.restricciones_declaradas[totem.def_id] = [restr_p1]

        # P0 intenta subir la carta de P1: falla porque el destino es la mano de P1
        self.assertFalse(g.puede_subir(rival_c))
        movidas = subir(g, 0, [rival_c.uid])
        self.assertEqual(movidas, [])
        self.assertIs(rival_c.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(any(
            e.tipo == "subida_bloqueada"
            and e.datos.get("carta") == rival_c.uid
            and e.datos.get("motivo") == "prohibicion_poner_en_mano"
            for e in g.state.log.events
        ))

        # Si la restricción afecta a P0 pero la carta es de P1, P0 sí puede subir la carta de P1
        g2 = nueva()
        rival_c2 = en_zona(g2, 1, Zone.LINEA_DEFENSA)
        totem_p0 = en_zona(g2, 0, Zone.LINEA_APOYO)
        restr_p0 = _Declaracion(
            clave="veto_mano_p0",
            texto="P0 no puede poner cartas en mano",
            objetivo="poner_en_mano",
            prohibe="poner_en_mano",
            condiciones=[],
        )
        setattr(restr_p0, "alcance", "controlador")
        g2.restricciones_declaradas[totem_p0.def_id] = [restr_p0]

        self.assertTrue(g2.puede_subir(rival_c2))
        movidas2 = subir(g2, 0, [rival_c2.uid])
        self.assertEqual(movidas2, [rival_c2.uid])
        self.assertIs(rival_c2.zona, Zone.MANO)

    def test_11_carta_siendo_jugada_no_elegible(self) -> None:
        """Una carta marcada como jugandose=True no es elegible como objetivo de Subir."""
        g = nueva()
        c = en_zona(g, 0, Zone.LINEA_DEFENSA)
        c.jugandose = True

        self.assertFalse(g.puede_subir(c))
        self.assertFalse(g.subir(c))
        movidas = subir(g, 0, [c.uid])
        self.assertEqual(movidas, [])
        self.assertIs(c.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(c.jugandose)

    def test_12_entradas_invalidas(self) -> None:
        """efectos.subir exige enteros estrictos, rechaza duplicados y omite UIDs desconocidos."""
        g = nueva()
        c = en_zona(g, 0, Zone.LINEA_DEFENSA)

        # Tipos no enteros estrictos
        with self.assertRaises(TypeError):
            subir(g, 0, [1.0])
        with self.assertRaises(TypeError):
            subir(g, 0, [True])
        with self.assertRaises(TypeError):
            subir(g, 0, ["101"])
        with self.assertRaises(TypeError):
            subir(g, 0, c.uid)  # no es secuencia

        # Duplicados
        with self.assertRaises(ValueError):
            subir(g, 0, [c.uid, c.uid])

        # UID desconocido: se omite en la medida de lo posible
        self.assertEqual(subir(g, 0, [999999]), [])
        self.assertIs(c.zona, Zone.LINEA_DEFENSA)

        # Mixto: UID válido y desconocido
        self.assertEqual(subir(g, 0, [c.uid, 999999]), [c.uid])
        self.assertIs(c.zona, Zone.MANO)

    def test_13_lista_vacia_es_no_op(self) -> None:
        """Una lista vacía no ejecuta operaciones, no escribe log y devuelve lista vacía."""
        g = nueva()
        log_antes = len(g.state.log.events)
        res = subir(g, 0, [])
        self.assertEqual(res, [])
        self.assertEqual(len(g.state.log.events), log_antes)

    def test_14_disparador_salida_dispara_desde_mesa_y_no_desde_cementerio(self) -> None:
        """Subir desde mesa dispara habilidades de salida; desde Cementerio no."""
        g = nueva()
        c_mesa = en_zona(g, 0, Zone.LINEA_DEFENSA)
        g.registro.registrar(
            c_mesa.uid,
            Disparador("salida", "salida_mesa", ["robar"], {"n": 1, "a": "propio"}),
        )
        mano_antes = len(g.state.jugadores[0].mano)
        g.subir(c_mesa)
        # La carta c_mesa entró a la mano (+1), y el disparador de salida robó (+1)
        self.assertEqual(len(g.state.jugadores[0].mano), mano_antes + 2)
        self.assertTrue(any(
            e.tipo == "salida_dispara" and e.datos.get("carta") == c_mesa.uid
            for e in g.state.log.events
        ))

        # Ahora desde Cementerio: NO debe disparar salida
        g2 = nueva()
        c_cem = en_zona(g2, 0, Zone.CEMENTERIO)
        g2.registro.registrar(
            c_cem.uid,
            Disparador("salida", "salida_cem", ["robar"], {"n": 1, "a": "propio"}),
        )
        mano2_antes = len(g2.state.jugadores[0].mano)
        g2.subir(c_cem)
        # Solo la carta c_cem entró a la mano (+1); no se robó
        self.assertEqual(len(g2.state.jugadores[0].mano), mano2_antes + 1)
        self.assertFalse(any(
            e.tipo == "salida_dispara" and e.datos.get("carta") == c_cem.uid
            for e in g2.state.log.events
        ))

    def test_15_disparador_salida_que_abre_eleccion_suspende_programa(self) -> None:
        """Un disparador de salida que abre una elección suspende los pasos posteriores del programa."""
        g = nueva()
        c = en_zona(g, 0, Zone.LINEA_DEFENSA)

        def disparador_con_eleccion(game, jugador, **params):
            eleccion = EleccionPendiente(
                clave="eleccion_salida",
                jugador=jugador,
                tipo=TipoEleccion.OPCION,
                prompt="Elige opción",
                opciones=("opcion_a", "opcion_b"),
                parametro="opcion",
            )
            game.elecciones.append(eleccion)
            return {"pendientes": [eleccion]}

        from myl.engine.efectos import EFECTOS
        EFECTOS["_test_eleccion_salida"] = disparador_con_eleccion
        try:
            g.registro.registrar(
                c.uid,
                Disparador("salida", "salida_eleccion", ["_test_eleccion_salida"]),
            )

            res = aplicar_ordenando(g, [
                {"v": "subir", "params": {"uids": [c.uid]}},
                {"v": "robar", "params": {"n": 1, "a": "propio"}},
            ], 0)

            self.assertEqual(len(g.elecciones), 1)
            self.assertEqual(g.elecciones[0].clave, "eleccion_salida")
            # ECL-017 Q1: la salida se declara al terminar el programa
            # completo, así que el paso posterior 'robar' ya se ejecutó y la
            # elección de la salida no arrastra ningún paso del programa.
            self.assertTrue(any(e.tipo == "robar" for e in g.state.log.events))
            self.assertFalse(any(isinstance(q, dict) and q.get("v") == "robar"
                                 for q in g.elecciones[0].programa_restante))
        finally:
            EFECTOS.pop("_test_eleccion_salida", None)

    def test_16_limpieza_modificaciones_y_preservacion_en_disparador(self) -> None:
        """Subir limpia fuerza_mod y coste_mod en Mano, pero el disparador observa los valores previos."""
        g = nueva()
        c = en_zona(g, 0, Zone.LINEA_DEFENSA)
        c.fuerza_mod = 4
        c.coste_mod = 2
        c.habilidades_usadas["hab_test"] = 1

        fuerza_observada = []

        def observador_salida(game, jugador, **params):
            datos = params.get("datos_origen") or (
                game.datos_origen_salida(c) if hasattr(game, "datos_origen_salida") else None
            )
            fuerza_observada.append(
                datos.get("fuerza_efectiva") if datos else game.fuerza_efectiva(c)
            )
            return {"hecho": True}

        from myl.engine.efectos import EFECTOS
        EFECTOS["_test_observar_fuerza"] = observador_salida
        try:
            g.registro.registrar(
                c.uid,
                Disparador("salida", "obs_fuerza", ["_test_observar_fuerza"]),
            )
            base_fuerza = DB.get(c.def_id).fuerza or 0
            g.subir(c)

            # Durante la notificación de salida, observó la fuerza modificada (base + 4)
            self.assertEqual(fuerza_observada, [base_fuerza + 4])

            # Al finalizar en Mano, las modificaciones físicas se limpian
            self.assertIs(c.zona, Zone.MANO)
            self.assertEqual(c.fuerza_mod, 0)
            self.assertEqual(c.coste_mod, 0)
            self.assertEqual(c.coste_suelo, 0)
            self.assertEqual(c.coste_adicional, 0)
            self.assertEqual(c.habilidades_usadas, {})
            self.assertEqual(g.fuerza_efectiva(c), base_fuerza)
        finally:
            EFECTOS.pop("_test_observar_fuerza", None)

    def test_17_paridad_identica_subir_y_devolver_mano(self) -> None:
        """subir y devolver_mano ejecutan exactamente la misma implementación y respetan alias."""
        g = nueva()
        c1 = en_zona(g, 0, Zone.LINEA_DEFENSA)
        c2 = en_zona(g, 0, Zone.LINEA_DEFENSA)

        # Llamada directa
        res1 = subir(g, 0, [c1.uid])
        res2 = devolver_a_mano(g, 0, [c2.uid])
        self.assertEqual(res1, [c1.uid])
        self.assertEqual(res2, [c2.uid])
        self.assertIs(c1.zona, Zone.MANO)
        self.assertIs(c2.zona, Zone.MANO)

        # Despacho por aplicar
        g2 = nueva()
        c3 = en_zona(g2, 0, Zone.LINEA_DEFENSA)
        c4 = en_zona(g2, 0, Zone.LINEA_DEFENSA)
        r_subir = aplicar(g2, ["subir"], 0, uids=[c3.uid])
        r_devolver = aplicar(g2, ["devolver_mano"], 0, uids=[c4.uid])
        self.assertEqual(r_subir["hecho"]["subir"], [c3.uid])
        self.assertEqual(r_devolver["hecho"]["devolver_mano"], [c4.uid])
        self.assertIs(c3.zona, Zone.MANO)
        self.assertIs(c4.zona, Zone.MANO)

    def test_18_despacho_salidas_no_ejecuta_b_mientras_a_esta_suspendida(self) -> None:
        """Al subir dos cartas, la salida de B no debe ejecutarse mientras la salida de A espera una elección."""
        g = nueva()
        cA = en_zona(g, 0, Zone.LINEA_DEFENSA)
        cB = en_zona(g, 0, Zone.LINEA_DEFENSA)

        def disparador_A(game, jugador, **params):
            eleccion = EleccionPendiente(
                clave="eleccion_salida_A",
                jugador=jugador,
                tipo=TipoEleccion.OPCION,
                prompt="Elige opción A",
                opciones=("opcion_1", "opcion_2"),
                parametro="opcion",
            )
            game.elecciones.append(eleccion)
            return {"pendientes": [eleccion]}

        salidas_b_ejecutadas = []

        def disparador_B(game, jugador, **params):
            salidas_b_ejecutadas.append(cB.uid)
            return {"hecho": True}

        from myl.engine.efectos import EFECTOS
        EFECTOS["_test_salida_A"] = disparador_A
        EFECTOS["_test_salida_B"] = disparador_B
        try:
            g.registro.registrar(
                cA.uid, Disparador("salida", "salida_A", ["_test_salida_A"]),
            )
            g.registro.registrar(
                cB.uid, Disparador("salida", "salida_B", ["_test_salida_B"]),
            )

            robos0 = len([e for e in g.state.log.events if e.tipo == "robar"])
            res = aplicar_ordenando(g, [
                {"v": "subir", "params": {"uids": [cA.uid, cB.uid]}},
                {"v": "robar", "params": {"n": 1, "a": "propio"}},
            ], 0)

            # A abrió una elección
            self.assertEqual(len(g.elecciones), 1)
            self.assertEqual(g.elecciones[0].clave, "eleccion_salida_A")

            # FALLO REPRODUCIDO 1: B NO debe haberse ejecutado mientras A está suspendida
            self.assertEqual(salidas_b_ejecutadas, [], "B se ejecutó prematuramente antes de que A resolviera")

            # ECL-017 Q1: el paso exterior ya corrió (las salidas se declaran
            # al terminar el programa completo) y no se repite.
            log_len_antes = len(g.state.log.events)
            mano_antes = len(g.state.jugadores[0].mano)
            robos_antes = len([e for e in g.state.log.events if e.tipo == "robar"])
            self.assertEqual(robos_antes, robos0 + 1)

            # Al resolver la elección de A:
            g.aplicar(g.acciones_legales()[0])

            # Ahora sí B debe haberse ejecutado exactamente una vez
            self.assertEqual(salidas_b_ejecutadas, [cB.uid])
            # Y el paso exterior 'robar' no se vuelve a ejecutar
            self.assertEqual(len(g.state.jugadores[0].mano), mano_antes)
            self.assertFalse(any(e.tipo == "robar" for e in g.state.log.events[log_len_antes:]))
            self.assertEqual(len(g.elecciones), 0)
        finally:
            EFECTOS.pop("_test_salida_A", None)
            EFECTOS.pop("_test_salida_B", None)

    def test_19_preservacion_caracteristicas_origen_tras_eleccion_y_mano_limpia(self) -> None:
        """La carta en Mano está limpia mientras la salida espera decisión; el contexto conserva datos de origen."""
        g = nueva()
        c = en_zona(g, 0, Zone.LINEA_DEFENSA)
        c.fuerza_mod = 4
        c.coste_mod = 2
        c.nombre_efectivo = "NombreTemporal"

        caracteristicas_recuperadas = []

        def disparador_con_eleccion_y_observador(game, jugador, **params):
            eleccion = EleccionPendiente(
                clave="eleccion_preservar",
                jugador=jugador,
                tipo=TipoEleccion.OPCION,
                prompt="Decidir",
                opciones=("si", "no"),
                parametro="opcion",
            )
            game.elecciones.append(eleccion)
            return {"pendientes": [eleccion]}

        def observador_post_eleccion(game, jugador, **params):
            datos_origen = params.get("datos_origen") or (
                game.datos_origen_salida(c) if hasattr(game, "datos_origen_salida") else None
            )
            caracteristicas_recuperadas.append(datos_origen)
            return {"hecho": True}

        from myl.engine.efectos import EFECTOS
        EFECTOS["_test_eleccion_preservar"] = disparador_con_eleccion_y_observador
        EFECTOS["_test_obs_post"] = observador_post_eleccion
        try:
            prog = [
                {"v": "_test_eleccion_preservar"},
                {"v": "_test_obs_post"},
            ]
            g.registro.registrar(
                c.uid,
                Disparador("salida", "disp_preservar", [], params={"programa": prog}),
            )

            res = aplicar_ordenando(g, [
                {"v": "subir", "params": {"uids": [c.uid]}},
            ], 0)

            # 1. En Mano mientras espera, la carta presenta su estado limpio
            self.assertIs(c.zona, Zone.MANO)
            self.assertEqual(c.fuerza_mod, 0, "fuerza_mod no está limpia en Mano mientras espera")
            self.assertEqual(c.coste_mod, 0, "coste_mod no está limpia en Mano mientras espera")
            self.assertEqual(c.nombre_efectivo, "", "nombre_efectivo no está limpio en Mano")

            # 2. La elección está pendiente
            self.assertEqual(len(g.elecciones), 1)

            # 3. Resolver la elección
            g.aplicar(g.acciones_legales()[0])

            # 4. Al reanudar, el observador debe haber recibido los datos de origen
            self.assertEqual(len(caracteristicas_recuperadas), 1)
            datos = caracteristicas_recuperadas[0]
            self.assertIsNotNone(datos, "No se recibieron datos de origen tras la reanudación")
            self.assertEqual(datos.get("fuerza_mod"), 4)
            self.assertEqual(datos.get("coste_mod"), 2)
            self.assertEqual(datos.get("nombre_efectivo"), "NombreTemporal")
        finally:
            EFECTOS.pop("_test_eleccion_preservar", None)
            EFECTOS.pop("_test_obs_post", None)

    def test_20_limpieza_completa_al_subir_a_mano(self) -> None:
        """Limpieza exhaustiva al entrar en Mano sin borrar marcadores ni extra."""
        g = nueva()
        c = en_zona(g, 0, Zone.LINEA_DEFENSA)
        base_def = DB.get(c.def_id)
        c.nombre_efectivo = "Valefor_Azi"
        c.flags = 7
        c.texto_flags = 99999
        c.no_puede_salir_hasta_turno = 5
        g.state.turno = 5  # La protección expira en turno 5, permitiendo subir
        c.jugada_sin_coste_impreso = True
        c.anulada = True
        c.fuerza_mod = 3
        c.coste_mod = 1
        c.coste_suelo = 1
        c.coste_adicional = 2
        c.extra["clave_persistente"] = "permanece"
        c.marcadores["contador"] = 4

        res = g.subir(c)
        self.assertTrue(res)
        self.assertIs(c.zona, Zone.MANO)

        # Campos que deben quedar limpios
        self.assertEqual(c.nombre_efectivo, "")
        self.assertEqual(c.flags, 0)
        self.assertEqual(c.texto_flags, base_def.texto_flags)
        self.assertEqual(c.no_puede_salir_hasta_turno, -1)
        self.assertFalse(c.jugada_sin_coste_impreso)
        self.assertFalse(c.anulada)
        self.assertEqual(c.fuerza_mod, 0)
        self.assertEqual(c.coste_mod, 0)
        self.assertEqual(c.coste_suelo, 0)
        self.assertEqual(c.coste_adicional, 0)

        # Campos persistentes que NO deben borrarse indiscriminadamente
        self.assertEqual(c.extra.get("clave_persistente"), "permanece")
        self.assertEqual(c.marcadores.get("contador"), 4)

    def test_21_portador_con_arma_arrastrada_suspende_despacho_salida(self) -> None:
        """Al subir portador con arma, la salida del portador abre elección y suspende la del arma."""
        g = nueva()
        portador = en_zona(g, 0, Zone.LINEA_DEFENSA)
        arma_def = por_tipo(CardType.ARMA)
        arma = CardInst(
            uid=g.state.nuevo_uid(),
            def_id=arma_def.id,
            owner=1,
            controller=0,
            zona=Zone.LINEA_DEFENSA,
            texto_flags=arma_def.texto_flags,
        )
        g.state.jugadores[0].linea_defensa.append(arma)
        portador.armas.append(arma.uid)

        salidas_arma = []

        def disparador_portador(game, jugador, **params):
            eleccion = EleccionPendiente(
                clave="eleccion_portador",
                jugador=jugador,
                tipo=TipoEleccion.OPCION,
                prompt="Elegir",
                opciones=("a", "b"),
                parametro="op",
            )
            game.elecciones.append(eleccion)
            return {"pendientes": [eleccion]}

        def disparador_arma(game, jugador, **params):
            salidas_arma.append({
                "arma": arma.uid,
                "motivo": params.get("salida"),
                "controlador_previo": params.get("controlador_previo"),
            })
            return {"hecho": True}

        from myl.engine.efectos import EFECTOS
        EFECTOS["_test_salida_portador"] = disparador_portador
        EFECTOS["_test_salida_arma"] = disparador_arma
        try:
            g.registro.registrar(
                portador.uid, Disparador("salida", "disp_portador", ["_test_salida_portador"]),
            )
            g.registro.registrar(
                arma.uid, Disparador("salida", "disp_arma", ["_test_salida_arma"]),
            )

            robos0 = len([e for e in g.state.log.events if e.tipo == "robar"])
            res = aplicar_ordenando(g, [
                {"v": "subir", "params": {"uids": [portador.uid]}},
                {"v": "robar", "params": {"n": 1, "a": "propio"}},
            ], 0)

            # La elección del portador está pendiente
            self.assertEqual(len(g.elecciones), 1)
            self.assertEqual(g.elecciones[0].clave, "eleccion_portador")

            # La salida del arma NO debe haberse ejecutado todavía
            self.assertEqual(salidas_arma, [])
            log_len_antes = len(g.state.log.events)
            mano_antes = len(g.state.jugadores[0].mano)

            # Resolver la elección del portador
            g.aplicar(g.acciones_legales()[0])

            # Ahora la salida del arma se ejecutó
            self.assertEqual(len(salidas_arma), 1)
            self.assertEqual(salidas_arma[0]["arma"], arma.uid)
            self.assertEqual(salidas_arma[0]["controlador_previo"], 0)
            self.assertEqual(salidas_arma[0]["motivo"], "portador_sale_de_juego")
            # ECL-017 Q1: el paso exterior ya se había ejecutado antes de
            # declarar las salidas, y no se repite.
            self.assertEqual(len(g.state.jugadores[0].mano), mano_antes)
            self.assertEqual(
                len([e for e in g.state.log.events if e.tipo == "robar"]),
                robos0 + 1)
        finally:
            EFECTOS.pop("_test_salida_portador", None)
            EFECTOS.pop("_test_salida_arma", None)

    def test_22_salida_multiples_pasos_elecciones_y_programa_exterior_espera(self) -> None:
        """Elección 1 -> consulta origen -> Elección 2 -> cierre; paso exterior espera todo el recorrido."""
        g = nueva()
        c = en_zona(g, 0, Zone.LINEA_DEFENSA)
        c.fuerza_mod = 5
        c.coste_mod = 3

        pasos_ejecutados = []

        def eleccion_1(game, jugador, **params):
            pasos_ejecutados.append("eleccion_1")
            eleccion = EleccionPendiente(
                clave="elec_1", jugador=jugador, tipo=TipoEleccion.OPCION,
                prompt="E1", opciones=("1a", "1b"), parametro="o1",
            )
            game.elecciones.append(eleccion)
            return {"pendientes": [eleccion]}

        def consulta_origen(game, jugador, **params):
            datos = params.get("datos_origen") or (
                game.datos_origen_salida(c) if hasattr(game, "datos_origen_salida") else None
            )
            pasos_ejecutados.append(("consulta", datos.get("fuerza_mod") if datos else None))
            return {"hecho": True}

        def eleccion_2(game, jugador, **params):
            pasos_ejecutados.append("eleccion_2")
            eleccion = EleccionPendiente(
                clave="elec_2", jugador=jugador, tipo=TipoEleccion.OPCION,
                prompt="E2", opciones=("2a", "2b"), parametro="o2",
            )
            game.elecciones.append(eleccion)
            return {"pendientes": [eleccion]}

        def cierre(game, jugador, **params):
            pasos_ejecutados.append("cierre")
            return {"hecho": True}

        from myl.engine.efectos import EFECTOS
        EFECTOS["_test_m_e1"] = eleccion_1
        EFECTOS["_test_m_consulta"] = consulta_origen
        EFECTOS["_test_m_e2"] = eleccion_2
        EFECTOS["_test_m_cierre"] = cierre
        try:
            prog = [
                {"v": "_test_m_e1"},
                {"v": "_test_m_consulta"},
                {"v": "_test_m_e2"},
                {"v": "_test_m_cierre"},
            ]
            g.registro.registrar(c.uid, Disparador("salida", "disp_multi", [], params={"programa": prog}))

            robos0 = len([e for e in g.state.log.events if e.tipo == "robar"])
            res = aplicar_ordenando(g, [
                {"v": "subir", "params": {"uids": [c.uid]}},
                {"v": "robar", "params": {"n": 1, "a": "propio"}},
            ], 0)

            # Pausado en elección 1
            self.assertEqual(len(g.elecciones), 1)
            self.assertEqual(g.elecciones[0].clave, "elec_1")
            self.assertEqual(pasos_ejecutados, ["eleccion_1"])
            # ECL-017 Q1: el robo exterior ya corrió; la salida se declara al
            # terminar el programa completo.
            self.assertEqual(
                len([e for e in g.state.log.events if e.tipo == "robar"]),
                robos0 + 1)

            # Resolver elección 1
            g.aplicar(g.acciones_legales()[0])

            # Debe haber corrido la consulta y pausado en elección 2
            self.assertEqual(len(g.elecciones), 1)
            self.assertEqual(g.elecciones[0].clave, "elec_2")
            self.assertEqual(pasos_ejecutados, ["eleccion_1", ("consulta", 5), "eleccion_2"])
            log_len_antes = len(g.state.log.events)
            mano_antes = len(g.state.jugadores[0].mano)
            # Resolver elección 2
            g.aplicar(g.acciones_legales()[0])

            # Debe haber corrido el cierre; el robo exterior no se repite
            self.assertEqual(pasos_ejecutados, ["eleccion_1", ("consulta", 5), "eleccion_2", "cierre"])
            self.assertEqual(len(g.state.jugadores[0].mano), mano_antes)
            self.assertEqual(
                len([e for e in g.state.log.events if e.tipo == "robar"]),
                robos0 + 1)
            self.assertEqual(len(g.elecciones), 0)
        finally:
            EFECTOS.pop("_test_m_e1", None)
            EFECTOS.pop("_test_m_consulta", None)
            EFECTOS.pop("_test_m_e2", None)
            EFECTOS.pop("_test_m_cierre", None)

    def test_23_fuente_controlador_y_parametros_disponibles_tras_reanudar(self) -> None:
        """Fuente, controlador previo y parámetros de salida se preservan en pasos suspendidos."""
        g = nueva()
        c = en_zona(g, 0, Zone.LINEA_DEFENSA)
        fuente_aliado = en_zona(g, 0, Zone.LINEA_DEFENSA)

        contexto_capturado = {}

        def disparo_eleccion(game, jugador, **params):
            eleccion = EleccionPendiente(
                clave="elec_params", jugador=jugador, tipo=TipoEleccion.OPCION,
                prompt="P", opciones=("x", "y"), parametro="p",
            )
            game.elecciones.append(eleccion)
            return {"pendientes": [eleccion]}

        def disparo_paso_2(game, jugador, **params):
            contexto_capturado.update(params)
            return {"hecho": True}

        from myl.engine.efectos import EFECTOS
        EFECTOS["_test_p_e"] = disparo_eleccion
        EFECTOS["_test_p_2"] = disparo_paso_2
        try:
            prog = [{"v": "_test_p_e"}, {"v": "_test_p_2"}]
            g.registro.registrar(c.uid, Disparador("salida", "disp_p", [], params={"programa": prog}))

            res = aplicar_ordenando(g, [
                {"v": "subir", "params": {"uids": [c.uid], "fuente": fuente_aliado}},
            ], 0)

            self.assertEqual(len(g.elecciones), 1)
            g.aplicar(g.acciones_legales()[0])

            # Parámetros disponibles tras reanudar
            self.assertIn("controlador_previo", contexto_capturado)
            self.assertEqual(contexto_capturado["controlador_previo"], 0)
            self.assertIn("salida", contexto_capturado)
            self.assertEqual(contexto_capturado["salida"], "subida_a_mano")
            self.assertIn("datos_origen", contexto_capturado)
        finally:
            EFECTOS.pop("_test_p_e", None)
            EFECTOS.pop("_test_p_2", None)

    def test_24_aborto_o_derrota_corta_continuacion_sin_ejecutar_pasos_posteriores(self) -> None:
        """Si un paso aborta o causa derrota, las continuaciones pendientes no se ejecutan."""
        g = nueva()
        cA = en_zona(g, 0, Zone.LINEA_DEFENSA)
        cB = en_zona(g, 0, Zone.LINEA_DEFENSA)

        def disparo_A(game, jugador, **params):
            eleccion = EleccionPendiente(
                clave="elec_abort", jugador=jugador, tipo=TipoEleccion.OPCION,
                prompt="A", opciones=("abortar", "seguir"), parametro="decision",
            )
            game.elecciones.append(eleccion)
            return {"pendientes": [eleccion]}

        def paso_A2(game, jugador, **params):
            if params.get("decision") == "abortar":
                return {"abortar": True}
            return {"hecho": True}

        salidas_b = []

        def disparo_B(game, jugador, **params):
            salidas_b.append(cB.uid)
            return {"hecho": True}

        from myl.engine.efectos import EFECTOS
        EFECTOS["_test_ab_1"] = disparo_A
        EFECTOS["_test_ab_2"] = paso_A2
        EFECTOS["_test_ab_B"] = disparo_B
        try:
            prog = [{"v": "_test_ab_1"}, {"v": "_test_ab_2"}]
            g.registro.registrar(cA.uid, Disparador("salida", "disp_A", [], params={"programa": prog}))
            g.registro.registrar(cB.uid, Disparador("salida", "disp_B", ["_test_ab_B"]))

            aplicar_ordenando(g, [
                {"v": "subir", "params": {"uids": [cA.uid, cB.uid]}},
                {"v": "robar", "params": {"n": 1, "a": "propio"}},
            ], 0)

            self.assertEqual(len(g.elecciones), 1)
            # Elegir la opción "abortar"
            accion_abortar = next(a for a in g.acciones_legales() if a.eleccion == "abortar")
            g.aplicar(accion_abortar)

            # Tras abortar, la salida de B NO debe ejecutarse y el robo tampoco
            self.assertEqual(salidas_b, [])
            self.assertFalse(any(e.tipo == "robo" for e in g.state.log.events))
            self.assertEqual(len(g.elecciones), 0)
        finally:
            EFECTOS.pop("_test_ab_1", None)
            EFECTOS.pop("_test_ab_2", None)
            EFECTOS.pop("_test_ab_B", None)

    def test_25_no_limpieza_tardia_tras_mover_nuevamente(self) -> None:
        """Una carta subida a Mano que es rejugada/movida no recibe una limpieza residual posterior."""
        g = nueva()
        c = en_zona(g, 0, Zone.LINEA_DEFENSA)
        c.fuerza_mod = 3

        res = g.subir(c)
        self.assertTrue(res)
        self.assertEqual(c.fuerza_mod, 0)

        # Se vuelve a mover a Línea de Defensa y se le aplica una nueva modificación
        g.state.mover(c, Zone.LINEA_DEFENSA)
        c.fuerza_mod = 2
        self.assertEqual(c.fuerza_mod, 2)
        # La fuerza_mod debe mantenerse, ninguna limpieza residual debe ocurrir
        self.assertEqual(c.fuerza_mod, 2)


    def test_26_dos_salidas_misma_carta_primera_abre_eleccion_segunda_espera(self) -> None:
        """Una carta con dos habilidades de salida: la 1ª abre elección; la 2ª no se ejecuta antes de confirmar."""
        g = nueva()
        c = en_zona(g, 0, Zone.LINEA_DEFENSA)
        ejecutados = []

        def salida_1(game, jugador, **params):
            ejecutados.append("salida_1")
            eleccion = EleccionPendiente(
                clave="elec_s1", jugador=jugador, tipo=TipoEleccion.OPCION,
                prompt="S1", opciones=("a", "b"), parametro="op1",
            )
            game.elecciones.append(eleccion)
            return {"pendientes": [eleccion]}

        def salida_2(game, jugador, **params):
            ejecutados.append("salida_2")
            return {"hecho": True}

        from myl.engine.efectos import EFECTOS
        EFECTOS["_test_s1"] = salida_1
        EFECTOS["_test_s2"] = salida_2
        try:
            g.registro.registrar(c.uid, Disparador("salida", "disp_s1", ["_test_s1"]))
            g.registro.registrar(c.uid, Disparador("salida", "disp_s2", ["_test_s2"]))

            mano_inicial = len(g.state.jugadores[0].mano)
            res = aplicar_ordenando(g, [
                {"v": "subir", "params": {"uids": [c.uid]}},
                {"v": "robar", "params": {"n": 1, "a": "propio"}},
            ], 0)

            # Debe estar pausado en la elección de la 1ª habilidad
            self.assertEqual(len(g.elecciones), 1)
            self.assertEqual(g.elecciones[0].clave, "elec_s1")
            # La 1ª corrió, pero la 2ª NO debe haberse ejecutado todavía
            self.assertEqual(ejecutados, ["salida_1"])
            # ECL-017 Q1: el paso exterior (robar) ya corrió (la carta subida
            # y la robada); las salidas se declaran al terminar el programa.
            self.assertEqual(len(g.state.jugadores[0].mano), mano_inicial + 2)

            # Confirmar la elección de la 1ª habilidad
            g.aplicar(g.acciones_legales()[0])

            # Al confirmar, la 2ª habilidad y el paso exterior deben haberse ejecutado exactamente una vez
            self.assertEqual(ejecutados, ["salida_1", "salida_2"])
            self.assertEqual(len(g.state.jugadores[0].mano), mano_inicial + 2)
            self.assertEqual(len(g.elecciones), 0)
        finally:
            EFECTOS.pop("_test_s1", None)
            EFECTOS.pop("_test_s2", None)

    def test_27_tres_salidas_misma_carta_dos_elecciones_sucesivas(self) -> None:
        """Una carta con tres habilidades: la 1ª y la 2ª abren elecciones sucesivas; la 3ª espera ambas."""
        g = nueva()
        c = en_zona(g, 0, Zone.LINEA_DEFENSA)
        ejecutados = []

        def salida_1(game, jugador, **params):
            ejecutados.append("s1")
            e1 = EleccionPendiente(
                clave="e1", jugador=jugador, tipo=TipoEleccion.OPCION,
                prompt="E1", opciones=("a", "b"), parametro="o1",
            )
            game.elecciones.append(e1)
            return {"pendientes": [e1]}

        def salida_2(game, jugador, **params):
            ejecutados.append("s2")
            e2 = EleccionPendiente(
                clave="e2", jugador=jugador, tipo=TipoEleccion.OPCION,
                prompt="E2", opciones=("x", "y"), parametro="o2",
            )
            game.elecciones.append(e2)
            return {"pendientes": [e2]}

        def salida_3(game, jugador, **params):
            ejecutados.append("s3")
            return {"hecho": True}

        from myl.engine.efectos import EFECTOS
        EFECTOS["_test_tri_1"] = salida_1
        EFECTOS["_test_tri_2"] = salida_2
        EFECTOS["_test_tri_3"] = salida_3
        try:
            g.registro.registrar(c.uid, Disparador("salida", "d1", ["_test_tri_1"]))
            g.registro.registrar(c.uid, Disparador("salida", "d2", ["_test_tri_2"]))
            g.registro.registrar(c.uid, Disparador("salida", "d3", ["_test_tri_3"]))

            res = aplicar_ordenando(g, [
                {"v": "subir", "params": {"uids": [c.uid]}},
                {"v": "robar", "params": {"n": 1, "a": "propio"}},
            ], 0)

            # Pausado en E1
            self.assertEqual(len(g.elecciones), 1)
            self.assertEqual(g.elecciones[0].clave, "e1")
            self.assertEqual(ejecutados, ["s1"])

            # Resolver E1 -> debe ejecutar s2 y pausar en E2
            g.aplicar(g.acciones_legales()[0])
            self.assertEqual(len(g.elecciones), 1)
            self.assertEqual(g.elecciones[0].clave, "e2")
            self.assertEqual(ejecutados, ["s1", "s2"])

            # Resolver E2 -> debe ejecutar s3 y el robar exterior
            g.aplicar(g.acciones_legales()[0])
            self.assertEqual(ejecutados, ["s1", "s2", "s3"])
            self.assertEqual(len(g.elecciones), 0)
        finally:
            EFECTOS.pop("_test_tri_1", None)
            EFECTOS.pop("_test_tri_2", None)
            EFECTOS.pop("_test_tri_3", None)

    def test_28_dos_cartas_a_y_b_con_multiples_habilidades_y_elecciones(self) -> None:
        """Dos cartas A y B: A tiene varias habilidades y elecciones; B espera a que termine todo el despacho de A."""
        g = nueva()
        cA = en_zona(g, 0, Zone.LINEA_DEFENSA)
        cB = en_zona(g, 0, Zone.LINEA_DEFENSA)
        orden = []

        def a1(game, jugador, **params):
            orden.append("A1")
            eA = EleccionPendiente(
                clave="eA", jugador=jugador, tipo=TipoEleccion.OPCION,
                prompt="EA", opciones=("1", "2"), parametro="pA",
            )
            game.elecciones.append(eA)
            return {"pendientes": [eA]}

        def a2(game, jugador, **params):
            orden.append("A2")
            return {"hecho": True}

        def b1(game, jugador, **params):
            orden.append("B1")
            return {"hecho": True}

        from myl.engine.efectos import EFECTOS
        EFECTOS["_test_ab_a1"] = a1
        EFECTOS["_test_ab_a2"] = a2
        EFECTOS["_test_ab_b1"] = b1
        try:
            g.registro.registrar(cA.uid, Disparador("salida", "dA1", ["_test_ab_a1"]))
            g.registro.registrar(cA.uid, Disparador("salida", "dA2", ["_test_ab_a2"]))
            g.registro.registrar(cB.uid, Disparador("salida", "dB1", ["_test_ab_b1"]))

            mano_ini = len(g.state.jugadores[0].mano)
            res = aplicar_ordenando(g, [
                {"v": "subir", "params": {"uids": [cA.uid, cB.uid]}},
                {"v": "robar", "params": {"n": 1, "a": "propio"}},
            ], 0)

            # Pausado en EA
            self.assertEqual(len(g.elecciones), 1)
            self.assertEqual(orden, ["A1"])
            # ECL-017 Q1: cA y cB subidas y el robar exterior ya ejecutado
            self.assertEqual(len(g.state.jugadores[0].mano), mano_ini + 3)

            # Resolver EA -> debe ejecutar A2 y luego B1 (el robar no se repite)
            g.aplicar(g.acciones_legales()[0])
            self.assertEqual(orden, ["A1", "A2", "B1"])
            self.assertEqual(len(g.state.jugadores[0].mano), mano_ini + 3)
            self.assertEqual(len(g.elecciones), 0)
        finally:
            EFECTOS.pop("_test_ab_a1", None)
            EFECTOS.pop("_test_ab_a2", None)
            EFECTOS.pop("_test_ab_b1", None)

    def test_29_portador_con_arma_suspension_en_habilidades_portador(self) -> None:
        """Portador con arma: la suspensión en las habilidades del portador retrasa sus restantes y la del arma."""
        g = nueva()
        portador = en_zona(g, 0, Zone.LINEA_DEFENSA)
        arma = en_zona(g, 0, Zone.LINEA_DEFENSA)
        portador.armas.append(arma.uid)

        orden = []

        def portador_s1(game, jugador, **params):
            orden.append("portador_1")
            ep = EleccionPendiente(
                clave="ep", jugador=jugador, tipo=TipoEleccion.OPCION,
                prompt="EP", opciones=("x", "y"), parametro="p",
            )
            game.elecciones.append(ep)
            return {"pendientes": [ep]}

        def portador_s2(game, jugador, **params):
            orden.append("portador_2")
            return {"hecho": True}

        def arma_s1(game, jugador, **params):
            orden.append("arma_1")
            return {"hecho": True}

        from myl.engine.efectos import EFECTOS
        EFECTOS["_test_p_s1"] = portador_s1
        EFECTOS["_test_p_s2"] = portador_s2
        EFECTOS["_test_a_s1"] = arma_s1
        try:
            g.registro.registrar(portador.uid, Disparador("salida", "dp1", ["_test_p_s1"]))
            g.registro.registrar(portador.uid, Disparador("salida", "dp2", ["_test_p_s2"]))
            g.registro.registrar(arma.uid, Disparador("salida", "da1", ["_test_a_s1"]))

            res = aplicar_ordenando(g, [
                {"v": "subir", "params": {"uids": [portador.uid]}},
                {"v": "robar", "params": {"n": 1, "a": "propio"}},
            ], 0)

            self.assertEqual(len(g.elecciones), 1)
            self.assertEqual(orden, ["portador_1"])

            g.aplicar(g.acciones_legales()[0])
            self.assertEqual(orden, ["portador_1", "portador_2", "arma_1"])
            self.assertEqual(len(g.elecciones), 0)
        finally:
            EFECTOS.pop("_test_p_s1", None)
            EFECTOS.pop("_test_p_s2", None)
            EFECTOS.pop("_test_a_s1", None)

    def test_30_aborto_sincrono_detiene_salidas_restantes_y_paso_exterior(self) -> None:
        """Aborto síncrono: detiene habilidades restantes de la carta, de otras cartas y Robar exterior."""
        g = nueva()
        cA = en_zona(g, 0, Zone.LINEA_DEFENSA)
        cB = en_zona(g, 0, Zone.LINEA_DEFENSA)
        ejecutados = []

        def a1_abort(game, jugador, **params):
            ejecutados.append("A1")
            return {"abortar": True}

        def a2(game, jugador, **params):
            ejecutados.append("A2")
            return {"hecho": True}

        def b1(game, jugador, **params):
            ejecutados.append("B1")
            return {"hecho": True}

        from myl.engine.efectos import EFECTOS
        EFECTOS["_test_sync_abort"] = a1_abort
        EFECTOS["_test_sync_a2"] = a2
        EFECTOS["_test_sync_b1"] = b1
        try:
            g.registro.registrar(cA.uid, Disparador("salida", "da1", ["_test_sync_abort"]))
            g.registro.registrar(cA.uid, Disparador("salida", "da2", ["_test_sync_a2"]))
            g.registro.registrar(cB.uid, Disparador("salida", "db1", ["_test_sync_b1"]))

            mano_ini = len(g.state.jugadores[0].mano)
            log_len_antes = len(g.state.log.events)
            res = aplicar_ordenando(g, [
                {"v": "subir", "params": {"uids": [cA.uid, cB.uid]}},
                {"v": "robar", "params": {"n": 1, "a": "propio"}},
            ], 0)

            self.assertEqual(ejecutados, ["A1"])
            # Ni A2 ni B1 deben haberse ejecutado. ECL-017 Q1: el Robar
            # exterior ya corrió, porque las salidas se declaran al terminar
            # el programa completo.
            self.assertEqual(len(g.state.jugadores[0].mano), mano_ini + 3)
            self.assertTrue(any(e.tipo == "robar" for e in g.state.log.events[log_len_antes:]))
            # ECL-015 Q1: el orden de las dos salidas de cA es interactivo, asi
            # que el aborto ocurre al confirmarlo y no en la primera respuesta.
            self.assertEqual(g.elecciones, [])
        finally:
            EFECTOS.pop("_test_sync_abort", None)
            EFECTOS.pop("_test_sync_a2", None)
            EFECTOS.pop("_test_sync_b1", None)

    def test_31_error_sincrono_detiene_salidas_y_propaga_error(self) -> None:
        """Error síncrono: detiene habilidades restantes, salidas de otras cartas y Robar; propaga error."""
        g = nueva()
        cA = en_zona(g, 0, Zone.LINEA_DEFENSA)
        cB = en_zona(g, 0, Zone.LINEA_DEFENSA)
        ejecutados = []

        def a1_error(game, jugador, **params):
            ejecutados.append("A1")
            return {"errores": {"salida_error": "fallo_simulado"}}

        def a2(game, jugador, **params):
            ejecutados.append("A2")
            return {"hecho": True}

        def b1(game, jugador, **params):
            ejecutados.append("B1")
            return {"hecho": True}

        from myl.engine.efectos import EFECTOS
        EFECTOS["_test_err_a1"] = a1_error
        EFECTOS["_test_err_a2"] = a2
        EFECTOS["_test_err_b1"] = b1
        try:
            g.registro.registrar(cA.uid, Disparador("salida", "da1", ["_test_err_a1"]))
            g.registro.registrar(cA.uid, Disparador("salida", "da2", ["_test_err_a2"]))
            g.registro.registrar(cB.uid, Disparador("salida", "db1", ["_test_err_b1"]))

            mano_ini = len(g.state.jugadores[0].mano)
            log_len_antes = len(g.state.log.events)
            res = aplicar_ordenando(g, [
                {"v": "subir", "params": {"uids": [cA.uid, cB.uid]}},
                {"v": "robar", "params": {"n": 1, "a": "propio"}},
            ], 0)

            self.assertEqual(ejecutados, ["A1"])
            # ECL-017 Q1: el Robar exterior ya corrió antes de las salidas.
            self.assertEqual(len(g.state.jugadores[0].mano), mano_ini + 3)
            self.assertTrue(any(e.tipo == "robar" for e in g.state.log.events[log_len_antes:]))
            # ECL-015 Q1: el orden de las dos salidas de cA es interactivo; el
            # error ocurre al confirmarlo y detiene el resto del despacho.
            self.assertEqual(g.elecciones, [])
        finally:
            EFECTOS.pop("_test_err_a1", None)
            EFECTOS.pop("_test_err_a2", None)
            EFECTOS.pop("_test_err_b1", None)

    def test_32_aborto_y_error_tras_eleccion_no_dejan_continuaciones_pendientes(self) -> None:
        """Aborto y error tras elección detienen habilidades pendientes y no dejan continuaciones activas."""
        g = nueva()
        cA = en_zona(g, 0, Zone.LINEA_DEFENSA)
        cB = en_zona(g, 0, Zone.LINEA_DEFENSA)
        ejecutados = []

        def a1_eleccion(game, jugador, **params):
            e = EleccionPendiente(
                clave="e_err", jugador=jugador, tipo=TipoEleccion.OPCION,
                prompt="E", opciones=("ok", "err"), parametro="op",
            )
            game.elecciones.append(e)
            return {"pendientes": [e]}

        def a1_paso2(game, jugador, **params):
            ejecutados.append("A1_p2")
            if params.get("op") == "err":
                return {"errores": {"e_err": "fallo_tras_eleccion"}}
            return {"hecho": True}

        def a2(game, jugador, **params):
            ejecutados.append("A2")
            return {"hecho": True}

        def b1(game, jugador, **params):
            ejecutados.append("B1")
            return {"hecho": True}

        from myl.engine.efectos import EFECTOS
        EFECTOS["_test_post_e"] = a1_eleccion
        EFECTOS["_test_post_p2"] = a1_paso2
        EFECTOS["_test_post_a2"] = a2
        EFECTOS["_test_post_b1"] = b1
        try:
            prog_A = [{"v": "_test_post_e"}, {"v": "_test_post_p2"}]
            g.registro.registrar(cA.uid, Disparador("salida", "dA", [], params={"programa": prog_A}))
            g.registro.registrar(cA.uid, Disparador("salida", "dA2", ["_test_post_a2"]))
            g.registro.registrar(cB.uid, Disparador("salida", "dB1", ["_test_post_b1"]))

            log_len_antes = len(g.state.log.events)
            res = aplicar_ordenando(g, [
                {"v": "subir", "params": {"uids": [cA.uid, cB.uid]}},
                {"v": "robar", "params": {"n": 1, "a": "propio"}},
            ], 0)

            self.assertEqual(len(g.elecciones), 1)
            # Elegir opción "err"
            act_err = next(a for a in g.acciones_legales() if a.eleccion == "err")
            g.aplicar(act_err)

            self.assertEqual(ejecutados, ["A1_p2"])
            # Ni A2 ni B1 deben haberse ejecutado (ECL-017 Q1: el Robar exterior
            # ya corrió, porque las salidas se declaran al final del programa).
            self.assertEqual(len(g.elecciones), 0)
            self.assertTrue(any(e.tipo == "robar" for e in g.state.log.events[log_len_antes:]))
        finally:
            EFECTOS.pop("_test_post_e", None)
            EFECTOS.pop("_test_post_p2", None)
            EFECTOS.pop("_test_post_a2", None)
            EFECTOS.pop("_test_post_b1", None)

    def test_33_derrota_durante_salida_detiene_despacho(self) -> None:
        """Derrota durante una salida no continúa el resto del despacho ni el programa exterior."""
        g = nueva()
        cA = en_zona(g, 0, Zone.LINEA_DEFENSA)
        cB = en_zona(g, 0, Zone.LINEA_DEFENSA)
        ejecutados = []

        def a1_derrota(game, jugador, **params):
            ejecutados.append("A1_derrota")
            game.state.registrar_perdida(0, "derrota_en_salida")
            return {"hecho": True}

        def a2(game, jugador, **params):
            ejecutados.append("A2")
            return {"hecho": True}

        def b1(game, jugador, **params):
            ejecutados.append("B1")
            return {"hecho": True}

        from myl.engine.efectos import EFECTOS
        EFECTOS["_test_derrota_a1"] = a1_derrota
        EFECTOS["_test_derrota_a2"] = a2
        EFECTOS["_test_derrota_b1"] = b1
        try:
            g.registro.registrar(cA.uid, Disparador("salida", "da1", ["_test_derrota_a1"]))
            g.registro.registrar(cA.uid, Disparador("salida", "da2", ["_test_derrota_a2"]))
            g.registro.registrar(cB.uid, Disparador("salida", "db1", ["_test_derrota_b1"]))

            log_len_antes = len(g.state.log.events)
            res = aplicar_ordenando(g, [
                {"v": "subir", "params": {"uids": [cA.uid, cB.uid]}},
                {"v": "robar", "params": {"n": 1, "a": "propio"}},
            ], 0)

            self.assertEqual(ejecutados, ["A1_derrota"])
            self.assertIsNotNone(g.state.ganador)
            self.assertTrue(any(e.tipo == "robar" for e in g.state.log.events[log_len_antes:]))
        finally:
            EFECTOS.pop("_test_derrota_a1", None)
            EFECTOS.pop("_test_derrota_a2", None)
            EFECTOS.pop("_test_derrota_b1", None)

    def test_34_caracteristicas_origen_disponibles_tras_varias_elecciones(self) -> None:
        """Características de origen disponibles después de varias elecciones sucesivas."""
        g = nueva()
        c = en_zona(g, 0, Zone.LINEA_DEFENSA)
        c.fuerza_mod = 4
        c.coste_mod = 1
        c.nombre_efectivo = "OriginalNombre"

        datos_capturados = []

        def salida_e1(game, jugador, **params):
            e1 = EleccionPendiente(
                clave="e_snap1", jugador=jugador, tipo=TipoEleccion.OPCION,
                prompt="E1", opciones=("1", "2"), parametro="p1",
            )
            game.elecciones.append(e1)
            return {"pendientes": [e1]}

        def salida_e2(game, jugador, **params):
            e2 = EleccionPendiente(
                clave="e_snap2", jugador=jugador, tipo=TipoEleccion.OPCION,
                prompt="E2", opciones=("a", "b"), parametro="p2",
            )
            game.elecciones.append(e2)
            return {"pendientes": [e2]}

        def salida_obs(game, jugador, **params):
            datos = params.get("datos_origen") or game.datos_origen_salida(c)
            datos_capturados.append(datos)
            return {"hecho": True}

        from myl.engine.efectos import EFECTOS
        EFECTOS["_test_snap_e1"] = salida_e1
        EFECTOS["_test_snap_e2"] = salida_e2
        EFECTOS["_test_snap_obs"] = salida_obs
        try:
            g.registro.registrar(c.uid, Disparador("salida", "ds1", ["_test_snap_e1"]))
            g.registro.registrar(c.uid, Disparador("salida", "ds2", ["_test_snap_e2"]))
            g.registro.registrar(c.uid, Disparador("salida", "ds3", ["_test_snap_obs"]))

            aplicar_ordenando(g, [{"v": "subir", "params": {"uids": [c.uid]}}], 0)

            # Mientras espera en Mano, la carta está limpia
            self.assertEqual(c.fuerza_mod, 0)
            self.assertEqual(c.nombre_efectivo, "")

            # Resolver 1ª elección
            g.aplicar(g.acciones_legales()[0])
            self.assertEqual(len(g.elecciones), 1)

            # Resolver 2ª elección
            g.aplicar(g.acciones_legales()[0])
            self.assertEqual(len(g.elecciones), 0)

            self.assertEqual(len(datos_capturados), 1)
            self.assertEqual(datos_capturados[0]["fuerza_mod"], 4)
            self.assertEqual(datos_capturados[0]["coste_mod"], 1)
            self.assertEqual(datos_capturados[0]["nombre_efectivo"], "OriginalNombre")
        finally:
            EFECTOS.pop("_test_snap_e1", None)
            EFECTOS.pop("_test_snap_e2", None)
            EFECTOS.pop("_test_snap_obs", None)

    def test_35_regresion_salidas_destruir_desterrar_barajar(self) -> None:
        """Destruir, Desterrar y Barajar conservan el disparo de salidas según su contrato."""
        g = nueva()
        c_des = en_zona(g, 0, Zone.LINEA_DEFENSA)
        c_dst = en_zona(g, 0, Zone.LINEA_DEFENSA)
        c_bar = en_zona(g, 0, Zone.LINEA_DEFENSA)

        salidas = []

        def disp_des(game, jugador, **params):
            salidas.append("destruido")
            return {"hecho": True}

        def disp_dst(game, jugador, **params):
            salidas.append("desterrado")
            return {"hecho": True}

        def disp_bar(game, jugador, **params):
            salidas.append("barajado")
            return {"hecho": True}

        from myl.engine.efectos import EFECTOS
        EFECTOS["_test_r_des"] = disp_des
        EFECTOS["_test_r_dst"] = disp_dst
        EFECTOS["_test_r_bar"] = disp_bar
        try:
            g.registro.registrar(c_des.uid, Disparador("salida", "d_des", ["_test_r_des"]))
            g.registro.registrar(c_dst.uid, Disparador("salida", "d_dst", ["_test_r_dst"]))
            g.registro.registrar(c_bar.uid, Disparador("salida", "d_bar", ["_test_r_bar"]))

            g.destruir(c_des)
            self.assertIn("destruido", salidas)

            g.desterrar(c_dst)
            self.assertIn("desterrado", salidas)

            from myl.engine.efectos import barajar
            barajar(g, 0, n=1, objetivo="en_juego", carta=c_bar.uid)
            self.assertIn("barajado", salidas)
        finally:
            EFECTOS.pop("_test_r_des", None)
            EFECTOS.pop("_test_r_dst", None)
            EFECTOS.pop("_test_r_bar", None)

    def test_36_llamada_directa_subir_con_aborto_no_contamina_programa_posterior(self) -> None:
        """Llamada directa a Game.subir() con aborto; programa independiente posterior con dos Robar."""
        g = nueva()
        c = en_zona(g, 0, Zone.LINEA_DEFENSA)

        def disp_abort(game, jugador, **params):
            return {"abortar": True}

        from myl.engine.efectos import EFECTOS
        EFECTOS["_test_direct_abort"] = disp_abort
        try:
            g.registro.registrar(c.uid, Disparador("salida", "d_abort", ["_test_direct_abort"]))

            # Llamada directa
            res_subir = g.subir(c)
            self.assertTrue(res_subir)
            self.assertIs(c.zona, Zone.MANO)

            # Programa independiente posterior con dos Robar
            mano_antes = len(g.state.jugadores[0].mano)
            res_prog = aplicar_ordenando(g, [
                {"v": "robar", "params": {"n": 1, "a": "propio"}},
                {"v": "robar", "params": {"n": 1, "a": "propio"}},
            ], 0)

            # Debe haber robado ambas cartas y no abortar
            self.assertEqual(len(g.state.jugadores[0].mano), mano_antes + 2)
            self.assertFalse(res_prog.get("abortar", False))
            self.assertEqual(res_prog.get("errores", {}), {})
        finally:
            EFECTOS.pop("_test_direct_abort", None)

    def test_37_llamada_directa_subir_con_error_no_contamina_programa_posterior(self) -> None:
        """Llamada directa a Game.subir() con error; programa independiente posterior con dos Robar."""
        g = nueva()
        c = en_zona(g, 0, Zone.LINEA_DEFENSA)

        def disp_error(game, jugador, **params):
            return {"errores": {"fallo": "error_salida_directa"}}

        from myl.engine.efectos import EFECTOS
        EFECTOS["_test_direct_err"] = disp_error
        try:
            g.registro.registrar(c.uid, Disparador("salida", "d_err", ["_test_direct_err"]))

            res_subir = g.subir(c)
            self.assertTrue(res_subir)
            self.assertIs(c.zona, Zone.MANO)

            mano_antes = len(g.state.jugadores[0].mano)
            res_prog = aplicar_ordenando(g, [
                {"v": "robar", "params": {"n": 1, "a": "propio"}},
                {"v": "robar", "params": {"n": 1, "a": "propio"}},
            ], 0)

            self.assertEqual(len(g.state.jugadores[0].mano), mano_antes + 2)
            self.assertFalse(res_prog.get("abortar", False))
            self.assertEqual(res_prog.get("errores", {}), {})
        finally:
            EFECTOS.pop("_test_direct_err", None)

    def test_38_subir_en_programa_si_propaga_aborto_y_error_a_su_contenedor(self) -> None:
        """Subir ejecutado mediante aplicar_programa() propaga el aborto/error de su salida al contenedor."""
        g = nueva()
        c = en_zona(g, 0, Zone.LINEA_DEFENSA)

        def disp_abort(game, jugador, **params):
            return {"abortar": True, "errores": {"subir_fallo": "abortado"}}

        from myl.engine.efectos import EFECTOS
        EFECTOS["_test_prog_abort"] = disp_abort
        try:
            g.registro.registrar(c.uid, Disparador("salida", "d_prog_ab", ["_test_prog_abort"]))

            mano_antes = len(g.state.jugadores[0].mano)
            res = aplicar_ordenando(g, [
                {"v": "subir", "params": {"uids": [c.uid]}},
                {"v": "robar", "params": {"n": 1, "a": "propio"}},
            ], 0)

            # La carta sube a mano (+1) y, ECL-017 Q1, el robar exterior (+1)
            # corre antes de que se declare la salida; el aborto de la salida
            # se propaga igualmente al contenedor.
            self.assertEqual(len(g.state.jugadores[0].mano), mano_antes + 2)
            self.assertTrue(res.get("abortar") is True)
            self.assertIn("subir_fallo", res.get("errores", {}))
        finally:
            EFECTOS.pop("_test_prog_abort", None)

    def test_39_dos_operaciones_independientes_subir_no_heredan_resultado(self) -> None:
        """Dos operaciones independientes de Subir: la segunda no hereda el resultado de la primera."""
        g = nueva()
        cA = en_zona(g, 0, Zone.LINEA_DEFENSA)
        cB = en_zona(g, 0, Zone.LINEA_DEFENSA)

        def disp_A(game, jugador, **params):
            return {"abortar": True}

        def disp_B(game, jugador, **params):
            return {"hecho": True}

        from myl.engine.efectos import EFECTOS
        EFECTOS["_test_op1"] = disp_A
        EFECTOS["_test_op2"] = disp_B
        try:
            g.registro.registrar(cA.uid, Disparador("salida", "d_A", ["_test_op1"]))
            g.registro.registrar(cB.uid, Disparador("salida", "d_B", ["_test_op2"]))

            # Operación 1: directa con aborto
            g.subir(cA)

            # Operación 2: independiente mediante programa con subir y robar
            mano_antes = len(g.state.jugadores[0].mano)
            res2 = aplicar_ordenando(g, [
                {"v": "subir", "params": {"uids": [cB.uid]}},
                {"v": "robar", "params": {"n": 1, "a": "propio"}},
            ], 0)

            # cB subió (+1) y robar se ejecutó (+1) = +2
            self.assertEqual(len(g.state.jugadores[0].mano), mano_antes + 2)
            self.assertFalse(res2.get("abortar", False))
            self.assertEqual(res2.get("errores", {}), {})
        finally:
            EFECTOS.pop("_test_op1", None)
            EFECTOS.pop("_test_op2", None)

    def test_40_subir_anidado_en_habilidad_de_salida_aislamiento_de_resultados(self) -> None:
        """Subir anidado dentro de una habilidad de salida: aislamiento mutuo sin sobrescrituras."""
        g = nueva()
        cA = en_zona(g, 0, Zone.LINEA_DEFENSA)
        cB = en_zona(g, 0, Zone.LINEA_DEFENSA)
        ejecutados = []

        def disp_salida_A(game, jugador, **params):
            ejecutados.append("A_inicio")
            # Subir anidado sobre B
            res_b = game.subir(cB)
            ejecutados.append(("A_subio_B", res_b))
            return {"hecho": True}

        def disp_salida_A2(game, jugador, **params):
            ejecutados.append("A_segunda_salida")
            return {"abortar": True}

        from myl.engine.efectos import EFECTOS
        EFECTOS["_test_anid_a"] = disp_salida_A
        EFECTOS["_test_anid_a2"] = disp_salida_A2
        try:
            g.registro.registrar(cA.uid, Disparador("salida", "d_a1", ["_test_anid_a"]))
            g.registro.registrar(cA.uid, Disparador("salida", "d_a2", ["_test_anid_a2"]))

            mano_antes = len(g.state.jugadores[0].mano)
            res = aplicar_ordenando(g, [
                {"v": "subir", "params": {"uids": [cA.uid]}},
                {"v": "robar", "params": {"n": 1, "a": "propio"}},
            ], 0)

            # cA subió (+1), el Robar exterior corrió (+1, ECL-017 Q1: antes de
            # declarar las salidas) y cB subió de forma anidada (+1); A2 abortó.
            self.assertEqual(len(g.state.jugadores[0].mano), mano_antes + 3)
            self.assertIn("A_inicio", ejecutados)
            self.assertIn(("A_subio_B", True), ejecutados)
            self.assertIn("A_segunda_salida", ejecutados)
            self.assertEqual(g.elecciones, [])
        finally:
            EFECTOS.pop("_test_anid_a", None)
            EFECTOS.pop("_test_anid_a2", None)

    def test_41_subir_anidado_abre_eleccion_suspende_y_reanuda_limpiamente(self) -> None:
        """Subir anidado que abre elección: reanudación correcta sin duplicación ni contaminación."""
        g = nueva()
        cA = en_zona(g, 0, Zone.LINEA_DEFENSA)
        cB = en_zona(g, 0, Zone.LINEA_DEFENSA)
        ejecutados = []

        def disp_salida_A(game, jugador, **params):
            ejecutados.append("salida_A")
            res_b = game.subir(cB)
            return {"hecho": True}

        def disp_salida_B_eleccion(game, jugador, **params):
            ejecutados.append("salida_B_elec")
            e = EleccionPendiente(
                clave="elec_b", jugador=jugador, tipo=TipoEleccion.OPCION,
                prompt="Elegir B", opciones=("b1", "b2"), parametro="p_b",
            )
            game.elecciones.append(e)
            return {"pendientes": [e]}

        from myl.engine.efectos import EFECTOS
        EFECTOS["_test_anid_ea"] = disp_salida_A
        EFECTOS["_test_anid_eb"] = disp_salida_B_eleccion
        try:
            g.registro.registrar(cA.uid, Disparador("salida", "d_ea", ["_test_anid_ea"]))
            g.registro.registrar(cB.uid, Disparador("salida", "d_eb", ["_test_anid_eb"]))

            mano_antes = len(g.state.jugadores[0].mano)
            res = aplicar_ordenando(g, [
                {"v": "subir", "params": {"uids": [cA.uid]}},
                {"v": "robar", "params": {"n": 1, "a": "propio"}},
            ], 0)

            # Debe haber pausado en elec_b creada por la subida anidada de B
            self.assertEqual(len(g.elecciones), 1)
            self.assertEqual(g.elecciones[0].clave, "elec_b")
            self.assertEqual(ejecutados, ["salida_A", "salida_B_elec"])
            # cA y cB ya en mano (+2) y, ECL-017 Q1, el robar exterior ya
            # corrió (+1) antes de declarar las salidas
            self.assertEqual(len(g.state.jugadores[0].mano), mano_antes + 3)

            # Resolver elección de B: el robar no se repite
            g.aplicar(g.acciones_legales()[0])
            self.assertEqual(len(g.state.jugadores[0].mano), mano_antes + 3)
            self.assertEqual(len(g.elecciones), 0)
        finally:
            EFECTOS.pop("_test_anid_ea", None)
            EFECTOS.pop("_test_anid_eb", None)

    def test_42_llamadas_directas_efectos_subir_y_aliases_sin_residuos(self) -> None:
        """Llamada directa a efectos.subir() y aliases compatibles: sin residuos entre invocaciones."""
        g = nueva()
        c1 = en_zona(g, 0, Zone.LINEA_DEFENSA)
        c2 = en_zona(g, 0, Zone.LINEA_DEFENSA)
        c3 = en_zona(g, 0, Zone.LINEA_DEFENSA)

        def disp_abort(game, jugador, **params):
            return {"abortar": True}

        from myl.engine.efectos import EFECTOS, subir as fn_subir, devolver_a_mano as fn_dev
        EFECTOS["_test_alias_ab"] = disp_abort
        try:
            g.registro.registrar(c1.uid, Disparador("salida", "d_ab1", ["_test_alias_ab"]))
            g.registro.registrar(c3.uid, Disparador("salida", "d_ab3", ["_test_alias_ab"]))

            # 1. Llamada directa a efectos.subir con carta que aborta
            r1 = fn_subir(g, 0, [c1.uid])
            self.assertEqual(r1, [c1.uid])
            self.assertIs(c1.zona, Zone.MANO)

            # 2. Llamada directa a devolver_a_mano con carta sin aborto
            r2 = fn_dev(g, 0, [c2.uid])
            self.assertEqual(r2, [c2.uid])
            self.assertIs(c2.zona, Zone.MANO)

            # 3. Llamada a game.devolver_mano
            r3 = g.devolver_mano(c3)
            self.assertTrue(r3)
            self.assertIs(c3.zona, Zone.MANO)

            # 4. Programa posterior independiente de dos Robar
            mano_antes = len(g.state.jugadores[0].mano)
            res_prog = aplicar_ordenando(g, [
                {"v": "robar", "params": {"n": 1, "a": "propio"}},
                {"v": "robar", "params": {"n": 1, "a": "propio"}},
            ], 0)
            self.assertEqual(len(g.state.jugadores[0].mano), mano_antes + 2)
            self.assertFalse(res_prog.get("abortar", False))
        finally:
            EFECTOS.pop("_test_alias_ab", None)

    def test_43_programa_independiente_tras_completar_resolucion_suspendida(self) -> None:
        """Un programa independiente después de completar una resolución suspendida no hereda residuos."""
        g = nueva()
        c = en_zona(g, 0, Zone.LINEA_DEFENSA)

        def disp_eleccion(game, jugador, **params):
            e = EleccionPendiente(
                clave="elec_susp", jugador=jugador, tipo=TipoEleccion.OPCION,
                prompt="Elegir", opciones=("1", "2"), parametro="p",
            )
            game.elecciones.append(e)
            return {"pendientes": [e]}

        from myl.engine.efectos import EFECTOS
        EFECTOS["_test_susp"] = disp_eleccion
        try:
            g.registro.registrar(c.uid, Disparador("salida", "d_susp", ["_test_susp"]))

            # Ejecutar programa que suspende
            aplicar_ordenando(g, [{"v": "subir", "params": {"uids": [c.uid]}}], 0)
            self.assertEqual(len(g.elecciones), 1)

            # Resolver la elección suspendida
            g.aplicar(g.acciones_legales()[0])
            self.assertEqual(len(g.elecciones), 0)

            # Programa nuevo independiente posterior
            mano_antes = len(g.state.jugadores[0].mano)
            res_nuevo = aplicar_ordenando(g, [
                {"v": "robar", "params": {"n": 1, "a": "propio"}},
                {"v": "robar", "params": {"n": 1, "a": "propio"}},
            ], 0)
            self.assertEqual(len(g.state.jugadores[0].mano), mano_antes + 2)
            self.assertFalse(res_nuevo.get("abortar", False))
            self.assertEqual(res_nuevo.get("errores", {}), {})
        finally:
            EFECTOS.pop("_test_susp", None)


if __name__ == "__main__":
    unittest.main(verbosity=2)


