"""#024 / #060 Estirpe Maldita: una prueba por clausula.

Clausulas conectadas (F4 A10 + D.KWTEMP + D.CTORTAL, AMB-196):

* «Por cada Aliado de distinto coste que controles, pon una carta del tope de
  un Castillo en juego como un Aliado de Fuerza 2 sin habilidad»: el Castillo
  se elige en el Paso A (propio/rival); el tope es determinista; la carta
  conserva su coste impreso y cuenta como entrada de Aliado (aunque este
  impresa como Oro o Talisman), sin consumir el cupo de Oro de Raguel.
* «Roba dos cartas».
* «Tus Aliados ganan 1 de Fuerza permanentemente».
* «Puedes Desterrarlo de tu Cementerio para que un Aliado de coste 2 o menos
  gane Furia» (indefinida, DAR 7.5).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardType, PlantillaCartas, Zone, colocar, def_de, entrada_de,
    eventos, jugar_desde_mano, partida, relleno,
)
from myl.engine.cards import keywords_efectivas  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402


P0, P1 = 0, 1


def responder(g, limite=20):
    """Responde la cola de elecciones aceptando la primera opcion/disparador."""
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
        elif e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        elif e.parametro == "declaracion_disparadores":
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
        else:
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.maximo])))
    raise AssertionError("eleccion sin terminar")


def resolver_talisman(g, modo):
    """Juega el modo elegido en el Paso A y termina de resolver."""
    assert g.elecciones and g.elecciones[0].tipo.value == "opcion", g.elecciones
    g.aplicar(Action.elegir_opcion(modo))
    responder(g)


def aliado(g, jugador, coste):
    """Aliado inerte del coste indicado (centinela -N del fixture)."""
    return colocar(g, jugador, -coste, Zone.LINEA_DEFENSA)


def castillo(g, jugador, n=7):
    return relleno(g, jugador, Zone.CASTILLO, n)


def convertidas(g):
    """Cartas que el efecto convirtio en Aliado (evento del log)."""
    return eventos(g, "convertir")


def talisman_de_coste(coste, excluir=24):
    excluido = def_de(excluir).id
    return next(d for d in DB.all()
                if d.tipo is CardType.TALISMAN and d.coste_oro == coste
                and d.id != excluido)


def oro_impreso():
    return next(d for d in DB.all() if d.tipo is CardType.ORO)


def activaciones(g, fuente, jugador=P0):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid]


def activar(g, fuente, indice=0, *objetivos):
    acc = [a for a in activaciones(g, fuente)
           if a.objetivo == indice or a.objetivo is None]
    assert acc, (indice, activaciones(g, fuente))
    g.aplicar(acc[0])
    responder(g)


class EstirpeMaldita(PlantillaCartas):
    # ------------------------------------------------------------------
    # Entrada de catalogo
    # ------------------------------------------------------------------
    def test_c024_entrada_del_catalogo(self):
        e = self.assert_entrada(24, completo_carta=True)
        r = e["resolucion_talisman"]
        self.assertEqual(r["elige"], 1)
        self.assertEqual([m["id"] for m in r["modos_declaracion"]],
                         ["castillo_propio", "castillo_rival"])
        paso = r["modos_declaracion"][0]["programa"][0]
        self.assertEqual(paso["op"], "por_cada")
        self.assertEqual(paso["de"]["cantidad"]["tipo"], "conteo_distintos")
        self.assertEqual(paso["de"]["cantidad"]["por"], "coste")
        poner = paso["entonces"][0]
        self.assertEqual(poner["v"], "poner_en_juego")
        self.assertEqual(poner["params"]["desde"], "tope_castillo")
        self.assertEqual(poner["params"]["conversion"]["a"], "aliado")
        self.assertEqual(poner["params"]["conversion"]["fuerza"], 2)
        self.assertIs(poner["params"]["conversion"]["sin_habilidad"], True)

    # ------------------------------------------------------------------
    # Clausula 1: por cada Aliado de distinto coste
    # ------------------------------------------------------------------
    def test_c024_por_cada_coste_distinto_pone_una_por_coste(self):
        g = partida(31)
        aliado(g, P0, 1)
        aliado(g, P0, 1)
        aliado(g, P0, 2)
        cartas = castillo(g, P0)
        t = colocar(g, P0, 24, Zone.MANO)
        jugar_desde_mano(g, t)
        resolver_talisman(g, "castillo_propio")
        self.assertEqual(len(convertidas(g)), 2)
        self.assertIs(cartas[0].zona, Zone.LINEA_DEFENSA)
        self.assertIs(cartas[1].zona, Zone.LINEA_DEFENSA)

    def test_c024_costes_repetidos_cuentan_una_sola_vez(self):
        g = partida(32)
        aliado(g, P0, 1)
        aliado(g, P0, 1)
        cartas = castillo(g, P0)
        t = colocar(g, P0, 24, Zone.MANO)
        jugar_desde_mano(g, t)
        resolver_talisman(g, "castillo_propio")
        self.assertEqual(len(convertidas(g)), 1)
        self.assertIs(cartas[0].zona, Zone.LINEA_DEFENSA)

    def test_c024_sin_aliados_no_pone_ninguna_carta(self):
        g = partida(33)
        cartas = castillo(g, P0)
        t = colocar(g, P0, 24, Zone.MANO)
        jugar_desde_mano(g, t)
        resolver_talisman(g, "castillo_propio")
        self.assertEqual(convertidas(g), [])
        self.assertEqual(
            [c for c in g.state.jugadores[P0].linea_defensa], [])

    def test_c024_el_castillo_se_elige_entre_propio_y_rival(self):
        g = partida(34)
        aliado(g, P0, 1)
        castillo(g, P0)
        rivales = castillo(g, P1)
        t = colocar(g, P0, 24, Zone.MANO)
        jugar_desde_mano(g, t)
        resolver_talisman(g, "castillo_rival")
        self.assertIs(rivales[0].zona, Zone.LINEA_DEFENSA)
        self.assertEqual(rivales[0].controller, P0)
        self.assertEqual([e.datos["carta"] for e in convertidas(g)],
                         [rivales[0].uid])

    def test_c024_el_tope_protegido_se_omite_y_entra_la_siguiente(self):
        g = partida(35)
        aliado(g, P0, 1)
        cartas = castillo(g, P0)
        cartas[0].jugandose = True
        t = colocar(g, P0, 24, Zone.MANO)
        jugar_desde_mano(g, t)
        resolver_talisman(g, "castillo_propio")
        self.assertIs(cartas[0].zona, Zone.CASTILLO)
        self.assertIs(cartas[1].zona, Zone.LINEA_DEFENSA)

    def test_c024_el_tope_no_admite_filtro_ni_seleccion(self):
        from myl.engine.efectos import ErrorDeEfecto, poner_en_juego

        g = partida(36)
        for params in (
            {"n": 1, "desde": "tope_castillo",
             "filtro": "aliado"},
            {"n": 1, "desde": "tope_castillo",
             "seleccion": [1]},
            {"n": 1, "desde": "tope_castillo", "alcance": "ambos"},
        ):
            with self.subTest(params=params), self.assertRaises(ErrorDeEfecto):
                poner_en_juego(g, P0, **params)

    # ------------------------------------------------------------------
    # Clausula 2: la carta entra como Aliado Fuerza 2 sin habilidad
    # ------------------------------------------------------------------
    def test_c024_entra_como_aliado_fuerza_2_sin_habilidad_conserva_coste(self):
        g = partida(37)
        aliado(g, P0, 1)
        impresa = talisman_de_coste(2)
        tope = colocar(g, P0, impresa.numero, Zone.CASTILLO)
        castillo(g, P0)
        t = colocar(g, P0, 24, Zone.MANO)
        jugar_desde_mano(g, t)
        resolver_talisman(g, "castillo_propio")
        self.assertIs(tope.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.state.tipo_efectivo(tope), CardType.ALIADO)
        efectiva = g.state.definicion_efectiva(tope)
        self.assertEqual(efectiva.fuerza, 2)
        self.assertEqual(efectiva.habilidad, "")
        self.assertEqual(efectiva.coste_oro, 2)
        self.assertEqual(tope.controller, P0)

    def test_c024_un_oro_impreso_cuenta_como_entrada_de_aliado(self):
        g = partida(38)
        aliado(g, P0, 1)
        tope = colocar(g, P0, oro_impreso().numero, Zone.CASTILLO)
        castillo(g, P0)
        cush = colocar(g, P1, 158, Zone.CEMENTERIO)
        t = colocar(g, P0, 24, Zone.MANO)
        jugar_desde_mano(g, t)
        g.aplicar(Action.elegir_opcion("castillo_propio"))
        # Cush (#158) observa entradas de Aliado: su disparada opcional debe
        # ofrecerse por la carta impresa como Oro.
        assert g.elecciones, "no se disparo el observador de entrada de Aliado"
        e = g.elecciones[0]
        self.assertEqual(e.parametro, "declaracion_disparadores")
        self.assertTrue(any(str(cush.uid) in etiqueta
                            for etiqueta in e.candidatos_etiquetas.values()))
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
        responder(g)
        self.assertIs(cush.zona, Zone.MANO)
        self.assertEqual(g.state.tipo_efectivo(tope), CardType.ALIADO)
        entradas = [h for h in g.state.jugadores[P0].historial
                    if h.evento == "entrada" and h.uid == tope.uid]
        self.assertEqual([h.tipo_carta for h in entradas], ["aliado"])

    def test_c024_un_oro_impreso_no_consume_el_cupo_de_raguel(self):
        g = partida(39)
        aliado(g, P0, 1)
        colocar(g, P1, 120, Zone.LINEA_DEFENSA)   # Raguel
        # El cupo de un Oro por turno ya esta consumido.
        g.state.registrar_historial(P0, "entrada", tipo_carta="oro")
        self.assertIsNotNone(g.veto_entrada_oro(P0))
        tope = colocar(g, P0, oro_impreso().numero, Zone.CASTILLO)
        castillo(g, P0)
        t = colocar(g, P0, 24, Zone.MANO)
        jugar_desde_mano(g, t)
        resolver_talisman(g, "castillo_propio")
        self.assertIs(tope.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.state.tipo_efectivo(tope), CardType.ALIADO)
        self.assertFalse(eventos(g, "entrada_oro_vetada"))

    # ------------------------------------------------------------------
    # Clausula 3: Roba dos cartas
    # ------------------------------------------------------------------
    def test_c024_roba_dos_cartas(self):
        g = partida(40)
        castillo(g, P0)
        t = colocar(g, P0, 24, Zone.MANO)
        base = len(g.state.jugadores[P0].mano) - 1
        jugar_desde_mano(g, t)
        resolver_talisman(g, "castillo_propio")
        self.assertEqual(len(g.state.jugadores[P0].mano), base + 2)
        self.assertIs(t.zona, Zone.CEMENTERIO)

    # ------------------------------------------------------------------
    # Clausula 4: tus Aliados ganan 1 de Fuerza permanentemente
    # ------------------------------------------------------------------
    def test_c024_tus_aliados_ganan_1_de_fuerza_permanentemente(self):
        g = partida(41)
        a1 = aliado(g, P0, 1)
        a2 = aliado(g, P0, 2)
        castillo(g, P0)
        antes = {a1.uid: g.fuerza_efectiva(a1),
                 a2.uid: g.fuerza_efectiva(a2)}
        t = colocar(g, P0, 24, Zone.MANO)
        jugar_desde_mano(g, t)
        resolver_talisman(g, "castillo_propio")
        for a in (a1, a2):
            self.assertEqual(g.fuerza_efectiva(a), antes[a.uid] + 1)
        g.state.expirar_efectos_fin_turno()
        g.state.expirar_efectos_comienzo_turno(P0)
        for a in (a1, a2):
            self.assertEqual(g.fuerza_efectiva(a), antes[a.uid] + 1)

    def test_c024_el_aliado_convertido_tambien_recibe_el_mas_1(self):
        g = partida(42)
        aliado(g, P0, 1)
        cartas = castillo(g, P0)
        t = colocar(g, P0, 24, Zone.MANO)
        jugar_desde_mano(g, t)
        resolver_talisman(g, "castillo_propio")
        self.assertIs(cartas[0].zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(cartas[0]), 3)

    # ------------------------------------------------------------------
    # Clausula 5: activada desde el Cementerio (Furia)
    # ------------------------------------------------------------------
    def test_c024_desterrarlo_del_cementerio_da_furia_a_un_aliado_de_coste_2(self):
        g = partida(43)
        estirpe = colocar(g, P0, 24, Zone.CEMENTERIO)
        objetivo = aliado(g, P0, 2)
        self.assertTrue(activaciones(g, estirpe))
        activar(g, estirpe, 0, objetivo.uid)
        self.assertIs(estirpe.zona, Zone.DESTIERRO)
        self.assertTrue(keywords_efectivas(objetivo) & KW_FURIA)

    def test_c024_la_furia_no_se_ofrece_a_un_aliado_de_coste_3(self):
        g = partida(44)
        estirpe = colocar(g, P0, 24, Zone.CEMENTERIO)
        aliado(g, P0, 1)
        aliado(g, P0, 2)
        caro = aliado(g, P0, 3)
        g.aplicar(activaciones(g, estirpe)[0])
        self.assertNotIn(caro.uid, g.elecciones[0].candidatos)

    # ------------------------------------------------------------------
    # Reimpresion #060
    # ------------------------------------------------------------------
    def test_c060_entrada_del_catalogo(self):
        e = self.assert_entrada(60, completo_carta=True)
        self.assertEqual(e["resolucion_talisman"],
                         entrada_de(24)["resolucion_talisman"])
        self.assertEqual(e["activadas"], entrada_de(24)["activadas"])

    def test_c060_reimpresion_por_cada_y_roba_dos(self):
        g = partida(45)
        aliado(g, P0, 1)
        cartas = castillo(g, P0)
        t = colocar(g, P0, 60, Zone.MANO)
        base = len(g.state.jugadores[P0].mano) - 1
        jugar_desde_mano(g, t)
        resolver_talisman(g, "castillo_propio")
        self.assertIs(cartas[0].zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.state.tipo_efectivo(cartas[0]), CardType.ALIADO)
        self.assertEqual(len(g.state.jugadores[P0].mano), base + 2)

    def test_c060_reimpresion_activada_del_cementerio(self):
        g = partida(46)
        estirpe = colocar(g, P0, 60, Zone.CEMENTERIO)
        objetivo = aliado(g, P0, 2)
        activar(g, estirpe, 0, objetivo.uid)
        self.assertIs(estirpe.zona, Zone.DESTIERRO)
        self.assertTrue(keywords_efectivas(objetivo) & KW_FURIA)


if __name__ == "__main__":
    unittest.main(verbosity=1)
