"""F4 lote I / D.LIMITE + D.TRIGMOV: #091 Lilith.

Un test por cláusula:

* «Exhumar» es palabra clave impresa;
* «Sólo puedes poner en juego una Lilith por turno» (`limites.jugar_por_turno`);
* «Cuando entra en juego, Roba una carta»;
* «Dos veces por turno, cuando se fuera a buscar cartas, Destierra dos cartas del
  fondo de un Castillo y hasta una carta de un Cementerio» (observador de
  `buscar`).

La interpretación de los casos ambiguos está en AMB-164.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, TP, Zone, colocar, definicion_libre,
    eventos, partida, relleno,
)
from myl.engine.efectos import aplicar  # noqa: E402

P0, P1 = 0, 1
LILITH = 91
CLAVE = "buscar:lilith_destierra_fondo_y_cementerio"


def montar(seed, castillo=8, cementerios=0):
    """Lilith en el Cementerio... no: en juego, con fondo y Cementerios."""
    g = partida(seed)
    lil = colocar(g, P0, LILITH, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(lil)
    relleno(g, P0, Zone.CASTILLO, castillo, permitir_conectadas=True)
    cem0 = relleno(g, P0, Zone.CEMENTERIO, cementerios,
                   permitir_conectadas=True)
    cem1 = relleno(g, P1, Zone.CEMENTERIO, cementerios,
                   permitir_conectadas=True)
    return g, lil, cem0, cem1


def buscar(g, n=1, filtro="aliado"):
    return aplicar(g, ["buscar"], P0, n=n, destino="mano", filtro=filtro,
                   castillo="propio")


def resolver(g, *, cementerio_uid=None, buscar_uid=None, limite=40):
    """Contesta la ventana/elecciones de una búsqueda observada por Lilith."""
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        elif e.tipo.value == "orden":
            # La elección de orden se contesta de UNA en UNA (uid a uid).
            g.aplicar(Action.elegir_orden(
                next(u for u in e.candidatos if u not in e.eleccion_uids)))
        elif e.clave.startswith("buscar:"):
            elegir = ((buscar_uid,) if buscar_uid in e.candidatos
                      else tuple(e.candidatos[:e.minimo]))
            g.aplicar(Action.elegir_cartas(tuple(elegir)))
        elif e.destino == "destierro":
            uids = ((cementerio_uid,) if cementerio_uid in e.candidatos
                    else ())
            g.aplicar(Action.elegir_cartas(uids))
        else:
            elegir = ((buscar_uid,) if buscar_uid in e.candidatos
                      else tuple(e.candidatos[:e.minimo]))
            g.aplicar(Action.elegir_cartas(tuple(elegir)))
    raise AssertionError("eleccion sin terminar")


def disparos(g):
    return [e for e in eventos(g, "buscar_efecto") if e.datos.get("clave")
            == CLAVE]


class Lilith091(PlantillaCartas):
    def test_c091_entrada_del_catalogo(self):
        e = self.assert_entrada(LILITH, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "buscar"])
        self.assertEqual(e["programa"][1]["veces_por_turno"], 2)
        self.assertEqual(e["limites"],
                         [{"tipo": "poner_en_juego_por_turno", "n": 1}])

    def test_c091_exhumar_impresa(self):
        g = partida(1)
        lil = colocar(g, P0, LILITH, Zone.MANO)
        self.assertTrue(g._tiene_exhumar(lil))

    def test_c091_solo_una_lilith_por_turno(self):
        g = partida(2)
        relleno(g, P0, Zone.CASTILLO, 25, permitir_conectadas=True)
        l1 = colocar(g, P0, LILITH, Zone.MANO)
        l2 = colocar(g, P0, LILITH, Zone.MANO)
        otro = colocar(g, P0, definicion_libre(g, CardType.ALIADO).numero,
                       Zone.MANO)
        for _ in range(4):
            g.state.oro_de_prueba(P0)
        g.state.tp = TP.VIGILIA_LIBRE

        def ofrecidas():
            return {a.uid for a in g.acciones_legales(P0)
                    if a.tipo.name == "JUGAR_CARTA"}

        antes = ofrecidas()
        self.assertIn(l1.uid, antes)
        self.assertIn(l2.uid, antes)
        g.aplicar(Action.jugar(l1.uid))
        resolver(g)
        despues = ofrecidas()
        self.assertNotIn(l2.uid, despues)
        # El límite es por NOMBRE: otra carta sigue siendo jugable.
        self.assertIn(otro.uid, despues)

    def test_c091_etb_roba_una_carta(self):
        g, lil, _, _ = montar(3)
        mano_antes = len(g.state.jugadores[P0].mano)
        g.registrar_habilidades_de(lil)
        g._registrar_y_disparar_etb(lil)
        resolver(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 1)

    def test_c091_al_buscar_destierra_dos_del_fondo_del_castillo(self):
        g, lil, _, _ = montar(4, castillo=6)
        castillo = list(g.state.jugadores[P0].castillo)
        fondo = castillo[-2:]
        buscar(g)
        resolver(g, buscar_uid=None)
        self.assertTrue(all(c.zona is Zone.DESTIERRO for c in fondo))
        # Y las del tope no: solo se toca el fondo.
        self.assertTrue(all(c.zona is Zone.CASTILLO
                            for c in castillo[:-2]))

    def test_c091_al_buscar_puede_desterrar_una_del_cementerio(self):
        g, lil, _, cem1 = montar(5, cementerios=1)
        objetivo = cem1[0]
        buscar(g)
        resolver(g, cementerio_uid=objetivo.uid)
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertIs(objetivo.owner, P1)

    def test_c091_desterrar_del_cementerio_es_hasta_una(self):
        g, lil, _, cem1 = montar(6, cementerios=1)
        objetivo = cem1[0]
        buscar(g)
        resolver(g)
        self.assertIs(objetivo.zona, Zone.CEMENTERIO)

    def test_c091_dos_disparos_por_turno(self):
        g, lil, _, _ = montar(7, castillo=20, cementerios=0)
        for _ in range(3):
            buscar(g)
            resolver(g)
        self.assertEqual(len(disparos(g)), 2)
        # Dos destierros de dos cartas del fondo.
        self.assertEqual(len(g.state.jugadores[P0].destierro), 4)

    def test_c091_no_dispara_sin_busqueda(self):
        g, lil, _, _ = montar(8)
        self.assertEqual(disparos(g), [])
        self.assertEqual(g.state.jugadores[P0].destierro, [])

    def test_c091_la_busqueda_sigue_tras_el_disparo(self):
        g, lil, _, _ = montar(9, castillo=6, cementerios=0)
        objetivo = g.state.jugadores[P0].castillo[0]
        buscar(g)
        resolver(g, buscar_uid=objetivo.uid)
        self.assertIs(objetivo.zona, Zone.MANO)
        self.assertEqual(len(disparos(g)), 1)

    def test_c091_dos_liliths_ordenan_sus_disparos_de_busqueda(self):
        # Regresión (auditoría 4b7af04): con dos Liliths en juego, una búsqueda
        # dispara las dos copias y el coordinador APNAP abre la elección de
        # ORDEN. `_abrir_orden_bloque_entrada` no tenía la clave "buscar" y
        # lanzaba `KeyError: 'buscar'`. Se resuelve el orden y ambas habilidades
        # se resuelven.
        g, lil, _, _ = montar(10, castillo=8, cementerios=0)
        lil2 = colocar(g, P0, LILITH, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(lil2)
        buscar(g)
        orden = [e for e in g.elecciones if e.tipo.value == "orden"]
        self.assertTrue(orden)
        self.assertEqual(orden[0].parametro, "orden_disparadores_busqueda")
        self.assertEqual(len(orden[0].candidatos), 2)
        resolver(g)
        self.assertEqual(len(disparos(g)), 2)


if __name__ == "__main__":
    unittest.main()
