"""Lote 71 de la edicion Dracula: #1227 MUNECO VUDU.

Clausulas:
1. En tu Vigilia, si controlas Aliados con Furia, puedes pagar la propia carta
   para mirar la mano del oponente.
2. Elige un Talisman o Totem de esa mano y Barajalo.
3. Esa habilidad no puede ser cancelada ni prevenida.
4. En tu Vigilia, una vez por turno, un Aliado gana 2 de Fuerza
   permanentemente.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, activaciones_dracula, activar_dracula,
    colocar_dracula, def_de_dracula, neutralizar_dracula, partida_dracula,
    relleno_dracula, responder_dracula,
)

P0, P1 = 0, 1
MUNECO = 1227
FURIA = 1214          # Aubrey: Aliado con Furia impresa.
ALIADO = 1152
TOTEM = 1048
TALISMAN = 1119


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def con_muneco(seed, con_furia=True):
    g = partida_dracula(seed)
    muneco = colocar_dracula(g, P0, MUNECO, Zone.RESERVA_ORO)
    g.registrar_habilidades_de(muneco)
    if con_furia:
        poner(g, P0, FURIA, Zone.LINEA_APOYO)
    return g, muneco


def opcion(g, muneco, indice):
    return next(a for a in activaciones_dracula(g, muneco)
                if a.objetivo == indice)


class MunecoVudu1227(PlantillaDracula):
    def test_c1227_entrada_del_catalogo(self):
        e = self.assert_entrada(MUNECO, completo_carta=True)
        primera, segunda = e["activadas"]
        self.assertEqual(primera["momentos"], ["vigilia_propia"])
        self.assertEqual(primera["coste"],
                         {"tipo": "accion", "accion": "pagar",
                          "fuente": True})
        self.assertEqual(primera["condiciones"], [{
            "tipo": "controlas_al_menos", "de": "aliado", "n": 1,
            "filtro": {"tipo": "con_furia"},
        }])
        self.assertEqual(sorted(primera["inmunidades"]),
                         ["cancelar", "prevenir"])
        mirar, barajar = primera["programa"]
        self.assertEqual(mirar["v"], "mirar")
        self.assertEqual(mirar["params"]["zona"], "mano")
        self.assertEqual(mirar["params"]["de"], "rival")
        self.assertTrue(mirar["params"]["todas"])
        self.assertEqual(barajar["v"], "barajar")
        self.assertEqual(barajar["params"]["objetivo"], "mano_rival")
        self.assertEqual(barajar["params"]["filtro"], "talisman_o_totem")
        self.assertFalse(barajar["params"]["revelar_seleccion_filtrada"])
        self.assertTrue(segunda["una_vez_por_turno"])
        self.assertEqual(segunda["momentos"], ["vigilia_propia"])
        self.assertEqual(segunda["objetivos_declaracion"][0]["de"],
                         "cualquiera")
        fuerza = segunda["programa"][0]["params"]
        self.assertEqual(fuerza["n"], 2)
        self.assertEqual(fuerza["duracion"], "permanente")

    def test_c1227_sin_aliado_con_furia_no_se_ofrece_mirar(self):
        g, muneco = con_muneco(1227001, con_furia=False)
        poner(g, P0, ALIADO, Zone.LINEA_APOYO)
        self.assertEqual([a.objetivo for a in activaciones_dracula(g, muneco)],
                         [1])

    def test_c1227_con_furia_paga_la_carta_y_mira_en_privado(self):
        g, muneco = con_muneco(1227002)
        talisman = poner(g, P1, TALISMAN, Zone.MANO)
        aliado = poner(g, P1, ALIADO, Zone.MANO)
        activar_dracula(g, muneco)
        self.assertIs(muneco.zona, Zone.ORO_PAGADO)
        self.assertIs(talisman.zona, Zone.CASTILLO)
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 1)
        evento = next(e for e in g.st.log.events
                      if getattr(e, "tipo", "") == "mirar_resuelto")
        self.assertFalse(evento.datos["publica"])
        self.assertEqual(list(evento.destinatarios_privados), [P0])
        self.assertEqual(evento.datos["zona"], "mano")

    def test_c1227_elige_entre_dos_talismanes_o_totems(self):
        g, muneco = con_muneco(1227003)
        totem = poner(g, P1, TOTEM, Zone.MANO)
        otro = poner(g, P1, TALISMAN, Zone.MANO)
        poner(g, P1, ALIADO, Zone.MANO)
        g.aplicar(opcion(g, muneco, 0))
        self.assertTrue(g.elecciones)
        responder_dracula(g, elegir=[otro.uid])
        self.assertIs(otro.zona, Zone.CASTILLO)
        self.assertIs(totem.zona, Zone.MANO)
        self.assertIs(muneco.zona, Zone.ORO_PAGADO)

    def test_c1227_sin_talisman_ni_totem_solo_mira(self):
        g, muneco = con_muneco(1227004)
        aliado = poner(g, P1, ALIADO, Zone.MANO)
        activar_dracula(g, muneco)
        self.assertIs(muneco.zona, Zone.ORO_PAGADO)
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 0)
        self.assertTrue(any(getattr(e, "tipo", "") == "mirar_resuelto"
                            for e in g.st.log.events))
        tipos = [getattr(e, "tipo", "") for e in g.st.log.events]
        self.assertNotIn("mostrar_carta", tipos)
        self.assertNotIn("demostrar_efecto_parcial_barajar", tipos)

    def test_c1227_habilidad_inmune_a_cancelar_y_prevenir(self):
        g, muneco = con_muneco(1227005)
        declaracion = g.habilidades[def_de_dracula(MUNECO).id]["activadas"][0]
        self.assertEqual(
            g._inmunidades_de_habilidad(muneco, declaracion),
            frozenset({"cancelar", "prevenir"}))

    def test_c1227_segunda_habilidad_da_2_permanente_y_una_vez(self):
        g, muneco = con_muneco(1227006)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        base = g.fuerza_efectiva(aliado)
        activar_dracula(g, muneco, 1, aliado.uid)
        self.assertEqual(g.fuerza_efectiva(aliado), base + 2)
        self.assertEqual([a.objetivo for a in activaciones_dracula(g, muneco)],
                         [0])

    def test_c1227_segunda_habilidad_alcanza_a_un_aliado_rival(self):
        g, muneco = con_muneco(1227007)
        aliado = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        base = g.fuerza_efectiva(aliado)
        activar_dracula(g, muneco, 1, aliado.uid)
        self.assertEqual(g.fuerza_efectiva(aliado), base + 2)

    def test_c1227_tras_pagar_no_se_repite_mirar(self):
        g, muneco = con_muneco(1227008)
        poner(g, P1, TOTEM, Zone.MANO)
        activar_dracula(g, muneco)
        self.assertIs(muneco.zona, Zone.ORO_PAGADO)
        self.assertEqual([a.objetivo for a in activaciones_dracula(g, muneco)],
                         [1])


if __name__ == "__main__":
    unittest.main()
