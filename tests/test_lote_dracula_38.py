"""Lote 38 de la edicion Dracula: seis cartas con primitivas existentes.

Clausulas:
* #1038 Angel Barachiel: coste reducido con Totem y sin Aliados; ETB convierte
  el tope de un Castillo en Oro sin habilidad en tu Oro Pagado; descarta un
  Totem para robar.
* #1051 Pricolici: ETB juega un Aliado del Cementerio con reduccion 1/min 0;
  el Cementerio oponente pierde habilidades y no puede barajarse.
* #1036 Dr. Jack Seward: ETB mata Aliados oponentes si controlas o jugaste
  Armas; activada de Oro para Armas o reparto de Cementerios + robo.
* #1205 Castillo de Karnstein: disparada de entrada de Totem; Destruirse para
  Anular una carta jugada en tu turno.
* #1010 Alucard: destierra cinco del tope rival o hasta dos cartas por coste
  total 3; juega una carta no Talisman del Destierro rival con reduccion.
* #1100 Mortaja: Baraja todos los Aliados; desde la Mano se pone al fondo del
  Castillo para subir hasta dos cartas no Talisman del Cementerio.

Interpretacion conservadora, no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, CardType, Zone, activaciones_dracula, activar_dracula,
    colocar_dracula, def_de_dracula, jugar_dracula, neutralizar_dracula,
    partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import Action, efectos as E  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.zones import RegistroHistorial  # noqa: E402

P0, P1 = 0, 1
BARACHIEL = 1038
PRICOLICI = 1051
SEWARD = 1036
KARNSTEIN = 1205
ALUCARD = 1010
MORTAJA = 1100


def entra(g, numero, zona=Zone.LINEA_DEFENSA, jugador=0, *, controlador=None,
          etb=False):
    c = colocar_dracula(g, jugador, numero, zona, controlador=controlador)
    g.registrar_habilidades_de(c)
    if etb:
        g._registrar_y_disparar_etb(c)
    return c


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona, controlador=controlador)


def relleno(g, jugador, zona, n, *, tipo=CardType.ALIADO):
    return relleno_dracula(g, jugador, zona, n, tipo=tipo)


def castillo(g, jugador=0, n=6):
    return relleno(g, jugador, Zone.CASTILLO, n)


def tope(g, jugador, numero, zona=Zone.CASTILLO):
    """Coloca ``numero`` como PRIMERA carta de la zona (tope)."""
    c = colocar_dracula(g, jugador, numero, zona)
    zona_deque = g.state.jugadores[jugador].zona(zona)
    if hasattr(zona_deque, "remove"):
        zona_deque.remove(c)
        zona_deque.appendleft(c)
    return c


def con_oro(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


class Barachiel1038(PlantillaDracula):
    def test_c1038_coste_reducido_con_totem_y_sin_aliados(self):
        g = partida_dracula(1038001)
        poner(g, P0, 1083, Zone.LINEA_APOYO)          # Totem de coste 2
        angel = colocar_dracula(g, P0, BARACHIEL, Zone.MANO)
        con_oro(g, P0, 1)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.jugar(angel.uid))
        self.assertIs(angel.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 0)

    def test_c1038_sin_totem_no_hay_reduccion(self):
        g = partida_dracula(1038002)
        angel = colocar_dracula(g, P0, BARACHIEL, Zone.MANO)
        con_oro(g, P0, 1)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        with self.assertRaises(Exception):
            g.aplicar(Action.jugar(angel.uid))
        self.assertIs(angel.zona, Zone.MANO)

    def test_c1038_etb_convierte_tope_propio_en_oro_pagado(self):
        g = partida_dracula(1038003)
        barachiel = entra(g, BARACHIEL, etb=True)
        arriba = tope(g, P0, 1089)                    # Criatura cualquiera
        castillo(g, P0, 4)
        responder_dracula(g, opcion="propio")
        self.assertIs(arriba.zona, Zone.ORO_PAGADO)
        self.assertEqual(arriba.controller, P0)
        self.assertIs(g.state.tipo_efectivo(arriba), CardType.ORO)
        self.assertEqual(g.state.definicion_efectiva(arriba).habilidad, "")

    def test_c1038_etb_puede_convertir_tope_rival(self):
        g = partida_dracula(1038004)
        entra(g, BARACHIEL, etb=True)
        arriba = tope(g, P1, 1156)
        castillo(g, P1, 4)
        responder_dracula(g, opcion="rival")
        self.assertIs(arriba.zona, Zone.ORO_PAGADO)
        self.assertEqual(arriba.controller, P0)

    def test_c1038_activada_descarta_totem_y_roba(self):
        g = partida_dracula(1038005)
        barachiel = entra(g, BARACHIEL)
        totem = poner(g, P0, 1083, Zone.MANO)
        castillo(g, P0, 3)
        activar_dracula(g, barachiel)
        self.assertIs(totem.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 2)


class Pricolici1051(PlantillaDracula):
    def test_c1051_etb_juega_aliado_del_cementerio_gratis(self):
        g = partida_dracula(1051001)
        aliado = poner(g, P0, 1068, Zone.CEMENTERIO)   # coste 1
        pricolici = entra(g, PRICOLICI, etb=True)
        responder_dracula(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(aliado.controller, P0)
        self.assertIs(pricolici.zona, Zone.LINEA_DEFENSA)

    def test_c1051_etb_puede_no_jugar_nada(self):
        g = partida_dracula(1051002)
        aliado = poner(g, P0, 1068, Zone.CEMENTERIO)
        entra(g, PRICOLICI, etb=True)
        responder_dracula(g, vaciar=True)
        self.assertIs(aliado.zona, Zone.CEMENTERIO)

    def test_c1051_cementerio_oponente_pierde_habilidad(self):
        g = partida_dracula(1051003)
        entra(g, PRICOLICI)
        carta = poner(g, P1, 1068, Zone.CEMENTERIO)
        self.assertTrue(C.silenciada(g, carta))

    def test_c1051_cementerio_oponente_no_puede_barajarse(self):
        g = partida_dracula(1051004)
        entra(g, PRICOLICI)
        carta = poner(g, P1, 1068, Zone.CEMENTERIO)
        self.assertTrue(C.prohibido_por_verbo(g, carta, "ser_barajado"))
        self.assertIs(carta.zona, Zone.CEMENTERIO)


class Seward1036(PlantillaDracula):
    def _rivales(self, g):
        return [poner(g, P1, 1154, Zone.LINEA_DEFENSA),
                poner(g, P1, 1089, Zone.LINEA_DEFENSA)]

    def test_c1036_etb_con_arma_controlada_mata_oponentes(self):
        g = partida_dracula(1036001)
        relleno(g, P0, Zone.LINEA_APOYO, 1, tipo=CardType.ARMA)
        rivales = self._rivales(g)
        entra(g, SEWARD, etb=True)
        responder_dracula(g)
        for c in rivales:
            self.assertIs(c.zona, Zone.CEMENTERIO)

    def test_c1036_etb_con_historial_de_arma_mata_oponentes(self):
        g = partida_dracula(1036002)
        g.state.turno = 3
        g.state.turno_de = P0
        g.state.jugadores[P0].historial.append(RegistroHistorial(
            turno=1, evento="jugada", tipo_carta="arma", cantidad=1))
        rivales = self._rivales(g)
        entra(g, SEWARD, etb=True)
        responder_dracula(g)
        for c in rivales:
            self.assertIs(c.zona, Zone.CEMENTERIO)

    def test_c1036_sin_arma_ni_historial_no_mata(self):
        g = partida_dracula(1036003)
        rivales = self._rivales(g)
        entra(g, SEWARD, etb=True)
        responder_dracula(g)
        for c in rivales:
            self.assertIs(c.zona, Zone.LINEA_DEFENSA)

    def test_c1036_activada_genera_oro_para_armas(self):
        g = partida_dracula(1036004)
        seward = entra(g, SEWARD)
        activar_dracula(g, seward, 0)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)

    def test_c1036_activada_reparte_cementerios_y_roba(self):
        g = partida_dracula(1036005)
        seward = entra(g, SEWARD)
        for _ in range(4):
            poner(g, P0, 1068, Zone.CEMENTERIO)
        castillo(g, P0, 3)
        activar_dracula(g, seward, 1,
                        elegir=[c.uid for c in
                                list(g.state.jugadores[P0].cementerio)[:4]])
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 0)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)


class Karnstein1205(PlantillaDracula):
    def test_c1205_entrada_propia_destierra_y_roba(self):
        g = partida_dracula(1205001)
        castillo(g, P0, 5)
        no_oro = poner(g, P1, 1156, Zone.LINEA_DEFENSA)
        karnstein = entra(g, KARNSTEIN, Zone.LINEA_APOYO, etb=True)
        responder_dracula(g, opcion="1", elegir=[no_oro.uid])
        self.assertIs(no_oro.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)
        self.assertIs(karnstein.zona, Zone.LINEA_APOYO)

    def test_c1205_entrada_de_otro_totem_dispara(self):
        g = partida_dracula(1205002)
        castillo(g, P0, 5)
        objetivo = poner(g, P1, 1156, Zone.LINEA_DEFENSA)
        entra(g, KARNSTEIN, Zone.LINEA_APOYO)
        otro = poner(g, P0, 1083, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(otro)
        g._registrar_y_disparar_etb(otro)
        responder_dracula(g, opcion="1", elegir=[objetivo.uid])
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)
        self.assertIs(otro.zona, Zone.LINEA_APOYO)

    def test_c1205_una_vez_por_turno(self):
        g = partida_dracula(1205003)
        castillo(g, P0, 8)
        objetivo = poner(g, P1, 1156, Zone.LINEA_DEFENSA)
        entra(g, KARNSTEIN, Zone.LINEA_APOYO)
        for _ in range(2):
            otro = poner(g, P0, 1083, Zone.LINEA_APOYO)
            g.registrar_habilidades_de(otro)
            g._registrar_y_disparar_etb(otro)
            responder_dracula(g, opcion="1", elegir=[objetivo.uid])
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)

    def test_c1205_no_anula_fuera_de_tu_turno(self):
        g = partida_dracula(1205004)
        karnstein = entra(g, KARNSTEIN, Zone.LINEA_APOYO)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        self.assertFalse(activaciones_dracula(g, karnstein, P0))

    def test_c1205_anula_una_carta_jugada_en_tu_turno(self):
        g = partida_dracula(1205005)
        karnstein = entra(g, KARNSTEIN, Zone.LINEA_APOYO)
        t0 = colocar_dracula(g, P0, 1169, Zone.MANO)
        # Este Talismán es el doble de prueba que se redefine abajo; no es Trempulcahue real.
        g.habilidades[t0.def_id].pop("coste_jugada", None)
        g.habilidades.setdefault(t0.def_id, {"nombre": "fixture", "texto": ""})[
            "resolucion_talisman"] = {
                "objetivos_declaracion": [],
                "programa": [{"v": "generar_oro", "params": {"n": 0}}],
            }
        t1 = colocar_dracula(g, P1, 1170, Zone.MANO)
        g.habilidades.setdefault(t1.def_id, {"nombre": "fixture", "texto": ""})[
            "resolucion_talisman"] = {
                "respuesta": {"categoria": "anular"},
                "objetivos_declaracion": [{
                    "clave": "j", "clase": "jugada_en_curso",
                    "de": "cualquiera", "n": 1, "minimo": 1,
                }],
                "programa": [{"v": "anular",
                              "params": {"carta": {"ref": "j"}}}],
            }
        for j in (P0, P1):
            con_oro(g, j, 2)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.jugar(t0.uid))
        # P1 responde con su Talisman anulador.
        acc = [a for a in g.acciones_legales(P1)
               if a.tipo.name == "JUGAR_CARTA" and a.uid == t1.uid]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        # P0 responde con Karnstein a la jugada de P1.
        acc = [a for a in g.acciones_legales(P0)
               if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == karnstein.uid]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder_dracula(g)
        self.assertIs(karnstein.zona, Zone.CEMENTERIO)
        self.assertTrue(any(e.tipo == "jugada_anulada"
                            and e.datos.get("carta") == t1.uid
                            for e in g.state.log.events))


class Alucard1010(PlantillaDracula):
    def test_c1010_destierra_cinco_del_tope_rival(self):
        g = partida_dracula(1010001)
        alucard = entra(g, ALUCARD)
        castillo(g, P1, 7)
        activar_dracula(g, alucard, 0)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 2)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 5)

    def test_c1010_destierra_dos_cartas_por_coste_total_tres(self):
        g = partida_dracula(1010002)
        alucard = entra(g, ALUCARD)
        a = poner(g, P1, 1068, Zone.LINEA_DEFENSA)     # coste 1
        b = poner(g, P1, 1156, Zone.LINEA_DEFENSA)     # coste 3
        c = poner(g, P1, 1089, Zone.LINEA_DEFENSA)     # coste 1
        # Solo a + c suman 2 <= 3; b no puede entrar en la pareja.
        activar_dracula(g, alucard, 1, elegir=[a.uid, c.uid])
        self.assertIs(a.zona, Zone.DESTIERRO)
        self.assertIs(c.zona, Zone.DESTIERRO)
        self.assertIs(b.zona, Zone.LINEA_DEFENSA)

    def test_c1010_juega_del_destierro_rival_con_reduccion(self):
        g = partida_dracula(1010003)
        alucard = entra(g, ALUCARD)
        carta = poner(g, P1, 1156, Zone.DESTIERRO)     # Aliado coste 3
        con_oro(g, P0, 2)
        activar_dracula(g, alucard, 2, elegir=[carta.uid])
        self.assertIs(carta.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(carta.controller, P0)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 0)

    def test_c1010_limite_una_vez_por_turno(self):
        g = partida_dracula(1010004)
        alucard = entra(g, ALUCARD)
        castillo(g, P1, 6)
        activar_dracula(g, alucard, 0)
        self.assertFalse([a for a in activaciones_dracula(g, alucard)
                          if "destierra_tope_o_dos" in str(a.objetivo)])


class Mortaja1100(PlantillaDracula):
    def test_c1100_baraja_todos_los_aliados_en_juego(self):
        g = partida_dracula(1100001)
        mis = poner(g, P0, 1156, Zone.LINEA_DEFENSA)
        suyos = poner(g, P1, 1154, Zone.LINEA_DEFENSA)
        mortaja = colocar_dracula(g, P0, MORTAJA, Zone.MANO)
        con_oro(g, P0, 3)
        jugar_dracula(g, mortaja)
        responder_dracula(g)
        self.assertIs(mis.zona, Zone.CASTILLO)
        self.assertIs(suyos.zona, Zone.CASTILLO)

    def test_c1100_desde_mano_paga_oro_fondo_y_sube_dos(self):
        g = partida_dracula(1100002)
        mortaja = colocar_dracula(g, P0, MORTAJA, Zone.MANO)
        c1 = poner(g, P0, 1068, Zone.CEMENTERIO)
        c2 = poner(g, P0, 1089, Zone.CEMENTERIO)
        talisman = poner(g, P0, 1169, Zone.CEMENTERIO)
        con_oro(g, P0, 1)
        activar_dracula(g, mortaja, opcion="2", elegir=[c1.uid, c2.uid])
        self.assertIs(mortaja.zona, Zone.CASTILLO)
        self.assertIn(mortaja, list(g.state.jugadores[P0].castillo))
        self.assertEqual(g.state.jugadores[P0].castillo[-1], mortaja)
        self.assertIs(c1.zona, Zone.MANO)
        self.assertIs(c2.zona, Zone.MANO)
        self.assertIs(talisman.zona, Zone.CEMENTERIO)

    def test_c1100_sube_hasta_dos_y_puede_subir_una(self):
        g = partida_dracula(1100003)
        mortaja = colocar_dracula(g, P0, MORTAJA, Zone.MANO)
        c1 = poner(g, P0, 1068, Zone.CEMENTERIO)
        poner(g, P0, 1089, Zone.CEMENTERIO)
        con_oro(g, P0, 1)
        activar_dracula(g, mortaja, opcion="1", elegir=[c1.uid])
        self.assertIs(c1.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)


if __name__ == "__main__":
    unittest.main()
