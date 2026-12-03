"""F4 oleada 1 (D.COND): condiciones declarativas y `barajar` con origen.

Registro comun `myl/engine/condiciones.py`, usado por continuas/restricciones,
activadas, disparadores y el constructor `si`. Fixtures sobre cartas reales.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardType, Zone, colocar, eventos, jugar_desde_mano, partida,
)
from test_continuas_ampliadas import aliado  # noqa: E402

from myl.engine import condiciones as COND  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.game import GameError, _validar_metadata_disparador  # noqa: E402


def puro(g, fn):
    n = len(g.state.log.events)
    r = fn()
    assert len(g.state.log.events) == n, "la evaluacion escribio en el log"
    return r


class Evaluadores(unittest.TestCase):
    def test_cartas_en_mano_comparadores(self):
        g = partida(71)
        for _ in range(3):
            colocar(g, 0, 187, Zone.MANO)
        ev = lambda c: puro(g, lambda: COND.evaluar(g, 0, c))  # noqa: E731
        self.assertTrue(ev({"tipo": "cartas_en_mano", "n": 3}))
        self.assertFalse(ev({"tipo": "cartas_en_mano", "n": 4}))
        self.assertTrue(ev({"tipo": "cartas_en_mano", "n": 3, "cmp": "=="}))
        self.assertTrue(ev({"tipo": "cartas_en_mano", "n": 3, "cmp": "<="}))
        self.assertFalse(ev({"tipo": "cartas_en_mano", "n": 3, "cmp": "<"}))
        self.assertTrue(ev({"tipo": "cartas_en_mano", "n": 0, "de": "oponente",
                            "cmp": "=="}))
        self.assertTrue(COND.evaluar(g, 1, {"t": "cartas_en_mano", "n": 3,
                                            "de": "oponente"}))

    def test_controlas_al_menos_por_raza(self):
        g = partida(72)
        aliado(g, 0, raza="guerrero")
        aliado(g, 0, raza="guerrero")
        aliado(g, 0, raza="sacerdote")
        aliado(g, 1, raza="guerrero")
        c = {"tipo": "controlas_al_menos", "de": "aliado", "raza": "guerrero"}
        self.assertTrue(COND.evaluar(g, 0, {**c, "n": 2}))
        self.assertFalse(COND.evaluar(g, 0, {**c, "n": 3}))
        self.assertTrue(COND.evaluar(g, 1, {**c, "n": 1}))
        self.assertTrue(COND.evaluar(g, 0, {"tipo": "controlas_exactos",
                                            "de": "aliado", "raza": "guerrero",
                                            "n": 2}))
        self.assertTrue(COND.evaluar(g, 0, {"tipo": "no_controlas",
                                            "de": "aliado", "raza": "sombra"}))
        self.assertFalse(COND.evaluar(g, 0, {"tipo": "no_controlas",
                                             "de": "aliado", "raza": "guerrero"}))

    def test_solo_controlas_aliados_conservador_con_cero(self):
        g = partida(73)
        c = {"tipo": "solo_controlas_aliados", "raza": "sombra"}
        self.assertFalse(COND.evaluar(g, 0, c), "sin Aliados no se cumple")
        aliado(g, 0, raza="sombra")
        aliado(g, 0, raza="sombra")
        self.assertTrue(COND.evaluar(g, 0, c))
        aliado(g, 0, raza="guerrero")
        self.assertFalse(COND.evaluar(g, 0, c))
        self.assertTrue(COND.evaluar(g, 0, {"tipo": "solo_controlas_aliados",
                                            "filtro": {"coste_min": 0}}))

    def test_tipo_desconocido_o_mal_formado_falla_cerrado(self):
        g = partida(74)
        for c in ({"tipo": "inventada"}, {"tipo": "cartas_en_mano"},
                  {"tipo": "cartas_en_mano", "n": True},
                  {"tipo": "cartas_en_mano", "n": 1, "cmp": "!="},
                  {"tipo": "controlas_al_menos", "de": "xx"},
                  {"tipo": "fuente_entro_desde", "zonas": ["marte"]},
                  {"tipo": "solo_controlas_aliados"}, "texto"):
            self.assertFalse(COND.es_tipo_soportado(c) and
                             COND.evaluar(g, 0, c), c)
        self.assertFalse(COND.evaluar(g, 0, {"tipo": "cartas_en_mano", "n": 0,
                                             "cmp": "!="}))

    def test_fuente_entro_desde_registra_el_origen_real(self):
        g = partida(75)
        a = aliado(g, 0, zona=Zone.MANO)
        b = aliado(g, 0, zona=Zone.CEMENTERIO)
        g.state.mover(a, Zone.LINEA_DEFENSA, razon="t")
        g.state.mover(b, Zone.LINEA_DEFENSA, razon="t")
        self.assertIs(a.origen_entrada, Zone.MANO)
        self.assertIs(b.origen_entrada, Zone.CEMENTERIO)
        desde_cem = {"tipo": "fuente_entro_desde", "zonas": ["cementerio"]}
        self.assertFalse(COND.evaluar(g, 0, desde_cem, fuente=a))
        self.assertTrue(COND.evaluar(g, 0, desde_cem, fuente=b))
        no_mano = {"tipo": "fuente_entro_desde", "zonas": ["mano"], "negar": True}
        self.assertFalse(COND.evaluar(g, 0, no_mano, fuente=a))
        self.assertTrue(COND.evaluar(g, 0, no_mano, fuente=b))
        g.state.mover(a, Zone.CEMENTERIO, razon="t")
        g.state.mover(a, Zone.LINEA_DEFENSA, razon="t")
        self.assertIs(a.origen_entrada, Zone.CEMENTERIO)


class EnActivadas(unittest.TestCase):
    def _activada(self, g, condiciones):
        fuente = aliado(g, 0, fuerza=3)
        decl = {"clave": "fix:act", "una_vez_por_turno": True,
                "condiciones": condiciones,
                "programa": [{"v": "robar", "params": {"n": 0}}]}
        g.habilidades[fuente.def_id] = {"activadas": [decl]}
        return fuente, decl

    def test_cartas_en_mano_condiciona_la_activacion(self):
        g = partida(76)
        fuente, decl = self._activada(g, [{"tipo": "cartas_en_mano", "n": 2}])
        self.assertFalse(puro(g, lambda: g.puede_activar_habilidad(
            fuente, "fix:act", decl))[0])
        colocar(g, 0, 187, Zone.MANO)
        colocar(g, 0, 188, Zone.MANO)
        self.assertTrue(g.puede_activar_habilidad(fuente, "fix:act", decl)[0])

    def test_controlas_al_menos_con_raza_en_activada(self):
        g = partida(77)
        fuente, decl = self._activada(g, [{"tipo": "controlas_al_menos",
                                           "de": "aliado", "raza": "guerrero"}])
        self.assertFalse(g.puede_activar_habilidad(fuente, "fix:act", decl)[0])
        aliado(g, 0, raza="guerrero")
        self.assertTrue(g.puede_activar_habilidad(fuente, "fix:act", decl)[0])

    def test_condicion_mal_formada_en_activada_no_se_ofrece(self):
        g = partida(78)
        fuente, decl = self._activada(g, [{"tipo": "cartas_en_mano"}])
        self.assertFalse(g.puede_activar_habilidad(fuente, "fix:act", decl)[0])


class EnDisparadores(unittest.TestCase):
    def _jugar(self, g, condiciones, numero_extra=None):
        c = aliado(g, 0, zona=Zone.MANO, coste=1)
        g.habilidades[c.def_id] = {"programa": [{
            "evento": "etb", "clave": "etb:fix", "condiciones": condiciones,
            "op": "secuencia",
            "pasos": [{"v": "generar_oro", "params": {"n": 1}}]}]}
        jugar_desde_mano(g, c)
        return c

    def test_metadata_acepta_las_condiciones_nuevas(self):
        for cond in ({"tipo": "cartas_en_mano", "n": 1},
                     {"tipo": "solo_controlas_aliados", "raza": "sombra"},
                     {"tipo": "controlas_al_menos", "de": "aliado",
                      "raza": "guerrero", "n": 2}):
            _validar_metadata_disparador({"condiciones": [cond]})
        with self.assertRaises(GameError):
            _validar_metadata_disparador({"condiciones": [
                {"tipo": "cartas_en_mano"}]})
        with self.assertRaises(GameError):
            _validar_metadata_disparador({"condiciones": [{"tipo": "zzz"}]})

    def test_etb_condicionado_por_cartas_en_mano(self):
        g = partida(79)
        self._jugar(g, [{"tipo": "cartas_en_mano", "n": 1}])
        self.assertFalse(eventos(g, "etb_efecto"))
        g = partida(79)
        colocar(g, 0, 187, Zone.MANO)
        self._jugar(g, [{"tipo": "cartas_en_mano", "n": 1}])
        self.assertTrue(eventos(g, "etb_efecto"))

    def test_etb_condicionado_por_zona_de_entrada(self):
        g = partida(80)
        self._jugar(g, [{"tipo": "fuente_entro_desde", "zonas": ["mano"],
                         "negar": True}])
        self.assertFalse(eventos(g, "etb_efecto"), "se jugo desde la mano")
        g = partida(80)
        self._jugar(g, [{"tipo": "fuente_entro_desde", "zonas": ["mano"]}])
        self.assertTrue(eventos(g, "etb_efecto"))


class EnConstructorSi(unittest.TestCase):
    def test_si_con_condiciones_nuevas(self):
        g = partida(81)
        aliado(g, 0, raza="sombra")
        paso = {"op": "si", "condicion": {"t": "solo_controlas_aliados",
                                          "raza": "sombra"},
                "entonces": [{"v": "generar_oro", "params": {"n": 2}}]}
        E.aplicar_programa(g, [paso], 0)
        self.assertEqual(g.state.jugadores[0].oro_virtual, 2)
        aliado(g, 0, raza="guerrero")
        E.aplicar_programa(g, [paso], 0)
        self.assertEqual(g.state.jugadores[0].oro_virtual, 2)

    def test_hecho_previo(self):
        g = partida(82)
        E.EFECTOS["_fix_hecho"] = lambda game, jugador, **kw: [1, 2]
        try:
            prog = [{"v": "_fix_hecho"},
                    {"op": "si", "condicion": {"t": "hecho_previo",
                                               "verbo": "_fix_hecho", "n": 2},
                     "entonces": [{"v": "generar_oro", "params": {"n": 1}}]}]
            E.aplicar_programa(g, prog, 0)
            self.assertEqual(g.state.jugadores[0].oro_virtual, 1)
            prog[1]["condicion"]["n"] = 3
            E.aplicar_programa(g, prog, 0)
            self.assertEqual(g.state.jugadores[0].oro_virtual, 1)
        finally:
            del E.EFECTOS["_fix_hecho"]


class BarajarOrigen(unittest.TestCase):
    def _cem(self, g):
        propia = aliado(g, 0, zona=Zone.CEMENTERIO)
        ajena = aliado(g, 1, zona=Zone.CEMENTERIO)
        return propia, ajena

    def test_defecto_es_el_cementerio_propio(self):
        g = partida(83)
        propia, ajena = self._cem(g)
        E.barajar(g, 0, n=1, objetivo="cementerio", al_azar=True)
        self.assertIs(propia.zona, Zone.CASTILLO)
        self.assertIs(ajena.zona, Zone.CEMENTERIO)

    def test_oponente(self):
        g = partida(84)
        propia, ajena = self._cem(g)
        E.barajar(g, 0, n=1, objetivo="cementerio", al_azar=True, de="oponente")
        self.assertIs(ajena.zona, Zone.CASTILLO)
        self.assertIn(ajena, g.state.jugadores[1].castillo)
        self.assertIs(propia.zona, Zone.CEMENTERIO)

    def test_cualquiera_mezcla_y_cada_carta_va_a_su_dueno(self):
        g = partida(85)
        propia, ajena = self._cem(g)
        E.barajar(g, 0, n=2, objetivo="cementerio", al_azar=True,
                  de="cualquiera")
        self.assertIn(propia, g.state.jugadores[0].castillo)
        self.assertIn(ajena, g.state.jugadores[1].castillo)

    def test_elegir_abre_eleccion_y_origenes_invalidos_fallan(self):
        # ECL-011 P1: «un Cementerio» abre la eleccion (ya no lanza error).
        g = partida(86)
        self._cem(g)
        E.barajar(g, 0, n=1, objetivo="cementerio", de="elegir", hasta=True)
        self.assertEqual(len(g.elecciones), 1)
        g.elecciones.clear()
        with self.assertRaises(E.ErrorDeEfecto):
            E.barajar(g, 0, objetivo="cementerio", de="marte")
        with self.assertRaises(E.ErrorDeEfecto):
            E.barajar(g, 0, objetivo="mano", de="oponente")


class ExtensionesDeCatalogo(unittest.TestCase):
    """`extensiones`: ampliar una carta de otro fragmento sin editarlo."""

    def _dir(self, base, otro):
        import json
        import shutil
        import tempfile

        from myl.engine import catalogo

        d = tempfile.mkdtemp(prefix="cat_ext_")
        self.addCleanup(shutil.rmtree, d, True)
        shutil.copy(os.path.join(catalogo.DIR_PROGRAMAS, "_comun.json"), d)
        json.dump(base, open(os.path.join(d, "base.json"), "w"))
        json.dump(otro, open(os.path.join(d, "x.json"), "w"))
        return d

    def test_la_extension_sustituye_campos_y_conserva_el_resto(self):
        from myl.engine import catalogo

        d = self._dir({"cartas": {"0001": {"nombre": "A", "programa": [1], "pendiente": "a"}}},
                      {"cartas": {}, "extensiones": {"1": {"continuas": [2], "pendiente": "b"}}})
        e = catalogo.cargar_catalogo(d)["cartas"]["0001"]
        self.assertEqual((e["programa"], e["continuas"], e["pendiente"]),
                         ([1], [2], "b"))

    def test_extender_una_carta_inexistente_o_repetida_falla(self):
        from myl.engine import catalogo

        d = self._dir({"cartas": {"0001": {"nombre": "A"}}},
                      {"cartas": {}, "extensiones": {"0002": {}}})
        with self.assertRaises(catalogo.ErrorCatalogo):
            catalogo.cargar_catalogo(d)
        d = self._dir({"cartas": {"0001": {"nombre": "A"}}},
                      {"cartas": {"0001": {"nombre": "B"}}, "extensiones": {"0001": {}}})
        with self.assertRaises(catalogo.ErrorCatalogo):
            catalogo.cargar_catalogo(d)


if __name__ == "__main__":
    unittest.main(verbosity=1)
