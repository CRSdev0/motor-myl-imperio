"""F4 Oleada 1 (costes): #225 Onsen, #233 Miguel Grau, #246 Arcanistas, #013/#093 Asmodeus.

Un test por clausula conectada (``test_cNNN_*``). Las clausulas NO conectadas
(y por que) estan en ``Documentacion/jugabilidad/F4_oleada1_costes.md``.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, Zone, candidatas_fixture, colocar, def_de,
    entrada_de, eventos, neutralizar, partida, poner_oro_en_reserva, relleno,
    uids,
)
from myl.engine import filtros as F  # noqa: E402


def aliado_barato(g, jugador=1, *, coste_max=2):
    """Aliado de fixture de coste <= ``coste_max``, sin keywords y neutralizado."""
    usadas = {c.def_id for j in g.state.jugadores for z in Zone
              for c in j.zona(z)}
    for d in candidatas_fixture(CardType.ALIADO, g=g, excluir=usadas):
        if d.texto_flags or (d.coste_oro or 0) > coste_max:
            continue
        neutralizar(g, d)
        return colocar(g, jugador, d.numero, Zone.LINEA_DEFENSA)
    raise AssertionError("sin Aliado barato para el fixture")


def activar(g, fuente, *sel):
    g.aplicar(Action.habilidad(fuente.uid, seleccion=tuple(sel) or None))


class Onsen225(PlantillaCartas):
    def test_c225_entrada_del_catalogo(self):
        e = self.assert_entrada(225, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 1)
        self.assertTrue(e["activadas"][0]["coste"]["fuente"])

    def test_c225_etb_busca_carta_que_no_sea_aliado_ni_talisman(self):
        g = partida(21)
        aliado = colocar(g, 0, 150, Zone.CASTILLO)       # Paladin: Aliado
        oro = colocar(g, 0, 227, Zone.CASTILLO)          # Oro
        onsen = colocar(g, 0, 225, Zone.MANO)
        poner_oro_en_reserva(g, onsen)
        e = g.elecciones[0]
        self.assertIn(oro.uid, e.candidatos)
        self.assertNotIn(aliado.uid, e.candidatos)
        g.aplicar(Action.elegir_cartas((oro.uid,)))
        self.assertIn(oro, g.state.jugadores[0].mano)

    def test_c225_puede_destruirlo_para_repartir_barajar_y_desterrar(self):
        g = partida(22)
        onsen = colocar(g, 0, 225, Zone.RESERVA_ORO)
        propia = relleno(g, 0, Zone.CEMENTERIO, 2)
        rival = relleno(g, 1, Zone.CEMENTERIO, 1)
        self.assertIn(Action.habilidad(onsen.uid), g.acciones_legales(0))
        activar(g, onsen)
        # Los objetivos se declaran en el Paso A, antes de pagar el coste.
        self.assertEqual(onsen.zona, Zone.RESERVA_ORO)
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), set(uids(propia + rival)))
        self.assertLessEqual(e.maximo, 5)
        a = propia[0]
        # Una seleccion parcial se confirma repitiendola.
        for _ in range(2):
            g.aplicar(Action.elegir_cartas([a.uid]))        # Barajar
        self.assertNotIn(a.uid, g.elecciones[0].candidatos)
        for _ in range(2):
            g.aplicar(Action.elegir_cartas([rival[0].uid])) # Desterrar
        self.assertFalse(g.elecciones)
        self.assertEqual(onsen.zona, Zone.CEMENTERIO)       # coste pagado
        self.assertEqual(eventos(g, "coste_accion")[0].datos["cartas"],
                         [onsen.uid])
        self.assertEqual(a.zona, Zone.CASTILLO)
        self.assertEqual(rival[0].zona, Zone.DESTIERRO)

    def test_c225_destruirlo_es_una_vez_por_turno(self):
        g = partida(23)
        onsen = colocar(g, 0, 225, Zone.RESERVA_ORO)
        activar(g, onsen)
        # La copia en Cementerio ya no esta en juego: no hay segunda activacion.
        self.assertNotIn(Action.habilidad(onsen.uid), g.acciones_legales(0))


class MiguelGrau233(PlantillaCartas):
    def test_c233_entrada_del_catalogo_parcial(self):
        e = self.assert_entrada(233, completo_carta=True)   # D.TRIGMOV
        self.assertEqual(e["activadas"][0]["coste"]["accion"], "barajar")
        # ECL-011 P1: la clausula ETB «de los Cementerios» esta conectada
        # (sus tests: test_cartas_ecl011.py).
        self.assertEqual(e["programa"][0]["evento"], "etb")

    def test_c233_puede_barajarlo_para_destruir_carta_de_coste_2_o_menos(self):
        g = partida(24)
        relleno(g, 0, Zone.CASTILLO, 3)
        grau = colocar(g, 0, 233, Zone.LINEA_DEFENSA)
        barata = aliado_barato(g, 1)
        activar(g, grau)
        # U1 (ECL-013 Q1): el objetivo se elige en el Paso A, antes de pagar el
        # coste (Barajarlo); sin decision real se captura sin preguntar.
        self.assertTrue(g.elecciones or grau.zona == Zone.CASTILLO)
        if g.elecciones:
            self.assertEqual(grau.zona, Zone.LINEA_DEFENSA)
            self.assertTrue(
                g.elecciones[0].clave.startswith("habilidad_objetivo:"))
            g.aplicar(Action.elegir_cartas((barata.uid,)))
        self.assertEqual(grau.zona, Zone.CASTILLO)          # Barajado
        self.assertEqual(barata.zona, Zone.CEMENTERIO)

    def test_c233_barajarlo_sin_objetivo_no_se_ofrece_si_es_impagable(self):
        g = partida(25)
        grau = colocar(g, 0, 233, Zone.CEMENTERIO)
        self.assertFalse([a for a in g.acciones_legales(0) if a.uid == grau.uid])


class Arcanistas246(PlantillaCartas):
    """ECL-012 Q7 / ECL-019 b: el modo (Barajar una carta que no sea Oro o
    buscar) y su objetivo se eligen en el Paso A, antes de pagar el Descartar;
    un modo sin objetivo legal no se ofrece (aqui la propia fuente, una carta
    que no es Oro en juego, siempre es candidata). Indices de activacion:
    0 = barajar una carta que no sea Oro, 1 = buscar una carta."""

    @staticmethod
    def _acc(g, arc, indice):
        return [x for x in g.acciones_legales(0)
                if x.tipo.name == "ACTIVAR_HABILIDAD" and x.uid == arc.uid
                and x.objetivo == indice]

    def test_c246_entrada_del_catalogo_parcial(self):
        e = self.assert_entrada(246, completo_carta=True)
        self.assertEqual(e["activadas"][0]["coste"]["accion"], "descartar")
        self.assertEqual([o["id"] for o in e["activadas"][0]["opciones"]],
                         ["barajar_no_oro", "buscar_a_mano"])

    def test_c246_descartar_para_barajar_carta_que_no_sea_oro(self):
        g = partida(26)
        arc = colocar(g, 0, 246, Zone.LINEA_DEFENSA)
        objetivo = relleno(g, 1, Zone.LINEA_ATAQUE, 1)[0]
        a, b = relleno(g, 0, Zone.MANO, 2)
        relleno(g, 1, Zone.CASTILLO, 2)
        legales = self._acc(g, arc, 0)
        self.assertEqual(sorted(x.uids for x in legales),
                         sorted([(a.uid,), (b.uid,)]))
        g.aplicar(next(x for x in legales if x.uids == (a.uid,)))
        # Paso A: el objetivo se elige y es publico antes de pagar el coste.
        e = g.elecciones[0]
        self.assertTrue(e.clave.startswith("habilidad_objetivo:"))
        self.assertIn(objetivo.uid, e.candidatos)
        self.assertIs(a.zona, Zone.MANO)               # el coste va despues
        g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertEqual(objetivo.zona, Zone.CASTILLO)

    def test_c246_descartar_para_buscar_una_carta_en_el_castillo(self):
        g = partida(27)
        arc = colocar(g, 0, 246, Zone.LINEA_DEFENSA)
        (a,) = relleno(g, 0, Zone.MANO, 1)
        buscada = relleno(g, 0, Zone.CASTILLO, 1)[0]
        g.aplicar(self._acc(g, arc, 1)[0])
        while g.elecciones:
            g.aplicar(Action.elegir_cartas((buscada.uid,)))
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertIn(buscada, g.state.jugadores[0].mano)

    def test_c246_sin_cartas_en_mano_no_se_ofrece(self):
        g = partida(28)
        arc = colocar(g, 0, 246, Zone.LINEA_DEFENSA)
        self.assertFalse([x for x in g.acciones_legales(0) if x.uid == arc.uid])


class Asmodeus013(PlantillaCartas):
    def test_c013_entrada_del_catalogo_parcial_y_reimpresion(self):
        e = self.assert_entrada(13, completo_carta=True)
        self.assertIn("modificadores_coste", e)
        self.assertIn(def_de(93).id, partida().habilidades)

    def test_c013_tus_cartas_en_juego_aumentan_su_coste_en_un_oro(self):
        g = partida(29)
        asm = colocar(g, 0, 13, Zone.LINEA_DEFENSA)
        propia = relleno(g, 0, Zone.LINEA_ATAQUE, 1)[0]
        ajena = relleno(g, 1, Zone.LINEA_ATAQUE, 1)[0]
        base = g.db.get(propia.def_id).coste_oro
        self.assertEqual(g.coste_en_juego(propia), base + 1)
        self.assertEqual(g.coste_en_juego(asm), g.db.get(asm.def_id).coste_oro + 1)
        self.assertEqual(g.coste_en_juego(ajena), g.db.get(ajena.def_id).coste_oro)

    def test_c013_el_aumento_cambia_los_filtros_de_coste(self):
        g = partida(30)
        colocar(g, 0, 13, Zone.LINEA_DEFENSA)
        # #035 Lucifer: Aliado de coste 2 SIN entrada en el catalogo, para que
        # el unico modificador de coste de la escena sea el de #013.
        propia = colocar(g, 0, 35, Zone.LINEA_ATAQUE)
        f = F.filtro_por_nombre("coste_2_o_menos")
        self.assertFalse(f(g.def_filtrable(propia), F.Contexto()))

    def test_c093_reimpresion_tiene_la_misma_continua(self):
        g = partida(31)
        asm = colocar(g, 0, 93, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_en_juego(asm), g.db.get(asm.def_id).coste_oro + 1)


if __name__ == "__main__":
    unittest.main()
