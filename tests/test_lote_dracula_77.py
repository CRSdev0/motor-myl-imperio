"""Lote 77 de la edicion Dracula: #1012 LOCURA DE RENFIELD.

Clausulas:
1. Mira tres cartas del tope de un Castillo y ponlas en la Mano o Destierro de
   su dueno, con reparto libre por carta.
2. Si el oponente puso en juego mas de un Oro en su ultimo turno, puede pagar
   un Oro y Desterrarse del Cementerio para Barajar un Oro oponente.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, activaciones_dracula, activar_dracula,
    colocar_dracula, def_de_dracula, jugar_dracula, neutralizar_dracula,
    partida_dracula, responder_dracula,
)
from myl.engine.actions import Action  # noqa: E402
from myl.engine.elecciones import TipoEleccion  # noqa: E402

P0, P1 = 0, 1
LOCURA = 1012
CARTA_A = 1048
CARTA_B = 1050
CARTA_C = 1152
ORO = 1019


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def resolver_tres(g, destinos):
    """Resuelve las tres ranuras de mano_o_destierro con ``destinos``."""
    for destino in destinos:
        eleccion = g.elecciones[0]
        if eleccion.tipo is TipoEleccion.CARTAS:
            g.aplicar(Action.elegir_cartas([eleccion.candidatos[0]]))
            eleccion = g.elecciones[0]
        g.aplicar(Action.elegir_opcion(destino))


class LocuraDeRenfield1012(PlantillaDracula):
    def test_c1012_entrada_del_catalogo(self):
        e = self.assert_entrada(LOCURA, completo_carta=True)
        resolucion = e["resolucion_talisman"]
        self.assertEqual(resolucion["elige"], 1)
        self.assertEqual([m["id"] for m in resolucion["modos_declaracion"]],
                         ["castillo_propio", "castillo_rival"])
        for modo, lado in zip(resolucion["modos_declaracion"], ("propio", "rival")):
            mirar = modo["programa"][0]["params"]
            self.assertEqual(mirar["n"], 3)
            self.assertEqual(mirar["zona"], "castillo")
            self.assertEqual(mirar["de"], lado)
            self.assertEqual(mirar["destinos"], ["mano_o_destierro"] * 3)
        (act,) = e["activadas"]
        self.assertEqual(act["zona"], "cementerio")
        self.assertEqual(act["coste"], {
            "tipo": "accion", "accion": "desterrar",
            "fuente": True, "oro": 1,
        })
        self.assertEqual(act["condiciones"], [
            {"tipo": "historial", "turno": "anterior_propio",
             "jugador": "rival", "evento": "entrada",
             "tipo_carta": "oro", "min": 2},
            {"tipo": "controlas_al_menos", "de": "oro",
             "jugador": "rival", "n": 1, "filtro": {"tipo": "oro"}},
        ])
        (oro_rival,) = act["objetivos_declaracion"]
        self.assertEqual(oro_rival, {
            "clave": "renfield_oro_rival", "clase": "carta",
            "zonas": ["reserva_oro", "oro_pagado"], "de": "rival",
            "filtro": "oro", "n": 1, "minimo": 1,
        })
        self.assertEqual(act["programa"][0]["v"], "barajar")
        self.assertEqual(act["programa"][0]["params"],
                         {"carta": {"ref": "renfield_oro_rival"}})

    def test_c1012_mira_tres_del_castillo_rival_reparto_libre(self):
        g = partida_dracula(1012001)
        locura = colocar_dracula(g, P0, LOCURA, Zone.MANO)
        g.registrar_habilidades_de(locura)
        for numero in (CARTA_A, CARTA_B, CARTA_C, 1042):
            poner(g, P1, numero, Zone.CASTILLO)
        jugar_dracula(g, locura)
        g.aplicar(Action.elegir_opcion("castillo_rival"))
        if g.elecciones[0].tipo is TipoEleccion.RESPUESTA:
            while g.elecciones and g.elecciones[0].tipo is TipoEleccion.RESPUESTA:
                g.aplicar(Action.no_responder())
        resolver_tres(g, ["destierro", "destierro", "mano"])
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 2)
        self.assertEqual(len(g.state.jugadores[P1].mano), 1)
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 1)

    def test_c1012_mira_tres_del_castillo_propio_todos_al_destierro(self):
        g = partida_dracula(1012002)
        locura = colocar_dracula(g, P0, LOCURA, Zone.MANO)
        g.registrar_habilidades_de(locura)
        for numero in (CARTA_A, CARTA_B, CARTA_C, 1042):
            poner(g, P0, numero, Zone.CASTILLO)
        jugar_dracula(g, locura)
        g.aplicar(Action.elegir_opcion("castillo_propio"))
        if g.elecciones[0].tipo is TipoEleccion.RESPUESTA:
            while g.elecciones and g.elecciones[0].tipo is TipoEleccion.RESPUESTA:
                g.aplicar(Action.no_responder())
        resolver_tres(g, ["destierro"] * 3)
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P0].destierro), 3)
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 1)

    def _con_activada(self, seed, *, historial=2, oro_rival=True,
                     en_cementerio=True, turno_historial=None):
        g = partida_dracula(seed)
        zona = Zone.CEMENTERIO if en_cementerio else Zone.MANO
        locura = colocar_dracula(g, P0, LOCURA, zona)
        g.registrar_habilidades_de(locura)
        oro = None
        if oro_rival:
            oro = poner(g, P1, ORO, Zone.RESERVA_ORO)
        turno_registro = 1 if turno_historial is None else turno_historial
        if historial:
            g.state.turno = turno_registro
            g.state.turno_de = 1
            g.state.activo = 1
            g.state.inactivo = 0
            g.state.registrar_historial(
                P1, "entrada", tipo_carta="oro", cantidad=historial)
        g.state.turno = (2 if turno_historial is None else turno_historial)
        g.state.turno_de = 0
        g.state.activo = 0
        g.state.inactivo = 1
        g.state.oro_de_prueba(P0)
        return g, locura, oro

    def test_c1012_activada_paga_desterrar_y_baraja_oro_rival(self):
        g, locura, oro = self._con_activada(1012003)
        self.assertEqual(len(activaciones_dracula(g, locura)), 1)
        activar_dracula(g, locura)
        self.assertIs(locura.zona, Zone.DESTIERRO)
        self.assertIs(oro.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 1)
        self.assertEqual(g.state.jugadores[P0].reserva_oro, [])

    def test_c1012_no_se_ofrece_con_un_solo_oro_el_turno_anterior(self):
        g, locura, _oro = self._con_activada(1012004, historial=1)
        self.assertEqual(activaciones_dracula(g, locura), [])

    def test_c1012_no_se_ofrece_sin_oro_oponente(self):
        g, locura, _oro = self._con_activada(1012005, oro_rival=False)
        self.assertEqual(activaciones_dracula(g, locura), [])

    def test_c1012_no_se_ofrece_si_no_esta_en_el_cementerio(self):
        g, locura, _oro = self._con_activada(
            1012006, en_cementerio=False)
        self.assertEqual(activaciones_dracula(g, locura), [])

    def test_c1012_no_cuenta_los_oros_puestos_en_el_turno_actual(self):
        g, locura, _oro = self._con_activada(
            1012007, historial=2, turno_historial=2)
        self.assertEqual(activaciones_dracula(g, locura), [])


if __name__ == "__main__":
    unittest.main()
