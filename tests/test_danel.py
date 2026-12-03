"""F4 D.TRIGMOV/D.KWTEMP: #070 Danel.

Un test por cláusula:

* al entrar, cada jugador Descarta una carta; si la descartada es un Arma, Robas
  una carta;
* una vez por turno, un Aliado con Arma gana Furia e Imbloqueable;
* los Talismanes puestos en el Cementerio este turno no tienen habilidad.

Interpretación de IA (EDE), no ruling oficial. AMB-110.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida, relleno,
)

from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import keywords_efectivas  # noqa: E402
from myl.engine.keywords import KW_FURIA, KW_IMBLOQUEABLE  # noqa: E402

P0, P1 = 0, 1
DANEL = 70
ARMA = 264          # Arma de coste 2
ALIADO = 158        # Aliado de coste 1
TALISMAN = 199      # Voces de Hielo: activada desde el Cementerio
OTRO_TALISMAN = 106


def montar(seed):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def resolver(g, limite=10):
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
            continue
        if e.parametro == "declaracion_disparadores":
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
            continue
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
            continue
        g.aplicar(Action.elegir_cartas(
            tuple(e.candidatos[:max(e.minimo, 0)])))


def jugar_danel(g):
    danel = colocar(g, P0, DANEL, Zone.MANO)
    g.state.oro_de_prueba(P0)
    g.aplicar(Action.jugar(danel.uid))
    resolver(g)
    return danel


class Danel070(PlantillaCartas):
    def test_c070_entrada_del_catalogo(self):
        e = self.assert_entrada(DANEL, completo_carta=True)
        etb = e["programa"][0]
        self.assertEqual(etb["evento"], "etb")
        descarte = next(p for p in etb["pasos"] if p.get("v") == "descartar")
        self.assertEqual(descarte["params"]["a"], "cada_jugador")
        act = e["activadas"][0]
        self.assertTrue(act["una_vez_por_turno"])
        self.assertEqual(act["objetivos_declaracion"][0]["filtro"],
                         "portando_arma")
        self.assertEqual(act["programa"][-1]["v"],
                         "sin_habilidad_en_cementerio")

    def test_c070_etb_cada_jugador_descarta_una(self):
        g = montar(2701)
        mia = colocar(g, P0, ALIADO, Zone.MANO)
        suya = colocar(g, P1, ALIADO, Zone.MANO)
        jugar_danel(g)
        self.assertIs(mia.zona, Zone.CEMENTERIO)
        self.assertIs(suya.zona, Zone.CEMENTERIO)

    def test_c070_si_descartas_arma_robas_una(self):
        g = montar(2702)
        colocar(g, P0, ARMA, Zone.MANO)
        colocar(g, P1, ALIADO, Zone.MANO)
        mano = len(g.state.jugadores[P0].mano)
        jugar_danel(g)
        # +1 (Danel) -1 (jugado) -1 (Arma) +1 (robo por Arma)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano)

    def test_c070_si_no_descartas_arma_no_robas(self):
        g = montar(2703)
        colocar(g, P0, ALIADO, Zone.MANO)
        colocar(g, P1, ALIADO, Zone.MANO)
        mano = len(g.state.jugadores[P0].mano)
        jugar_danel(g)
        # +1 (Danel) -1 (jugado) -1 (Aliado), sin robo
        self.assertEqual(len(g.state.jugadores[P0].mano), mano - 1)

    def test_c070_activada_da_furia_e_imbloqueable_a_un_aliado_con_arma(self):
        g = montar(2704)
        danel = colocar(g, P0, DANEL, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(danel)
        portador = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = colocar(g, P0, ARMA, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        acts = [a for a in g.acciones_legales(P0) if a.uid == danel.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        resolver(g)
        self.assertTrue(keywords_efectivas(portador) & KW_FURIA)
        self.assertTrue(keywords_efectivas(portador) & KW_IMBLOQUEABLE)

    def test_c070_no_se_ofrece_sin_aliado_con_arma(self):
        g = montar(2705)
        danel = colocar(g, P0, DANEL, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(danel)
        colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)   # sin Arma
        self.assertEqual([a for a in g.acciones_legales(P0)
                          if a.uid == danel.uid], [])

    def test_c070_los_talismanes_en_el_cementerio_quedan_sin_habilidad(self):
        g = montar(2706)
        danel = colocar(g, P0, DANEL, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(danel)
        portador = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = colocar(g, P0, ARMA, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        talisman = colocar(g, P1, TALISMAN, Zone.CEMENTERIO)
        g.registrar_habilidades_de(talisman)
        self.assertFalse(C.silenciada(g, talisman))
        g.aplicar([a for a in g.acciones_legales(P0)
                   if a.uid == danel.uid][0])
        resolver(g)
        self.assertTrue(C.silenciada(g, talisman))

    def test_c070_la_regla_caduca_al_cambiar_de_turno(self):
        g = montar(2707)
        danel = colocar(g, P0, DANEL, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(danel)
        portador = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = colocar(g, P0, ARMA, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        talisman = colocar(g, P1, TALISMAN, Zone.CEMENTERIO)
        g.registrar_habilidades_de(talisman)
        g.aplicar([a for a in g.acciones_legales(P0)
                   if a.uid == danel.uid][0])
        resolver(g)
        g.state.turno += 1
        self.assertFalse(C.silenciada(g, talisman))


if __name__ == "__main__":
    unittest.main()
