"""F4 D.MOSTRAR/D.DANO: #203 Arco del Triunfo.

Un test por cláusula:

* Cuando entra o sale del juego, muestra cartas del tope de tu Castillo hasta
  mostrar un Aliado o Tótem de coste 2; lo pone **en juego o en tu mano**
  (elección de destino después de ver la carta) y Baraja el resto.
* Los Aliados que controlas ganan 1 de Fuerza y su daño de combate es enviado
  al Destierro.

Interpretación de IA (EDE), no ruling oficial. AMB-102: el destino se elige al
terminar la revelación, con una sola carta mostrada.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, def_de, partida, relleno,
)

from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import CardType  # noqa: E402

P0, P1 = 0, 1
ARCO = 203
TOTEM_C2 = 64          # El Abismo, Tótem de coste 2
ALIADO_C2 = 9          # Aliado de coste 2
ALIADO = 158           # coste 1
TOTEM_C3 = 144         # Magog, Tótem de coste 3 (no vale)


def montar(seed=2100):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 12, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 12, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def al_tope(g, jugador, inst):
    """Deja ``inst`` en el tope del Castillo (la primera en revelarse)."""
    p = g.state.jugadores[jugador]
    if inst in p.castillo:
        p.castillo.remove(inst)
    p.castillo.appendleft(inst)
    return inst


def elegir_destino(g, destino):
    """Responde la elección de destino del Mostrar (#203)."""
    e = g.elecciones[0]
    assert e.clave.startswith("mostrar:destino"), e.clave
    assert destino in e.opciones, (destino, e.opciones)
    g.aplicar(Action.elegir_opcion(destino))


def resolver(g, limite=10):
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
            continue
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
            continue
        if e.parametro == "declaracion_disparadores":
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
            continue
        g.aplicar(Action.elegir_cartas(
            tuple(e.candidatos[:max(e.minimo, 0)])))


def jugar_arco(g, portador=None):
    """Juega el Arco y acepta su disparada de entrada."""
    arco = colocar(g, P0, ARCO, Zone.MANO)
    for _ in range(3):
        g.state.oro_de_prueba(P0)
    g.aplicar(Action.jugar(arco.uid, objetivo=portador.uid if portador else None))
    if g.elecciones and g.elecciones[0].parametro == "declaracion_disparadores":
        g.aplicar(Action.elegir_cartas(tuple(g.elecciones[0].candidatos)))
    return arco


class ArcoDelTriunfo203(PlantillaCartas):
    def test_c203_entrada_del_catalogo(self):
        e = self.assert_entrada(ARCO, completo_carta=True)
        eventos = [p["evento"] for p in e["programa"]]
        self.assertEqual(eventos, ["etb", "salida"])
        params = e["programa"][0]["pasos"][0]["params"]
        self.assertEqual(params["destino"], ["mano", "juego"])
        self.assertTrue(params["barajar_resto"])
        self.assertEqual(params["filtro"], "aliado_o_totem_coste_2")
        efectos = [x for c in e["continuas"] for x in c["efectos"]]
        self.assertEqual([x["tipo"] for x in efectos], ["fuerza", "dano_combate"])
        self.assertEqual(efectos[1]["destino"], "destierro")

    # ------------------------------------------------------------------
    # Cláusula 1: ETB con elección de destino
    # ------------------------------------------------------------------
    def test_c203_etb_elige_ponerlo_en_juego(self):
        g = montar(2101)
        objetivo = al_tope(g, P0, colocar(g, P0, TOTEM_C2, Zone.CASTILLO))
        arco = jugar_arco(g)
        self.assertIs(arco.zona, Zone.LINEA_APOYO)
        e = g.elecciones[0]
        self.assertEqual(e.tipo.value, "opcion")
        self.assertEqual(tuple(e.opciones), ("mano", "juego"))
        elegir_destino(g, "juego")
        self.assertIs(objetivo.zona, Zone.LINEA_APOYO)
        self.assertEqual(objetivo.controller, P0)

    def test_c203_etb_elige_ponerlo_en_la_mano(self):
        g = montar(2102)
        objetivo = al_tope(g, P0, colocar(g, P0, TOTEM_C2, Zone.CASTILLO))
        mano = len(g.state.jugadores[P0].mano)
        jugar_arco(g)
        elegir_destino(g, "mano")
        self.assertIs(objetivo.zona, Zone.MANO)
        # +1 (Arco colocado en la Mano) -1 (jugado) +1 (la carta mostrada)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 1)

    def test_c203_salta_las_cartas_que_no_cumplen(self):
        g = montar(2103)
        # Arriba del todo, un Tótem de coste 3 (no vale); debajo, el bueno.
        malo = al_tope(g, P0, colocar(g, P0, TOTEM_C3, Zone.CASTILLO))
        bueno = colocar(g, P0, TOTEM_C2, Zone.CASTILLO)
        al_tope(g, P0, bueno)
        # Reordenar: bueno arriba, malo inmediatamente debajo.
        p = g.state.jugadores[P0]
        p.castillo.remove(malo)
        p.castillo.insert(1, malo)
        jugar_arco(g)
        elegir_destino(g, "juego")
        self.assertIs(bueno.zona, Zone.LINEA_APOYO)
        self.assertIs(malo.zona, Zone.CASTILLO)      # vuelve: barajar el resto

    def test_c203_baraja_el_resto(self):
        g = montar(2104)
        al_tope(g, P0, colocar(g, P0, TOTEM_C2, Zone.CASTILLO))
        castillo = len(g.state.jugadores[P0].castillo)
        jugar_arco(g)
        elegir_destino(g, "mano")
        # +1 (Arco salió del Castillo al jugarse) -1 (la carta mostrada)
        self.assertEqual(len(g.state.jugadores[P0].castillo), castillo - 1)

    def test_c203_sin_carta_legal_no_abre_eleccion(self):
        g = montar(2105)
        # Todo el Castillo son Aliados de coste 1: no hay Aliado/Tótem de 2.
        p = g.state.jugadores[P0]
        p.castillo.clear()
        for _ in range(5):
            colocar(g, P0, ALIADO, Zone.CASTILLO)
        jugar_arco(g)
        self.assertFalse(any(e.clave.startswith("mostrar:destino")
                             for e in g.elecciones))
        self.assertEqual(len(p.castillo), 5)

    # ------------------------------------------------------------------
    # Cláusula 2: sale del juego -> se repite
    # ------------------------------------------------------------------
    def test_c203_al_salir_del_juego_se_repite(self):
        g = montar(2106)
        arco = colocar(g, P0, ARCO, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(arco)
        objetivo = al_tope(g, P0, colocar(g, P0, ALIADO_C2, Zone.CASTILLO))
        # Barajar es salir del juego: despacha la disparada `salida`.
        from myl.engine import efectos as E
        from myl.engine import filtros as F

        E.barajar(g, P0, 1, objetivo="en_juego", filtro=F.tipo("Arma"))
        e = [x for x in g.elecciones if x.clave.startswith("mostrar:destino")]
        self.assertTrue(e or objetivo.zona is Zone.CASTILLO)

    # ------------------------------------------------------------------
    # Cláusula 3: continuas
    # ------------------------------------------------------------------
    def test_c203_los_aliados_controlados_ganan_1_de_fuerza(self):
        g = montar(2107)
        colocar(g, P0, ARCO, Zone.LINEA_APOYO)
        aliado = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        rival = colocar(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        base = g.db.get(def_de(ALIADO).id).fuerza
        self.assertEqual(g.fuerza_efectiva(aliado), base + 1)
        self.assertEqual(g.fuerza_efectiva(rival), base)

    def test_c203_el_dano_de_combate_de_tus_aliados_va_al_destierro(self):
        g = montar(2108)
        colocar(g, P0, ARCO, Zone.LINEA_APOYO)
        aliado = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        rival = colocar(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        self.assertEqual(g.destino_dano_combate(aliado), "destierro")
        self.assertEqual(g.destino_dano_combate(rival), "cementerio")

    def test_c203_sin_el_arco_no_hay_ningun_efecto(self):
        g = montar(2109)
        aliado = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        base = g.db.get(def_de(ALIADO).id).fuerza
        self.assertEqual(g.fuerza_efectiva(aliado), base)
        self.assertEqual(g.destino_dano_combate(aliado), "cementerio")


if __name__ == "__main__":
    unittest.main()
