"""F4 D.CONVERTIR: #075 Valefor.

Un test por cláusula:

* Furia (impresa);
* cuando haga daño de combate, se convierte en un Oro **de nombre Azi** hasta tu
  próximo turno, con la habilidad concedida «En tu Fase Final, Baraja una carta
  de un Cementerio», y se mueve a tu Oro Pagado;
* al expirar la conversión recupera su tipo y su nombre impreso.

Interpretación de IA (EDE), no ruling oficial. AMB-108.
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
from test_combate_eventos import preparar as preparar_combate  # noqa: E402

from myl.engine.cards import CardType  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
VALEFOR = 75
ALIADO = 158
ORO = 212


def montar(seed):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 12)
    relleno(g, P1, Zone.CASTILLO, 12)
    valefor = colocar(g, P0, VALEFOR, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(valefor)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g, valefor


def golpear(g, valefor):
    preparar_combate(g, valefor)
    g._asignar_dano()
    responder(g)


class Valefor075(PlantillaCartas):
    def test_c075_entrada_del_catalogo(self):
        e = self.assert_entrada(VALEFOR, completo_carta=False)
        # Incompleta: falta la rama «o mira tres cartas del tope de tu
        # Castillo, pon una carta en tu mano y otra en tu Cementerio».
        self.assertTrue(e.get("pendiente"))
        disparo = e["programa"][0]
        self.assertEqual(disparo["evento"], "dano_combate")
        params = disparo["pasos"][0]["params"]
        self.assertEqual((params["a"], params["nombre"], params["zona"]),
                         ("oro", "Azi", "oro_pagado"))
        self.assertEqual(params["duracion"], "proximo_turno")
        concedida = params["habilidad"]
        self.assertEqual(concedida["programa"][0]["evento"], "fase_final")

    def test_c075_tiene_furia_impresa(self):
        g, valefor = montar(2501)
        flags = g.db.get(valefor.def_id).texto_flags
        self.assertTrue(flags & KW_FURIA)

    def test_c075_al_hacer_dano_se_convierte_en_azi_en_oro_pagado(self):
        g, valefor = montar(2502)
        golpear(g, valefor)
        self.assertIs(g.state.tipo_efectivo(valefor), CardType.ORO)
        self.assertIs(valefor.zona, Zone.ORO_PAGADO)
        self.assertEqual(g.state.nombre_de(valefor), "Azi")

    def test_c075_la_habilidad_concedida_baraja_en_la_fase_final(self):
        g, valefor = montar(2503)
        golpear(g, valefor)
        colocar(g, P1, ALIADO, Zone.CEMENTERIO)
        cem = len(g.state.jugadores[P1].cementerio)
        g.state.tp = TP.INICIO_FASE_FINAL
        g.auto_avanzar()
        if g.elecciones and g.elecciones[0].parametro == "declaracion_disparadores":
            g.aplicar(Action.elegir_cartas(tuple(g.elecciones[0].candidatos)))
        e = g.elecciones[0]
        self.assertTrue(e.clave.startswith("barajar:0:cementerio"))
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:1])))
        responder(g)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), cem - 1)

    def test_c075_al_expirar_recupera_tipo_y_nombre(self):
        g, valefor = montar(2504)
        golpear(g, valefor)
        g.state.expirar_efectos_comienzo_turno(P0)
        self.assertIs(g.state.tipo_efectivo(valefor), CardType.ALIADO)
        self.assertEqual(g.state.nombre_de(valefor), "Valefor")
        self.assertIs(valefor.zona, Zone.LINEA_DEFENSA)

    def test_c075_sin_dano_no_se_convierte(self):
        g, valefor = montar(2505)
        self.assertIs(g.state.tipo_efectivo(valefor), CardType.ALIADO)
        self.assertIs(valefor.zona, Zone.LINEA_DEFENSA)


if __name__ == "__main__":
    unittest.main()
