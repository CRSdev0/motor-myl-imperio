"""ECL-014 Q2 (usuario, 2026-10-09): momentos por defecto de las activadas.

Sin indicacion, una activada se usa en la Vigilia propia y en la Guerra de
Talismanes de cualquier turno, con prioridad (ECL-004 Q4; DAR 07:37-40).
«En tu Vigilia» (`momentos: ["vigilia_propia"]`) solo en la Vigilia propia;
«(una vez) en tu turno» (`limite: "en_tu_turno"`) en la Vigilia propia y la
Guerra del turno propio. Nunca en la Agrupacion, la Fase Final ni el Paso D
(salvo modos de respuesta). CP-055: aviso de auditoria solo en una activacion
efectiva en la Guerra con los momentos por defecto.
"""
from __future__ import annotations

import json
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (  # noqa: E402
    Action, DB, TP, Zone, colocar, partida, relleno,
)
from myl.engine.catalogo import cargar_catalogo  # noqa: E402
from myl.engine.cards import CardType  # noqa: E402

ORO = 227


def montar(seed, tp=TP.VIGILIA_LIBRE, turno_de=0):
    g = partida(seed)
    g.primer_turno = False
    st = g.state
    st.turno = 2
    st.turno_de = st.activo = turno_de
    st.inactivo = 1 - turno_de
    for j in (0, 1):
        relleno(g, j, Zone.CASTILLO, 14)
    if tp is TP.GUERRA_TALISMANES:
        st.tp = TP.INICIO_GUERRA_TALISMANES
        g._resolver_no_decision(TP.INICIO_GUERRA_TALISMANES)
    return g


def aliado_barato(g, jugador=1):
    """Objetivo legal de la 2.ª activada de Magog (ECL-019 Q1: sin Aliado de
    coste 3 o menos en juego no se ofrece)."""
    from plantilla_cartas import candidatas_fixture

    d = candidatas_fixture(CardType.ALIADO, g=g, coste=1)[0]
    return colocar(g, jugador, d.numero, Zone.LINEA_DEFENSA)


def cp055(g):
    return [e for e in g.state.log.events
            if e.tipo == "criterio_provisional_aplicado"
            and e.datos.get("criterio") == "CP-055"]


def ofrecidas(g, jugador, fuente):
    return sorted(a.objetivo for a in g.acciones_legales(jugador)
                  if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid)


class MomentosPorDefecto(unittest.TestCase):
    def test_sin_clave_momentos_vale_vigilia_propia_y_guerra(self):
        g = montar(1)
        self.assertEqual(g._momentos_de(None),
                         frozenset({"vigilia_propia", "guerra"}))
        self.assertEqual(g._momentos_de({}),
                         frozenset({"vigilia_propia", "guerra"}))
        self.assertEqual(g._momentos_de({"momentos": ["vigilia_propia"]}),
                         frozenset({"vigilia_propia"}))

    def test_fixture_sin_momentos_se_ofrece_al_defensor_en_la_guerra_ajena(self):
        g = montar(2, TP.GUERRA_TALISMANES)
        self.assertEqual(g.state.quien_tiene_prioridad(), 1)
        f = colocar(g, 1, 144, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(f)
        colocar(g, 0, ORO, Zone.RESERVA_ORO)
        aliado_barato(g)
        # segunda activada de Magog (sin «En tu Vigilia»): si; la primera, no
        self.assertEqual(ofrecidas(g, 1, f), [1])

    def test_no_se_ofrece_sin_la_prioridad(self):
        g = montar(3, TP.GUERRA_TALISMANES)
        f = colocar(g, 0, 144, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(f)
        self.assertEqual(g.state.quien_tiene_prioridad(), 1)
        self.assertEqual(ofrecidas(g, 0, f), [])

    def test_no_se_ofrece_en_la_vigilia_rival(self):
        g = montar(4, turno_de=0)
        f = colocar(g, 1, 144, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(f)
        self.assertEqual(ofrecidas(g, 1, f), [])

    def test_en_tu_vigilia_no_se_ofrece_en_ninguna_guerra(self):
        for turno_de in (0, 1):
            g = montar(5 + turno_de, TP.GUERRA_TALISMANES, turno_de=turno_de)
            j = g.state.quien_tiene_prioridad()
            f = colocar(g, j, 144, Zone.LINEA_APOYO)
            g.registrar_habilidades_de(f)
            colocar(g, j, ORO, Zone.RESERVA_ORO)
            self.assertNotIn(0, ofrecidas(g, j, f))

    def test_c190_segunda_activada_en_la_guerra_propia(self):
        g = montar(7, TP.GUERRA_TALISMANES, turno_de=1)
        # el defensor (P0) tiene la prioridad en la Guerra del turno de P1
        # (turno ajeno): la segunda de #190 si, la primera no
        lab = colocar(g, 0, 190, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(lab)
        rel = relleno(g, 0, Zone.CEMENTERIO, 1)
        self.assertEqual(g.state.quien_tiene_prioridad(), 0)
        self.assertEqual(ofrecidas(g, 0, lab), [1])
        self.assertTrue(rel)

    def test_una_vez_en_tu_turno_solo_vigilia_y_guerra_propias_c064(self):
        # #064 El Abismo
        propio = montar(8, TP.GUERRA_TALISMANES, turno_de=1)
        f = colocar(propio, 1, 64, Zone.LINEA_APOYO)
        propio.registrar_habilidades_de(f)
        # Guerra del turno de P1: el defensor es P0; tras pasar, P1 tiene prioridad
        propio.aplicar(Action.pasar())
        self.assertEqual(propio.state.quien_tiene_prioridad(), 1)
        # #064 tiene DOS activadas: la de "en tu turno" (mirar y barajar) y la
        # de "una vez por turno" (desterrar por cada Totem), que no restringe
        # fase y por tanto tambien vale en la Guerra.
        self.assertEqual(len(ofrecidas(propio, 1, f)), 2)
        ajeno = montar(9, TP.GUERRA_TALISMANES, turno_de=0)
        f2 = colocar(ajeno, 1, 64, Zone.LINEA_APOYO)
        ajeno.registrar_habilidades_de(f2)
        self.assertEqual(ajeno.state.quien_tiene_prioridad(), 1)
        # Fuera de su turno solo se ofrece la que no restringe fase.
        self.assertEqual(len(ofrecidas(ajeno, 1, f2)), 1)

    def test_nunca_en_agrupacion_ni_fase_final(self):
        g = montar(10)
        f = colocar(g, 0, 144, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(f)
        for tp in (TP.INICIO_FASE_FINAL, TP.AGRUPACION):
            g.state.tp = tp
            ok, _ = g._ventana_activacion(0, {"clave": "x"})
            self.assertFalse(ok)


class Cp055(unittest.TestCase):
    def test_se_emite_al_activar_en_la_guerra_con_los_momentos_por_defecto(self):
        g = montar(11, TP.GUERRA_TALISMANES)
        f = colocar(g, 1, 144, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(f)
        aliado_barato(g)
        self.assertEqual(cp055(g), [])           # las consultas no emiten
        g.aplicar([a for a in g.acciones_legales(1)
                   if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == f.uid][0])
        avisos = cp055(g)
        self.assertEqual(len(avisos), 1)
        self.assertIs(avisos[0].datos.get("solo_auditoria"), True)
        self.assertEqual(avisos[0].datos["escenario"],
                         "ACTIVADA-SIN-INDICACION-VIGILIA-PROPIA-Y-GUERRA")

    def test_no_se_emite_en_la_vigilia_propia(self):
        g = montar(12)
        f = colocar(g, 0, 144, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(f)
        aliado_barato(g)
        g.aplicar([a for a in g.acciones_legales(0)
                   if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == f.uid][0])
        self.assertEqual(cp055(g), [])


class CatalogoCoherente(unittest.TestCase):
    """Guardian: el texto manda sobre los momentos por defecto."""

    def test_en_tu_vigilia_declara_vigilia_propia_y_en_tu_turno_su_limite(self):
        cat = cargar_catalogo()
        cartas = cat["cartas"]
        vistas = 0
        for num, c in cartas.items():
            for a in c.get("activadas", []) or []:
                t = a.get("texto", "")
                if re.search(r"En tu Vigilia", t, re.I):
                    vistas += 1
                    esperado = (["vigilia_propia", "fase_final_propia"]
                                if re.search(r"Fase Final", t, re.I)
                                else ["vigilia_propia"])
                    self.assertEqual(a.get("momentos"), esperado,
                                     f"{num} {a.get('clave')}")
                if re.search(r"en tu turno(?! anterior)", t, re.I):
                    self.assertEqual(a.get("limite"), "en_tu_turno",
                                     f"{num} {a.get('clave')}")
        self.assertGreaterEqual(vistas, 9)


if __name__ == "__main__":
    unittest.main()
