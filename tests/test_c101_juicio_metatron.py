"""F4 lote K: #101 Juicio de Metatron (Talisman).

Texto impreso (DB): «No puede ser Anulado. / Baraja o Destierra una carta que
no sea Oro. Tu oponente Destierra tantas cartas del tope de su Castillo como
coste o Fuerza tenga esa carta y tu Robas tantas cartas como su coste. /
Puedes Desterrarlo del Cementerio para que los Aliados pierdan 1 de Fuerza por
el turno.»

Decisiones conservadoras (AMB-173): «coste o Fuerza» es UNA cantidad: la
Fuerza impresa si la carta es un Aliado (CP-090) y el coste impreso en
cualquier otro caso; «los Aliados» sin sujeto alcanza a los de ambos jugadores
(AMB-008). El modo Barajar/Destierra se declara en el Paso A (CP-081).

Un test por clausula (``test_c101_*``).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ayudas_lote_k import (  # noqa: E402
    P0,
    P1,
    activar,
    aliado,
    jugar,
    montar,
    neutralizar,
)
from plantilla_cartas import (  # noqa: E402
    DB,
    Action,
    PlantillaCartas,
    Zone,
    colocar,
)

from myl.engine import GameError  # noqa: E402


def aliado_concreto(g, jugador, numero, zona=Zone.LINEA_DEFENSA):
    """Copia de una carta concreta neutralizada en esta partida."""
    d = DB.get(next(x.id for x in DB.all()
                    if x.numero.lstrip("0") == str(numero)))
    neutralizar(g, d)
    return colocar(g, jugador, d.numero, zona)


def escena(seed, *, coste=2, castillos=(8, 12)):
    g = montar(seed, castillos=castillos)
    objetivo = aliado(g, P0, coste)
    return g, objetivo


class JuicioDeMetatron101(PlantillaCartas):
    def test_c101_entrada_completa(self):
        e = self.assert_entrada(101, completo_carta=True)
        self.assertEqual(e["inmunidades"], ["anular"])
        r = e["resolucion_talisman"]
        self.assertEqual(r["elige"], 1)
        self.assertEqual([m["id"] for m in r["modos_declaracion"]],
                         ["barajar", "desterrar"])
        self.assertEqual(len(e["activadas"]), 1)
        self.assertEqual(e["activadas"][0]["zona"], "cementerio")

    def test_c101_baraja_una_carta_que_no_sea_oro(self):
        g, objetivo = escena(32001)
        t = colocar(g, P0, 101, Zone.MANO)
        mano_antes = len(g.state.jugadores[P0].mano)
        jugar(g, t, respuestas=["barajar"])
        self.assertIs(objetivo.zona, Zone.CASTILLO)
        # El Talisman sale de la Mano y se roban 2 (coste del objetivo).
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes - 1 + 2)

    def test_c101_destierra_una_carta_que_no_sea_oro(self):
        g, objetivo = escena(32002)
        t = colocar(g, P0, 101, Zone.MANO)
        jugar(g, t, respuestas=["desterrar"])
        self.assertIs(objetivo.zona, Zone.DESTIERRO)

    def test_c101_oponente_destierra_tantas_como_fuerza_del_aliado(self):
        g = montar(32003, castillos=(8, 12))
        objetivo = aliado_concreto(g, P0, 3)      # #003 Rafael: coste 2, F 3
        self.assertEqual((DB.get(objetivo.def_id).coste_oro,
                          g.fuerza_efectiva(objetivo)), (2, 3))
        t = colocar(g, P0, 101, Zone.MANO)
        castillo_rival = len(g.state.jugadores[P1].castillo)
        destierro_rival = len(g.state.jugadores[P1].destierro)
        jugar(g, t, respuestas=["barajar"])
        self.assertEqual(len(g.state.jugadores[P1].castillo),
                         castillo_rival - 3)
        self.assertEqual(len(g.state.jugadores[P1].destierro),
                         destierro_rival + 3)

    def test_c101_roba_tantas_como_el_coste(self):
        g = montar(32004, castillos=(8, 12))
        aliado_concreto(g, P0, 3)          # coste 2, Fuerza 3
        t = colocar(g, P0, 101, Zone.MANO)
        mano_antes = len(g.state.jugadores[P0].mano)
        jugar(g, t, respuestas=["barajar"])
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes - 1 + 2)

    def test_c101_carta_que_no_es_aliado_usa_su_coste(self):
        # Magog (#144): Totem de coste 3, sin Fuerza. Aporta 3 al destierro
        # rival y 3 al robo propio (su coste).
        g = montar(32005, castillos=(10, 12))
        neutralizar(g, DB.get(next(x.id for x in DB.all()
                                   if x.numero.lstrip("0") == "144")))
        objetivo = colocar(g, P0, 144, Zone.LINEA_APOYO)
        t = colocar(g, P0, 101, Zone.MANO)
        castillo_rival = len(g.state.jugadores[P1].castillo)
        mano_antes = len(g.state.jugadores[P0].mano)
        jugar(g, t, respuestas=["desterrar"])
        self.assertEqual(len(g.state.jugadores[P1].castillo),
                         castillo_rival - 3)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes - 1 + 3)
        self.assertIs(objetivo.zona, Zone.DESTIERRO)

    def test_c101_oro_no_es_candidato(self):
        g = montar(32006)
        from ayudas_lote_k import oro

        oro(g, P1)
        t = colocar(g, P0, 101, Zone.MANO)
        self.assertNotIn(Action.jugar(t.uid), g.acciones_legales(P0))
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.MANO)

    def test_c101_barajar_protegida_no_destierra_ni_roba(self):
        # Leviathan (#011) no puede ser Barajado: la parte del destierro y del
        # robo queda condicionada a que la carta se mueva (resolver en la
        # medida de lo posible).
        g = montar(32007, castillos=(8, 12))
        leviathan = colocar(g, P0, 11, Zone.LINEA_DEFENSA)
        t = colocar(g, P0, 101, Zone.MANO)
        castillo_rival = len(g.state.jugadores[P1].castillo)
        mano_antes = len(g.state.jugadores[P0].mano)
        jugar(g, t, respuestas=["barajar"])
        self.assertIs(leviathan.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P1].castillo), castillo_rival)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes - 1)

    def test_c101_activada_desde_el_cementerio(self):
        g = montar(32010)
        mio = aliado(g, P0, 2)
        rival = aliado(g, P1, 3)
        t = colocar(g, P0, 101, Zone.CEMENTERIO)
        fuerza_mia, fuerza_rival = g.fuerza_efectiva(mio), g.fuerza_efectiva(rival)
        activar(g, t)
        self.assertEqual(g.fuerza_efectiva(mio), max(0, fuerza_mia - 1))
        self.assertEqual(g.fuerza_efectiva(rival), max(0, fuerza_rival - 1))
        self.assertIs(t.zona, Zone.DESTIERRO)

    def test_c101_activada_no_esta_en_la_mano(self):
        g = montar(32011)
        t = colocar(g, P0, 101, Zone.MANO)
        acciones = [a for a in g.acciones_legales(P0)
                    if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == t.uid]
        self.assertEqual(acciones, [])

    def test_c101_activada_dura_solo_el_turno(self):
        g = montar(32012)
        mio = aliado(g, P0, 2)
        t = colocar(g, P0, 101, Zone.CEMENTERIO)
        fuerza = g.fuerza_efectiva(mio)
        activar(g, t)
        self.assertEqual(g.fuerza_efectiva(mio), fuerza - 1)
        g._concluir_efectos_de_turno()
        self.assertEqual(g.fuerza_efectiva(mio), fuerza)

    def test_c101_no_puede_ser_anulado(self):
        e = self.assert_entrada(101, completo_carta=True)
        self.assertEqual(e["inmunidades"], ["anular"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
