"""F4: #001/#015/#028 Miguel y la reduccion de coste de `jugar` (ECL-026 P3, CP-088).

Cambio estructural autorizado por el usuario (F3_adopciones.md, «Adopciones de
ECL-026», P3):

* Un Talisman que no es de respuesta se juega POR EFECTO desde la Mano (rama
  Mano: se elige en el Paso E de Miguel) o desde un Cementerio (rama Cementerio:
  objetivo del Paso A de Miguel, CP-068/069). Su `MarcoJugada` se abre anidado
  en el Paso E de Miguel con su propio Paso A, B, C, D (puede ser anulado) y E.
* `reduccion_coste` en el verbo `jugar` (D.COSTE): B1 = impreso + aumentos -
  reducciones con el MENOR de los minimos (0 con Miguel), sin subir nunca el
  coste ni bajar de 0; ese B1 es el coste a efectos de anular (CP-044). Luego B2.
  Reducido a 0 NO es «sin pagar su coste». #229 («solo pagando su coste
  impreso») no es elegible por Miguel.

Un test por clausula de la carta (`test_c001_*`) y uno por decision. Fixtures
sobre definiciones reales (Talismanes sin programa de catalogo con una
`resolucion_talisman` inyectada); Miguel, #229, #208 y #041 son los reales.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (  # noqa: E402
    PlantillaCartas, entrada_de, neutralizar, relleno,
)
from myl.engine import Action, ActionType, CardType, GameError, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import filtros as F  # noqa: E402
from myl.engine.efectos import aplicar_programa  # noqa: E402
from myl.engine.marcos import MarcoHabilidad, MarcoJugada  # noqa: E402
from myl.engine.keywords import KW_EXHUMAR  # noqa: E402
from tests import test_anular as A  # noqa: E402
from tests import test_talismanes_objetivos as O  # noqa: E402
from tests.test_buscar_jugar_talismanes import (  # noqa: E402
    DB, declarar_resolucion, oros, poner,
)
from tests.test_cancelar import cancelador  # noqa: E402
from tests.test_paso_d_disparadas import (  # noqa: E402
    jugar_aliado, marco_de_habilidad,
)

P0, P1 = 0, 1
RED = {"cantidad": 1, "minimo": 0}
ROBAR = {"v": "robar", "params": {"n": 1}}


def _def(numero):
    return next(d for d in DB.all() if d.numero.lstrip("0") == str(numero))


MIGUEL = _def(1)
SANTO = _def(229)            # coste 2, «Sólo puede jugarse pagando su coste impreso»
ENOC = _def(41)              # coste 1, Talisman de respuesta (anular / prevenir)
CAMINO = _def(208)           # Camino del Inca (Oro)

F.registrar_filtro("test_miguel_talisman_coste_0",
                   F.y(F.tipo("Talismán"), F.coste_max(0)))
F.registrar_filtro("test_miguel_talisman_coste_1",
                   F.y(F.tipo("Talismán"), F.coste_exacto(1)))


# ----------------------------------------------------------------------
# Fixtures
# ----------------------------------------------------------------------
def escena(seed):
    """Partida con ventanas de respuesta en todo (Paso D siempre), Miguel de P0
    en su Linea de Defensa y Castillos de relleno."""
    g = A.preparar(seed, P0)
    m = poner(g, MIGUEL, P0, Zone.LINEA_DEFENSA)
    return g, m


def talisman(g, coste, zona=Zone.MANO, dueno=P0, *, ranuras=None,
             programa=None, **extra):
    """Talisman de coste ``coste`` sin programa de catalogo, con una
    `resolucion_talisman` de fixture (por defecto «Roba una carta»)."""
    candidatas = [x for x in DB.all()
                  if x.tipo is CardType.TALISMAN and x.coste_oro == coste
                  and x.texto_flags == 0]
    d = next((x for x in candidatas if x.id not in g.habilidades), None)
    if d is None:
        # El pool «Talisman de coste N sin entrada» se agota al conectar el
        # catalogo: se acepta uno conectado y se neutraliza en esta partida.
        d = candidatas[0]
        neutralizar(g, d)
    t = poner(g, d, dueno, zona)
    declarar_resolucion(g, t, programa or [ROBAR],
                        objetivos_declaracion=ranuras or [])
    g.habilidades[d.id].update(extra)
    return t


def activaciones(g, opcion=None):
    idx = None if opcion is None else {"mano": 0, "cementerio": 1}[opcion]
    return [a for a in g.acciones_legales(P0)
            if a.tipo is ActionType.ACTIVAR_HABILIDAD
            and (idx is None or a.objetivo == idx)]


def activar(g, opcion="mano"):
    acc = activaciones(g, opcion)
    assert len(acc) == 1, (opcion, acc)
    g.aplicar(acc[0])


def cerrar(g, *, responder=None, limite=60):
    """Cierra todas las ventanas de respuesta. Si ``responder`` (carta de P1)
    es una respuesta legal en la ventana de una JUGADA, P1 la juega."""
    for _ in range(limite):
        v = A.ventana(g)
        if v is None:
            return
        marco = g._marco_por_id(v.marco)
        if (responder is not None and isinstance(marco, MarcoJugada)
                and Action.jugar(responder.uid) in g.acciones_legales(P1)):
            g.aplicar(Action.jugar(responder.uid))
            responder = None
            continue
        A.no_responder(g)
    raise AssertionError("ventanas sin cerrar")


def elegir_todo(g, limite=40):
    """Cierra ventanas y toma la primera opcion de cada eleccion (declaracion
    de disparadores: todas)."""
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if A.ventana(g) is not None:
            A.no_responder(g)
        elif e.parametro == "declaracion_disparadores":
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
        elif e.parametro == "elige":
            g.aplicar(Action.elegir_opcion(e.opciones[-1]))
        else:
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.maximo])))
    raise AssertionError("elecciones sin cerrar")


def oro(g, jugador=P0):
    return g.state.jugadores[jugador].n_oro_total("")


def cp(g, criterio):
    return [e for e in g.state.log.events
            if e.tipo == "criterio_provisional_aplicado"
            and e.datos.get("criterio") == criterio]


def tipos_log(g):
    return [e.tipo for e in g.state.log.events]


def foto(g):
    return A.foto(g)


def jugar_verbo(g, **params):
    return aplicar_programa(
        g, [{"v": "jugar", "params": params}], P0)


# ======================================================================
# #001 / #015 / #028 Miguel: una prueba por clausula
# ======================================================================
class Miguel001(PlantillaCartas):
    def test_c001_entrada_del_catalogo(self):
        e = self.assert_entrada(1, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]], ["etb"])
        self.assertEqual(len(e["activadas"]), 1)
        self.assertEqual([o["id"] for o in e["activadas"][0]["opciones"]],
                         ["mano", "cementerio"])
        self.assertEqual(e["activadas"][0]["limite"], "en_tu_turno")

    def test_c015_y_c028_son_reimpresiones_con_la_misma_entrada(self):
        base = entrada_de(1)
        for n in (15, 28):
            e = self.assert_entrada(n, completo_carta=True)
            self.assertEqual(e["programa"], base["programa"])
            self.assertEqual(e["activadas"], base["activadas"])

    def test_c001_etb_el_oponente_descarta_dos_y_tu_robas_hasta_dos(self):
        g = A.preparar(5101, P0)
        m = poner(g, MIGUEL, P0, Zone.MANO)
        oros(g, P0, 3)
        relleno(g, P1, Zone.MANO, 4)
        g.aplicar(Action.jugar(m.uid))
        mano0 = len(g.state.jugadores[P0].mano)
        visto = []
        for _ in range(20):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            if A.ventana(g) is not None:
                A.no_responder(g)
            elif e.parametro == "declaracion_disparadores":
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
            elif e.parametro == "elige":
                visto.append((e.parametro, e.jugador, e.opciones))
                g.aplicar(Action.elegir_opcion("2"))
            else:
                visto.append((e.parametro, e.jugador, e.minimo, e.maximo))
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.maximo])))
        self.assertEqual(visto[0], ("seleccion", P1, 2, 2))   # el RIVAL elige
        self.assertEqual(visto[1], ("elige", P0, ("0", "1", "2")))
        self.assertEqual(len(g.state.jugadores[P1].mano), 2)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), 2)
        # Miguel sale de la Mano (-1) y se roban dos cartas
        self.assertEqual(len(g.state.jugadores[P0].mano), mano0 - 1 + 2)

    def test_c001_etb_robar_hasta_dos_admite_robar_menos(self):
        g = A.preparar(5102, P0)
        m = poner(g, MIGUEL, P0, Zone.MANO)
        oros(g, P0, 3)
        relleno(g, P1, Zone.MANO, 2)
        g.aplicar(Action.jugar(m.uid))
        mano0 = len(g.state.jugadores[P0].mano)
        for _ in range(20):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            if A.ventana(g) is not None:
                A.no_responder(g)
            elif e.parametro == "declaracion_disparadores":
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
            elif e.parametro == "elige":
                g.aplicar(Action.elegir_opcion("1"))
            else:
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.maximo])))
        self.assertEqual(len(g.state.jugadores[P0].mano), mano0 - 1 + 1)

    def test_c001_etb_no_puede_ser_cancelada(self):
        g = A.preparar(5103, P0)
        m = poner(g, MIGUEL, P0, Zone.MANO)
        oros(g, P0, 3)
        relleno(g, P1, Zone.MANO, 3)
        c = cancelador(g, P1)
        jugar_aliado(g, m)
        marco = marco_de_habilidad(g)
        self.assertIsNotNone(marco, "debe quedar abierta la ventana del ETB")
        self.assertEqual(marco.inmunidades_fijadas, frozenset({"cancelar"}))
        self.assertEqual(g.puede_cancelar_marco(marco), (False, "inmunidad"))
        self.assertNotIn(Action.jugar(c.uid), g.acciones_legales(P1))

    def test_c001_activada_mano_juega_una_carta_pagando_un_oro_menos(self):
        g, m = escena(5104)
        a = O.aliado(g, P0, 2, Zone.MANO)
        oros(g, P0, 1)
        self.assertEqual(len(activaciones(g)), 1)       # solo la rama Mano
        activar(g, "mano")
        cerrar(g)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(oro(g), 0)                      # coste 2 - 1 = 1
        self.assertEqual(len(cp(g, "CP-088")), 1)

    def test_c001_activada_cementerio_juega_una_carta_objetivo_del_paso_a(self):
        g, m = escena(5105)
        a = O.aliado(g, P0, 3, Zone.CEMENTERIO)
        b = O.aliado(g, P1, 2, Zone.CEMENTERIO)          # "de un Cementerio"
        oros(g, P0, 2)
        activar(g, "cementerio")
        e = g.elecciones[0]
        self.assertEqual(e.parametro, "objetivo")        # Paso A de Miguel
        self.assertEqual(set(e.candidatos), {a.uid, b.uid})
        g.aplicar(Action.elegir_cartas((a.uid,)))
        cerrar(g)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(oro(g), 0)                      # coste 3 - 1 = 2
        self.assertIs(b.zona, Zone.CEMENTERIO)

    def test_c001_activada_una_vez_en_tu_turno(self):
        g, m = escena(5106)
        O.aliado(g, P0, 1, Zone.MANO)
        O.aliado(g, P0, 1, Zone.MANO)
        oros(g, P0, 4)
        activar(g, "mano")
        elegir_todo(g)
        self.assertEqual(activaciones(g), [])            # ya usada este turno
        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(m.uid, objetivo=0))

    def test_c001_activada_solo_en_tu_turno(self):
        g, m = escena(5107)
        O.aliado(g, P0, 1, Zone.MANO)
        oros(g, P0, 1)
        self.assertEqual(len(activaciones(g)), 1)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        self.assertEqual(activaciones(g), [])

# ======================================================================
# Talismanes jugados por Miguel: anidamiento, Mano y Cementerio
# ======================================================================
class TalismanPorEfecto(unittest.TestCase):
    def test_talisman_de_la_mano_se_juega_dentro_del_paso_e_de_miguel(self):
        g, m = escena(5201)
        t = talisman(g, 2)
        oros(g, P0, 1)
        activar(g, "mano")
        # Paso D de la ACTIVADA de Miguel: el Talisman aun esta en la Mano
        v = A.ventana(g)
        self.assertIsInstance(g._marco_por_id(v.marco), MarcoHabilidad)
        self.assertIs(t.zona, Zone.MANO)
        self.assertFalse(t.jugandose)
        A.no_responder(g)
        A.no_responder(g)
        # Paso D del TALISMAN: su marco esta anidado dentro del de Miguel
        v = A.ventana(g)
        self.assertIsInstance(g._marco_por_id(v.marco), MarcoJugada)
        self.assertEqual([type(x).__name__ for x in g.en_curso],
                         ["MarcoHabilidad", "MarcoJugada"])
        self.assertTrue(t.jugandose)
        self.assertIs(t.zona, Zone.MANO)       # sigue en su origen de A a E
        cerrar(g)
        self.assertEqual(g.en_curso, [])
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertFalse(t.jugandose)
        self.assertEqual(len(g.state.log.of_type("robar")), 1)
        tipos = tipos_log(g)
        self.assertLess(tipos.index("habilidad_activada"),
                        tipos.index("jugada_declarada"))
        self.assertLess(tipos.index("jugada_declarada"),
                        tipos.index("coste_pagado"))
        self.assertLess(tipos.index("coste_pagado"),
                        tipos.index("talisman_resolucion_finalizada"))

    def test_el_talisman_va_al_cementerio_de_su_dueno(self):
        g, m = escena(5202)
        t = talisman(g, 1)
        activar(g, "mano")
        cerrar(g)
        self.assertIn(t, g.state.jugadores[P0].cementerio)
        self.assertEqual(oro(g), 0)

    def test_paso_a_del_talisman_objetivos_antes_de_pagar_y_dentro_de_miguel(self):
        g, m = escena(5203)
        r1 = O.aliado(g, P1, 1)
        r2 = O.aliado(g, P1, 2)
        t = talisman(g, 2, ranuras=[O.ranura(filtro="coste_2_o_menos")],
                     programa=[O.paso("barajar")])
        oros(g, P0, 1)
        activar(g, "mano")
        A.no_responder(g)
        A.no_responder(g)                       # cierra la ventana de Miguel
        e = g.elecciones[0]
        self.assertEqual(e.parametro, "objetivo")        # Paso A del Talisman
        self.assertEqual(set(e.candidatos), {r1.uid, r2.uid})
        self.assertEqual(oro(g), 1)                      # aun sin cobrar
        self.assertEqual([type(x).__name__ for x in g.en_curso],
                         ["MarcoHabilidad"])         # el Talisman aun no abrio
        g.aplicar(Action.elegir_cartas((r2.uid,)))
        self.assertEqual(oro(g), 0)                      # B: paga 2 - 1
        self.assertEqual([type(x).__name__ for x in g.en_curso],
                         ["MarcoHabilidad", "MarcoJugada"])
        cerrar(g)
        self.assertIs(r2.zona, Zone.CASTILLO)
        self.assertIs(r1.zona, Zone.LINEA_DEFENSA)
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_talisman_con_objetivo_no_elegible_si_no_hay_candidatas(self):
        g, m = escena(5204)
        t = talisman(g, 1, ranuras=[O.ranura(filtro="coste_2_o_menos")],
                     programa=[O.paso("barajar")])          # sin rivales
        self.assertEqual(g.jugables_por_efecto(
            P0, "mano", reduccion_coste=(1, 0)), [])
        self.assertFalse(g.puede_jugar_por_efecto(
            P0, t, reduccion_coste=(1, 0))[0])

    def test_talisman_que_resolveria_un_cero_por_ciento_no_es_elegible(self):
        g, m = escena(5205)
        t = talisman(g, 1, programa=[{"v": "robar", "params": {"n": 0}}])
        self.assertFalse(g.puede_jugar_por_efecto(
            P0, t, reduccion_coste=(1, 0))[0])

    def test_sin_jugables_la_parte_resuelve_sin_efecto_y_no_revela_la_mano(self):
        g, m = escena(5206)
        relleno(g, P0, Zone.MANO, 2, CardType.ORO)         # solo Oros: no se juegan
        activar(g, "mano")
        cerrar(g)
        self.assertEqual(g.elecciones, [])
        vistos = g.state.log.eventos_visibles_para(P1)
        self.assertEqual(
            [e for e in vistos if e["tipo"].startswith("jugar_")], [])
        self.assertEqual(activaciones(g), [])               # Miguel se uso

    def test_talisman_de_respuesta_no_es_elegible_aunque_este_en_la_mano(self):
        g, m = escena(5207)
        e = poner(g, ENOC, P0, Zone.MANO)                  # #041 real
        self.assertFalse(g.puede_jugar_por_efecto(
            P0, e, reduccion_coste=(1, 0))[0])
        self.assertEqual(g.jugables_por_efecto(
            P0, ["mano", "cementerios"], reduccion_coste=(1, 0)), [])
        with self.assertRaises(GameError):
            g._jugar_carta(P0, e.uid, None, origen_autorizado=Zone.MANO,
                           autorizado_por_efecto=True, reduccion_coste=(1, 0))

    def test_restriccion_de_talismanes_del_jugador_los_excluye(self):
        g, m = escena(5208)
        t = talisman(g, 1)
        a = O.aliado(g, P0, 1, Zone.MANO)
        fuente = O.aliado(g, P1, 1)
        g.restricciones_declaradas[fuente.def_id] = [C._Declaracion(
            clave="fixture:un_talisman", texto="fixture", prohibe="jugar",
            objetivo="jugador", alcance="oponente",
            filtro={"tipo": "talisman"})]
        self.assertFalse(g.puede_jugar_por_efecto(
            P0, t, reduccion_coste=(1, 0))[0])
        self.assertTrue(g.puede_jugar_por_efecto(
            P0, a, reduccion_coste=(1, 0))[0])

    def test_rama_cementerio_talisman_con_exhumar_va_al_cementerio_no_al_destierro(self):
        g, m = escena(5209)
        candidatas = [x for x in DB.all()
                      if x.tipo is CardType.TALISMAN and x.coste_oro == 3
                      and x.texto_flags & KW_EXHUMAR]
        d = next((x for x in candidatas if x.id not in g.habilidades), None)
        if d is None:
            d = candidatas[0]
            neutralizar(g, d)
        t = poner(g, d, P0, Zone.CEMENTERIO)
        declarar_resolucion(g, t, [ROBAR])
        self.assertTrue(g._tiene_exhumar(t), "el fixture debe tener Exhumar")
        oros(g, P0, 2)
        activar(g, "cementerio")
        if g.elecciones and g.elecciones[0].parametro == "objetivo":
            g.aplicar(Action.elegir_cartas((t.uid,)))
        cerrar(g)
        self.assertIs(t.zona, Zone.CEMENTERIO)               # CP-067: no es Exhumar
        self.assertEqual(len(g.state.log.of_type("robar")), 1)
        self.assertEqual(oro(g), 0)

    def test_rama_cementerio_talisman_del_rival_vuelve_al_cementerio_de_su_dueno(self):
        g, m = escena(5210)
        t = talisman(g, 1, Zone.CEMENTERIO, dueno=P1)
        activar(g, "cementerio")
        cerrar(g)       # unico objetivo posible: se captura en el Paso A
        self.assertIn(t, g.state.jugadores[P1].cementerio)   # cementerio del DUENO
        self.assertNotIn(t, g.state.jugadores[P0].cementerio)
        self.assertEqual(len(g.state.log.of_type("robar")), 1)

    def test_aliado_jugado_por_miguel_dispara_su_etb_dentro_del_paso_e(self):
        g, m = escena(5211)
        a = O.aliado(g, P0, 1, Zone.MANO)
        g.habilidades[a.def_id] = {
            "nombre": "Fixture ETB",
            "programa": [{"evento": "etb", "clave": "fix:etb_robar",
                          "op": "secuencia", "pasos": [ROBAR]}],
            "completo": False, "completo_carta": False}
        oros(g, P0, 0)
        activar(g, "mano")
        elegir_todo(g)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.log.of_type("robar")), 1)
        self.assertEqual(g.en_curso, [])

    def test_arma_jugada_por_miguel_paga_un_oro_menos_y_necesita_portador(self):
        g, m = escena(5212)
        # Fixture estable: prefiere un Arma de coste 3 sin entrada; si el
        # catalogo ya las conecto todas, acepta una conectada sin disparador.
        candidatas = [x for x in DB.all() if x.tipo is CardType.ARMA
                      and x.coste_oro == 3 and x.texto_flags == 0]
        libres = [x for x in candidatas if x.id not in g.habilidades]
        sin_programa = [
            x for x in candidatas
            if not (g.habilidades.get(x.id) or {}).get("programa")
        ]
        d = (libres or sin_programa or candidatas)[0]
        arma = poner(g, d, P0, Zone.MANO)
        oros(g, P0, 2)
        activar(g, "mano")
        cerrar(g)
        self.assertTrue(arma.zona.en_juego)
        self.assertIn(arma.uid, m.armas)                     # el unico portador
        self.assertEqual(oro(g), 0)


# ======================================================================
# reduccion_coste: B1, minimos, B2, no es "sin pagar su coste"
# ======================================================================
class ReduccionDeCoste(unittest.TestCase):
    def _jugar(self, g, oros_n):
        oros(g, P0, oros_n)
        r = jugar_verbo(g, origen="mano", reduccion_coste=RED)
        self.assertEqual(r["errores"], {})
        return r

    def test_talisman_de_coste_3_paga_2(self):
        g, m = escena(5301)
        t = talisman(g, 3)
        self._jugar(g, 2)
        cerrar(g)
        self.assertEqual(oro(g), 0)
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_talisman_de_coste_0_sigue_pagando_0_nunca_sube_ni_baja_de_0(self):
        g, m = escena(5302)
        t = talisman(g, 0)
        self.assertEqual(g.coste_efectivo(t, jugador=P0), 0)
        self.assertEqual(g.coste_efectivo(t, jugador=P0,
                                          reduccion_efecto=(1, 0)), 0)
        self.assertEqual(g.coste_efectivo(t, jugador=P0,
                                          reduccion_efecto=(5, 0)), 0)
        self._jugar(g, 0)
        cerrar(g)
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_coste_1_se_reduce_a_0_y_se_juega_sin_oro(self):
        g, m = escena(5303)
        t = talisman(g, 1)
        self.assertEqual(g.coste_efectivo(t, jugador=P0), 1)
        self.assertEqual(g.coste_efectivo(t, jugador=P0,
                                          reduccion_efecto=(1, 0)), 0)
        self._jugar(g, 0)
        cerrar(g)
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_el_minimo_nunca_sube_el_coste(self):
        g, m = escena(5304)
        t = talisman(g, 1)
        # "hasta un minimo de 5" sobre un coste 1: el suelo solo acota la
        # reduccion, no sube el coste por encima del que tendria sin reducir.
        self.assertEqual(g.coste_efectivo(t, jugador=P0,
                                          reduccion_efecto=(1, 5)), 1)

    def test_menor_de_los_minimos_139_con_miguel_da_0(self):
        g, m = escena(5305)
        t = talisman(g, 3)
        g.habilidades[t.def_id]["coste_propio"] = [{
            "clave": "fix:139", "texto": "Reduce su coste en un Oro por cada "
            "Aliado que controles, hasta un minimo de 1", "efecto": "reducir",
            "n": 1, "por_cada": {"contar": "aliados_controlados"},
            "minimo": 1}]
        O.aliado(g, P0, 1)                    # con Miguel son 2 Aliados
        self.assertEqual(g.coste_efectivo(t, jugador=P0), 1)      # 3 - 2, minimo 1
        self.assertEqual(g.coste_efectivo(t, jugador=P0,
                                          reduccion_efecto=(1, 0)), 0)  # 3-2-1
        self._jugar(g, 0)
        cerrar(g)
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_b2_los_adicionales_se_suman_despues_del_b1_reducido(self):
        g, m = escena(5306)
        t = talisman(g, 1)
        t.coste_adicional = 1                  # "un Oro adicional por jugar"
        self.assertEqual(g.coste_efectivo(t, jugador=P0,
                                          reduccion_efecto=(1, 0)), 1)  # 0 + 1
        t3 = talisman(g, 3)
        t3.coste_adicional = 2
        self.assertEqual(g.coste_efectivo(t3, jugador=P0,
                                          reduccion_efecto=(1, 0)), 4)  # 2 + 2

    def test_el_b1_reducido_es_el_coste_a_efectos_de_anular(self):
        # Talisman de coste impreso 1, reducido a B1 = 0 por Miguel.
        for filtro, legal in (("test_miguel_talisman_coste_0", True),
                              ("test_miguel_talisman_coste_1", False)):
            with self.subTest(filtro=filtro):
                g, m = escena(5307 if legal else 5308)
                t = talisman(g, 1)
                anul = A.anulador(g, P1, filtro=filtro)
                activar(g, "mano")
                A.no_responder(g)
                A.no_responder(g)                      # ventana de Miguel
                self.assertEqual(g.en_curso[-1].coste_b1, 0)
                self.assertEqual(
                    Action.jugar(anul.uid) in g.acciones_legales(P1), legal)
                cerrar(g, responder=anul)
                if legal:
                    self.assertIs(t.zona, Zone.CEMENTERIO)
                    self.assertEqual(len(g.state.log.of_type("jugada_anulada")), 1)
                    self.assertEqual(g.state.log.of_type("robar"), [])
                    self.assertEqual(g.en_curso, [])
                else:
                    self.assertEqual(len(g.state.log.of_type("robar")), 1)

    def test_anulado_el_talisman_miguel_ya_uso_su_habilidad_y_pago_el_coste(self):
        g, m = escena(5309)
        t = talisman(g, 2)                              # B1 = 1
        anul = A.anulador(g, P1, filtro="test_miguel_talisman_coste_1")
        oros(g, P0, 1)
        activar(g, "mano")
        A.no_responder(g)
        A.no_responder(g)
        self.assertIn(Action.jugar(anul.uid), g.acciones_legales(P1))
        cerrar(g, responder=anul)
        self.assertEqual(oro(g), 0)                     # el coste no se devuelve
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertEqual(activaciones(g), [])

    def test_reducido_a_0_no_es_sin_pagar_su_coste_208_no_recarga(self):
        g, m = escena(5310)
        poner(g, CAMINO, P1, Zone.RESERVA_ORO)          # recarga "sin pagar"
        propio = poner(g, CAMINO, P0, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(propio)
        t = talisman(g, 1)
        oros_antes = oro(g)
        activar(g, "mano")
        cerrar(g)
        self.assertEqual(oro(g), oros_antes)            # sin recargo: paga 0
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertEqual(g.state.jugadores[P0].jugadas_sin_coste_este_turno, 0)
        self.assertEqual(g.state.log.of_type("jugada_sin_coste"), [])
        self.assertEqual(cp(g, "CP-070"), [])
        self.assertEqual(cp(g, "CP-066"), [])
        self.assertFalse(t.jugada_sin_coste_impreso)
        self.assertEqual(len(cp(g, "CP-088")), 1)

    def test_c229_no_es_elegible_por_miguel_pero_si_por_la_jugada_ordinaria(self):
        g, m = escena(5311)
        relleno(g, P1, Zone.MANO, 4)
        santo = poner(g, SANTO, P0, Zone.MANO)
        oros(g, P0, 2)
        self.assertTrue(g._exige_coste_impreso(santo))
        self.assertFalse(g.puede_jugar_por_efecto(
            P0, santo, reduccion_coste=(1, 0))[0])
        self.assertEqual(g.jugables_por_efecto(
            P0, "mano", reduccion_coste=(1, 0)), [])
        # sin reduccion (otro efecto que la juegue) y por la accion ordinaria, si
        self.assertTrue(g.puede_jugar_por_efecto(P0, santo)[0])
        self.assertIn(Action.jugar(santo.uid), g.acciones_legales(P0))
        antes = foto(g)
        with self.assertRaises(GameError):
            g._jugar_carta(P0, santo.uid, None, origen_autorizado=Zone.MANO,
                           autorizado_por_efecto=True, reduccion_coste=(1, 0))
        self.assertEqual(foto(g), antes)

    def test_c229_en_el_cementerio_tampoco_es_objetivo_de_miguel(self):
        g, m = escena(5312)
        relleno(g, P1, Zone.MANO, 4)
        santo = poner(g, SANTO, P0, Zone.CEMENTERIO)
        oros(g, P0, 2)
        self.assertFalse(g.puede_jugar_por_efecto(
            P0, santo, reduccion_coste=(1, 0))[0])
        self.assertEqual(activaciones(g, "cementerio"), [])

    def test_normalizacion_estricta_de_reduccion_coste(self):
        g, m = escena(5313)
        norm = g._normalizar_reduccion_coste
        self.assertIsNone(norm(None))
        self.assertEqual(norm({"cantidad": 1, "minimo": 0}), (1, 0))
        for malo in ({"cantidad": 1}, {"cantidad": True, "minimo": 0},
                     {"cantidad": 1.0, "minimo": 0}, {"cantidad": 0, "minimo": 0},
                     {"cantidad": 1, "minimo": -1}, "1", (1,), [1, 2, 3]):
            with self.subTest(malo=malo):
                with self.assertRaises(GameError):
                    norm(malo)
        r = jugar_verbo(g, origen="mano", reduccion_coste=RED, sin_coste=True)
        self.assertIn("sin_coste", r["errores"]["jugar"])
        r = jugar_verbo(g, origen="mano", reduccion_coste={"cantidad": 0,
                                                           "minimo": 0})
        self.assertIn("jugar", r["errores"])

    def test_la_reduccion_solo_existe_en_una_jugada_de_efecto_que_paga(self):
        g, m = escena(5314)
        t = talisman(g, 1)
        oros(g, P0, 1)
        for kw in ({"sin_pagar_coste_impreso": True},
                   {"autorizado_por_efecto": False}):
            antes = foto(g)
            with self.assertRaises(GameError):
                g._jugar_carta(P0, t.uid, None, origen_autorizado=Zone.MANO,
                               **{"autorizado_por_efecto": True, **kw},
                               reduccion_coste=(1, 0))
            self.assertEqual(foto(g), antes)


# ======================================================================
# Consulta pura y validacion antes de cobrar
# ======================================================================
class ConsultaPuraYValidacion(unittest.TestCase):
    def test_consultas_no_mutan_estado_log_ni_rng(self):
        g, m = escena(5401)
        talisman(g, 2)
        O.aliado(g, P0, 2, Zone.MANO)
        O.aliado(g, P0, 1, Zone.CEMENTERIO)
        oros(g, P0, 1)
        antes = foto(g)
        g.acciones_legales(P0)
        g.jugables_por_efecto(P0, ["mano", "cementerios"],
                              reduccion_coste=(1, 0))
        for c in g.state.jugadores[P0].mano:
            g.puede_jugar_por_efecto(P0, c, reduccion_coste=(1, 0))
            g.coste_efectivo(c, jugador=P0, reduccion_efecto=(1, 0))
        self.assertEqual(foto(g), antes)
        self.assertEqual(cp(g, "CP-088"), [])

    def test_sin_oro_para_el_coste_reducido_no_es_candidata_y_no_se_cobra(self):
        g, m = escena(5402)
        t = talisman(g, 3)                      # B1 = 2 y solo hay 1 Oro
        oros(g, P0, 1)
        self.assertFalse(g.puede_jugar_por_efecto(
            P0, t, reduccion_coste=(1, 0))[0])
        antes = foto(g)
        with self.assertRaises(GameError):
            g._jugar_carta(P0, t.uid, None, origen_autorizado=Zone.MANO,
                           autorizado_por_efecto=True, reduccion_coste=(1, 0))
        self.assertEqual(foto(g), antes)         # ni Oro, ni log, ni RNG
        self.assertEqual(oro(g), 1)

    def test_cp088_se_emite_una_vez_por_aplicacion_efectiva_y_nunca_desde_consultas(self):
        g, m = escena(5403)
        t = talisman(g, 2)
        oros(g, P0, 1)
        g.jugables_por_efecto(P0, "mano", reduccion_coste=(1, 0))
        self.assertEqual(cp(g, "CP-088"), [])
        activar(g, "mano")
        cerrar(g)
        ev = cp(g, "CP-088")
        self.assertEqual(len(ev), 1)
        self.assertTrue(ev[0].datos["solo_auditoria"])
        self.assertEqual(ev[0].datos["destinatarios"], [])
        self.assertEqual(
            [e for e in g.state.log.eventos_visibles_para(P1)
             if e["tipo"] == "criterio_provisional_aplicado"], [])

    def test_regresion_la_jugada_ordinaria_de_un_talisman_paga_el_coste_entero(self):
        g, m = escena(5404)
        t = talisman(g, 2)
        oros(g, P0, 1)
        self.assertNotIn(Action.jugar(t.uid), g.acciones_legales(P0))
        oros(g, P0, 1)
        self.assertIn(Action.jugar(t.uid), g.acciones_legales(P0))
        g.aplicar(Action.jugar(t.uid))
        cerrar(g)
        self.assertEqual(oro(g), 0)
        self.assertEqual(cp(g, "CP-088"), [])

    def test_la_reduccion_exige_autorizacion_de_efecto(self):
        g, m = escena(5405)
        t = talisman(g, 1)
        oros(g, P0, 1)
        with self.assertRaises(GameError):
            g._jugar_carta(P0, t.uid, None, reduccion_coste=(1, 0))


if __name__ == "__main__":
    unittest.main(verbosity=1)