"""Lote 96 de la edicion Dracula: #1206 RETRATO DE LA CONDESA.

Clausulas:
1. Cuando entra en juego, busca un Oro en tu Castillo y ponlo en tu mano.
2. Los jugadores no pueden ganar el control de cartas de las que no sean dueno.
3. Para afectarte tu oponente debe Desterrar una carta del tope de su Castillo
   (pago obligatorio de un coste de Desterrar desde Castillo; si no puede
   pagarlo, no puede afectar al controlador).
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, Zone, activar_dracula, colocar_dracula,
    def_de_dracula, jugar_dracula, neutralizar_dracula, partida_dracula,
    poner_oro_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import efectos as E  # noqa: E402

P0, P1 = 0, 1
RETRATO = 1206
ORO = 1087                 # Ajo Protector: Oro con habilidad
ALIADO = 1152
ALIADO_2 = 1050
BARON = 1199               # ETB: el oponente Bota por la Fuerza del Aliado


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona, controlador=controlador)


def fixture(g, jugador, numero, pasos):
    """Coloca una carta con un programa ETB sintetico (pruebas del hook)."""
    d = def_de_dracula(numero)
    g.habilidades[d.id] = {
        "programa": [{"evento": "etb", "clave": "t:fx",
                      "op": "secuencia", "pasos": pasos}]
    }
    inst = colocar_dracula(g, jugador, numero, Zone.MANO)
    g.registrar_habilidades_de(inst)
    return inst


def montar(seed):
    g = partida_dracula(seed)
    retrato = colocar_dracula(g, P0, RETRATO, Zone.RESERVA_ORO)
    g.registrar_habilidades_de(retrato)
    return g, retrato


def baron_bota(g, controlador, victima, seed):
    """Juega Baron desde la Mano de ``controlador`` y devuelve el Castillo de
    ``victima`` tras su ETB (Bota por la Fuerza del Aliado elegido)."""
    baron = colocar_dracula(g, controlador, BARON, Zone.MANO)
    g.registrar_habilidades_de(baron)
    aliado = poner(g, controlador, ALIADO, Zone.LINEA_DEFENSA)
    relleno_dracula(g, victima, Zone.CASTILLO, 6)
    jugar_dracula(g, baron)
    responder_dracula(g, elegir=[aliado.uid])
    return len(g.state.jugadores[victima].castillo)


class RetratoDeLaCondesa1206(PlantillaDracula):
    def test_c1206_entrada_del_catalogo(self):
        e = self.assert_entrada(RETRATO, completo_carta=True)
        (etb,) = e["programa"]
        self.assertEqual(etb["evento"], "etb")
        (busca,) = etb["pasos"]
        self.assertEqual(busca["v"], "buscar")
        self.assertEqual(busca["params"]["n"], 1)
        self.assertEqual(busca["params"]["castillo"], "propio")
        self.assertEqual(busca["params"]["destino"], "mano")
        self.assertEqual(busca["params"]["filtro"], "oro")
        control, proteccion = e["restricciones"]
        self.assertEqual(control["objetivo"], "jugador")
        self.assertEqual(control["prohibe"], "ganar_control")
        self.assertEqual(control["alcance"], "ambos")
        self.assertEqual(proteccion["objetivo"], "jugador")
        self.assertEqual(proteccion["prohibe"], "ser_afectado")
        self.assertEqual(proteccion["alcance"], "controlador")
        self.assertEqual(proteccion["escape"],
                         {"accion": "desterrar", "desde": "castillo",
                          "posicion": "tope", "n": 1})

    def test_c1206_etb_busca_un_oro_del_castillo(self):
        g = partida_dracula(1206001)
        retrato = colocar_dracula(g, P0, RETRATO, Zone.MANO)
        g.registrar_habilidades_de(retrato)
        oro = colocar_dracula(g, P0, ORO, Zone.CASTILLO)
        poner_oro_dracula(g, retrato)
        responder_dracula(g, elegir=[oro.uid])
        self.assertIs(oro.zona, Zone.MANO)
        self.assertIn(oro.uid, [c.uid for c in g.state.jugadores[P0].mano])

    def test_c1206_etb_sin_oro_no_abre_ventana(self):
        g = partida_dracula(1206002)
        retrato = colocar_dracula(g, P0, RETRATO, Zone.MANO)
        g.registrar_habilidades_de(retrato)
        poner_oro_dracula(g, retrato)
        self.assertEqual(g.elecciones, [])
        self.assertEqual(g.state.jugadores[P0].mano, [])

    def test_c1206_no_se_gana_el_control_de_cartas_ajenas(self):
        g, retrato = montar(1206003)
        ajena = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        self.assertTrue(g.prohibe_ganar_control(ajena, P0)[0])
        self.assertEqual(E.ganar_control(g, P0, carta=ajena.uid), [])
        self.assertEqual(ajena.controller, P1)
        propia = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        self.assertFalse(g.prohibe_ganar_control(propia, P0)[0])

    def test_c1206_la_restriccion_de_control_cesa_al_salir(self):
        g, retrato = montar(1206004)
        ajena = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        self.assertTrue(g.prohibe_ganar_control(ajena, P0)[0])
        g.state.mover(retrato, Zone.CEMENTERIO, razon="prueba")
        self.assertFalse(g.prohibe_ganar_control(ajena, P0)[0])

    def test_c1206_protege_al_controlador_del_botar_oponente(self):
        g, retrato = montar(1206005)
        self.assertEqual(baron_bota(g, P1, P0, 1206005), 6)

    def test_c1206_sin_retrato_el_botar_oponente_se_resuelve(self):
        g = partida_dracula(1206006)
        self.assertEqual(baron_bota(g, P1, P0, 1206006), 4)

    def test_c1206_la_proteccion_cesa_al_salir(self):
        g, retrato = montar(1206007)
        g.state.mover(retrato, Zone.CEMENTERIO, razon="prueba")
        self.assertEqual(baron_bota(g, P1, P0, 1206007), 4)

    def test_c1206_no_protege_al_oponente(self):
        g, retrato = montar(1206008)
        self.assertEqual(baron_bota(g, P0, P1, 1206008), 4)

    def test_c1206_no_bloquea_los_efectos_propios(self):
        g, retrato = montar(1206009)
        ajo = colocar_dracula(g, P0, ORO, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(ajo)
        relleno_dracula(g, P0, Zone.CASTILLO, 6)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        activar_dracula(g, ajo)
        self.assertLess(len(g.state.jugadores[P0].castillo), 6)

    def test_c1206_etb_solo_ofrece_oros_y_mueve_uno(self):
        g = partida_dracula(1206010)
        retrato = colocar_dracula(g, P0, RETRATO, Zone.MANO)
        g.registrar_habilidades_de(retrato)
        o1 = colocar_dracula(g, P0, ORO, Zone.CASTILLO)
        o2 = colocar_dracula(g, P0, ORO, Zone.CASTILLO)
        no_oro = colocar_dracula(g, P0, ALIADO, Zone.CASTILLO)
        poner_oro_dracula(g, retrato)
        (eleccion,) = g.elecciones
        self.assertEqual(set(eleccion.candidatos), {o1.uid, o2.uid})
        responder_dracula(g, elegir=[o1.uid])
        self.assertIn(o1.uid, [c.uid for c in g.state.jugadores[P0].mano])
        self.assertIs(o2.zona, Zone.CASTILLO)
        self.assertIs(no_oro.zona, Zone.CASTILLO)

    def test_c1206_etb_admite_fallar_voluntariamente(self):
        g = partida_dracula(1206011)
        retrato = colocar_dracula(g, P0, RETRATO, Zone.MANO)
        g.registrar_habilidades_de(retrato)
        oro = colocar_dracula(g, P0, ORO, Zone.CASTILLO)
        poner_oro_dracula(g, retrato)
        responder_dracula(g, vaciar=True)
        self.assertIs(oro.zona, Zone.CASTILLO)
        self.assertEqual(g.state.jugadores[P0].mano, [])

    def test_c1206_recuperar_una_carta_propia_si_se_permite(self):
        g, retrato = montar(1206012)
        propia = colocar_dracula(
            g, P0, ALIADO, Zone.LINEA_DEFENSA, controlador=P1)
        self.assertEqual(E.ganar_control(g, P0, carta=propia.uid), [propia.uid])
        self.assertEqual(propia.controller, P0)

    def test_c1206_intercambio_de_ajenas_se_deniega(self):
        g, retrato = montar(1206013)
        a = colocar_dracula(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        b = colocar_dracula(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        self.assertEqual(
            E.intercambiar_control(g, P0, carta=a.uid, otra=b.uid), [])
        self.assertEqual((a.controller, b.controller), (P1, P1))

    def test_c1206_protege_del_descarte_forzado(self):
        g, retrato = montar(1206014)
        poner(g, P0, ALIADO, Zone.MANO)
        f = fixture(g, P1, 1060, [{"v": "descartar",
                                   "params": {"n": 1, "a": "rival"}}])
        jugar_dracula(g, f)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)

    def test_c1206_protege_del_robo_forzado(self):
        g, retrato = montar(1206015)
        poner(g, P0, ALIADO, Zone.MANO)
        relleno_dracula(g, P0, Zone.CASTILLO, 6)
        f = fixture(g, P1, 1060, [{"v": "robar",
                                   "params": {"n": 1, "a": "rival"}}])
        jugar_dracula(g, f)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)

    def test_c1206_protege_de_mirar_la_mano(self):
        g, retrato = montar(1206016)
        poner(g, P0, ALIADO, Zone.MANO)
        f = fixture(g, P1, 1060, [{"v": "mirar",
                                   "params": {"n": 1, "zona": "mano",
                                              "de": "rival"}}])
        jugar_dracula(g, f)
        self.assertEqual(g.elecciones, [])
        self.assertIn("proteccion_jugador_aplicada",
                      [e.tipo for e in g.st.log.events])

    def test_c1206_desterrar_cada_jugador_protege_solo_al_rival(self):
        g, retrato = montar(1206017)
        poner(g, P0, ALIADO, Zone.MANO)
        poner(g, P1, ALIADO_2, Zone.MANO)
        f = fixture(g, P1, 1060, [{"v": "desterrar",
                                   "params": {"n": 1, "cada_jugador": True,
                                              "zonas": ["mano"]}}])
        jugar_dracula(g, f)
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)
        self.assertEqual(len(g.state.jugadores[P1].mano), 0)

    def test_c1206_la_proteccion_no_bloquea_destruir_cartas(self):
        g, retrato = montar(1206018)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        f = fixture(g, P1, 1060, [{"v": "destruir",
                                   "params": {"carta": aliado.uid}}])
        jugar_dracula(g, f)
        responder_dracula(g)
        self.assertIs(aliado.zona, Zone.CEMENTERIO)

    def test_c1206_en_oro_pagado_sigue_protegiendo(self):
        g, retrato = montar(1206019)
        g.state.mover(retrato, Zone.ORO_PAGADO, razon="prueba")
        self.assertEqual(baron_bota(g, P1, P0, 1206019), 6)

    def test_c1206_en_la_mano_no_protege(self):
        g, retrato = montar(1206020)
        g.state.mover(retrato, Zone.MANO, razon="prueba")
        self.assertEqual(baron_bota(g, P1, P0, 1206020), 4)

    def test_c1206_dos_retratos_protegen_a_su_controlador(self):
        g, r0 = montar(1206021)
        r1 = colocar_dracula(g, P1, RETRATO, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(r1)
        f = fixture(g, P1, 1060, [{"v": "botar",
                                   "params": {"n": 1, "a": "cada_jugador"}}])
        relleno_dracula(g, P0, Zone.CASTILLO, 6)
        relleno_dracula(g, P1, Zone.CASTILLO, 6)
        jugar_dracula(g, f)
        responder_dracula(g)
        # P1 paga el peaje del Retrato de P0 (1 del tope de su Castillo) y
        # despues su propio efecto le Bota 1: 6 - 1 - 1 = 4.
        self.assertEqual(len(g.state.jugadores[P0].castillo), 5)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 4)

    def test_c1206_salida_del_dhampir_atribuye_al_controlador_correcto(self):
        g, retrato = montar(1206022)
        dhampir = colocar_dracula(g, P0, 1181, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(dhampir)
        f = fixture(g, P1, 1060, [{"v": "destruir",
                                   "params": {"carta": dhampir.uid}}])
        relleno_dracula(g, P0, Zone.CASTILLO, 6)
        relleno_dracula(g, P1, Zone.CASTILLO, 6)
        jugar_dracula(g, f)
        responder_dracula(g)
        self.assertIs(dhampir.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 3)


if __name__ == "__main__":
    unittest.main()
