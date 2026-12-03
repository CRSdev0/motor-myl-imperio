"""F4 etapa ECL-012: cartas conectadas al adoptar el dictamen.

Un test por clausula (``test_cNNN_*``, ver ``plantilla_cartas.py``).

* #215 Yelmo Jepresh (ECL-012 Q9c): «mostrar ... hasta mostrar una carta del
  mismo tipo» usa el tipo de la carta Descartada como coste.
* #188 Hacha de Seth (ECL-012 Q1): «Barajar una carta de coste 2 o menos» sin
  zona = en juego (E.COSTE0 para el filtro de coste).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardType, PlantillaCartas, Zone, colocar, def_de, elegir_fixture, eventos,
    partida, relleno,
)


def activar(g, fuente, indice=None):
    acc = [a for a in g.acciones_legales(0)
           if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid
           and (indice is None or a.objetivo == indice)]
    return acc


def castillo_de(g, jugador, numeros):
    """Castillo con esas cartas (primera = tope)."""
    p = g.state.jugadores[jugador]
    p.castillo.clear()
    return [colocar(g, jugador, n, Zone.CASTILLO) for n in numeros]


class Yelmo215(PlantillaCartas):
    def _montar(self, seed):
        g = partida(seed)
        g.primer_turno = False
        yelmo = colocar(g, 0, 215, Zone.RESERVA_ORO)
        return g, yelmo

    def test_c215_entrada_del_catalogo(self):
        e = self.assert_entrada(215, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 2)

    def test_c215_descartar_y_mostrar_hasta_el_mismo_tipo(self):
        g, yelmo = self._montar(51)
        aliado_mano = relleno(g, 0, Zone.MANO, 1)[0]
        # Tope -> fondo: Talisman, Oro, Aliado (el buscado), Aliado.
        t, oro, al1, al2 = castillo_de(g, 0, [56, 227, 234, 163])
        acc = activar(g, yelmo, 0)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])                        # descarta la unica carta de mano
        self.assertIs(aliado_mano.zona, Zone.CEMENTERIO)
        self.assertIs(al1.zona, Zone.MANO)       # primer Aliado revelado
        self.assertIs(al2.zona, Zone.CASTILLO)
        self.assertIs(t.zona, Zone.CASTILLO)
        self.assertIs(oro.zona, Zone.CASTILLO)
        reveladas = [e.datos["uid"] for e in eventos(g, "mostrar_carta")]
        self.assertEqual(reveladas, [t.uid, oro.uid, al1.uid])
        self.assertEqual(
            len([e for e in eventos(g, "barajar_castillo")
                 if e.datos.get("razon") == "mostrar"]), 1)

    def test_c215_usa_el_tipo_de_la_carta_descartada(self):
        g, yelmo = self._montar(52)
        talisman_mano = colocar(g, 0, 56, Zone.MANO)       # Talisman
        t1, al, t2 = castillo_de(g, 0, [234, 163, 56])
        g.aplicar(activar(g, yelmo, 0)[0])
        self.assertIs(t2.zona, Zone.MANO)                   # el Talisman, no el Aliado
        self.assertIs(al.zona, Zone.CASTILLO)

    def test_c215_sin_carta_del_tipo_revela_todo_y_baraja(self):
        g, yelmo = self._montar(53)
        relleno(g, 0, Zone.MANO, 1)                         # Aliado descartado
        cartas = castillo_de(g, 0, [56, 227, 56])
        g.aplicar(activar(g, yelmo, 0)[0])
        self.assertTrue(all(c.zona is Zone.CASTILLO for c in cartas))
        self.assertEqual(len(eventos(g, "mostrar_carta")), 3)

    def test_c215_el_descarte_es_coste_sin_mano_no_se_ofrece(self):
        g, yelmo = self._montar(54)
        self.assertEqual(activar(g, yelmo, 0), [])

    def test_c215_activada_desterrarlo_baraja_dos_del_cementerio_y_roba_dos(self):
        g, yelmo = self._montar(55)
        cem = relleno(g, 0, Zone.CEMENTERIO, 3)
        cast = relleno(g, 0, Zone.CASTILLO, 4)
        acc = activar(g, yelmo, 1)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        self.assertIs(yelmo.zona, Zone.DESTIERRO)            # coste: Desterrarlo
        while g.elecciones:
            e = g.elecciones[0]
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))
        p = g.state.jugadores[0]
        self.assertEqual(len(p.cementerio), 1)               # 3 - 2 barajadas
        self.assertEqual(len(p.mano), 2)                     # roba dos

    def test_c215_cada_activada_una_vez_por_turno(self):
        g, yelmo = self._montar(56)
        relleno(g, 0, Zone.MANO, 2)
        castillo_de(g, 0, [234, 163, 56, 227])
        g.aplicar(activar(g, yelmo, 0)[0])
        self.assertEqual(activar(g, yelmo, 0), [])


class Hacha188(PlantillaCartas):
    def _montar(self, seed):
        g = partida(seed)
        g.primer_turno = False
        hacha = colocar(g, 0, 188, Zone.LINEA_APOYO)
        return g, hacha

    def test_c188_activada_barajar_carta_de_coste_2_o_menos_sin_zona_es_en_juego(self):
        g, hacha = self._montar(61)
        propio = elegir_fixture(
            g, [d for d in DB.by_type(CardType.ALIADO) if d.coste_oro == 2],
            motivo="Aliado de coste 2")
        rival_ok = colocar(g, 1, propio.numero, Zone.LINEA_DEFENSA)
        def _sin_etb(d):
            entrada = g.habilidades.get(d.id)
            if not entrada:
                return True
            return not any(
                isinstance(p, dict)
                and p.get("evento") in ("etb", "entrada")
                for p in entrada.get("programa") or ())

        # Al conectar #122 Valac el pool de Aliados de coste 4 SIN entrada se
        # agoto: sirve una conectada que no dispare nada al entrar.
        caro = next(d for d in DB.by_type(CardType.ALIADO)
                    if d.coste_oro == 4 and _sin_etb(d))
        rival_caro = colocar(g, 1, caro.numero, Zone.LINEA_DEFENSA)
        oro = colocar(g, 1, 190, Zone.RESERVA_ORO)          # Oro: sin coste
        mano_rival = relleno(g, 1, Zone.MANO, 1)[0]          # fuera de juego
        relleno(g, 1, Zone.CASTILLO, 2)
        acc = activar(g, hacha)
        self.assertTrue(acc)
        g.aplicar(next(a for a in acc if a.objetivo in (None, 0)))
        e = g.elecciones[0]
        self.assertIn(rival_ok.uid, e.candidatos)
        self.assertIn(hacha.uid, e.candidatos)              # la fuente es elegible
        self.assertNotIn(rival_caro.uid, e.candidatos)
        self.assertNotIn(oro.uid, e.candidatos)             # E.COSTE0
        self.assertNotIn(mano_rival.uid, e.candidatos)
        g.aplicar(Action.elegir_cartas((rival_ok.uid,)))
        self.assertIs(rival_ok.zona, Zone.CASTILLO)

    def test_c188_u1_objetivo_en_el_paso_a_visible_en_el_paso_d_y_revalidado(self):
        """ECL-013 Q1: se elige al declarar (público), el rival lo ve en el
        Paso D y se revalida al resolver (CP-041)."""
        g, hacha = self._montar(63)
        g.modo_ventana_respuesta = "siempre"
        d2 = elegir_fixture(
            g, [d for d in DB.by_type(CardType.ALIADO) if d.coste_oro == 2],
            motivo='Aliado de coste 2')
        a = colocar(g, 1, d2.numero, Zone.LINEA_DEFENSA)
        b = colocar(g, 1, d2.numero, Zone.LINEA_APOYO)
        relleno(g, 1, Zone.CASTILLO, 2)
        g.aplicar(next(x for x in activar(g, hacha) if x.objetivo in (None, 0)))
        e = g.elecciones[0]
        self.assertTrue(e.clave.startswith("habilidad_objetivo:"))
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        g.aplicar(Action.elegir_cartas((a.uid,)))
        self.assertEqual(g.elecciones[0].tipo.name, "RESPUESTA")
        self.assertIn("objetivos_declarados",
                      [x["tipo"] for x in g.eventos_para(1)])
        g.state.mover(a, Zone.MANO, razon="test")
        g.state.mover(a, Zone.LINEA_DEFENSA, razon="test")
        while g.elecciones:
            g.aplicar(Action.no_responder())
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)       # copia nueva: no vigente
        self.assertIs(b.zona, Zone.LINEA_APOYO)         # sin sustitución
        self.assertEqual(len(eventos(g, "objetivo_no_vigente")), 1)

    def test_c188_cp044_con_el_modificador_de_asmodeus(self):
        # Asmodeus (#013) encarece +1 las cartas propias en juego: un Aliado de
        # coste impreso 2 deja de ser «de coste 2 o menos» (E.COSTE0, CP-044).
        g, hacha = self._montar(62)
        colocar(g, 0, 13, Zone.LINEA_DEFENSA)
        d2 = elegir_fixture(
            g, [d for d in DB.by_type(CardType.ALIADO) if d.coste_oro == 2],
            motivo='Aliado de coste 2')
        propio = colocar(g, 0, d2.numero, Zone.LINEA_DEFENSA)
        rival = colocar(g, 1, d2.numero, Zone.LINEA_DEFENSA)   # sin modificador
        relleno(g, 1, Zone.CASTILLO, 2)
        g.aplicar(next(a for a in activar(g, hacha)
                       if a.objetivo in (None, 0)))
        # Solo el Aliado rival es «de coste 2 o menos»: una unica candidata, sin
        # eleccion. El propio (coste en juego 3) queda fuera.
        self.assertFalse(g.elecciones)
        self.assertIs(rival.zona, Zone.CASTILLO)
        self.assertIs(propio.zona, Zone.LINEA_DEFENSA)
        avisos = [x for x in eventos(g, "criterio_provisional_aplicado")
                  if x.datos.get("criterio") == "CP-044"]
        self.assertEqual(len(avisos), 1)


if __name__ == "__main__":
    unittest.main(verbosity=1)

