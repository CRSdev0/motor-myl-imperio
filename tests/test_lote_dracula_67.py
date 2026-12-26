"""Lote 67 de la edicion Dracula: #1037 WHITE WORM.

Clausulas:
1. Una vez en tu turno, convierte cualquier carta en juego que no sea Oro en un
   Oro sin habilidad y muevelo a tu Oro Pagado. Si su coste en juego era 3 o
   mas, Baraja un Oro que controles.
2. Una vez por turno, Baraja y/o Destierra hasta tres cartas de los Cementerios
   y Roba una carta.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, CardType, PlantillaDracula, Zone, activaciones_dracula,
    activar_dracula, colocar_dracula, def_de_dracula, eventos_dracula,
    neutralizar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402

P0, P1 = 0, 1
WHITE_WORM = 1037
ALIADO_2 = 1152         # Duque Godofredo, coste 2
ALIADO_3 = 1156         # Cathach, coste 3


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def montar(seed, *, castillo=8):
    g = partida_dracula(seed)
    white = colocar_dracula(g, P0, WHITE_WORM, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(white)
    relleno_dracula(g, P0, Zone.CASTILLO, castillo)
    return g, white


def resolver_reparto(g, barajar=(), desterrar=()):
    """Declara las dos ranuras publicas antes de D; confirma las mismas marcas."""
    for verbo, uids in (("barajar", tuple(barajar)), ("desterrar", tuple(desterrar))):
        if not g.elecciones:
            assert not uids, ("se omitio una ranura con blancos", verbo)
            break
        e = g.elecciones[0]
        clave = f"habilidad_objetivo:{P0}:activada:white_worm_reparte_cementerios:reparto_1037_{verbo}"
        if e.clave != clave:
            # El presupuesto puede quedar agotado o no existir candidatas:
            # solo se admite la ausencia de una ranura con lista vacia.
            assert not uids, (clave, e.clave)
            continue
        assert e.parametro == "objetivo" and not e.privada
        assert e.jugador == P0 and e.minimo <= len(uids) <= e.maximo
        assert set(uids) <= set(e.candidatos)
        if verbo == "desterrar":
            assert e.maximo <= 3 - len(barajar)
            assert not set(barajar) & set(e.candidatos)
        g.aplicar(Action.elegir_cartas(uids))
        if g.elecciones and g.elecciones[0] is e:
            assert set(e.eleccion_uids) == set(uids)
            g.aplicar(Action.elegir_cartas(uids))
        assert not g.elecciones or g.elecciones[0] is not e
    responder_dracula(g)


class WhiteWorm1037(PlantillaDracula):
    def test_c1037_entrada_del_catalogo(self):
        e = self.assert_entrada(WHITE_WORM, completo_carta=True)
        primera, segunda = e["activadas"]
        self.assertEqual(primera["objetivos_declaracion"][0]["filtro"],
                         "no_oro")
        self.assertEqual(primera["objetivos_declaracion"][0]["de"],
                         "cualquiera")
        b, d = segunda["objetivos_declaracion"]
        for ranura, verbo in ((b, "barajar"), (d, "desterrar")):
            self.assertEqual(ranura["clave"], f"reparto_1037_{verbo}")
            self.assertEqual(ranura["clase"], "carta")
            self.assertEqual(ranura["zonas"], ["cementerio"])
            self.assertEqual(ranura["de"], "cualquiera")
            self.assertEqual((ranura["minimo"], ranura["n"]), (0, 3))
            self.assertEqual(ranura["movimiento_cementerio"], verbo)
            self.assertEqual(ranura["presupuesto"],
                             {"grupo": "reparto_cementerios_1037", "max": 3})
        self.assertEqual(d["distinta_de"], [b["clave"]])
        self.assertEqual(segunda["programa"], [
            {"v": "barajar", "params": {"carta": {"ref": b["clave"]}}},
            {"v": "desterrar", "params": {"carta": {"ref": d["clave"]}}},
            {"v": "robar", "params": {"n": 1}},
        ])

    def test_c1037_convierte_aliado_rival_de_coste_3_y_baraja(self):
        g, white = montar(1037001)
        victima = poner(g, P1, ALIADO_3, Zone.LINEA_DEFENSA)
        activar_dracula(g, white, 0, victima.uid)
        self.assertEqual(victima.owner, P1)
        self.assertTrue(eventos_dracula(g, "barajar_castillo"))
        self.assertTrue(eventos_dracula(g, "convertir"))
        self.assertIn(victima.zona, (Zone.CASTILLO, Zone.ORO_PAGADO))

    def test_c1037_convierte_aliado_rival_de_coste_2_sin_barajar(self):
        g, white = montar(1037002)
        victima = poner(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        activar_dracula(g, white, 0, victima.uid)
        self.assertIs(victima.zona, Zone.ORO_PAGADO)
        self.assertEqual(victima.controller, P0)
        self.assertEqual(victima.owner, P1)
        self.assertIs(g.state.tipo_efectivo(victima), CardType.ORO)
        self.assertTrue(C.silenciada(g, victima))
        self.assertEqual(eventos_dracula(g, "barajar_castillo"), [])

    def test_c1037_puede_convertir_una_carta_propia(self):
        g, white = montar(1037003)
        propia = poner(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        activar_dracula(g, white, 0, propia.uid)
        self.assertIs(propia.zona, Zone.ORO_PAGADO)
        self.assertEqual(propia.controller, P0)
        self.assertEqual(propia.owner, P0)

    def test_c1037_primer_efecto_una_vez_por_turno(self):
        g, white = montar(1037004)
        victima = poner(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        activar_dracula(g, white, 0, victima.uid)
        self.assertFalse([a for a in activaciones_dracula(g, white)
                          if a.objetivo == 0])

    def test_c1037_reparte_barajar_y_desterrar_hasta_tres(self):
        g, white = montar(1037005)
        propios = [poner(g, P0, ALIADO_2, Zone.CEMENTERIO)
                   for _ in range(4)]
        poner(g, P1, ALIADO_2, Zone.CEMENTERIO)
        poner(g, P1, ALIADO_3, Zone.CEMENTERIO)
        mano = len(g.state.jugadores[P0].mano)
        acts = [a for a in activaciones_dracula(g, white)
                if a.objetivo == 1]
        g.aplicar(acts[0])
        resolver_reparto(
            g, barajar=(propios[0].uid, propios[1].uid),
            desterrar=(propios[2].uid,))
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 1)
        self.assertEqual(len(g.state.jugadores[0].destierro), 1)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), 2)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 1)

    def test_c1037_segundo_efecto_una_vez_por_turno(self):
        g, white = montar(1037006)
        poner(g, P0, ALIADO_2, Zone.CEMENTERIO)
        acts = [a for a in activaciones_dracula(g, white)
                if a.objetivo == 1]
        g.aplicar(acts[0])
        resolver_reparto(g, barajar=(g.elecciones[0].candidatos[0],))
        self.assertFalse([a for a in activaciones_dracula(g, white)
                          if a.objetivo == 1])

    def test_c1037_los_dos_efectos_tienen_contadores_separados(self):
        g, white = montar(1037007)
        victima = poner(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        poner(g, P0, ALIADO_2, Zone.CEMENTERIO)
        activar_dracula(g, white, 0, victima.uid)
        acts = [a for a in activaciones_dracula(g, white)
                if a.objetivo == 1]
        self.assertTrue(acts)

    def test_c1037_los_oros_no_son_objetivo(self):
        g, white = montar(1037008)
        poner(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        oro = poner(g, P1, 1086, Zone.RESERVA_ORO)
        acts = [a for a in activaciones_dracula(g, white)
                if a.objetivo == 0]
        g.aplicar(acts[0])
        candidatos = g.elecciones[0].candidatos
        self.assertNotIn(oro.uid, candidatos)


if __name__ == "__main__":
    unittest.main()
