"""Lote 97 de la edicion Dracula: #1042 LOS ALTOS SOLOMONARI.

Clausulas:
1. Cuando entra en juego, genera un Oro para jugar o utilizar habilidades de
   Aliados o Totem.
2. Cuando salga del juego, busca un Totem en tu Castillo y ponlo en tu mano o
   Destierro.
3. Tus demas Aliados y Totem no pueden ser convertidos ni cambiar de
   controlador.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, activaciones_dracula,
    activar_dracula, colocar_dracula, def_de_dracula, jugar_dracula,
    neutralizar_dracula, partida_dracula, relleno_dracula,
    responder_dracula, responder_dracula,
)
from myl.engine import GameError  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402

P0, P1 = 0, 1
SOLOMONARI = 1042
ALIADO = 1152
TOTEM = 1084
TOTEM_2 = 1017


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona, controlador=controlador)


def montar(seed):
    g = partida_dracula(seed)
    solomonari = colocar_dracula(g, P0, SOLOMONARI, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(solomonari)
    return g, solomonari


def salir(g, inst, controlador=P0):
    g.state.mover(inst, Zone.CEMENTERIO, razon="prueba")
    g.disparar_salidas_lote(
        [{"inst": inst, "razon": "prueba", "controlador_previo": controlador}])


class LosAltosSolomonari1042(PlantillaDracula):
    def test_c1042_entrada_del_catalogo(self):
        e = self.assert_entrada(SOLOMONARI, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "salida"])
        etb, salida = e["programa"]
        (generar,) = etb["pasos"]
        self.assertEqual(generar["v"], "generar_oro")
        self.assertEqual(generar["params"]["n"], 1)
        self.assertEqual(generar["params"]["restriccion"]["tipos"],
                         ["Aliados", "Tótems"])
        (elegir,) = salida["pasos"]
        self.assertEqual(elegir["op"], "elegir_entre")
        opciones = {o["clave"]: o for o in elegir["opciones"]}
        self.assertEqual(set(opciones), {"mano", "destierro"})
        for opcion in opciones.values():
            (busca,) = opcion["pasos"]
            self.assertEqual(busca["v"], "buscar")
            self.assertEqual(busca["params"]["castillo"], "propio")
            self.assertEqual(busca["params"]["filtro"], "totem")
        self.assertEqual(opciones["mano"]["pasos"][0]["params"]["destino"],
                         "mano")
        self.assertEqual(opciones["destierro"]["pasos"][0]["params"]["destino"],
                         "destierro")
        self.assertEqual(len(e["restricciones"]), 4)
        claves = {(r["objetivo"], r["prohibe"]) for r in e["restricciones"]}
        self.assertEqual(claves, {
            ("aliado", "ser_convertido"), ("aliado", "ganar_control"),
            ("totem", "ser_convertido"), ("totem", "ganar_control"),
        })
        for r in e["restricciones"]:
            self.assertEqual(r["alcance"], "controlador")
            self.assertTrue(r["excluye_fuente"])

    def test_c1042_salida_busca_totem_a_la_mano(self):
        g, solomonari = montar(1042001)
        totem = colocar_dracula(g, P0, TOTEM, Zone.CASTILLO)
        salir(g, solomonari)
        responder_dracula(g, opcion="mano")
        self.assertIs(totem.zona, Zone.MANO)
        self.assertIn(totem.uid, [c.uid for c in g.state.jugadores[P0].mano])

    def test_c1042_salida_busca_totem_al_destierro(self):
        g, solomonari = montar(1042002)
        totem = colocar_dracula(g, P0, TOTEM, Zone.CASTILLO)
        salir(g, solomonari)
        responder_dracula(g, opcion="destierro")
        self.assertIs(totem.zona, Zone.DESTIERRO)

    def test_c1042_salida_solo_ofrece_totems(self):
        g, solomonari = montar(1042003)
        aliado = colocar_dracula(g, P0, ALIADO, Zone.CASTILLO)
        totem = colocar_dracula(g, P0, TOTEM_2, Zone.CASTILLO)
        salir(g, solomonari)
        responder_dracula(g, opcion="mano", elegir=[totem.uid])
        self.assertIs(totem.zona, Zone.MANO)
        self.assertIs(aliado.zona, Zone.CASTILLO)

    def test_c1042_protege_a_los_demas_aliados_y_totems(self):
        g, solomonari = montar(1042004)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        totem = poner(g, P0, TOTEM, Zone.LINEA_APOYO)
        rival = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        self.assertTrue(C.prohibido_por_verbo(
            g, aliado, "ser_convertido"))
        self.assertTrue(C.prohibido_por_verbo(
            g, totem, "ser_convertido"))
        self.assertFalse(C.prohibido_por_verbo(
            g, solomonari, "ser_convertido"))
        self.assertFalse(C.prohibido_por_verbo(
            g, rival, "ser_convertido"))

    def test_c1042_protege_a_los_demas_del_cambio_de_control(self):
        g, solomonari = montar(1042005)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        totem = poner(g, P0, TOTEM, Zone.LINEA_APOYO)
        rival = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        self.assertTrue(g.prohibe_ganar_control(aliado, P1)[0])
        self.assertTrue(g.prohibe_ganar_control(totem, P1)[0])
        self.assertFalse(g.prohibe_ganar_control(solomonari, P1)[0])
        self.assertFalse(g.prohibe_ganar_control(rival, P0)[0])

    def test_c1042_la_proteccion_cesa_al_salir(self):
        g, solomonari = montar(1042006)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        self.assertTrue(C.prohibido_por_verbo(
            g, aliado, "ser_convertido"))
        g.state.mover(solomonari, Zone.CEMENTERIO, razon="prueba")
        self.assertFalse(C.prohibido_por_verbo(
            g, aliado, "ser_convertido"))

    def test_c1042_etb_genera_oro_para_jugar_aliados_o_totems(self):
        g = partida_dracula(1042007)
        solomonari = colocar_dracula(g, P0, SOLOMONARI, Zone.MANO)
        g.registrar_habilidades_de(solomonari)
        aliado = colocar_dracula(g, P0, 1039, Zone.MANO)   # Aliado coste 1
        jugar_dracula(g, solomonari)
        creditos = g.state.jugadores[P0].creditos_oro_virtual
        self.assertEqual(
            [(c.restriccion.accion, c.restriccion.tipos) for c in creditos],
            [("jugar_o_activar", ("Aliados", "Tótems"))])
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.jugar(aliado.uid))
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.state.jugadores[P0].creditos_oro_virtual, [])

    def test_c1042_el_oro_no_paga_otros_tipos(self):
        g = partida_dracula(1042008)
        solomonari = colocar_dracula(g, P0, SOLOMONARI, Zone.MANO)
        g.registrar_habilidades_de(solomonari)
        talisman = colocar_dracula(g, P0, 1044, Zone.MANO)  # Talisman coste 1
        jugar_dracula(g, solomonari)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(talisman.uid))
        self.assertIs(talisman.zona, Zone.MANO)

    def test_c1042_el_oro_paga_activar_un_totem(self):
        g = partida_dracula(1042009)
        solomonari = colocar_dracula(g, P0, SOLOMONARI, Zone.MANO)
        g.registrar_habilidades_de(solomonari)
        jugar_dracula(g, solomonari)
        totem = colocar_dracula(g, P0, 1033, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(totem)
        relleno_dracula(g, P1, Zone.CASTILLO, 6)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(len(activaciones_dracula(g, totem)), 3)
        activar_dracula(g, totem, indice=2)   # Bota cinco
        self.assertEqual(len(g.state.jugadores[P1].castillo), 1)
        self.assertEqual(g.state.jugadores[P0].creditos_oro_virtual, [])

    def test_c1042_el_oro_no_paga_activar_otros_tipos(self):
        g = partida_dracula(1042010)
        solomonari = colocar_dracula(g, P0, SOLOMONARI, Zone.MANO)
        g.registrar_habilidades_de(solomonari)
        jugar_dracula(g, solomonari)
        mortaja = colocar_dracula(g, P0, 1100, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(mortaja)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(activaciones_dracula(g, mortaja), [])

    def test_c1042_credito_jugar_carta_no_paga_activacion(self):
        g = partida_dracula(1042011)
        totem = colocar_dracula(g, P0, 1033, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(totem)
        E.generar_oro(
            g, P0, n=1,
            restriccion={"accion": "jugar_carta", "tipos": ["Tótems"]})
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(activaciones_dracula(g, totem), [])


if __name__ == "__main__":
    unittest.main()
