"""Lote 127 de la edicion Dracula: #1206 RETRATO DE LA CONDESA y #1201
BAOBHAN-SITH.

Clausulas de #1206:
1. Cuando entra en juego, busca un Oro en tu Castillo y ponlo en tu mano.
2. Los jugadores no pueden ganar el control de cartas de las que no sean dueño.
3. Para afectarte tu oponente debe Desterrar una carta del tope de su Castillo.

Clausulas de #1201:
1. Cuando entra en juego, nombra un tipo de carta que no sea Aliado.
2. Hasta tu proximo turno, para jugar una carta de ese tipo se debe Desterrar
   una carta de la mano.
3. Los Aliados oponentes de Fuerza menor a este Aliado no pueden utilizar
   habilidades activadas.

La clausula 3 de #1206 y la 2 de #1201 comparten el peaje generalizado
``escape``: Desterrar desde el tope del Castillo o desde la Mano.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    CardType, PlantillaDracula, Zone, colocar_dracula, def_de_dracula,
    eventos_dracula, jugar_dracula, neutralizar_dracula, partida_dracula,
    relleno_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine import GameError  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
RETRATO = 1206
BAOBHAN = 1201
ALIADO = 1152
ARMA = 1080                 # Kukri, coste 1
ARMA_2 = 1081               # Diabolista de Ebano, coste 1
TOTEM = 1048                # Abadia de Carfax, coste 1
FUERZA1 = 1109              # Plaga de Ratas, Aliado con activada
FUERZA2 = 1038              # Angel Barachiel, Aliado con activada
ORO = 1087                  # Ajo Protector


def base(seed: int, *, pad: bool = False):
    g = partida_dracula(seed)
    for j in (P0, P1):
        for z in Zone:
            g.state.jugadores[j].zona(z).clear()
    g.state.turno = 5
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False
    if pad:
        relleno_dracula(g, P0, Zone.CASTILLO, 6, tipo=CardType.ORO)
        relleno_dracula(g, P1, Zone.CASTILLO, 6, tipo=CardType.ORO)
    return g


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona,
                           controlador=controlador)


def en_mano(g, jugador, numero, n=1):
    out = []
    for _ in range(n):
        out.append(poner(g, jugador, numero, Zone.MANO))
    return out


def fixture(g, jugador, numero, pasos):
    """Carta con un programa ETB sintetico para probar el punto de proteccion."""
    d = def_de_dracula(numero)
    g.habilidades[d.id] = {
        "programa": [{"evento": "etb", "clave": "t:fx",
                      "op": "secuencia", "pasos": pasos}]
    }
    inst = colocar_dracula(g, jugador, numero, Zone.MANO)
    g.registrar_habilidades_de(inst)
    return inst


def montar_retrato(g):
    retrato = colocar_dracula(g, P0, RETRATO, Zone.RESERVA_ORO)
    g.registrar_habilidades_de(retrato)
    return retrato


def jugar_baobhan(g, opcion="Arma"):
    b = colocar_dracula(g, P0, BAOBHAN, Zone.MANO)
    jugar_dracula(g, b)
    responder_dracula(g, opcion=opcion)
    return b


class Retrato1206(PlantillaDracula):
    # --- catalogo / clausula 1 ---------------------------------------
    def test_c1206_entrada_del_catalogo(self):
        e = self.assert_entrada(RETRATO, completo_carta=True)
        (etb,) = e["programa"]
        self.assertEqual(etb["evento"], "etb")
        busca = etb["pasos"][0]
        self.assertEqual((busca["v"], busca["params"]["n"],
                          busca["params"]["castillo"],
                          busca["params"]["destino"],
                          busca["params"]["filtro"]),
                         ("buscar", 1, "propio", "mano", "oro"))
        control, proteccion = e["restricciones"]
        self.assertEqual(control["prohibe"], "ganar_control")
        self.assertEqual(proteccion["prohibe"], "ser_afectado")
        self.assertEqual(proteccion["escape"],
                         {"accion": "desterrar", "desde": "castillo",
                          "posicion": "tope", "n": 1})

    def test_c1206_etb_busca_un_oro_del_castillo(self):
        g = base(127100)
        retrato = colocar_dracula(g, P0, RETRATO, Zone.MANO)
        g.registrar_habilidades_de(retrato)
        oro = colocar_dracula(g, P0, ORO, Zone.CASTILLO)
        relleno_dracula(g, P0, Zone.CASTILLO, 2, tipo=CardType.ALIADO)
        from plantilla_dracula import poner_oro_dracula
        poner_oro_dracula(g, retrato)
        responder_dracula(g, elegir=[oro.uid])
        self.assertIs(oro.zona, Zone.MANO)

    # --- clausula 2 ---------------------------------------------------
    def test_c1206_no_se_gana_el_control_de_cartas_ajenas(self):
        g = base(127101)
        montar_retrato(g)
        ajena = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        self.assertTrue(g.prohibe_ganar_control(ajena, P0)[0])
        self.assertEqual(E.ganar_control(g, P0, carta=ajena.uid), [])
        self.assertEqual(ajena.controller, P1)

    # --- clausula 3: pago del tope -----------------------------------
    def test_c1206_paga_el_tope_y_deja_afectar(self):
        g = base(127102, pad=True)
        montar_retrato(g)
        castillo_p0 = len(g.state.jugadores[P0].castillo)
        castillo_p1 = len(g.state.jugadores[P1].castillo)
        top = list(g.state.jugadores[P1].castillo)[0]
        f = fixture(g, P1, 1060, [{"v": "botar",
                                   "params": {"n": 1, "a": "rival"}}])
        jugar_dracula(g, f)
        self.assertEqual(len(g.state.jugadores[P0].castillo), castillo_p0 - 1)
        self.assertEqual(len(g.state.jugadores[P1].castillo), castillo_p1 - 1)
        self.assertIs(top.zona, Zone.DESTIERRO)
        self.assertIn(top, list(g.state.jugadores[P1].zona(Zone.DESTIERRO)))
        self.assertTrue(eventos_dracula(g, "proteccion_jugador_peaje_pagado"))

    def test_c1206_sin_carta_en_su_castillo_no_puede_afectar(self):
        g = base(127103)
        montar_retrato(g)
        relleno_dracula(g, P0, Zone.CASTILLO, 3)
        castillo_p0 = len(g.state.jugadores[P0].castillo)
        f = fixture(g, P1, 1060, [{"v": "botar",
                                   "params": {"n": 1, "a": "rival"}}])
        jugar_dracula(g, f)
        self.assertEqual(len(g.state.jugadores[P0].castillo), castillo_p0)
        self.assertFalse(eventos_dracula(g, "proteccion_jugador_peaje_pagado"))
        self.assertTrue(eventos_dracula(g, "proteccion_jugador_aplicada"))

    def test_c1206_el_pago_es_del_tope_exacto(self):
        g = base(127104)
        montar_retrato(g)
        relleno_dracula(g, P0, Zone.CASTILLO, 3)
        primero = poner(g, P1, ORO, Zone.CASTILLO)
        segundo = poner(g, P1, ORO, Zone.CASTILLO)
        f = fixture(g, P1, 1060, [{"v": "botar",
                                   "params": {"n": 1, "a": "rival"}}])
        jugar_dracula(g, f)
        self.assertIs(primero.zona, Zone.DESTIERRO)
        self.assertIs(segundo.zona, Zone.CASTILLO)

    def test_c1206_el_pago_es_obligatorio_y_automatico(self):
        g = base(127105, pad=True)
        montar_retrato(g)
        f = fixture(g, P1, 1060, [{"v": "botar",
                                   "params": {"n": 1, "a": "rival"}}])
        jugar_dracula(g, f)
        self.assertFalse(g.elecciones)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.DESTIERRO)), 1)

    def test_c1206_no_cobra_por_sus_propios_efectos(self):
        g = base(127106)
        montar_retrato(g)
        relleno_dracula(g, P0, Zone.CASTILLO, 3)
        castillo_p1 = len(g.state.jugadores[P1].castillo)
        f = fixture(g, P0, 1060, [{"v": "botar",
                                   "params": {"n": 1, "a": "propio"}}])
        jugar_dracula(g, f)
        self.assertEqual(len(g.state.jugadores[P1].castillo), castillo_p1)
        self.assertFalse(eventos_dracula(g, "proteccion_jugador_peaje_pagado"))

    def test_c1206_no_cobra_por_destruir_cartas(self):
        g = base(127107)
        montar_retrato(g)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        f = fixture(g, P1, 1060, [{"v": "destruir",
                                   "params": {"carta": aliado.uid}}])
        jugar_dracula(g, f)
        self.assertIs(aliado.zona, Zone.CEMENTERIO)
        self.assertFalse(eventos_dracula(g, "proteccion_jugador_peaje_pagado"))

    def test_c1206_pago_en_efecto_de_cada_jugador(self):
        g = base(127108)
        montar_retrato(g)
        relleno_dracula(g, P0, Zone.CASTILLO, 3, tipo=CardType.ORO)
        relleno_dracula(g, P1, Zone.CASTILLO, 3, tipo=CardType.ORO)
        f = fixture(g, P1, 1060, [{"v": "botar",
                                   "params": {"n": 1, "a": "cada_jugador"}}])
        jugar_dracula(g, f)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 2)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 1)


class Baobhan1201(PlantillaDracula):
    # --- catalogo / clausula 1 ---------------------------------------
    def test_c1201_entrada_del_catalogo(self):
        e = self.assert_entrada(BAOBHAN, completo_carta=True)
        (etb,) = e["programa"]
        self.assertEqual(etb["evento"], "etb")
        self.assertEqual(etb["pasos"][0]["v"], "nombrar_tipo")
        self.assertEqual(etb["pasos"][0]["params"]["duracion"],
                         "proximo_turno_propio")
        restr = e["restricciones"][0]
        self.assertEqual((restr["prohibe"], restr["objetivo"],
                          restr["alcance"]),
                         ("activar", "aliado", "oponente"))
        self.assertEqual(restr["filtro"], {"fuerza_menor_que_fuente": True})

    def test_c1201_nombra_un_tipo_no_aliado(self):
        g = base(127200)
        b = colocar_dracula(g, P0, BAOBHAN, Zone.MANO)
        jugar_dracula(g, b)
        (eleccion,) = g.elecciones
        self.assertEqual(eleccion.parametro, "tipo_carta")
        self.assertEqual(set(eleccion.opciones),
                         {"Oro", "Tótem", "Arma", "Talismán"})
        responder_dracula(g, opcion="Arma")
        self.assertEqual(g.state.peajes_jugar_por_tipo[0]["tipo"], "arma")
        self.assertEqual(g.state.peajes_jugar_por_tipo[0]["hasta_turno"], 7)
        self.assertTrue(eventos_dracula(g, "nombrar_tipo"))

    def test_c1201_no_puede_nombrar_aliado(self):
        g = base(127201)
        b = colocar_dracula(g, P0, BAOBHAN, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(b)
        with self.assertRaises(E.ErrorDeEfecto):
            E.nombrar_tipo(g, P0, tipo_carta="Aliado", fuente=b)

    # --- clausula 2: peaje de Desterrar de la Mano --------------------
    def test_c1201_paga_una_carta_de_la_mano_al_jugar_el_tipo(self):
        g = base(127202)
        b = jugar_baobhan(g, "Arma")
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        spare = poner(g, P0, ALIADO, Zone.MANO)
        arma = poner(g, P0, ARMA, Zone.MANO)
        jugar_dracula(g, arma, objetivo=portador.uid)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertIs(spare.zona, Zone.DESTIERRO)
        self.assertTrue(eventos_dracula(g, "peaje_jugar_tipo"))
        self.assertIs(b.zona, Zone.LINEA_DEFENSA)

    def test_c1201_sin_carta_en_la_mano_no_puede_jugar_el_tipo(self):
        g = base(127203)
        jugar_baobhan(g, "Arma")
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = poner(g, P0, ARMA, Zone.MANO)
        self.assertFalse(g.puede_jugar_carta(P0, arma)[0])
        with self.assertRaises(GameError):
            jugar_dracula(g, arma, objetivo=portador.uid)
        self.assertIs(arma.zona, Zone.MANO)

    def test_c1201_el_peaje_no_grava_otro_tipo(self):
        g = base(127204)
        jugar_baobhan(g, "Arma")
        spare = poner(g, P0, ALIADO, Zone.MANO)
        totem = poner(g, P0, TOTEM, Zone.MANO)
        jugar_dracula(g, totem)
        self.assertIs(totem.zona, Zone.LINEA_APOYO)
        self.assertIs(spare.zona, Zone.MANO)
        self.assertFalse(eventos_dracula(g, "peaje_jugar_tipo"))

    def test_c1201_dos_cartas_del_tipo_pagan_dos_peajes(self):
        g = base(127212)
        jugar_baobhan(g, "Arma")
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        portador2 = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        spare1 = poner(g, P0, ALIADO, Zone.MANO)
        arma1 = poner(g, P0, ARMA, Zone.MANO)
        arma2 = poner(g, P0, ARMA_2, Zone.MANO)
        spare2 = poner(g, P0, ALIADO, Zone.MANO)
        jugar_dracula(g, arma1, objetivo=portador.uid)
        responder_dracula(g, elegir=[spare2.uid])
        self.assertIs(spare2.zona, Zone.DESTIERRO)
        jugar_dracula(g, arma2, objetivo=portador2.uid)
        responder_dracula(g, elegir=[spare1.uid])
        self.assertIs(spare1.zona, Zone.DESTIERRO)
        self.assertEqual(len(eventos_dracula(g, "peaje_jugar_tipo")), 2)

    def test_c1201_el_jugador_puede_elegir_la_primera_o_ultima_de_su_mano(self):
        g = base(127205)
        jugar_baobhan(g, "Arma")
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        primera = poner(g, P0, ALIADO, Zone.MANO)
        arma = poner(g, P0, ARMA, Zone.MANO)
        ultima = poner(g, P0, ALIADO, Zone.MANO)
        jugar_dracula(g, arma, objetivo=portador.uid)
        pendiente = g.elecciones[0]
        self.assertEqual(set(pendiente.candidatos), {primera.uid, ultima.uid})
        self.assertTrue(pendiente.privada)
        self.assertIs(arma.zona, Zone.MANO)
        self.assertFalse(eventos_dracula(g, "peaje_jugar_tipo"))
        responder_dracula(g, elegir=[primera.uid])
        self.assertIs(primera.zona, Zone.DESTIERRO)
        self.assertIs(ultima.zona, Zone.MANO)

    def test_c1201_el_peaje_alcanza_al_oponente(self):
        g = base(127206)
        jugar_baobhan(g, "Arma")
        portador = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        spare = poner(g, P1, ALIADO, Zone.MANO)
        arma = poner(g, P1, ARMA, Zone.MANO)
        jugar_dracula(g, arma, objetivo=portador.uid)
        self.assertIs(spare.zona, Zone.DESTIERRO)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)

    def test_c1201_el_peaje_dura_hasta_tu_proximo_turno(self):
        g = base(127207)
        jugar_baobhan(g, "Arma")
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = poner(g, P0, ARMA, Zone.MANO)
        self.assertFalse(g.puede_jugar_carta(P0, arma)[0])
        g.state.turno = 6
        self.assertFalse(g.puede_jugar_carta(P0, arma)[0])
        g.state.turno = 7
        self.assertTrue(g.puede_jugar_carta(P0, arma)[0])

    # --- clausula 3: Aliados oponentes debiles ------------------------
    def test_c1201_bloquea_activadas_de_fuerza_menor(self):
        g = base(127208)
        b = jugar_baobhan(g, "Oro")
        debil = poner(g, P1, FUERZA1, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(b), 2)
        self.assertEqual(g.fuerza_efectiva(debil), 1)
        self.assertFalse(C.puede_activar_habilidades(g, debil)[0])

    def test_c1201_no_bloquea_fuerza_igual(self):
        g = base(127209)
        jugar_baobhan(g, "Oro")
        igual = poner(g, P1, FUERZA2, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(igual), 2)
        self.assertTrue(C.puede_activar_habilidades(g, igual)[0])

    def test_c1201_no_bloquea_a_los_propios(self):
        g = base(127210)
        jugar_baobhan(g, "Oro")
        propio = poner(g, P0, FUERZA1, Zone.LINEA_DEFENSA)
        self.assertTrue(C.puede_activar_habilidades(g, propio)[0])

    def test_c1201_la_restriccion_cesa_al_salir_baobhan(self):
        g = base(127211)
        b = jugar_baobhan(g, "Oro")
        debil = poner(g, P1, FUERZA1, Zone.LINEA_DEFENSA)
        self.assertFalse(C.puede_activar_habilidades(g, debil)[0])
        g.state.mover(b, Zone.CEMENTERIO, razon="prueba")
        self.assertTrue(C.puede_activar_habilidades(g, debil)[0])

    # --- interaccion con #1086 ----------------------------------------
    def _hostias(self, g):
        h = colocar_dracula(g, P0, 1086, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(h)
        return h

    def _tercera_arma_con_historial(self, g):
        g.state.registrar_historial(P0, "jugada", tipo_carta="arma")
        g.state.registrar_historial(P0, "jugada", tipo_carta="arma")
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        return portador

    def test_c1201_con_hostias_un_solo_recambio_no_basta(self):
        # #1086 exige Barajar 1 y #1201 Desterrar 1: con una sola carta de
        # recambio la legalidad no puede declarar jugable la tercera Arma,
        # porque el cobro necesitaria dos cartas distintas.
        g = base(127213)
        self._hostias(g)
        jugar_baobhan(g, "Arma")
        portador = self._tercera_arma_con_historial(g)
        spare = poner(g, P0, ALIADO, Zone.MANO)
        arma = poner(g, P0, ARMA, Zone.MANO)
        ok, motivo = g.puede_jugar_carta(P0, arma)
        self.assertFalse(ok)
        self.assertIn("peaje", motivo)
        with self.assertRaises(GameError):
            jugar_dracula(g, arma, objetivo=portador.uid)
        self.assertIs(spare.zona, Zone.MANO)
        self.assertIs(arma.zona, Zone.MANO)
        self.assertFalse(eventos_dracula(g, "peaje_jugar_mismo_tipo"))
        self.assertFalse(eventos_dracula(g, "peaje_jugar_tipo"))

    def test_c1201_con_hostias_dos_recambios_pagan_dos_cartas(self):
        g = base(127214)
        self._hostias(g)
        jugar_baobhan(g, "Arma")
        portador = self._tercera_arma_con_historial(g)
        spare1 = poner(g, P0, ALIADO, Zone.MANO)
        spare2 = poner(g, P0, ALIADO, Zone.MANO)
        arma = poner(g, P0, ARMA, Zone.MANO)
        self.assertTrue(g.puede_jugar_carta(P0, arma)[0])
        jugar_dracula(g, arma, objetivo=portador.uid)
        responder_dracula(g, elegir=[spare2.uid])
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        # El jugador asigna una al primer coste y queda exactamente una
        # candidata para el segundo. No se reuse la carta ya elegida.
        self.assertIs(spare2.zona, Zone.CASTILLO)
        self.assertIs(spare1.zona, Zone.DESTIERRO)
        self.assertTrue(eventos_dracula(g, "peaje_jugar_mismo_tipo"))
        self.assertTrue(eventos_dracula(g, "peaje_jugar_tipo"))


if __name__ == "__main__":
    unittest.main()
