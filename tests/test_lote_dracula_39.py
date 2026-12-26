"""Lote 38 de la edicion Dracula: Templo, Frederick, Upir, Mala Flecha y Kukri.

Clausulas:
* #1105 Templo Gotico: ETB baraja hasta dos cartas en juego con coste total 4 o
  busca dos del Castillo; Vigilia/Fase Final baraja hasta tantas de los
  Cementerios como Oros controle.
* #1236 Frederick Ransom: Exhumar; Vigilia, si no controla mas Aliados que el
  rival, pone el tope de un Castillo como Aliado 2 sin habilidad que puede
  atacar al entrar.
* #1192 Upir: una vez por turno Bota 3; si Bota Aliados, destierra dos del fondo
  de un Castillo y baraja hasta una de los Cementerios; Aliados con Exhumar +1.
* #1171 Mala Flecha: se destierra al jugarse; anula una carta de coste 1 o menos
  o mira la mano rival y descarta una de coste 1 o menos elegida por el jugador.
* #1080 Kukri: jugable en Guerra o Fase Final oponente; portador +2 e
  Indestructible; el oponente baraja una carta de su mano y, en su turno, Roba 2.

Interpretacion conservadora, no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, CardType, Zone, activaciones_dracula, activar_dracula,
    colocar_dracula, def_de_dracula, neutralizar_dracula, partida_dracula,
    relleno_dracula, responder_dracula,
)
from myl.engine import Action  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import EFECTO_SILENCIO, EXP_TURNO_ORDINAL  # noqa: E402
from myl.engine.keywords import KW_EXHUMAR  # noqa: E402

P0, P1 = 0, 1
TEMPLO = 1105
RANSOM = 1236
UPIR = 1192
MALA = 1171
KUKRI = 1080
SNAPHANCE = 1124


def entra(g, numero, zona=Zone.LINEA_DEFENSA, jugador=0, *, etb=False,
          controlador=None):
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
    c = colocar_dracula(g, jugador, numero, zona)
    z = g.state.jugadores[jugador].zona(zona)
    z.remove(c)
    z.appendleft(c)
    return c


def con_oro(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def equipar(g, portador, arma):
    portador.armas.append(arma.uid)


class TemploGotico1105(PlantillaDracula):
    def test_c1105_etb_baraja_dos_mesa_con_suma_cuatro(self):
        g = partida_dracula(1105001)
        c1 = poner(g, P0, 1152, Zone.LINEA_DEFENSA)  # C2
        c2 = poner(g, P1, 1065, Zone.LINEA_DEFENSA)  # C2
        cem = poner(g, P0, 1152, Zone.CEMENTERIO)
        castillo(g, P0, 4)
        castillo(g, P1, 4)
        entra(g, TEMPLO, Zone.LINEA_APOYO, etb=True)
        responder_dracula(g, opcion="barajar_en_juego",
                          elegir=[c1.uid, c2.uid])
        self.assertIs(c1.zona, Zone.CASTILLO)
        self.assertIs(c2.zona, Zone.CASTILLO)
        self.assertIn(c1, g.state.jugadores[P0].castillo)
        self.assertIn(c2, g.state.jugadores[P1].castillo)
        self.assertIs(cem.zona, Zone.CEMENTERIO)

    def test_c1105_etb_busca_dos_a_la_mano(self):
        g = partida_dracula(1105002)
        cartas = castillo(g, P0, 4)
        entra(g, TEMPLO, Zone.LINEA_APOYO, etb=True)
        responder_dracula(g, opcion="buscar",
                          elegir=[cartas[0].uid, cartas[1].uid])
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)

    def test_c1105_activa_baraja_hasta_los_oros(self):
        g = partida_dracula(1105003)
        templo = entra(g, TEMPLO, Zone.LINEA_APOYO)
        relleno(g, P0, Zone.RESERVA_ORO, 2, tipo=CardType.ORO)
        c1 = poner(g, P0, 1068, Zone.CEMENTERIO)
        c2 = poner(g, P0, 1089, Zone.CEMENTERIO)
        c3 = poner(g, P0, 1156, Zone.CEMENTERIO)
        castillo(g, P0, 3)
        activar_dracula(g, templo, elegir=[c1.uid, c2.uid])
        self.assertIs(c1.zona, Zone.CASTILLO)
        self.assertIs(c2.zona, Zone.CASTILLO)
        self.assertIs(c3.zona, Zone.CEMENTERIO)

    def test_c1105_activa_sin_oros_no_baraja(self):
        g = partida_dracula(1105004)
        templo = entra(g, TEMPLO, Zone.LINEA_APOYO)
        c1 = poner(g, P0, 1068, Zone.CEMENTERIO)
        castillo(g, P0, 3)
        activar_dracula(g, templo)
        self.assertIs(c1.zona, Zone.CEMENTERIO)


class FrederickRansom1236(PlantillaDracula):
    def test_c1236_exhumar_impresa(self):
        self.assertTrue(def_de_dracula(RANSOM).texto_flags & KW_EXHUMAR)

    def test_c1236_vigilia_pone_tope_como_aliado2_con_ataque(self):
        g = partida_dracula(1236001)
        ransom = entra(g, RANSOM)
        poner(g, P1, 1156, Zone.LINEA_DEFENSA)       # iguala Aliados
        arriba = tope(g, P0, 1089)
        castillo(g, P0, 4)
        activar_dracula(g, ransom, 0)
        self.assertIs(arriba.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(arriba.controller, P0)
        self.assertEqual(g.fuerza_efectiva(arriba), 2)
        self.assertTrue(g.es_ataque_al_entrar(arriba))
        self.assertEqual(g.state.definicion_efectiva(arriba).habilidad, "")

    def test_c1236_puede_atacar_el_turno_que_entra(self):
        g = partida_dracula(1236002)
        ransom = entra(g, RANSOM)
        poner(g, P1, 1156, Zone.LINEA_DEFENSA)
        arriba = tope(g, P0, 1089)
        castillo(g, P0, 3)
        activar_dracula(g, ransom, 0)
        arriba.turno_entrada_juego = g.state.turno
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.DECLARAR_ATAQUE
        self.assertIn(arriba.uid, {c.uid for c in g.atacantes_posibles(P0)})

    def test_c1236_no_se_ofrece_con_mas_aliados(self):
        g = partida_dracula(1236003)
        ransom = entra(g, RANSOM)
        poner(g, P0, 1089, Zone.LINEA_DEFENSA)
        # P1 no controla Aliados: 2 > 0.
        self.assertFalse(activaciones_dracula(g, ransom))


class Upir1192(PlantillaDracula):
    def test_c1192_bota_tres_y_si_hay_aliado_destierra_y_baraja(self):
        g = partida_dracula(1192001)
        upir = entra(g, UPIR)
        aliado = tope(g, P0, 1089)                   # Aliado en el tope
        relleno(g, P0, Zone.CASTILLO, 5, tipo=CardType.ORO)
        # Cementerio con una carta para barajar y fondo de Castillo con 2.
        cementerio = poner(g, P0, 1068, Zone.CEMENTERIO)
        castillo(g, P0, 4)
        activar_dracula(g, upir, opcion="propio",
                        elegir=[cementerio.uid])
        self.assertIs(aliado.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].destierro), 2)
        self.assertIs(cementerio.zona, Zone.CASTILLO)

    def test_c1192_sin_aliados_botados_no_destierra(self):
        g = partida_dracula(1192002)
        upir = entra(g, UPIR)
        for _ in range(3):
            tope(g, P0, 1068)                        # Aliado? ajustar abajo
        # Se sustituyen por Oros: el tope son Oros, no Aliados.
        for c in list(g.state.jugadores[P0].castillo)[:3]:
            g.state.jugadores[P0].castillo.remove(c)
            g.state.jugadores[P0].cementerio.append(c)
        relleno(g, P0, Zone.CASTILLO, 5, tipo=CardType.ORO)
        castillo(g, P0, 4)
        activar_dracula(g, upir)
        self.assertEqual(len(g.state.jugadores[P0].destierro), 0)

    def test_c1192_aliados_con_exhumar_mas_uno(self):
        g = partida_dracula(1192003)
        entra(g, UPIR)
        exhumar = poner(g, P0, RANSOM, Zone.LINEA_DEFENSA)
        normal = poner(g, P0, 1156, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(exhumar), 3)
        self.assertEqual(g.fuerza_efectiva(normal), 2)

    def test_c1192_una_vez_por_turno(self):
        g = partida_dracula(1192004)
        upir = entra(g, UPIR)
        castillo(g, P0, 8)
        activar_dracula(g, upir)
        self.assertFalse(activaciones_dracula(g, upir))


class MalaFlecha1171(PlantillaDracula):
    def _talisman_fixture(self, g, jugador, numero, coste=1):
        t = colocar_dracula(g, jugador, numero, Zone.MANO)
        # Este Talismán es el doble de prueba que se redefine abajo; no es Trempulcahue real.
        g.habilidades[t.def_id].pop("coste_jugada", None)
        g.habilidades.setdefault(t.def_id, {"nombre": "fixture", "texto": ""})[
            "resolucion_talisman"] = {
                "objetivos_declaracion": [],
                "programa": [{"v": "generar_oro", "params": {"n": 0}}],
            }
        con_oro(g, jugador, coste)
        return t

    def test_c1171_anula_carta_de_coste_uno_como_respuesta(self):
        g = partida_dracula(1171001)
        mala = colocar_dracula(g, P0, MALA, Zone.MANO)
        objetivo = self._talisman_fixture(g, P1, 1169)
        con_oro(g, P0, 1)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.jugar(objetivo.uid))
        acc = [a for a in g.acciones_legales(P0)
               if a.tipo.name == "JUGAR_CARTA" and a.uid == mala.uid]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder_dracula(g)
        self.assertIs(mala.zona, Zone.DESTIERRO)
        self.assertTrue(any(e.tipo == "jugada_anulada"
                            and e.datos.get("carta") == objetivo.uid
                            for e in g.state.log.events))

    def test_c1171_mira_y_descarta_coste_uno(self):
        g = partida_dracula(1171002)
        mala = colocar_dracula(g, P0, MALA, Zone.MANO)
        barata = poner(g, P1, 1068, Zone.MANO)       # coste 1
        cara = poner(g, P1, 1156, Zone.MANO)         # coste 3
        con_oro(g, P0, 1)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.jugar(mala.uid))
        responder_dracula(g, opcion="mirar_y_descartar",
                          elegir=[barata.uid])
        self.assertIs(barata.zona, Zone.CEMENTERIO)
        self.assertIs(cara.zona, Zone.MANO)
        self.assertIs(mala.zona, Zone.DESTIERRO)

    def test_c1171_no_descarta_coste_mayor(self):
        g = partida_dracula(1171003)
        mala = colocar_dracula(g, P0, MALA, Zone.MANO)
        cara = poner(g, P1, 1156, Zone.MANO)
        con_oro(g, P0, 1)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.jugar(mala.uid))
        responder_dracula(g, opcion="mirar_y_descartar", vaciar=True)
        self.assertIs(cara.zona, Zone.MANO)
        self.assertIs(mala.zona, Zone.DESTIERRO)


class Kukri1080(PlantillaDracula):
    def test_c1080_portador_gana_dos_e_indestructible(self):
        g = partida_dracula(1080001)
        portador = poner(g, P0, 1156, Zone.LINEA_DEFENSA)
        kukri = entra(g, KUKRI, Zone.LINEA_APOYO)
        equipar(g, portador, kukri)
        self.assertEqual(g.fuerza_efectiva(portador), 4)
        self.assertTrue(g.es_indestructible(portador))

    def test_c1080_etb_oponente_baraja_una_de_su_mano(self):
        g = partida_dracula(1080002)
        portador = poner(g, P0, 1156, Zone.LINEA_DEFENSA)
        kukri = entra(g, KUKRI, Zone.LINEA_APOYO)
        equipar(g, portador, kukri)
        a = poner(g, P1, 1068, Zone.MANO)
        b = poner(g, P1, 1089, Zone.MANO)
        castillo(g, P1, 3)
        g._registrar_y_disparar_etb(kukri)
        responder_dracula(g, elegir=[a.uid])
        self.assertIs(a.zona, Zone.CASTILLO)
        self.assertIs(b.zona, Zone.MANO)

    def test_c1080_en_turno_oponente_roba_dos(self):
        g = partida_dracula(1080003)
        portador = poner(g, P0, 1156, Zone.LINEA_DEFENSA)
        kukri = entra(g, KUKRI, Zone.LINEA_APOYO)
        equipar(g, portador, kukri)
        castillo(g, P0, 4)
        castillo(g, P1, 3)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g._registrar_y_disparar_etb(kukri)
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)

    def test_c1080_momentos_de_juego(self):
        e = next(x for x in [def_de_dracula(KUKRI)] if x)
        entrada = __import__("plantilla_dracula").entrada_de_dracula(KUKRI)
        self.assertIn("guerra", entrada["momentos_jugar"])
        self.assertIn("fase_final_oponente", entrada["momentos_jugar"])


class ViejaSnaphance1124(PlantillaDracula):
    def test_c1124_no_cuenta_para_el_limite_de_armas(self):
        g = partida_dracula(1124001)
        host = poner(g, P0, 1156, Zone.LINEA_DEFENSA)
        snaphance = entra(g, SNAPHANCE, Zone.LINEA_APOYO)
        otra = poner(g, P0, 1080, Zone.LINEA_APOYO)
        equipar(g, host, snaphance)
        equipar(g, host, otra)
        self.assertEqual(g.peso_arma(snaphance), 0)
        self.assertEqual(g.peso_arma(otra), 1)

    def test_c1124_portador_fuerza_y_no_cambia_control(self):
        g = partida_dracula(1124002)
        host = poner(g, P0, 1156, Zone.LINEA_DEFENSA)
        snaphance = entra(g, SNAPHANCE, Zone.LINEA_APOYO)
        equipar(g, host, snaphance)
        self.assertEqual(g.fuerza_efectiva(host), 3)
        self.assertTrue(g.prohibe_ganar_control(host, P1)[0])

    def test_c1124_etb_silencia_oro_por_dos_turnos(self):
        g = partida_dracula(1124003)
        host = poner(g, P0, 1156, Zone.LINEA_DEFENSA)
        snaphance = entra(g, SNAPHANCE, Zone.LINEA_APOYO)
        equipar(g, host, snaphance)
        oro = relleno(g, P1, Zone.RESERVA_ORO, 1, tipo=CardType.ORO)[0]
        castillo(g, P0, 3)
        g._registrar_y_disparar_etb(snaphance)
        responder_dracula(g, elegir=[oro.uid])
        self.assertTrue(C.silenciada(g, oro))
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)
        efectos = [e for e in oro.efectos_temporales
                   if e.clave == EFECTO_SILENCIO]
        self.assertEqual(len(efectos), 1)
        self.assertEqual(efectos[0].expiracion, EXP_TURNO_ORDINAL)
        self.assertEqual(efectos[0].datos.get("hasta_turno"),
                         g.state.turno + 1)

    def test_c1124_no_silencia_coste_tres(self):
        g = partida_dracula(1124004)
        host = poner(g, P0, 1156, Zone.LINEA_DEFENSA)
        snaphance = entra(g, SNAPHANCE, Zone.LINEA_APOYO)
        equipar(g, host, snaphance)
        cara = poner(g, P1, 1154, Zone.LINEA_DEFENSA)   # coste 4
        castillo(g, P0, 3)
        g._registrar_y_disparar_etb(snaphance)
        responder_dracula(g, vaciar=True)
        self.assertFalse(C.silenciada(g, cara))


if __name__ == "__main__":
    unittest.main()
