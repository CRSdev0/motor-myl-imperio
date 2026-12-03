"""F4 oleada 3 / D.CTORTAL: constructores en la resolucion de un Talisman.

Contrato (ver ``Documentacion/jugabilidad/F4_oleada3_ctortal.md``):

* ``resolucion_talisman.programa`` admite ``secuencia``, ``si`` (con rama
  ``si_no``), ``hasta``, ``por_cada``, ``repartir`` y ``registro_pasos``,
  anidados, con ``ref`` a las ranuras del Paso A en cualquier rama.
  ``elegir_entre`` NO: en un Talisman la eleccion es del Paso A y se declara con
  ``modos_declaracion`` (CP-081).
* Validacion en carga y en el Paso A, antes de cobrar.
* ``si_no`` tambien en el constructor comun (activadas / disparadas).
* Condicion ``resultado_paso``.
* Ranura con ``presupuesto`` compartido (reparto en el Paso A; ECL-011 P1,
  ECL-027 O1).
* ``elige`` como rango ``{min, max}`` y modos con ``condicion`` (E.RAZAS).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.engine import Action, CardType, GameError, Zone  # noqa: E402
from myl.engine.efectos import aplicar_programa  # noqa: E402
from tests.test_buscar_jugar_talismanes import (  # noqa: E402
    DB, declarar_resolucion, definicion, poner,
)
from tests.test_talismanes_objetivos import (  # noqa: E402
    EXPULSAR, aliado, foto, jugables, oros, preparar, ranura, ref,
)


def talisman(game, programa, ranuras=None, *, owner=0, pagar=True, **extra):
    t = poner(game, EXPULSAR, owner, Zone.MANO)
    declarar_resolucion(
        game, t, programa,
        objetivos_declaracion=ranuras if ranuras is not None else [])
    game.habilidades[t.def_id]["resolucion_talisman"].update(extra)
    if pagar:
        oros(game, owner, int(EXPULSAR.coste_oro))
    return t


def validar(game, t):
    return game._validar_resolucion_talisman(
        t, 0, Zone.MANO, autorizado_por_efecto=False, exigir_candidatas=False)


def paso_ref(verbo, clave="o1", **extra):
    return {"v": verbo, "params": {"carta": ref(clave), **extra}}


def robar(n=1):
    return {"v": "robar", "params": {"n": n}}


def mano(game, owner=0):
    return len(game.state.jugadores[owner].mano)


def elegir(game, uids):
    """Elige cartas y, si la eleccion sigue abierta (seleccion parcial),
    reenvia la misma seleccion para confirmarla."""
    uids = tuple(uids)
    e = game.elecciones[0]
    game.aplicar(Action.elegir_cartas(uids))
    if game.elecciones and game.elecciones[0] is e:
        game.aplicar(Action.elegir_cartas(uids))


def responder_todo(game, opcion=None, limite=20):
    for _ in range(limite):
        if not game.elecciones:
            return
        e = game.elecciones[0]
        if e.tipo.value == "opcion":
            clave = opcion if opcion in e.opciones else e.opciones[0]
            game.aplicar(Action.elegir_opcion(clave))
        elif e.tipo.value == "respuesta":
            game.aplicar(Action.no_responder())
        else:
            elegir(game, tuple(e.candidatos[:e.maximo]))
    raise AssertionError("eleccion sin terminar")


COND_MANO = {"t": "cartas_en_mano", "n": 0}


class ValidacionDeConstructores(unittest.TestCase):
    def setUp(self):
        self.g = preparar(91001)

    def _valida(self, programa, ranuras=None, **extra):
        return validar(self.g, talisman(self.g, programa, ranuras, **extra))

    def test_si_con_rama_si_no_se_admite(self):
        r = self._valida([{"op": "si", "condicion": {"t": "cartas_en_mano", "n": 2},
                           "entonces": [robar(1)], "si_no": [robar(2)]}])
        self.assertEqual(r["programa"][0]["op"], "si")

    def test_secuencia_hasta_por_cada_y_registro_se_admiten(self):
        self._valida([
            {"op": "secuencia", "pasos": [robar(1), robar(1)]},
            {"op": "hasta", "n": 2, "v": "robar", "params": {}},
            {"op": "por_cada", "de": {"contar": "aliado", "zona": "ambos"},
             "entonces": [robar(1)]},
            {"op": "registro_pasos", "accion": "abrir", "clave": "k"},
            robar(1),
            {"op": "registro_pasos", "accion": "cerrar", "clave": "k"},
        ])

    def test_ref_dentro_de_una_rama_cuenta_como_uso(self):
        self._valida([{"op": "si", "condicion": COND_MANO,
                       "entonces": [paso_ref("barajar")], "si_no": [robar(1)]}],
                     [ranura(filtro="aliado", minimo=0)])

    def test_ranura_sin_uso_en_ninguna_rama_se_rechaza(self):
        with self.assertRaises(GameError):
            self._valida([{"op": "si", "condicion": COND_MANO,
                           "entonces": [robar(1)]}], [ranura(filtro="aliado")])

    def test_ref_a_ranura_inexistente_en_una_rama_se_rechaza(self):
        with self.assertRaises(GameError):
            self._valida([{"op": "si", "condicion": COND_MANO,
                           "entonces": [paso_ref("barajar", "no_existe")]}])

    def test_elegir_entre_se_rechaza_y_remite_a_modos_declaracion(self):
        with self.assertRaises(GameError) as cm:
            self._valida([{"op": "elegir_entre", "opciones": [
                {"clave": "a", "pasos": [robar(1)]},
                {"clave": "b", "pasos": [robar(2)]}]}])
        self.assertIn("modos_declaracion", str(cm.exception))

    def test_constructores_mal_formados_se_rechazan(self):
        c1 = {"t": "cartas_en_mano", "n": 1}
        malos = [
            {"op": "si", "entonces": [robar(1)]},
            {"op": "si", "condicion": {"t": "no_existe"}, "entonces": [robar(1)]},
            {"op": "si", "condicion": c1, "entonces": []},
            {"op": "si", "condicion": c1, "entonces": [robar(1)], "si_no": []},
            {"op": "si", "condicion": c1, "entonces": [robar(1)], "otra": 1},
            {"op": "secuencia", "pasos": []},
            {"op": "por_cada", "de": {"contar": "aliado"}, "entonces": []},
            {"op": "hasta", "n": 0, "v": "robar", "params": {}},
            {"op": "registro_pasos", "accion": "otra", "clave": "k"},
            {"op": "luego", "verbos_1": [], "verbos_2": []},
            {"op": "desconocido"},
        ]
        for malo in malos:
            with self.subTest(malo=malo), self.assertRaises(GameError):
                self._valida([malo])

    def test_un_verbo_invalido_dentro_de_una_rama_se_rechaza(self):
        for hoja in ({"v": "no_es_un_verbo", "params": {}},
                     {"v": "robar", "params": {"n": -1}}):
            with self.subTest(hoja=hoja), self.assertRaises(GameError):
                self._valida([{"op": "si", "condicion": COND_MANO,
                               "entonces": [hoja]}])

    def test_el_rechazo_es_previo_al_cobro(self):
        t = talisman(self.g, [{"op": "si", "entonces": [robar(1)]}])
        antes = foto(self.g)
        with self.assertRaises(GameError):
            self.g.aplicar(Action.jugar(t.uid))
        self.assertEqual(foto(self.g), antes)
        self.assertIs(t.zona, Zone.MANO)

    def test_profundidad_maxima(self):
        prog = [robar(1)]
        for _ in range(12):
            prog = [{"op": "secuencia", "pasos": prog}]
        with self.assertRaises(GameError):
            self._valida(prog)


class EjecucionDeConstructores(unittest.TestCase):
    def test_si_rama_entonces_y_rama_si_no(self):
        for n_mano, esperado in ((0, 2), (3, 1)):
            g = preparar(91010 + n_mano)
            for _ in range(n_mano):
                poner(g, definicion(CardType.ALIADO), 0, Zone.MANO)
            t = talisman(g, [{"op": "si", "condicion": {"t": "cartas_en_mano", "n": 3},
                              "entonces": [robar(1)], "si_no": [robar(2)]}])
            base = mano(g) - 1
            g.aplicar(Action.jugar(t.uid))
            responder_todo(g)
            self.assertEqual(mano(g) - base, esperado, n_mano)

    def test_si_no_en_el_constructor_comun_de_habilidades(self):
        g = preparar(91020)
        antes = mano(g)
        aplicar_programa(g, [{"op": "si", "condicion": {"t": "cartas_en_mano", "n": 99},
                              "entonces": [robar(1)], "si_no": [robar(2)]}], 0)
        self.assertEqual(mano(g) - antes, 2)

    def test_si_sin_si_no_y_condicion_falsa_no_hace_nada(self):
        g = preparar(91021)
        antes = mano(g)
        aplicar_programa(g, [{"op": "si", "condicion": {"t": "cartas_en_mano", "n": 99},
                              "entonces": [robar(1)]}], 0)
        self.assertEqual(mano(g), antes)

    def test_ref_del_paso_a_dentro_de_una_rama(self):
        g = preparar(91030)
        a = aliado(g, 1, 1)
        t = talisman(g, [{"op": "si", "condicion": COND_MANO,
                          "entonces": [paso_ref("barajar")], "si_no": [robar(1)]}],
                     [ranura(filtro="aliado")])
        g.aplicar(Action.jugar(t.uid))
        responder_todo(g)
        self.assertIs(a.zona, Zone.CASTILLO)
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_ref_en_la_rama_no_ejecutada_no_mueve_nada(self):
        g = preparar(91031)
        a = aliado(g, 1, 1)
        t = talisman(g, [{"op": "si", "condicion": {"t": "cartas_en_mano", "n": 99},
                          "entonces": [paso_ref("barajar")], "si_no": [robar(1)]}],
                     [ranura(filtro="aliado")])
        g.aplicar(Action.jugar(t.uid))
        responder_todo(g)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)

    def _desterrar_y_comparar(self, seed, coste, indesterrable=False):
        from myl.engine.keywords import KW_INDESTERRABLE
        g = preparar(seed)
        a = aliado(g, 1, coste)
        if indesterrable:
            a.texto_flags |= KW_INDESTERRABLE
        t = talisman(g, [
            {"op": "registro_pasos", "accion": "abrir", "clave": "d"},
            paso_ref("desterrar"),
            {"op": "registro_pasos", "accion": "cerrar", "clave": "d"},
            {"op": "si", "condicion": {"t": "resultado_paso", "clave": "d",
                                       "medida": "cartas", "cmp": ">=", "n": 1},
             "entonces": [{"op": "si", "condicion": {
                 "t": "resultado_paso", "clave": "d", "medida": "coste",
                 "cmp": ">=", "n": 2},
                 "entonces": [robar(1)], "si_no": [robar(2)]}]},
        ], [ranura(filtro="aliado")])
        base = mano(g) - 1
        g.aplicar(Action.jugar(t.uid))
        responder_todo(g)
        return g, a, mano(g) - base

    def test_resultado_paso_coste_alto_rama_entonces(self):
        g, a, robadas = self._desterrar_y_comparar(91040, 3)
        self.assertIs(a.zona, Zone.DESTIERRO)
        self.assertEqual(robadas, 1)

    def test_resultado_paso_coste_bajo_rama_si_no(self):
        g, a, robadas = self._desterrar_y_comparar(91041, 1)
        self.assertEqual(robadas, 2)

    def test_resultado_paso_sin_movimiento_ninguna_rama(self):
        g, a, robadas = self._desterrar_y_comparar(91042, 1, True)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(robadas, 0)

    def test_condicion_resultado_paso_sin_registro_y_formato(self):
        from myl.engine import condiciones as COND
        g = preparar(91043)
        self.assertFalse(COND.evaluar(g, 0, {
            "t": "resultado_paso", "clave": "nada", "medida": "cartas",
            "cmp": ">=", "n": 0}, contexto={"carta_fuente": 1}))
        with self.assertRaises(ValueError):
            COND.validar({"t": "resultado_paso", "clave": "", "n": 1})
        with self.assertRaises(ValueError):
            COND.validar({"t": "resultado_paso", "clave": "k", "n": 1,
                          "medida": "otra"})

    def test_hasta_anidado_pregunta_la_cantidad(self):
        g = preparar(91050)
        t = talisman(g, [{"op": "si", "condicion": COND_MANO, "entonces": [
            {"op": "hasta", "n": 2, "v": "robar", "params": {}}]}])
        base = mano(g) - 1
        g.aplicar(Action.jugar(t.uid))
        self.assertEqual(tuple(g.elecciones[0].opciones), ("0", "1", "2"))
        g.aplicar(Action.elegir_opcion("1"))
        responder_todo(g)
        self.assertEqual(mano(g) - base, 1)

    def test_por_cada_con_cantidad_de_valores_distintos(self):
        g = preparar(91060)
        aliado(g, 0, 1)
        aliado(g, 0, 1)
        aliado(g, 0, 2)
        t = talisman(g, [{"op": "por_cada", "de": {"cantidad": {
            "tipo": "conteo_distintos", "por": "coste", "a": "propio",
            "filtro": "aliado"}}, "entonces": [robar(1)]}])
        base = mano(g) - 1
        g.aplicar(Action.jugar(t.uid))
        responder_todo(g)
        self.assertEqual(mano(g) - base, 2)

    def test_por_cada_clasico_sigue_contando_en_juego(self):
        g = preparar(91061)
        aliado(g, 0, 1)
        aliado(g, 0, 2)
        t = talisman(g, [{"op": "por_cada", "de": {"contar": "aliado",
                                                    "zona": "propio"},
                          "entonces": [robar(1)]}])
        base = mano(g) - 1
        g.aplicar(Action.jugar(t.uid))
        responder_todo(g)
        self.assertEqual(mano(g) - base, 2)

    def test_la_consulta_de_jugadas_es_pura_con_constructores(self):
        g = preparar(91070)
        aliado(g, 1, 1)
        talisman(g, [{"op": "si", "condicion": COND_MANO,
                      "entonces": [paso_ref("barajar")], "si_no": [robar(1)]}],
                 [ranura(filtro="aliado")])
        antes = foto(g)
        self.assertTrue(jugables(g))
        self.assertEqual(foto(g), antes)


def ranuras_reparto(maximo=4):
    comun = {"clase": "carta", "zonas": ["cementerio"], "de": "cualquiera",
             "n": maximo, "minimo": 0,
             "presupuesto": {"grupo": "r", "max": maximo}}
    return [{**comun, "clave": "barajar"},
            {**comun, "clave": "desterrar", "distinta_de": ["barajar"]}]


def programa_reparto(maximo=4):
    return [{"op": "repartir", "n": maximo, "verbos": [
        paso_ref("barajar", "barajar"), paso_ref("desterrar", "desterrar")]}]


class RepartoEnElPasoA(unittest.TestCase):
    def _montar(self, seed, maximo=4, n=6):
        g = preparar(seed)
        cartas = [aliado(g, i % 2, 1, Zone.CEMENTERIO) for i in range(n)]
        t = talisman(g, programa_reparto(maximo), ranuras_reparto(maximo))
        return g, t, cartas

    def test_el_presupuesto_es_uno_solo_y_se_reparte(self):
        g, t, c = self._montar(91100)
        g.aplicar(Action.jugar(t.uid))
        self.assertEqual(g.elecciones[0].maximo, 4)
        elegir(g, (c[0].uid, c[1].uid))
        e2 = g.elecciones[0]
        self.assertEqual(e2.maximo, 2)
        self.assertNotIn(c[0].uid, e2.candidatos)
        elegir(g, (c[2].uid, c[3].uid))
        responder_todo(g)
        for x in (c[0], c[1]):
            self.assertIs(x.zona, Zone.CASTILLO)
        for x in (c[2], c[3]):
            self.assertIs(x.zona, Zone.DESTIERRO)
        for x in (c[4], c[5]):
            self.assertIs(x.zona, Zone.CEMENTERIO)

    def test_todo_a_una_accion_o_a_ninguna(self):
        g, t, c = self._montar(91101)
        g.aplicar(Action.jugar(t.uid))
        elegir(g, ())
        self.assertEqual(g.elecciones[0].maximo, 4)
        elegir(g, tuple(x.uid for x in c[:4]))
        responder_todo(g)
        self.assertTrue(all(x.zona is Zone.DESTIERRO for x in c[:4]))

    def test_agotado_el_presupuesto_no_se_pregunta_la_segunda(self):
        g, t, c = self._montar(91102)
        g.aplicar(Action.jugar(t.uid))
        elegir(g, tuple(x.uid for x in c[:4]))
        self.assertFalse(g.elecciones)
        self.assertTrue(all(x.zona is Zone.CASTILLO for x in c[:4]))

    def test_no_se_puede_superar_el_presupuesto(self):
        g, t, c = self._montar(91103)
        g.aplicar(Action.jugar(t.uid))
        with self.assertRaises(GameError):
            elegir(g, tuple(x.uid for x in c[:5]))

    def test_cada_carta_va_al_castillo_de_su_dueno(self):
        g, t, c = self._montar(91104)
        g.aplicar(Action.jugar(t.uid))
        elegir(g, (c[0].uid, c[1].uid))
        elegir(g, ())
        responder_todo(g)
        self.assertIn(c[0], g.state.jugadores[0].castillo)
        self.assertIn(c[1], g.state.jugadores[1].castillo)

    def test_validacion_del_formato_del_presupuesto(self):
        g = preparar(91105)
        b = ranuras_reparto()
        malas = [
            [{**b[0], "presupuesto": {"grupo": "r"}}, b[1]],
            [{**b[0], "presupuesto": {"grupo": "r", "max": 0}}, b[1]],
            [{**b[0], "minimo": 1}, b[1]],
            [{**b[0], "presupuesto": {"grupo": "r", "max": 3}}, b[1]],
        ]
        for ranuras in malas:
            with self.subTest(ranuras=ranuras), self.assertRaises(GameError):
                validar(g, talisman(g, programa_reparto(), ranuras))

    def test_repartir_exige_n_igual_al_presupuesto_y_dos_verbos(self):
        g = preparar(91106)
        verbos = programa_reparto()[0]["verbos"]
        for prog in ([{"op": "repartir", "n": 3, "verbos": verbos}],
                     [{"op": "repartir", "n": 4, "verbos": verbos[:1]}]):
            with self.subTest(prog=prog), self.assertRaises(GameError):
                validar(g, talisman(g, prog, ranuras_reparto()))

    def test_cementerios_vacios_el_talisman_se_juega_con_hasta_cero(self):
        g = preparar(91107)
        t = talisman(g, programa_reparto(), ranuras_reparto())
        g.aplicar(Action.jugar(t.uid))
        responder_todo(g)
        self.assertIs(t.zona, Zone.CEMENTERIO)


def modo(id_, programa, ranuras=None, condicion=None):
    m = {"id": id_, "objetivos_declaracion": ranuras or [], "programa": programa}
    if condicion is not None:
        m["condicion"] = condicion
    return m


def raza_cond(raza):
    return {"t": "controlas_al_menos", "de": "aliado", "n": 1, "raza": raza}


class ModosConRangoYCondicion(unittest.TestCase):
    def _talisman(self, g, modos, elige):
        t = poner(g, EXPULSAR, 0, Zone.MANO)
        g.habilidades[t.def_id] = {"resolucion_talisman": {
            "modos_declaracion": modos, "elige": elige},
            "completo": False, "completo_carta": False}
        oros(g, 0, 1)
        return t

    def _tres(self):
        return [modo("a", [robar(1)]), modo("b", [robar(2)]),
                modo("c", [robar(3)])]

    def test_rango_ofrece_todos_los_subconjuntos(self):
        g = preparar(91200)
        t = self._talisman(g, self._tres(), {"min": 1, "max": 2})
        g.aplicar(Action.jugar(t.uid))
        self.assertEqual(set(g.elecciones[0].opciones),
                         {"a", "b", "c", "a+b", "a+c", "b+c"})

    def test_rango_hasta_el_total(self):
        g = preparar(91201)
        t = self._talisman(g, self._tres(), {"min": 1, "max": 3})
        g.aplicar(Action.jugar(t.uid))
        self.assertIn("a+b+c", g.elecciones[0].opciones)

    def test_resuelve_los_modos_en_el_orden_impreso(self):
        g = preparar(91202)
        t = self._talisman(g, self._tres(), {"min": 1, "max": 2})
        base = mano(g) - 1
        g.aplicar(Action.jugar(t.uid))
        g.aplicar(Action.elegir_opcion("a+c"))
        responder_todo(g)
        self.assertEqual(mano(g) - base, 4)

    def test_elige_entero_sigue_siendo_exacto(self):
        g = preparar(91203)
        t = self._talisman(g, self._tres(), 2)
        g.aplicar(Action.jugar(t.uid))
        self.assertEqual(set(g.elecciones[0].opciones), {"a+b", "a+c", "b+c"})

    def test_condicion_incumplida_oculta_el_modo(self):
        g = preparar(91204)
        t = self._talisman(g, [modo("a", [robar(1)]),
                               modo("b", [robar(2)], condicion=raza_cond("Bestia"))],
                           {"min": 1, "max": 2})
        base = mano(g) - 1
        g.aplicar(Action.jugar(t.uid))
        responder_todo(g)
        self.assertEqual(mano(g) - base, 1)

    def test_condicion_cumplida_habilita_el_modo(self):
        g = preparar(91205)
        d = next(x for x in DB.all() if x.tipo is CardType.ALIADO and x.raza == "Bestia")
        poner(g, d, 0, Zone.LINEA_DEFENSA)
        t = self._talisman(g, [modo("a", [robar(1)]),
                               modo("b", [robar(2)], condicion=raza_cond("Bestia"))],
                           {"min": 1, "max": 2})
        g.aplicar(Action.jugar(t.uid))
        self.assertEqual(set(g.elecciones[0].opciones), {"a", "b", "a+b"})

    def test_ningun_modo_aplicable_no_se_puede_jugar(self):
        g = preparar(91206)
        t = self._talisman(g, [modo("a", [robar(1)], condicion=raza_cond("Bestia")),
                               modo("b", [robar(2)], condicion=raza_cond("Dragón"))],
                           {"min": 1, "max": 2})
        self.assertEqual(jugables(g), [])
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(t.uid))

    def test_validacion_del_rango_y_de_la_condicion(self):
        g = preparar(91207)
        for elige in ({"min": 0, "max": 2}, {"min": 2, "max": 1},
                      {"min": 1, "max": 4}, {"min": 1}, {"max": 2},
                      {"min": 1, "max": 2, "otro": 1}):
            with self.subTest(elige=elige), self.assertRaises(GameError):
                validar(g, self._talisman(g, self._tres(), elige))
        with self.assertRaises(GameError):
            validar(g, self._talisman(g, [
                modo("a", [robar(1)], condicion={"t": "no_existe"}),
                modo("b", [robar(2)])], {"min": 1, "max": 2}))

    def test_un_modo_con_constructores_y_ranura_propia(self):
        g = preparar(91208)
        x = aliado(g, 1, 1)
        t = self._talisman(g, [
            modo("a", [paso_ref("barajar", "x")], [ranura("x", filtro="aliado")]),
            modo("b", [{"op": "si", "condicion": {"t": "cartas_en_mano", "n": 99},
                        "entonces": [robar(1)], "si_no": [robar(3)]}])],
            {"min": 1, "max": 2})
        base = mano(g) - 1
        g.aplicar(Action.jugar(t.uid))
        g.aplicar(Action.elegir_opcion("a+b"))
        responder_todo(g)
        self.assertIs(x.zona, Zone.CASTILLO)
        self.assertEqual(mano(g) - base, 3)


if __name__ == "__main__":
    unittest.main()
