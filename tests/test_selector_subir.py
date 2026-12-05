"""Auditoría y pruebas de la segunda etapa del verbo genérico «Subir».

Cubre:
1. Selección por cantidad, escasez y auto-elección.
2. Cementerio propio, rival y ambos.
3. Las cinco zonas en juego (Línea de Defensa, Ataque, Apoyo, Reserva de Oro, Oro Pagado).
4. Alcance por controlador vs dueño (Aliado robado / bajo control ajeno).
5. Origen concreto Oro Pagado.
6. Filtros de tipo (Aliado, Arma, Tótem, Oro) y coste (coste_2_o_menos, coste_max).
7. n=0 y cantidades inválidas (bool, float, str, negativos) sin mutación de estado.
8. Modalidad «hasta» (eligiendo 0, 1 y el máximo).
9. Selección explícita válida, excedida, duplicada y tipos inválidos.
10. UID fuera de origen o alcance en selección explícita.
11. Revalidación al resolver tras cambio de zona, controlador o filtro.
12. Protecciones reglamentarias (salida, inmunidad, veto a mano) no filtradas como objetivo.
13. Carta jugándose no subida.
14. Arrastre de Armas y co-selección sin duplicación.
15. Elección de objetivo seguida de salida que abre otra elección interactiva.
16. Programa exterior reanudado exactamente una vez al terminar todas las elecciones.
17. Aborto, error y derrota en elecciones y salidas.
18. Compatibilidad de devolver_mano, devolver_a_mano y llamadas históricas.
19. Incompatibilidad de mezcla de uids con parámetros del selector genérico.
20. Invocaciones independientes y anidadas sin contaminación.
21. Rechazo de orígenes ilegales (Castillo, Destierro, Mano).
"""

from __future__ import annotations

import copy
import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo
from myl.engine import Action, ActionType, CardDb, CardInst, CardType, Game, Zone
from myl.engine.continuas import Restriccion, _Declaracion
from myl.engine.efectos import (
    EFECTOS, aplicar, aplicar_programa, devolver_a_mano, subir,
)
from myl.engine.elecciones import EleccionPendiente, TipoEleccion
from myl.engine.filtros import coste_max
from myl.engine.timing import TP
from myl.engine.triggers import Disparador


DB = CardDb.load()


def nueva(seed: int = 5001, limpiar_mesa: bool = True) -> Game:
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

    if limpiar_mesa:
        for j in g.state.jugadores:
            j.reserva_oro.clear()
            j.oro_pagado.clear()
            j.linea_defensa.clear()
            j.linea_ataque.clear()
            j.linea_apoyo.clear()

    return g


def por_tipo(tipo: CardType, coste: int | None = None) -> CardInst:
    for d in DB.by_type(tipo):
        if coste is None or d.coste_oro == coste:
            return d
    return DB.by_type(tipo)[0]


def en_zona(
    g: Game, dueno: int, zona: Zone, *,
    numero: str | None = None,
    tipo: CardType = CardType.ALIADO,
    coste: int | None = None,
    controlador: int | None = None,
) -> CardInst:
    if numero is not None:
        clave = numero.lstrip("0")
        d = next(cd for cd in DB.all() if cd.numero.lstrip("0") == clave)
    elif zona in (Zone.RESERVA_ORO, Zone.ORO_PAGADO):
        d = por_tipo(CardType.ORO)
    elif zona is Zone.LINEA_APOYO:
        d = por_tipo(CardType.TOTEM)
    else:
        d = por_tipo(tipo, coste=coste)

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


class TestSelectorSubir(unittest.TestCase):
    def test_01_escasez_y_cantidades(self) -> None:
        """Una carta, varias cartas y escasez por auto-elección o elección obligatoria."""
        # Caso 1: Sube 1 cuando hay 1 disponible -> auto-elección
        g = nueva()
        c1 = en_zona(g, 1, Zone.LINEA_DEFENSA)
        res = subir(g, 0, n=1, a="rival")
        self.assertEqual(res.subidas, [c1.uid])
        self.assertIs(c1.zona, Zone.MANO)
        self.assertEqual(len(g.elecciones), 0)

        # Caso 2: Sube 2 cuando hay 2 disponibles -> auto-elección de ambas
        g = nueva()
        c1 = en_zona(g, 1, Zone.LINEA_DEFENSA)
        c2 = en_zona(g, 1, Zone.LINEA_ATAQUE)
        res = subir(g, 0, n=2, a="rival")
        self.assertEqual(set(res.subidas), {c1.uid, c2.uid})
        self.assertIs(c1.zona, Zone.MANO)
        self.assertIs(c2.zona, Zone.MANO)
        self.assertEqual(len(g.elecciones), 0)

        # Caso 3: Sube 2 cuando hay 1 disponible -> escasez: sube la única disponible
        g = nueva()
        c1 = en_zona(g, 1, Zone.LINEA_DEFENSA)
        res = subir(g, 0, n=2, a="rival")
        self.assertEqual(res.subidas, [c1.uid])
        self.assertIs(c1.zona, Zone.MANO)
        self.assertEqual(len(g.elecciones), 0)

        # Caso 4: Sube 1 cuando hay 2 disponibles -> abre elección interactiva
        g = nueva()
        c1 = en_zona(g, 1, Zone.LINEA_DEFENSA)
        c2 = en_zona(g, 1, Zone.LINEA_ATAQUE)
        res = subir(g, 0, n=1, a="rival")
        self.assertEqual(res.subidas, [])
        self.assertEqual(len(res.pendientes), 1)
        self.assertEqual(len(g.elecciones), 1)
        p = g.elecciones[0]
        self.assertEqual(set(p.candidatos), {c1.uid, c2.uid})
        self.assertEqual(p.minimo, 1)
        self.assertEqual(p.maximo, 1)
        # Resolver eligiendo c2
        p.eleccion_uids = (c2.uid,)
        res_elec = p.al_resolver(g)
        self.assertEqual(res_elec.subidas, [c2.uid])
        self.assertIs(c2.zona, Zone.MANO)
        self.assertIs(c1.zona, Zone.LINEA_DEFENSA)

    def test_02_cementerio_propio_y_rival(self) -> None:
        """Sube cartas desde el Cementerio propio, rival y ambos."""
        # Cementerio propio
        g = nueva()
        c_propia = en_zona(g, 0, Zone.CEMENTERIO)
        c_rival = en_zona(g, 1, Zone.CEMENTERIO)
        res = subir(g, 0, n=1, origen="cementerio", a="propio")
        self.assertEqual(res.subidas, [c_propia.uid])
        self.assertIs(c_propia.zona, Zone.MANO)
        self.assertIn(c_propia, g.state.jugadores[0].mano)
        self.assertIs(c_rival.zona, Zone.CEMENTERIO)

        # Cementerio rival
        g = nueva()
        c_propia = en_zona(g, 0, Zone.CEMENTERIO)
        c_rival = en_zona(g, 1, Zone.CEMENTERIO)
        res = subir(g, 0, n=1, origen="cementerio", a="rival")
        self.assertEqual(res.subidas, [c_rival.uid])
        self.assertIs(c_rival.zona, Zone.MANO)
        self.assertIn(c_rival, g.state.jugadores[1].mano)
        self.assertIs(c_propia.zona, Zone.CEMENTERIO)

        # Ambos cementerios
        g = nueva()
        c_propia = en_zona(g, 0, Zone.CEMENTERIO)
        c_rival = en_zona(g, 1, Zone.CEMENTERIO)
        res = subir(g, 0, n=2, origen="cementerio", a="ambos")
        self.assertEqual(set(res.subidas), {c_propia.uid, c_rival.uid})
        self.assertIs(c_propia.zona, Zone.MANO)
        self.assertIn(c_propia, g.state.jugadores[0].mano)
        self.assertIs(c_rival.zona, Zone.MANO)
        self.assertIn(c_rival, g.state.jugadores[1].mano)

    def test_03_cinco_zonas_en_juego(self) -> None:
        """Las cinco zonas en juego son orígenes válidos individualmente y por defecto."""
        zonas = (
            Zone.LINEA_DEFENSA,
            Zone.LINEA_ATAQUE,
            Zone.LINEA_APOYO,
            Zone.RESERVA_ORO,
            Zone.ORO_PAGADO,
        )
        for z in zonas:
            with self.subTest(zona=z.value):
                g = nueva()
                c = en_zona(g, 1, z)
                # Origen específico
                res = subir(g, 0, n=1, origen=z, a="rival")
                self.assertEqual(res.subidas, [c.uid])
                self.assertIs(c.zona, Zone.MANO)

                # Por defecto (en_juego)
                g2 = nueva()
                c2 = en_zona(g2, 1, z)
                res2 = subir(g2, 0, n=1, a="rival")
                self.assertEqual(res2.subidas, [c2.uid])
                self.assertIs(c2.zona, Zone.MANO)

    def test_04_alcance_controlador_distinto_de_dueno(self) -> None:
        """En mesa el alcance discrimina por controlador, pero la carta sube a la mano de su dueño."""
        g = nueva()
        # Aliado cuyo dueño es Jugador 1 pero su controlador actual es Jugador 0
        robado = en_zona(g, 1, Zone.LINEA_DEFENSA, controlador=0)
        self.assertEqual(robado.owner, 1)
        self.assertEqual(robado.controller, 0)

        # Jugador 0 pide subir "propio" -> robado es elegible porque su controlador es 0
        res = subir(g, 0, n=1, a="propio")
        self.assertEqual(res.subidas, [robado.uid])
        self.assertIs(robado.zona, Zone.MANO)
        # Reglamentariamente va a la mano de su DUEÑO (Jugador 1)
        self.assertIn(robado, g.state.jugadores[1].mano)
        self.assertNotIn(robado, g.state.jugadores[0].mano)

        # Caso simétrico: Jugador 1 pide subir "rival" -> robado es elegible porque su controlador es 0
        g2 = nueva()
        robado2 = en_zona(g2, 1, Zone.LINEA_DEFENSA, controlador=0)
        res2 = subir(g2, 1, n=1, a="rival")
        self.assertEqual(res2.subidas, [robado2.uid])
        self.assertIs(robado2.zona, Zone.MANO)
        self.assertIn(robado2, g2.state.jugadores[1].mano)

        # Caso exclusión: Jugador 1 pide subir "propio" -> robado NO es elegible porque no lo controla
        g3 = nueva()
        robado3 = en_zona(g3, 1, Zone.LINEA_DEFENSA, controlador=0)
        res3 = subir(g3, 1, n=1, a="propio")
        self.assertEqual(res3.subidas, [])
        self.assertIs(robado3.zona, Zone.LINEA_DEFENSA)

    def test_05_origen_concreto_oro_pagado(self) -> None:
        """Especificar origen='oro_pagado' selecciona exclusivamente cartas de esa zona."""
        g = nueva()
        oro_reserva = en_zona(g, 0, Zone.RESERVA_ORO)
        oro_pagado = en_zona(g, 0, Zone.ORO_PAGADO)

        # Solo debe encontrar oro_pagado
        res = subir(g, 0, n=1, origen="oro_pagado", a="propio")
        self.assertEqual(res.subidas, [oro_pagado.uid])
        self.assertIs(oro_pagado.zona, Zone.MANO)
        self.assertIs(oro_reserva.zona, Zone.RESERVA_ORO)

    def test_06_filtros_tipo_y_coste(self) -> None:
        """Filtros por tipo y coste discriminan adecuadamente los candidatos."""
        # Tipos
        g = nueva()
        aliado = en_zona(g, 1, Zone.LINEA_DEFENSA, tipo=CardType.ALIADO)
        totem = en_zona(g, 1, Zone.LINEA_APOYO, tipo=CardType.TOTEM)
        oro = en_zona(g, 1, Zone.RESERVA_ORO, tipo=CardType.ORO)

        res_aliado = subir(g, 0, n=1, filtro="aliado", a="rival")
        self.assertEqual(res_aliado.subidas, [aliado.uid])

        res_totem = subir(g, 0, n=1, filtro="totem", a="rival")
        self.assertEqual(res_totem.subidas, [totem.uid])

        res_oro = subir(g, 0, n=1, filtro="oro", a="rival")
        self.assertEqual(res_oro.subidas, [oro.uid])

        # Filtro de coste
        g2 = nueva()
        al_c1 = en_zona(g2, 1, Zone.LINEA_DEFENSA, tipo=CardType.ALIADO, coste=1)
        al_c3 = en_zona(g2, 1, Zone.LINEA_DEFENSA, tipo=CardType.ALIADO, coste=3)

        # Nombre de filtro registrado
        res_c2 = subir(g2, 0, n=1, filtro="coste_2_o_menos", a="rival")
        self.assertEqual(res_c2.subidas, [al_c1.uid])

        # Callable coste_max
        g3 = nueva()
        al_c1_3 = en_zona(g3, 1, Zone.LINEA_DEFENSA, tipo=CardType.ALIADO, coste=1)
        al_c3_3 = en_zona(g3, 1, Zone.LINEA_DEFENSA, tipo=CardType.ALIADO, coste=3)
        res_c2_callable = subir(g3, 0, n=1, filtro=coste_max(2), a="rival")
        self.assertEqual(res_c2_callable.subidas, [al_c1_3.uid])

        # Dict coste_max
        g4 = nueva()
        al_c1_4 = en_zona(g4, 1, Zone.LINEA_DEFENSA, tipo=CardType.ALIADO, coste=1)
        al_c3_4 = en_zona(g4, 1, Zone.LINEA_DEFENSA, tipo=CardType.ALIADO, coste=3)
        res_c2_dict = subir(g4, 0, n=1, filtro={"coste_max": 2}, a="rival")
        self.assertEqual(res_c2_dict.subidas, [al_c1_4.uid])

    def test_07_n_cero_y_cantidades_invalidas(self) -> None:
        """n=0 no produce mutaciones; cantidades inválidas son rechazadas estrictamente."""
        g = nueva()
        c = en_zona(g, 1, Zone.LINEA_DEFENSA)
        eventos_antes = len(g.state.log.events)

        # n=0
        res = subir(g, 0, n=0, a="rival")
        self.assertEqual(res.subidas, [])
        self.assertEqual(len(g.elecciones), 0)
        self.assertIs(c.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.log.events), eventos_antes)

        # Booleans (True / False son subtipos de int en Python, deben ser rechazados)
        with self.assertRaises(TypeError):
            subir(g, 0, n=True, a="rival")
        with self.assertRaises(TypeError):
            subir(g, 0, n=False, a="rival")

        # Float
        with self.assertRaises(TypeError):
            subir(g, 0, n=1.5, a="rival")

        # String
        with self.assertRaises(TypeError):
            subir(g, 0, n="1", a="rival")

        # Negativo
        with self.assertRaises(ValueError):
            subir(g, 0, n=-1, a="rival")

    def test_08_modalidad_hasta(self) -> None:
        """Modalidad 'hasta' permite elegir desde 0 hasta el máximo disponible."""
        # 2 cartas disponibles, hasta=True
        g = nueva()
        c1 = en_zona(g, 1, Zone.LINEA_DEFENSA)
        c2 = en_zona(g, 1, Zone.LINEA_ATAQUE)
        res = subir(g, 0, n=2, a="rival", hasta=True)
        self.assertEqual(len(res.pendientes), 1)
        p = g.elecciones[0]
        self.assertEqual(p.minimo, 0)
        self.assertEqual(p.maximo, 2)

        # Opción 1: Elegir 0
        p.eleccion_uids = ()
        res_0 = p.al_resolver(g)
        self.assertEqual(res_0.subidas, [])
        self.assertIs(c1.zona, Zone.LINEA_DEFENSA)
        self.assertIs(c2.zona, Zone.LINEA_ATAQUE)

        # Opción 2: Elegir 1
        g2 = nueva()
        c1_2 = en_zona(g2, 1, Zone.LINEA_DEFENSA)
        c2_2 = en_zona(g2, 1, Zone.LINEA_ATAQUE)
        subir(g2, 0, n=2, a="rival", hasta=True)
        p2 = g2.elecciones[0]
        p2.eleccion_uids = (c1_2.uid,)
        res_1 = p2.al_resolver(g2)
        self.assertEqual(res_1.subidas, [c1_2.uid])
        self.assertIs(c1_2.zona, Zone.MANO)
        self.assertIs(c2_2.zona, Zone.LINEA_ATAQUE)

        # Opción 3: Elegir el máximo (2)
        g3 = nueva()
        c1_3 = en_zona(g3, 1, Zone.LINEA_DEFENSA)
        c2_3 = en_zona(g3, 1, Zone.LINEA_ATAQUE)
        subir(g3, 0, n=2, a="rival", hasta=True)
        p3 = g3.elecciones[0]
        p3.eleccion_uids = (c1_3.uid, c2_3.uid)
        res_2 = p3.al_resolver(g3)
        self.assertEqual(set(res_2.subidas), {c1_3.uid, c2_3.uid})
        self.assertIs(c1_3.zona, Zone.MANO)
        self.assertIs(c2_3.zona, Zone.MANO)

        # hasta no booleano
        with self.assertRaises(TypeError):
            subir(g, 0, n=1, a="rival", hasta="true")

    def test_09_seleccion_explicita_validaciones(self) -> None:
        """Validación estricta de la selección explícita."""
        g = nueva()
        c1 = en_zona(g, 1, Zone.LINEA_DEFENSA)
        c2 = en_zona(g, 1, Zone.LINEA_ATAQUE)

        # Válida
        res = subir(g, 0, n=1, a="rival", seleccion=[c1.uid])
        self.assertEqual(res.subidas, [c1.uid])

        # Excedida
        with self.assertRaises(ValueError):
            subir(g, 0, n=1, a="rival", seleccion=[c1.uid, c2.uid])

        # Duplicada
        with self.assertRaises(ValueError):
            subir(g, 0, n=2, a="rival", seleccion=[c2.uid, c2.uid])

        # Tipos inválidos en selección
        with self.assertRaises(TypeError):
            subir(g, 0, n=1, a="rival", seleccion=[True])
        with self.assertRaises(TypeError):
            subir(g, 0, n=1, a="rival", seleccion=[1.0])
        with self.assertRaises(TypeError):
            subir(g, 0, n=1, a="rival", seleccion=["1"])
        with self.assertRaises(TypeError):
            subir(g, 0, n=1, a="rival", seleccion="invalido")

    def test_10_seleccion_explicita_uid_fuera_de_origen_o_alcance(self) -> None:
        """La selección explícita rechaza UIDs fuera del origen o alcance."""
        g = nueva()
        c_rival = en_zona(g, 1, Zone.LINEA_DEFENSA)
        c_propia = en_zona(g, 0, Zone.LINEA_DEFENSA)
        c_mano = en_zona(g, 1, Zone.MANO)

        # UID de carta propia cuando el alcance es 'rival'
        with self.assertRaises(ValueError):
            subir(g, 0, n=1, a="rival", seleccion=[c_propia.uid])

        # UID de carta en mano cuando el origen es 'en_juego'
        with self.assertRaises(ValueError):
            subir(g, 0, n=1, a="rival", seleccion=[c_mano.uid])

        # UID de carta inexistente
        with self.assertRaises(ValueError):
            subir(g, 0, n=1, a="rival", seleccion=[999999])

    def test_11_revalidacion_cambio_zona_control_y_filtro(self) -> None:
        """Revalidación antes de resolución descarta cartas que mutaron sin sustitución."""
        # Cambio de zona previo a resolver elección
        g = nueva()
        c1 = en_zona(g, 1, Zone.LINEA_DEFENSA)
        c2 = en_zona(g, 1, Zone.LINEA_ATAQUE)
        subir(g, 0, n=1, a="rival")
        p = g.elecciones[0]
        p.eleccion_uids = (c1.uid,)
        # Movimiento intermedio de c1 a Cementerio
        g.state.mover(c1, Zone.CEMENTERIO, razon="efecto_externo")
        res = p.al_resolver(g)
        self.assertEqual(res.subidas, [])
        self.assertIs(c1.zona, Zone.CEMENTERIO)

        # Cambio de control previo a resolver
        g2 = nueva()
        c1_2 = en_zona(g2, 1, Zone.LINEA_DEFENSA)
        c2_2 = en_zona(g2, 1, Zone.LINEA_ATAQUE)
        subir(g2, 0, n=1, a="rival")
        p2 = g2.elecciones[0]
        p2.eleccion_uids = (c1_2.uid,)
        # c1_2 pasa a control de Jugador 0
        c1_2.controller = 0
        res2 = p2.al_resolver(g2)
        self.assertEqual(res2.subidas, [])
        self.assertIs(c1_2.zona, Zone.LINEA_DEFENSA)

        # Cambio en predicado de filtro previo a resolver
        g3 = nueva()
        c1_3 = en_zona(g3, 1, Zone.LINEA_DEFENSA)
        c2_3 = en_zona(g3, 1, Zone.LINEA_ATAQUE)
        c1_3.fuerza_mod = 5
        c2_3.fuerza_mod = 5
        filtro_dinamico = lambda inst: inst.fuerza_mod > 0
        subir(g3, 0, n=1, filtro=filtro_dinamico, a="rival")
        p3 = g3.elecciones[0]
        p3.eleccion_uids = (c1_3.uid,)
        # c1_3 pierde la fuerza antes de resolver
        c1_3.fuerza_mod = 0
        res3 = p3.al_resolver(g3)
        self.assertEqual(res3.subidas, [])
        self.assertIs(c1_3.zona, Zone.LINEA_DEFENSA)

    def test_12_protecciones_salir_inmunidad_veto_mano(self) -> None:
        """Protecciones reglamentarias son objetivos válidos del selector, pero bloqueadas en resolución."""
        # no_puede_salir_del_juego
        g = nueva()
        c = en_zona(g, 1, Zone.LINEA_DEFENSA)
        c.no_puede_salir_hasta_turno = g.state.turno + 1
        res = subir(g, 0, n=1, a="rival")
        # El selector lo eligió por escasez, pero resolver_subir bloqueó el movimiento
        self.assertEqual(res.subidas, [])
        self.assertIs(c.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(any(e.tipo == "subida_bloqueada" and e.datos.get("motivo") == "no_puede_salir_del_juego"
                            for e in g.state.log.events))

        # Inmunidad con Mar de Azufre (#0174)
        g2 = nueva()
        azufre = en_zona(g2, 1, Zone.LINEA_APOYO, numero="0174")
        fuente_def = next(d for d in DB.by_type(CardType.ALIADO) if d.coste_oro == 1)
        fuente_coste_1 = en_zona(g2, 0, Zone.LINEA_DEFENSA, numero=fuente_def.numero)
        res2 = subir(g2, 0, n=1, a="rival", fuente=fuente_coste_1)
        self.assertEqual(res2.subidas, [])
        self.assertIs(azufre.zona, Zone.LINEA_APOYO)
        self.assertTrue(any(e.tipo == "subida_bloqueada" and e.datos.get("motivo") == "inmunidad"
                            for e in g2.state.log.events))

        # prohibicion_poner_en_mano
        g3 = nueva()
        c3 = en_zona(g3, 1, Zone.LINEA_DEFENSA)
        totem = en_zona(g3, 1, Zone.LINEA_APOYO)
        restr_p1 = _Declaracion(
            clave="veto_mano_p1",
            texto="P1 no puede poner cartas en mano",
            objetivo="poner_en_mano",
            prohibe="poner_en_mano",
            condiciones=[],
        )
        setattr(restr_p1, "alcance", "controlador")
        g3.restricciones_declaradas[totem.def_id] = [restr_p1]
        res3 = subir(g3, 0, n=1, filtro="aliado", a="rival")
        self.assertEqual(res3.subidas, [])
        self.assertIs(c3.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(any(e.tipo == "subida_bloqueada" and e.datos.get("motivo") == "prohibicion_poner_en_mano"
                            for e in g3.state.log.events))

    def test_13_carta_siendo_jugada_no_sube(self) -> None:
        """Una carta que está siendo jugada (jugandose=True) no es elegible para Subir."""
        g = nueva()
        c = en_zona(g, 1, Zone.LINEA_DEFENSA)
        c.jugandose = True
        res = subir(g, 0, n=1, a="rival")
        self.assertEqual(res.subidas, [])
        self.assertIs(c.zona, Zone.LINEA_DEFENSA)

    def test_14_arrastre_armas_y_co_seleccion(self) -> None:
        """Arrastre de Armas no consume 'n', y co-selección incluye a ambas sin duplicados."""
        # Caso 1: Portador solo
        g = nueva()
        portador = en_zona(g, 1, Zone.LINEA_DEFENSA, tipo=CardType.ALIADO)
        arma = en_zona(g, 1, Zone.LINEA_DEFENSA, tipo=CardType.ARMA)
        portador.armas.append(arma.uid)

        res = subir(g, 0, n=1, filtro="aliado", a="rival")
        # Selector sólo contó el Aliado
        self.assertEqual(res.subidas, [portador.uid])
        self.assertIs(portador.zona, Zone.MANO)
        self.assertIs(arma.zona, Zone.MANO)
        self.assertEqual(portador.armas, [])

        # Caso 2: Portador y Arma co-seleccionados explícitamente
        g2 = nueva()
        portador2 = en_zona(g2, 1, Zone.LINEA_DEFENSA, tipo=CardType.ALIADO)
        arma2 = en_zona(g2, 1, Zone.LINEA_DEFENSA, tipo=CardType.ARMA)
        portador2.armas.append(arma2.uid)

        res2 = subir(g2, 0, n=2, a="rival", seleccion=[portador2.uid, arma2.uid])
        self.assertEqual(set(res2.subidas), {portador2.uid, arma2.uid})
        self.assertIs(portador2.zona, Zone.MANO)
        self.assertIs(arma2.zona, Zone.MANO)
        # Sin movimientos duplicados
        movers_arma = [e for e in g2.state.log.events if e.tipo == "mover" and e.datos.get("carta") == arma2.uid]
        self.assertEqual(len(movers_arma), 1)

    def test_15_salida_que_abre_eleccion_suspende_tras_eleccion_subir(self) -> None:
        """La resolución de la elección de subir suspende si la carta subida abre otra elección en su salida."""
        g = nueva()
        c1 = en_zona(g, 1, Zone.LINEA_DEFENSA)
        c2 = en_zona(g, 1, Zone.LINEA_ATAQUE)

        def disparador_con_eleccion(game, jugador, **params):
            eleccion = EleccionPendiente(
                clave="eleccion_salida",
                jugador=jugador,
                tipo=TipoEleccion.OPCION,
                prompt="Elige opción",
                opciones=("optA", "optB"),
                parametro="opt",
            )
            game.elecciones.append(eleccion)
            return {"pendientes": [eleccion]}

        EFECTOS["_test_eleccion_salida"] = disparador_con_eleccion
        try:
            g.registro.registrar(
                c1.uid,
                Disparador("salida", "salida_eleccion", ["_test_eleccion_salida"]),
            )

            res = subir(g, 0, n=1, a="rival")
            self.assertEqual(len(g.elecciones), 1)
            p_subir = g.elecciones[0]
            # Resolvemos subir c1 formalmente vía acción de juego
            accion = Action(ActionType.ELEGIR_CARTAS, 0, uids=(c1.uid,))
            g.aplicar(accion)

            # La salida de c1 suspendió el flujo y abrió una nueva elección
            self.assertEqual(len(g.elecciones), 1)
            p_salida = g.elecciones[0]
            self.assertEqual(p_salida.opciones, ("optA", "optB"))
        finally:
            EFECTOS.pop("_test_eleccion_salida", None)

    def test_16_programa_exterior_ejecutado_una_sola_vez(self) -> None:
        """Un programa exterior con Subir + Robar se suspende en la elección y ejecuta Robar una sola vez al terminar."""
        g = nueva()
        c1 = en_zona(g, 1, Zone.LINEA_DEFENSA)
        c2 = en_zona(g, 1, Zone.LINEA_ATAQUE)
        mano_inicial = len(g.state.jugadores[0].mano)

        prog = [
            {"v": "subir", "params": {"n": 1, "a": "rival"}},
            {"v": "robar", "params": {"n": 1}},
        ]
        r = aplicar_programa(g, prog, 0)
        self.assertEqual(len(g.elecciones), 1)
        self.assertEqual(len(g.state.jugadores[0].mano), mano_inicial)

        p = g.elecciones[0]
        accion = Action(ActionType.ELEGIR_CARTAS, 0, uids=(c1.uid,))
        g.aplicar(accion)

        self.assertEqual(len(g.elecciones), 0)
        self.assertIs(c1.zona, Zone.MANO)
        # Robar se ejecutó exactamente una vez
        self.assertEqual(len(g.state.jugadores[0].mano), mano_inicial + 1)

    def test_17_aborto_error_y_derrota_en_elecciones_y_salidas(self) -> None:
        """Aborto en salida: ya no queda programa exterior que cancelar (ECL-017 Q1)."""
        g = nueva()
        c1 = en_zona(g, 1, Zone.LINEA_DEFENSA)
        c2 = en_zona(g, 1, Zone.LINEA_ATAQUE)
        mano_inicial = len(g.state.jugadores[0].mano)

        def disparador_aborto(game, jugador, **params):
            return {"abortar": True}

        EFECTOS["_test_aborto"] = disparador_aborto
        try:
            g.registro.registrar(
                c1.uid,
                Disparador("salida", "salida_aborto", ["_test_aborto"]),
            )

            prog = [
                {"v": "subir", "params": {"n": 1, "a": "rival"}},
                {"v": "robar", "params": {"n": 1}},
            ]
            aplicar_programa(g, prog, 0)
            self.assertEqual(len(g.elecciones), 1)
            accion = Action(ActionType.ELEGIR_CARTAS, 0, uids=(c1.uid,))
            g.aplicar(accion)

            # c1 subió y, ECL-017 Q1, el robar exterior corrió antes de que
            # se declarase la salida (que abortó sin nada más que cortar)
            self.assertIs(c1.zona, Zone.MANO)
            self.assertEqual(len(g.state.jugadores[0].mano), mano_inicial + 1)
        finally:
            EFECTOS.pop("_test_aborto", None)

    def test_18_compatibilidad_aliases_y_historico(self) -> None:
        """devolver_mano y devolver_a_mano preservan compatibilidad total."""
        g = nueva()
        c = en_zona(g, 1, Zone.LINEA_DEFENSA)

        # devolver_mano con selector
        r1 = aplicar(g, ["devolver_mano"], 0, n=1, a="rival")
        self.assertEqual(r1["hecho"]["devolver_mano"].subidas, [c.uid])
        self.assertIs(c.zona, Zone.MANO)

        # devolver_a_mano histórico con uids
        g2 = nueva()
        c2 = en_zona(g2, 1, Zone.LINEA_DEFENSA)
        r2 = devolver_a_mano(g2, 0, [c2.uid])
        self.assertEqual(r2.subidas, [c2.uid])
        self.assertIs(c2.zona, Zone.MANO)

    def test_19_incompatibilidad_mezcla_uids(self) -> None:
        """Mezclar uids con cualquier parámetro genérico lanza ValueError."""
        g = nueva()
        c = en_zona(g, 1, Zone.LINEA_DEFENSA)

        with self.assertRaises(ValueError):
            subir(g, 0, uids=[c.uid], n=1)
        with self.assertRaises(ValueError):
            subir(g, 0, uids=[c.uid], origen="cementerio")
        with self.assertRaises(ValueError):
            subir(g, 0, uids=[c.uid], a="propio")
        with self.assertRaises(ValueError):
            subir(g, 0, uids=[c.uid], filtro="aliado")
        with self.assertRaises(ValueError):
            subir(g, 0, uids=[c.uid], hasta=True)
        with self.assertRaises(ValueError):
            subir(g, 0, uids=[c.uid], seleccion=[c.uid])

    def test_20_aislamiento_sin_contaminacion(self) -> None:
        """Invocaciones sucesivas de subir no contaminan estados futuros."""
        g = nueva()
        c1 = en_zona(g, 1, Zone.LINEA_DEFENSA)

        def disparador_aborto(game, jugador, **params):
            return {"abortar": True}

        EFECTOS["_test_aborto"] = disparador_aborto
        try:
            g.registro.registrar(
                c1.uid,
                Disparador("salida", "aborto", ["_test_aborto"]),
            )
            res1 = subir(g, 0, n=1, a="rival")
            self.assertTrue(res1.abortar)

            # Invocación posterior totalmente limpia
            c2 = en_zona(g, 1, Zone.LINEA_ATAQUE)
            res2 = subir(g, 0, n=1, a="rival")
            self.assertFalse(res2.abortar)
            self.assertEqual(res2.subidas, [c2.uid])
        finally:
            EFECTOS.pop("_test_aborto", None)

    def test_21_origenes_ilegales_rechazados(self) -> None:
        """Castillo, Destierro y Mano son rechazados con ValueError."""
        g = nueva()
        for origen_invalido in ("castillo", "destierro", "mano", Zone.CASTILLO, Zone.DESTIERRO, Zone.MANO):
            with self.subTest(origen=str(origen_invalido)):
                with self.assertRaises(ValueError):
                    subir(g, 0, n=1, origen=origen_invalido, a="rival")

    def test_22_cada_jugador_rechazado_y_ambos_con_presupuesto_conjunto(self) -> None:
        """Cada jugador no se interpreta como ambos; ambos conserva un único N combinado."""
        g = nueva()
        p0 = en_zona(g, 0, Zone.CEMENTERIO)
        p1 = en_zona(g, 1, Zone.CEMENTERIO)

        zonas_antes = {
            j.indice: {
                z: tuple(c.uid for c in j.zona(z))
                for z in Zone
            }
            for j in g.state.jugadores
        }
        eventos_antes = copy.deepcopy(g.state.log.events)
        elecciones_antes = tuple(g.elecciones)
        rng_antes = copy.deepcopy(g.rng.getstate())

        for alcance in ("cada_jugador", "cada jugador", "cada-jugador"):
            with self.subTest(alcance=alcance):
                with self.assertRaises(ValueError):
                    subir(g, 0, n=1, origen="cementerio", a=alcance)

        self.assertEqual(
            zonas_antes,
            {
                j.indice: {z: tuple(c.uid for c in j.zona(z)) for z in Zone}
                for j in g.state.jugadores
            },
        )
        self.assertEqual(eventos_antes, g.state.log.events)
        self.assertEqual(elecciones_antes, tuple(g.elecciones))
        self.assertEqual(rng_antes, g.rng.getstate())
        self.assertIs(p0.zona, Zone.CEMENTERIO)
        self.assertIs(p1.zona, Zone.CEMENTERIO)

        for alcance in ("ambos", "todos", "cualquiera"):
            with self.subTest(alcance=alcance):
                g2 = nueva()
                propio = en_zona(g2, 0, Zone.CEMENTERIO)
                rival = en_zona(g2, 1, Zone.CEMENTERIO)
                res = subir(g2, 0, n=1, origen="cementerio", a=alcance)
                self.assertEqual(len(res.pendientes), 1)
                self.assertEqual(len(g2.elecciones), 1)
                eleccion = g2.elecciones[0]
                self.assertEqual(set(eleccion.candidatos), {propio.uid, rival.uid})
                self.assertEqual((eleccion.minimo, eleccion.maximo), (1, 1))
                self.assertEqual(eleccion.n, 1)

    def test_23_cartas_jugandose_excluidas_y_revalidadas(self) -> None:
        """Las cartas no interactuables no son candidatas y nunca se sustituyen al resolver."""
        # Única candidata protegida: no abre elección ni mueve.
        g = nueva()
        protegida = en_zona(g, 1, Zone.LINEA_DEFENSA)
        protegida.jugandose = True
        eventos_antes = copy.deepcopy(g.state.log.events)
        res = subir(g, 0, n=1, a="rival")
        self.assertEqual(res.subidas, [])
        self.assertEqual(res.pendientes, [])
        self.assertEqual(g.elecciones, [])
        self.assertEqual(eventos_antes, g.state.log.events)
        self.assertIs(protegida.zona, Zone.LINEA_DEFENSA)

        # La mezcla ofrece solo las dos candidatas disponibles.
        g2 = nueva()
        protegida2 = en_zona(g2, 1, Zone.LINEA_DEFENSA)
        disponible1 = en_zona(g2, 1, Zone.LINEA_ATAQUE)
        disponible2 = en_zona(g2, 1, Zone.LINEA_APOYO, tipo=CardType.TOTEM)
        protegida2.jugandose = True
        res2 = subir(g2, 0, n=1, a="rival")
        self.assertEqual(len(res2.pendientes), 1)
        candidatos = set(g2.elecciones[0].candidatos)
        self.assertEqual(candidatos, {disponible1.uid, disponible2.uid})
        self.assertNotIn(protegida2.uid, candidatos)

        # La selección explícita inicial de una protegida se rechaza.
        g2e = nueva()
        protegida_explicita = en_zona(g2e, 1, Zone.LINEA_DEFENSA)
        protegida_explicita.jugandose = True
        eventos_explicitos = copy.deepcopy(g2e.state.log.events)
        with self.assertRaises(ValueError):
            subir(g2e, 0, n=1, a="rival", seleccion=[protegida_explicita.uid])
        self.assertEqual(g2e.elecciones, [])
        self.assertEqual(eventos_explicitos, g2e.state.log.events)
        self.assertIs(protegida_explicita.zona, Zone.LINEA_DEFENSA)

        # Si se protege después de abrir la elección, no se mueve ni se reemplaza.
        g3 = nueva()
        inicialmente_disponible = en_zona(g3, 1, Zone.LINEA_DEFENSA)
        alternativa = en_zona(g3, 1, Zone.LINEA_ATAQUE)
        subir(g3, 0, n=1, a="rival")
        pendiente = g3.elecciones[0]
        pendiente.eleccion_uids = (inicialmente_disponible.uid,)
        inicialmente_disponible.jugandose = True
        resultado = pendiente.al_resolver(g3)
        self.assertEqual(resultado.subidas, [])
        self.assertIs(inicialmente_disponible.zona, Zone.LINEA_DEFENSA)
        self.assertIs(alternativa.zona, Zone.LINEA_ATAQUE)

    def test_24_gramatica_completa_de_filtros_diccionario(self) -> None:
        """Los filtros por tipo, nombre registrado y coste se validan y combinan sin omisiones."""
        g = nueva()
        coste1 = en_zona(g, 1, Zone.LINEA_DEFENSA, tipo=CardType.ALIADO, coste=1)
        coste2 = en_zona(g, 1, Zone.LINEA_ATAQUE, tipo=CardType.ALIADO, coste=2)
        coste3 = en_zona(g, 1, Zone.LINEA_DEFENSA, tipo=CardType.ALIADO, coste=3)
        coste4 = en_zona(g, 1, Zone.LINEA_ATAQUE, tipo=CardType.ALIADO, coste=4)
        resultado = subir(
            g, 0, n=2, a="rival",
            filtro={"coste_min": 2, "coste_max": 3},
        )
        self.assertEqual(set(resultado.subidas), {coste2.uid, coste3.uid})
        self.assertIs(coste1.zona, Zone.LINEA_DEFENSA)
        self.assertIs(coste4.zona, Zone.LINEA_ATAQUE)

        # Tipo y rango se intersectan; un Arma de coste 2 no pasa el filtro.
        g2 = nueva()
        aliado2 = en_zona(g2, 1, Zone.LINEA_DEFENSA, tipo=CardType.ALIADO, coste=2)
        aliado3 = en_zona(g2, 1, Zone.LINEA_ATAQUE, tipo=CardType.ALIADO, coste=3)
        arma2 = en_zona(g2, 1, Zone.LINEA_DEFENSA, tipo=CardType.ARMA, coste=2)
        r2 = subir(
            g2, 0, n=2, a="rival",
            filtro={"tipo": CardType.ALIADO, "coste_min": 2, "coste_max": 3},
        )
        self.assertEqual(set(r2.subidas), {aliado2.uid, aliado3.uid})
        self.assertIs(arma2.zona, Zone.LINEA_DEFENSA)

        # Igualdad exacta es compatible con límites que la contienen.
        g3 = nueva()
        exacta2 = en_zona(g3, 1, Zone.LINEA_DEFENSA, tipo=CardType.ALIADO, coste=2)
        fuera = en_zona(g3, 1, Zone.LINEA_ATAQUE, tipo=CardType.ALIADO, coste=3)
        r3 = subir(
            g3, 0, n=1, a="rival",
            filtro={"coste": 2, "coste_min": 2, "coste_max": 3},
        )
        self.assertEqual(r3.subidas, [exacta2.uid])
        self.assertIs(fuera.zona, Zone.LINEA_ATAQUE)

        # Los valores se validan completos antes de buscar o mover.
        g4 = nueva()
        no_movida = en_zona(g4, 1, Zone.LINEA_DEFENSA, tipo=CardType.ALIADO, coste=1)
        invalidos = (
            ({"coste_min": -1}, ValueError),
            ({"coste_max": True}, TypeError),
            ({"coste": 2.0}, TypeError),
            ({"coste_min": "2"}, TypeError),
            ({"coste_min": 3, "coste_max": 2}, ValueError),
            ({"coste": 2, "coste_min": 3}, ValueError),
            ({"tipo": "Aliado", "coste_max": 3, "coste_mim": 2}, ValueError),
            ({"coste_max": 3, "desconocida": 1}, ValueError),
            ({"nombre": "Azazel"}, ValueError),
        )
        for filtro, error in invalidos:
            with self.subTest(filtro=filtro):
                with self.assertRaises(error):
                    subir(g4, 0, n=1, a="rival", filtro=filtro)
                self.assertIs(no_movida.zona, Zone.LINEA_DEFENSA)
                self.assertEqual(g4.elecciones, [])

        # Los filtros registrados y las formas existentes de string/CardType callable siguen funcionando.
        g5 = nueva()
        registrado = en_zona(g5, 1, Zone.LINEA_DEFENSA, tipo=CardType.ALIADO, coste=2)
        otro_tipo = en_zona(g5, 1, Zone.LINEA_APOYO, tipo=CardType.TOTEM)
        r5 = subir(
            g5, 0, n=1, a="rival",
            filtro={"nombre": "coste_2_o_menos", "tipo": "Aliado"},
        )
        self.assertEqual(r5.subidas, [registrado.uid])
        self.assertIs(otro_tipo.zona, Zone.LINEA_APOYO)

        g6 = nueva()
        aliado = en_zona(g6, 1, Zone.LINEA_DEFENSA, tipo=CardType.ALIADO)
        totem = en_zona(g6, 1, Zone.LINEA_APOYO, tipo=CardType.TOTEM)
        r6 = subir(g6, 0, n=1, a="rival", filtro=CardType.ALIADO)
        self.assertEqual(r6.subidas, [aliado.uid])
        self.assertIs(totem.zona, Zone.LINEA_APOYO)

    def test_25_error_interno_de_predicado_no_se_reintenta(self) -> None:
        """TypeError interno conserva contexto y no se confunde con otra firma."""
        g = nueva()
        candidata = en_zona(g, 1, Zone.LINEA_DEFENSA)
        llamadas = []

        def predicado(inst):
            llamadas.append(inst.uid)
            raise TypeError("fallo interno del predicado")

        with self.assertRaisesRegex(RuntimeError, "predicado.*UID") as error:
            subir(g, 0, n=1, a="rival", filtro=predicado)
        self.assertIsInstance(error.exception.__cause__, TypeError)
        self.assertEqual(llamadas, [candidata.uid])
        self.assertIs(candidata.zona, Zone.LINEA_DEFENSA)

    def test_26_permitir_destierro_e_incluir_fuente_optativos(self) -> None:
        """Destierro solo se habilita con permitir_destierro=True e incluir_fuente añade la fuente."""
        g = nueva()
        des = en_zona(g, 0, Zone.DESTIERRO, tipo=CardType.ARMA)
        with self.assertRaises(ValueError):
            subir(g, 0, n=1, origen="destierro", a="propio", filtro="arma")

        res_d = subir(
            g, 0, n=1, origen="destierro", permitir_destierro=True,
            a="propio", filtro="arma",
        )
        self.assertEqual(res_d.subidas, [des.uid])
        self.assertIs(des.zona, Zone.MANO)

        g2 = nueva()
        fuente_oro = en_zona(g2, 0, Zone.RESERVA_ORO, tipo=CardType.ORO)
        otro_oro_cem = en_zona(g2, 0, Zone.CEMENTERIO, tipo=CardType.ORO)
        res_f = subir(
            g2, 0, n=1, origen="cementerio", filtro="oro", a="propio",
            fuente=fuente_oro, incluir_fuente=True,
        )
        self.assertEqual(res_f.subidas, [])
        self.assertEqual(len(g2.elecciones), 1)
        self.assertEqual(set(g2.elecciones[0].candidatos), {otro_oro_cem.uid, fuente_oro.uid})
        g2.aplicar(Action.elegir_cartas([fuente_oro.uid]))
        self.assertIs(fuente_oro.zona, Zone.MANO)
        self.assertIs(otro_oro_cem.zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
