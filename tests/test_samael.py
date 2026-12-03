"""F4 D.CANT/D.COSTE: #092 Samael.

Un test por cláusula:

* Exhumar (impresa);
* al entrar en juego: Destierra hasta una carta de coste 1 o menos, hasta dos
  cartas de un Cementerio y las dos cartas del fondo de tu Castillo;
* las cartas oponentes en juego reducen su coste en un Oro.

Interpretación de IA (EDE), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida, relleno,
)
from test_cartas_oleada3_fuerza import responder  # noqa: E402

from myl.engine.cards import tiene_exhumar  # noqa: E402

P0, P1 = 0, 1
SAMAEL = 92
BARATO = -1
CARO = 33
ORO = 227


def montar(seed=8200):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def elegir(g, uids):
    """Selecciona y, si la eleccion 'hasta' quedo parcial, confirma.

    Con una seleccion vacia no hay nada que confirmar, y NO se debe reaplicar:
    la siguiente eleccion de la secuencia es otra distinta.
    """
    uids = tuple(uids)
    pend = g.elecciones[0] if g.elecciones else None
    g.aplicar(Action.elegir_cartas(uids))
    if pend is None or not uids:
        return
    if (g.elecciones and g.elecciones[0] is pend
            and tuple(g.elecciones[0].eleccion_uids) == uids):
        g.aplicar(Action.elegir_cartas(uids))


class Samael092(PlantillaCartas):
    def test_c092_entrada_del_catalogo(self):
        # Dictamen 2026-11-06: «un Castillo» permite elegir propio o rival.
        e = self.assert_entrada(SAMAEL, completo_carta=True)
        pasos = e["programa"][0]["pasos"]
        self.assertEqual([p["v"] if "v" in p else p["op"] for p in pasos],
                         ["desterrar", "desterrar", "elegir_entre"])
        self.assertEqual(pasos[0]["params"]["filtro"], "coste_1_o_menos")
        self.assertTrue(pasos[0]["params"]["hasta"])
        self.assertEqual(pasos[1]["params"]["zonas"], ["cementerio"])
        self.assertTrue(pasos[1]["params"]["hasta"])
        opciones = {o["clave"]: o for o in pasos[2]["opciones"]}
        self.assertEqual(set(opciones), {"propio", "rival"})
        for clave, quien in (("propio", "controlador"), ("rival", "rival")):
            params = opciones[clave]["pasos"][0]["params"]
            self.assertEqual(params["zonas"], ["fondo_castillo"])
            self.assertEqual(params["a"], quien)
            self.assertEqual(params["n"], 2)
        mod = e["modificadores_coste"][0]
        self.assertEqual(mod["aplica"], "en_juego")
        self.assertEqual(mod["efecto"], "reducir")
        self.assertEqual(mod["n"], 1)
        self.assertEqual(mod["objetivo"], {"quien": "oponentes"})

    def test_c092_tiene_exhumar(self):
        g = montar(8201)
        inst = colocar(g, P0, SAMAEL, Zone.MANO)
        self.assertTrue(tiene_exhumar(inst))

    def test_c092_exhumar_permite_jugarlo_del_cementerio(self):
        g = montar(8202)
        inst = colocar(g, P0, SAMAEL, Zone.CEMENTERIO)
        g.state.oro_de_prueba(P0)
        ofrecidas = [a for a in g.acciones_legales(P0)
                     if a.tipo.name == "JUGAR_CARTA" and a.uid == inst.uid]
        self.assertTrue(ofrecidas)
        self.assertTrue(ofrecidas[0].via_exhumar)

    def test_c092_etb_destierra_hasta_una_carta_de_coste_1(self):
        g = montar(8203)
        s = colocar(g, P0, SAMAEL, Zone.MANO)
        g.state.oro_de_prueba(P0)
        barato = colocar(g, P1, BARATO, Zone.LINEA_DEFENSA)
        caro = colocar(g, P1, CARO, Zone.LINEA_DEFENSA)
        g.aplicar(Action.jugar(s.uid))
        e = g.elecciones[0]
        self.assertEqual(e.minimo, 0)
        self.assertIn(barato.uid, e.candidatos)
        self.assertNotIn(caro.uid, e.candidatos)
        elegir(g, (barato.uid,))
        self.assertIs(barato.zona, Zone.DESTIERRO)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)

    def test_c092_etb_destierra_hasta_dos_de_un_cementerio(self):
        g = montar(8204)
        s = colocar(g, P0, SAMAEL, Zone.MANO)
        g.state.oro_de_prueba(P0)
        c1 = colocar(g, P0, BARATO, Zone.CEMENTERIO)
        c2 = colocar(g, P0, BARATO, Zone.CEMENTERIO)
        c3 = colocar(g, P0, BARATO, Zone.CEMENTERIO)
        # Consume la primera clausula sin objetivo de coste 1 en juego.
        g.aplicar(Action.jugar(s.uid))
        if g.elecciones and g.elecciones[0].clave.startswith("desterrar"):
            elegir(g, ())
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].minimo, 0)
        elegir(g, (c1.uid, c2.uid))
        self.assertIs(c1.zona, Zone.DESTIERRO)
        self.assertIs(c2.zona, Zone.DESTIERRO)
        self.assertIs(c3.zona, Zone.CEMENTERIO)

    def _salta_hasta_la_eleccion_de_castillo(self, g):
        for _ in range(2):
            if not g.elecciones:
                break
            if g.elecciones[0].tipo.value != "cartas":
                break
            elegir(g, ())
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].tipo.value, "opcion")

    def test_c092_etb_destierra_las_dos_del_fondo_del_castillo_propio(self):
        g = montar(8205)
        s = colocar(g, P0, SAMAEL, Zone.MANO)
        g.state.oro_de_prueba(P0)
        fondo = list(g.state.jugadores[P0].castillo)[-2:]
        antes = len(g.state.jugadores[P0].castillo)
        g.aplicar(Action.jugar(s.uid))
        # Clausulas 1 y 2: no desterrar nada. La 3 elige Castillo.
        self._salta_hasta_la_eleccion_de_castillo(g)
        g.aplicar(Action.elegir_opcion("propio"))
        self.assertEqual(len(g.state.jugadores[P0].castillo), antes - 2)
        for c in fondo:
            self.assertIs(c.zona, Zone.DESTIERRO)

    def test_c092_etb_puede_elegir_el_castillo_oponente(self):
        g = montar(8207)
        s = colocar(g, P0, SAMAEL, Zone.MANO)
        g.state.oro_de_prueba(P0)
        fondo_rival = list(g.state.jugadores[P1].castillo)[-2:]
        castillo_propio = len(g.state.jugadores[P0].castillo)
        rival_antes = len(g.state.jugadores[P1].castillo)
        g.aplicar(Action.jugar(s.uid))
        self._salta_hasta_la_eleccion_de_castillo(g)
        g.aplicar(Action.elegir_opcion("rival"))
        self.assertEqual(len(g.state.jugadores[P0].castillo), castillo_propio)
        self.assertEqual(len(g.state.jugadores[P1].castillo), rival_antes - 2)
        for c in fondo_rival:
            self.assertIs(c.zona, Zone.DESTIERRO)

    def test_c092_etb_con_una_sola_carta_en_el_fondo_no_falla(self):
        g = montar(8208)
        s = colocar(g, P0, SAMAEL, Zone.MANO)
        g.state.oro_de_prueba(P0)
        p0 = g.state.jugadores[P0]
        while len(p0.castillo) > 1:
            g.state.mover(p0.castillo[0], Zone.DESTIERRO, razon="test")
        ultima = list(p0.castillo)[-1]
        g.aplicar(Action.jugar(s.uid))
        for _ in range(2):
            if not g.elecciones:
                break
            elegir(g, ())
        if g.elecciones and g.elecciones[0].tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion("propio"))
        self.assertIs(ultima.zona, Zone.DESTIERRO)

    def test_c092_las_cartas_oponentes_cuestan_un_oro_menos(self):
        g = montar(8206)
        colocar(g, P0, SAMAEL, Zone.LINEA_DEFENSA)
        caro = colocar(g, P1, CARO, Zone.LINEA_DEFENSA)
        propio = colocar(g, P0, BARATO, Zone.LINEA_DEFENSA)
        base = g.db.get(caro.def_id).coste_oro
        self.assertEqual(g.coste_en_juego(caro), base - 1)
        self.assertEqual(g.coste_en_juego(propio),
                         g.db.get(propio.def_id).coste_oro)


if __name__ == "__main__":
    unittest.main()
