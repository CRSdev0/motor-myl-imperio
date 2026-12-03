"""ECL-012 (adopciones de la oleada 1): pruebas de motor.

Q3  arquetipo «Angel» por nombre (Aliados cuyo nombre contiene «Angel»).
Q5  «Al comienzo del turno» no se dispara en el turno 1.
Q7  costes ligados a una opcion de `elegir_entre` en activadas.
Q8  CP-044 (E.COSTE0) se emite solo en resolucion efectiva que cambia el resultado.

Las pruebas por carta (#051, #072, #171...) estan en los ``test_cartas_*``.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, PlantillaCartas, Zone, colocar, def_de, elegir_fixture, eventos, partida,
    relleno,
)
from myl.engine.efectos import EFECTOS  # noqa: E402
from myl.engine.game import GameError  # noqa: E402
from myl.engine import arquetipos as AQ  # noqa: E402
from myl.engine import filtros as F  # noqa: E402
from myl.engine.cards import CardType  # noqa: E402

ANGELES = {2, 6, 30, 50, 123, 249, 299}


class ArquetipoAngel(unittest.TestCase):
    def test_miembros_son_los_aliados_con_angel_en_el_nombre(self):
        self.assertEqual(set(AQ.miembros("angel")), ANGELES)
        self.assertEqual(set(AQ.miembros("Ángel")), ANGELES)

    def test_solo_aliados_cuyo_nombre_contiene_angel(self):
        import re
        import unicodedata

        def palabras(nombre):
            plano = "".join(c for c in unicodedata.normalize("NFD", nombre)
                            if unicodedata.category(c) != "Mn")
            return re.findall(r"[a-z]+", plano.lower())

        por_nombre = {
            int(d.numero) for d in DB.all()
            if d.tipo is CardType.ALIADO and "angel" in palabras(d.nombre)
        }
        self.assertEqual(por_nombre, ANGELES)

    def test_exclusiones_documentadas(self):
        for n in (171, 112, 286):   # Arma y dos Oros
            self.assertFalse(AQ.es_arquetipo(n, "angel"), n)
        self.assertIn(171, AQ.EXCLUIDAS["angel"])

    def test_no_es_una_raza_ni_cambia_azi(self):
        self.assertTrue(AQ.es_arquetipo(123, "angel"))
        self.assertFalse(AQ.es_arquetipo(123, "azi"))     # Raziel sigue sin ser Azi
        self.assertEqual(AQ.arquetipos_de(123), ["angel"])

    def test_filtro_de_nombre_y_filtro_registrado(self):
        f = F.filtro_por_nombre("nombre_angel")
        ctx = F.Contexto(nombre_referencia="")
        miembros = {int(d.numero) for d in DB.all() if f(d, ctx)}
        self.assertEqual(miembros, ANGELES)
        self.assertEqual(
            {int(d.numero) for d in DB.all() if F.de_nombre("angel")(d, ctx)},
            ANGELES)

    def test_cumple_filtro_declarativo(self):
        from myl.engine import continuas as C
        g = partida(61)
        raziel = colocar(g, 0, 123, Zone.LINEA_DEFENSA)
        remiel = colocar(g, 0, 72, Zone.LINEA_DEFENSA)
        self.assertTrue(C.cumple_filtro(g, raziel, {"nombre": "angel"}))
        self.assertFalse(C.cumple_filtro(g, remiel, {"nombre": "angel"}))


# ---------------------------------------------------------------------------
# Q7: costes ligados a una opcion de `elegir_entre` en activadas
# ---------------------------------------------------------------------------
CLAVE_Q7 = "fixture:q7"
USOS_Q7: list = []


def _verbo_a(game, jugador, **params):
    USOS_Q7.append("a")
    return {"hecho": True}


def _verbo_b(game, jugador, **params):
    USOS_Q7.append("b")
    return {"hecho": True}


def foto(g):
    st = g.state
    zonas = tuple((j.indice, z, tuple(c.uid for c in j.zona(z)))
                  for j in st.jugadores for z in Zone)
    oro = tuple((j.indice, j.oro_virtual) for j in st.jugadores)
    log = tuple((e.tipo, e.jugador, dict(e.datos)) for e in st.log.events)
    return zonas, oro, log, tuple(g.elecciones), g.rng.getstate()


class OpcionesConCoste(unittest.TestCase):
    """«Descartar una carta para A, o pagar un Oro para B» (ECL-012 Q7).

    La opcion se elige en el Paso A (es una accion distinta de
    `acciones_legales`), su coste se paga en el Paso B y el limite por turno es
    compartido por todas las opciones.
    """

    def setUp(self):
        USOS_Q7.clear()
        EFECTOS["_test_q7_a"] = _verbo_a
        EFECTOS["_test_q7_b"] = _verbo_b
        self.addCleanup(EFECTOS.pop, "_test_q7_a", None)
        self.addCleanup(EFECTOS.pop, "_test_q7_b", None)

    def montar(self, seed=7, *, oro=1, mano=1, opciones=None, **extra):
        g = partida(seed)
        g.primer_turno = False
        f = relleno(g, 0, Zone.LINEA_DEFENSA, 1)[0]
        g.habilidades[f.def_id] = {"activadas": [{
            "clave": CLAVE_Q7, "una_vez_por_turno": True, **extra,
            "opciones": opciones or [
                {"id": "descartar", "coste": {
                    "tipo": "accion", "accion": "descartar", "n": 1},
                 "programa": [{"v": "_test_q7_a"}]},
                {"id": "oro", "coste": {"tipo": "oro", "n": 1},
                 "programa": [{"v": "_test_q7_b"}]},
            ],
        }]}
        for _ in range(oro):
            g.state.oro_de_prueba(0)
        mano_cartas = relleno(g, 0, Zone.MANO, mano) if mano else []
        return g, f, mano_cartas

    def acciones(self, g, f):
        return [a for a in g.acciones_legales(0)
                if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == f.uid]

    def test_cada_opcion_pagable_es_una_accion_distinta(self):
        g, f, _ = self.montar()
        objetivos = sorted(a.objetivo for a in self.acciones(g, f))
        self.assertEqual(objetivos, [0, 1])

    def test_una_opcion_impagable_no_se_ofrece(self):
        g, f, _ = self.montar(oro=0)               # sin Oro: solo descartar
        self.assertEqual([a.objetivo for a in self.acciones(g, f)], [0])
        g, f, _ = self.montar(mano=0)              # sin mano: solo Oro
        self.assertEqual([a.objetivo for a in self.acciones(g, f)], [1])
        g, f, _ = self.montar(oro=0, mano=0)       # ninguna
        self.assertEqual(self.acciones(g, f), [])

    def test_la_consulta_es_pura(self):
        g, f, _ = self.montar()
        antes = foto(g)
        g.acciones_legales(0)
        g.acciones_legales(0)
        self.assertEqual(foto(g), antes)

    def test_solo_se_paga_el_coste_de_la_opcion_elegida_en_el_paso_b(self):
        g, f, (m,) = self.montar()
        elegida = next(a for a in self.acciones(g, f) if a.objetivo == 1)
        g.aplicar(elegida)                          # opcion «pagar un Oro»
        self.assertEqual(USOS_Q7, ["b"])
        self.assertIs(m.zona, Zone.MANO)            # no se descarto nada
        self.assertEqual(len(g.state.jugadores[0].reserva_oro), 0)   # Oro pagado

        USOS_Q7.clear()
        g, f, (m,) = self.montar(8)
        elegida = next(a for a in self.acciones(g, f) if a.objetivo == 0)
        g.aplicar(elegida)                          # opcion «descartar»
        self.assertEqual(USOS_Q7, ["a"])
        self.assertIs(m.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[0].reserva_oro), 1)   # Oro intacto

    def test_el_limite_por_turno_es_compartido_por_las_opciones(self):
        g, f, _ = self.montar(oro=2, mano=2)
        g.aplicar(next(a for a in self.acciones(g, f) if a.objetivo == 0))
        self.assertEqual(self.acciones(g, f), [])
        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(f.uid, objetivo=1))
        self.assertEqual(USOS_Q7, ["a"])
        g.state.turno += 2                          # turno siguiente propio
        self.assertEqual(sorted(a.objetivo for a in self.acciones(g, f)), [0, 1])

    def test_opcion_impagable_forzada_se_rechaza_sin_mutar(self):
        g, f, _ = self.montar(oro=0)
        antes = foto(g)
        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(f.uid, objetivo=1))
        self.assertEqual(foto(g), antes)
        self.assertEqual(USOS_Q7, [])

    def test_opcion_sin_efecto_no_se_ofrece(self):
        g, f, _ = self.montar(opciones=[
            {"id": "nula", "programa": [{"v": "robar", "params": {"n": 0}}]},
            {"id": "real", "programa": [{"v": "_test_q7_b"}]},
        ])
        self.assertEqual([a.objetivo for a in self.acciones(g, f)], [1])

    def test_opcion_de_respuesta_no_se_ofrece_en_vigilia_libre(self):
        g, f, _ = self.montar(opciones=[
            {"id": "libre", "programa": [{"v": "_test_q7_a"}]},
            {"id": "resp", "respuesta": {"categoria": "anular"},
             "programa": [{"v": "_test_q7_b"}]},
        ])
        self.assertEqual([a.objetivo for a in self.acciones(g, f)], [0])

    def test_cp046_una_vez_por_activacion_efectiva_y_solo_auditoria(self):
        g, f, _ = self.montar()
        antes = g.acciones_legales(0)
        self.assertEqual(cp(g, "CP-046"), [])          # las consultas no emiten
        g.aplicar(next(a for a in antes if a.objetivo == 1))
        avisos = cp(g, "CP-046")
        self.assertEqual(len(avisos), 1)
        self.assertIs(avisos[0].datos.get("solo_auditoria"), True)
        # Una opcion rechazada no emite.
        g2, f2, _ = self.montar(9, oro=0)
        with self.assertRaises(GameError):
            g2.aplicar(Action.habilidad(f2.uid, objetivo=1))
        self.assertEqual(cp(g2, "CP-046"), [])

    def test_coste_en_la_declaracion_y_en_la_opcion_es_invalido(self):
        g, f, _ = self.montar(coste={"tipo": "oro", "n": 1})
        self.assertEqual(self.acciones(g, f), [])


# ---------------------------------------------------------------------------
# Q6: CP-045 (una busqueda de varias cartas usa UN solo origen elegido)
# ---------------------------------------------------------------------------
class BusquedaUnOrigen(unittest.TestCase):
    def _g(self, seed):
        g = partida(seed)
        relleno(g, 0, Zone.CASTILLO, 4)
        relleno(g, 0, Zone.CEMENTERIO, 2)
        return g

    def test_cp045_se_emite_una_vez_al_elegir_origen_con_varias_cartas(self):
        from myl.engine.efectos import aplicar
        g = self._g(91)
        aplicar(g, ["buscar"], 0, n=2, destino="mano",
                origenes=["castillo_propio", "cementerio_propio"])
        self.assertEqual(g.elecciones[0].tipo.value, "opcion")
        avisos = cp(g, "CP-045")
        self.assertEqual(len(avisos), 1)
        self.assertIs(avisos[0].datos.get("solo_auditoria"), True)

    def test_cp045_no_se_emite_con_una_sola_carta(self):
        from myl.engine.efectos import aplicar
        g = self._g(92)
        aplicar(g, ["buscar"], 0, n=1, destino="mano",
                origenes=["castillo_propio", "cementerio_propio"])
        self.assertEqual(cp(g, "CP-045"), [])

    def test_cp045_no_se_emite_con_un_solo_origen(self):
        from myl.engine.efectos import aplicar
        g = self._g(93)
        aplicar(g, ["buscar"], 0, n=2, destino="mano", origen="castillo_propio")
        self.assertEqual(cp(g, "CP-045"), [])


# ---------------------------------------------------------------------------
# Q8: CP-044 (E.COSTE0)
# ---------------------------------------------------------------------------
def cp(g, criterio):
    return [e for e in eventos(g, "criterio_provisional_aplicado")
            if e.datos.get("criterio") == criterio]


def cp044(g):
    return [e for e in eventos(g, "criterio_provisional_aplicado")
            if e.datos.get("criterio") == "CP-044"]


class Coste0Cp044(unittest.TestCase):
    """E.COSTE0: un Oro no tiene coste; en juego, impreso + modificadores.

    CP-044 se emite solo al RESOLVER un verbo cuyo filtro de coste dio un
    resultado distinto del que daria el coste impreso de la base; nunca desde
    consultas.
    """

    def _barajar_en_juego(self, g, jugador=0):
        from myl.engine.efectos import aplicar
        return aplicar(g, ["barajar"], jugador, objetivo="en_juego", n=1,
                       filtro="coste_2_o_menos", al_azar=True)

    def _oro_sin_coste(self):
        # Oro con coste '0' en la base (no None): E.COSTE0 lo deja sin coste.
        d = next(d for d in DB.all() if d.tipo is CardType.ORO
                 and d.coste_oro == 0)
        return d.numero

    def test_un_oro_nunca_es_de_coste_2_o_menos_y_se_emite_cp044(self):
        g = partida(81)
        oro = colocar(g, 1, self._oro_sin_coste(), Zone.RESERVA_ORO)
        aliado = relleno(g, 1, Zone.LINEA_DEFENSA, 1)[0]
        self._barajar_en_juego(g)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)          # el Oro no entra
        self.assertEqual(len(cp044(g)), 1)
        self.assertIs(cp044(g)[0].datos.get("solo_auditoria"), True)

    def test_coste_en_juego_con_modificador_cambia_el_resultado(self):
        g = partida(82)
        colocar(g, 0, 13, Zone.LINEA_DEFENSA)   # Asmodeus: tus cartas +1 coste
        candidato = elegir_fixture(
            g, [d for d in DB.by_type(CardType.ALIADO) if d.coste_oro == 2],
            motivo='Aliado de coste 2')
        a = colocar(g, 0, candidato.numero, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_en_juego(a), 3)
        self._barajar_en_juego(g)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)           # coste 3 > 2
        self.assertEqual(len(cp044(g)), 1)

    def test_sin_divergencia_no_se_emite(self):
        g = partida(83)
        a = elegir_fixture(
            g, [d for d in DB.by_type(CardType.ALIADO) if d.coste_oro == 1],
            motivo='Aliado de coste 1')
        colocar(g, 0, a.numero, Zone.LINEA_DEFENSA)
        self._barajar_en_juego(g)
        self.assertEqual(cp044(g), [])

    def test_las_consultas_no_emiten_ni_dejan_rastro(self):
        g = partida(84)
        colocar(g, 1, self._oro_sin_coste(), Zone.RESERVA_ORO)
        colocar(g, 0, 13, Zone.LINEA_DEFENSA)
        a = elegir_fixture(
            g, [d for d in DB.by_type(CardType.ALIADO) if d.coste_oro == 2],
            motivo='Aliado de coste 2')
        colocar(g, 0, a.numero, Zone.LINEA_DEFENSA)
        antes = foto(g)
        for _ in range(2):
            g.acciones_legales(0)
            g.acciones_legales(1)
        from myl.engine.costes import Coste, puede_pagar_accion
        puede_pagar_accion(g, 0, Coste(accion="barajar", n=1, zona="mano",
                                       filtro="coste_2_o_menos"))
        self.assertEqual(foto(g), antes)
        self.assertEqual(cp044(g), [])
        self.assertIsNone(getattr(g, "_coste0_registro", None))

    def test_un_oro_en_juego_no_tiene_coste_para_los_filtros(self):
        g = partida(85)
        oro = colocar(g, 0, self._oro_sin_coste(), Zone.RESERVA_ORO)
        self.assertIsNone(g.def_filtrable(oro).coste_oro)
        self.assertIsNone(g.coste_en_juego(oro))


if __name__ == "__main__":
    unittest.main(verbosity=1)

