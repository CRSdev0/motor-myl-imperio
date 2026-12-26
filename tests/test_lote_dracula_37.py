"""Lote 37 de la edicion Dracula: seis cartas y dos primitivas acotadas.

Clausulas:
* #1155 Draig Ifang: ETB opcional Roba 1; al ser Destruido o Barajado desde el
  juego, si solo controlaba Aliados Dragon, busca un Oro y lo pone en el Oro
  Pagado.
* #1083 Bistritz: ETB Roba hasta tres; una vez por turno convierte la primera
  carta de un Castillo en Aliado de Fuerza 4 sin habilidad salvo Furia; los
  Aliados oponentes pierden 1 de Fuerza.
* #1199 Baron Vordenburg: ETB Bota Fuerza de un Aliado mas una por Arma; sus
  Aliados hacen dano de combate al Destierro y su ataque no puede cancelarse.
* #1041 Abraham Van Helsing: ETB busca Aliado y Arma; activada de +1 Fuerza e
  Indestructible; se Baraja para prevenir que OTRO Aliado salga del juego.
* #1113 Keshalyi: hasta dos veces por turno al jugar un Talisman Roba 1, Baraja
  1 de la mano y el oponente Bota 3; Fase Final condicionada a otro Aliado;
  los Aliados oponentes pierden 1 de Fuerza.
* #1180 Rugiaevit: ETB, el oponente convierte una carta suya no Oro en Totem
  sin habilidad y tu ganas su control; desde el Cementerio, Destruye un Totem
  para subirse a la mano, una vez por turno.

Interpretacion conservadora, no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, CardType, Zone, activaciones_dracula, activar_dracula,
    colocar_dracula, def_de_dracula, jugar_dracula, neutralizar_dracula, partida_dracula,
    relleno_dracula, responder_dracula,
)
from myl.engine import Action, efectos as E  # noqa: E402

P0, P1 = 0, 1
DRAIG = 1155
BISTRITZ = 1083
BARON = 1199
ABRAHAM = 1041
KESHALYI = 1113
RUGIAEVIT = 1180

RELLENOS = (1156, 1154, 1112, 1089, 1068)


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


def relleno(g, jugador, zona, n, *, tipo=CardType.ALIADO, excluir=()):
    return relleno_dracula(g, jugador, zona, n, tipo=tipo, excluir=excluir)


def oro_en_castillo(g, jugador=0):
    return relleno(g, jugador, Zone.CASTILLO, 1, tipo=CardType.ORO)[0]


def castillo(g, jugador=0, n=10):
    return relleno(g, jugador, Zone.CASTILLO, n)


class DraigIfang1155(PlantillaDracula):
    def test_c1155_etb_opcional_roba_una(self):
        g = partida_dracula(1155001)
        castillo(g, P0, 4)
        draig = entra(g, DRAIG, etb=True)
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)
        self.assertIs(draig.zona, Zone.LINEA_DEFENSA)

    def test_c1155_etb_se_puede_declinar(self):
        g = partida_dracula(1155002)
        castillo(g, P0, 4)
        entra(g, DRAIG, etb=True)
        responder_dracula(g, aceptar=False)
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)

    def test_c1155_destruido_solo_dragones_busca_oro(self):
        g = partida_dracula(1155003)
        draig = entra(g, DRAIG)
        poner(g, P0, 1156, Zone.LINEA_DEFENSA)      # otro Dragon
        oro = oro_en_castillo(g, P0)
        castillo(g, P0, 4)
        g.destruir(draig)
        responder_dracula(g, aceptar=True)
        responder_dracula(g, elegir=[oro.uid])
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertEqual(oro.controller, P0)

    def test_c1155_sin_otros_aliados_la_propia_raza_cuenta(self):
        g = partida_dracula(1155004)
        draig = entra(g, DRAIG)
        oro = oro_en_castillo(g, P0)
        castillo(g, P0, 4)
        g.destruir(draig)
        responder_dracula(g, aceptar=True)
        responder_dracula(g, elegir=[oro.uid])
        self.assertIs(oro.zona, Zone.ORO_PAGADO)

    def test_c1155_con_aliado_no_dragon_no_busca(self):
        g = partida_dracula(1155005)
        draig = entra(g, DRAIG)
        poner(g, P0, 1152, Zone.LINEA_DEFENSA)     # Aliado sin raza Dragon
        oro = oro_en_castillo(g, P0)
        castillo(g, P0, 4)
        g.destruir(draig)
        responder_dracula(g, aceptar=True)
        self.assertIs(oro.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)

    def test_c1155_barajado_tambien_dispara(self):
        g = partida_dracula(1155006)
        draig = entra(g, DRAIG)
        oro = oro_en_castillo(g, P0)
        castillo(g, P0, 4)
        E._barajar_una(g, draig, "barajada")
        responder_dracula(g, aceptar=True)
        responder_dracula(g, elegir=[oro.uid])
        self.assertIs(draig.zona, Zone.CASTILLO)
        self.assertIs(oro.zona, Zone.ORO_PAGADO)

    def test_c1155_rotura_de_lote_mixto_conserva_estado_anterior(self):
        g = partida_dracula(1155011)
        castillo(g, P0, 8)
        castillo(g, P1, 8)
        draig = entra(g, DRAIG)
        otro = entra(g, 1152)
        oro = oro_en_castillo(g)
        E.modificar_fuerza(g, P0, carta=draig.uid, n=1, signo="fijar")
        E.modificar_fuerza(g, P0, carta=otro.uid, n=1, signo="fijar")
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        fuente = colocar_dracula(g, P1, 1157, Zone.MANO)
        jugar_dracula(g, fuente)
        responder_dracula(g, aceptar=True, elegir=[oro.uid])
        self.assertIs(draig.zona, Zone.CEMENTERIO)
        self.assertIs(otro.zona, Zone.CEMENTERIO)
        self.assertIs(oro.zona, Zone.CASTILLO)
        self.assertFalse(any(e.tipo=="salida_dispara" and e.datos.get("carta")==draig.uid
                             for e in g.log.events))


class Bistritz1083(PlantillaDracula):
    def test_c1083_etb_roba_hasta_tres(self):
        g = partida_dracula(1083001)
        castillo(g, P0, 5)
        entra(g, BISTRITZ, Zone.LINEA_APOYO, etb=True)
        responder_dracula(g, opcion="2")
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)

    def test_c1083_etb_permite_cero(self):
        g = partida_dracula(1083002)
        castillo(g, P0, 5)
        entra(g, BISTRITZ, Zone.LINEA_APOYO, etb=True)
        responder_dracula(g, opcion="0")
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)

    def test_c1083_activa_convierte_tope_en_aliado_furia_4(self):
        g = partida_dracula(1083003)
        bistritz = entra(g, BISTRITZ, Zone.LINEA_APOYO)
        top = relleno(g, P0, Zone.CASTILLO, 1)[0]
        castillo(g, P0, 4)
        antes = len(g.state.jugadores[P0].castillo)
        activar_dracula(g, bistritz, 0)
        nuevo = top
        self.assertEqual(len(g.state.jugadores[P0].castillo), antes - 1)
        self.assertIs(nuevo.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(nuevo.controller, P0)
        self.assertIs(g.state.tipo_efectivo(nuevo), CardType.ALIADO)
        self.assertEqual(g.fuerza_efectiva(nuevo), 4)
        self.assertTrue(g.es_con_furia(nuevo))

    def test_c1083_activa_puede_elegir_castillo_rival(self):
        g = partida_dracula(1083004)
        bistritz = entra(g, BISTRITZ, Zone.LINEA_APOYO)
        top = relleno(g, P1, Zone.CASTILLO, 1)[0]
        castillo(g, P1, 4)
        activar_dracula(g, bistritz, 1)
        self.assertIs(top.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(top.controller, P0)

    def test_c1083_aliados_oponentes_pierden_uno(self):
        g = partida_dracula(1083005)
        rival = poner(g, P1, 1156, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(rival), 2)
        entra(g, BISTRITZ, Zone.LINEA_APOYO)
        self.assertEqual(g.fuerza_efectiva(rival), 1)


class BaronVordenburg1199(PlantillaDracula):
    def _base(self, seed):
        g = partida_dracula(seed)
        baron = entra(g, BARON)
        otro = poner(g, P0, 1156, Zone.LINEA_DEFENSA)
        return g, baron, otro

    def test_c1199_etb_bota_fuerza_del_aliado_mas_armas(self):
        g, baron, otro = self._base(1199001)
        for _ in range(2):
            relleno(g, P0, Zone.LINEA_APOYO, 1, tipo=CardType.ARMA)
        castillo(g, P1, 10)
        g._registrar_y_disparar_etb(baron)
        responder_dracula(g, elegir=[otro.uid])
        # Fuerza 2 del Aliado elegido + 2 Armas.
        self.assertEqual(len(g.state.jugadores[P1].castillo), 6)

    def test_c1199_etb_sin_armas_solo_bota_la_fuerza(self):
        g, baron, otro = self._base(1199002)
        castillo(g, P1, 10)
        g._registrar_y_disparar_etb(baron)
        responder_dracula(g, elegir=[otro.uid])
        self.assertEqual(len(g.state.jugadores[P1].castillo), 8)

    def test_c1199_aliados_hacen_dano_al_destierro(self):
        g, baron, otro = self._base(1199003)
        self.assertEqual(g.destino_dano_combate(otro), "destierro")
        self.assertEqual(g.destino_dano_combate(baron), "destierro")

    def test_c1199_su_ataque_no_puede_cancelarse(self):
        g, baron, otro = self._base(1199004)
        castillo(g, P0, 4)
        castillo(g, P1, 4)
        otro.turno_entrada_juego = g.state.turno - 1
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([otro.uid])
        cancelados = E.cancelar_ataque(g, P1, carta=otro.uid)
        self.assertEqual(cancelados, [])
        self.assertIn(otro.uid, g.atacantes)
        motivos = [e.datos.get("motivo") for e in g.state.log.events
                   if e.tipo == "ataque_no_cancelado"]
        self.assertIn("continua_no_cancelar_ataque", motivos)

    def test_c1199_sin_baron_el_ataque_si_se_cancela(self):
        g = partida_dracula(1199005)
        otro = poner(g, P0, 1156, Zone.LINEA_DEFENSA)
        castillo(g, P0, 4)
        castillo(g, P1, 4)
        otro.turno_entrada_juego = g.state.turno - 1
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([otro.uid])
        cancelados = E.cancelar_ataque(g, P1, carta=otro.uid)
        self.assertEqual(cancelados, [otro.uid])
        self.assertNotIn(otro.uid, g.atacantes)


class AbrahamVanHelsing1041(PlantillaDracula):
    def test_c1041_etb_busca_aliado_y_arma(self):
        g = partida_dracula(1041001)
        aliado = relleno(g, P0, Zone.CASTILLO, 1, tipo=CardType.ALIADO)[0]
        arma = relleno(g, P0, Zone.CASTILLO, 1, tipo=CardType.ARMA)[0]
        entra(g, ABRAHAM, etb=True)
        responder_dracula(g)
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertIs(arma.zona, Zone.MANO)

    def test_c1041_activa_aliado_gana_fuerza_e_indestructible(self):
        g = partida_dracula(1041002)
        abraham = entra(g, ABRAHAM)
        aliado = poner(g, P0, 1156, Zone.LINEA_DEFENSA)
        activar_dracula(g, abraham, elegir=[aliado.uid])
        self.assertEqual(g.fuerza_efectiva(aliado), 3)
        self.assertTrue(g.es_indestructible(aliado))

    def test_c1041_prevenir_otro_aliado_y_no_a_si_mismo(self):
        g = partida_dracula(1041003)
        abraham = entra(g, ABRAHAM)
        otro = poner(g, P0, 1156, Zone.LINEA_DEFENSA)
        # Un Talisman oponente fixture destruye un Aliado de P0.
        t = colocar_dracula(g, P1, 1169, Zone.MANO)
        # Este Talismán es el doble de prueba que se redefine abajo; no es Trempulcahue real.
        g.habilidades[t.def_id].pop("coste_jugada", None)
        g.habilidades.setdefault(t.def_id, {"nombre": "fixture", "texto": ""})["resolucion_talisman"] = {
            "objetivos_declaracion": [{
                "clave": "objetivo", "clase": "carta",
                "zonas": ["linea_defensa", "linea_ataque", "linea_apoyo"],
                "de": "rival", "filtro": "aliado", "n": 1, "minimo": 1,
            }],
            "programa": [{"v": "destruir", "params": {
                "carta": {"ref": "objetivo"}}}],
        }
        for _ in range(2):
            g.state.oro_de_prueba(P1)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.jugar(t.uid))
        # P1 elige el Aliado a destruir.
        eleccion = g.elecciones[0]
        g.aplicar(Action.elegir_cartas([otro.uid]))
        # P0 responde con Abraham.
        acc = [a for a in g.acciones_legales(P0)
               if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == abraham.uid]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder_dracula(g, elegir=[otro.uid])
        self.assertIs(otro.zona, Zone.LINEA_DEFENSA)
        self.assertIs(abraham.zona, Zone.CASTILLO)
        self.assertIs(t.zona, Zone.CEMENTERIO)


class Keshalyi1113(PlantillaDracula):
    def test_c1113_al_jugar_talisman_roba_baraja_y_bota(self):
        g = partida_dracula(1113001)
        entra(g, KESHALYI)
        t = colocar_dracula(g, P0, 1169, Zone.MANO)
        # Este Talismán es el doble de prueba que se redefine abajo; no es Trempulcahue real.
        g.habilidades[t.def_id].pop("coste_jugada", None)
        g.habilidades.setdefault(t.def_id, {"nombre": "fixture", "texto": ""})["resolucion_talisman"] = {
            "objetivos_declaracion": [],
            "programa": [{"v": "generar_oro", "params": {"n": 1}}],
        }
        castillo(g, P0, 10)
        castillo(g, P1, 10)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.jugar(t.uid))
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 7)
        # Roba 1 y luego Baraja 1 de la mano: la mano no crece.
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)

    def test_c1113_limite_dos_por_turno(self):
        g = partida_dracula(1113002)
        entra(g, KESHALYI)
        castillo(g, P0, 20)
        castillo(g, P1, 20)
        # Relleno en la Mano para que el Barajar de Keshalyi no se lleve los
        # Talismanes que aun faltan por jugar.
        for _ in range(3):
            relleno(g, P0, Zone.MANO, 1)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        for _ in range(8):
            g.state.oro_de_prueba(P0)
        for i in range(3):
            t = colocar_dracula(g, P0, 1169 + i, Zone.MANO)
            # Este Talismán es el doble de prueba que se redefine abajo; no es Trempulcahue real.
            g.habilidades[t.def_id].pop("coste_jugada", None)
            g.habilidades.setdefault(t.def_id, {"nombre": "fixture", "texto": ""})["resolucion_talisman"] = {
                "objetivos_declaracion": [],
                "programa": [{"v": "generar_oro", "params": {"n": 1}}],
            }
            g.aplicar(Action.jugar(t.uid))
            responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 20 - 6)

    def test_c1113_fase_final_destierra_si_jugo_otro_aliado(self):
        g = partida_dracula(1113003)
        kesh = entra(g, KESHALYI)
        cementerio = [relleno(g, P0, Zone.CEMENTERIO, 1)[0] for _ in range(3)]
        # Keshalyi no se jugo este turno; basta con un Aliado jugado.
        aliado = colocar_dracula(g, P0, 1156, Zone.MANO)
        neutralizar_dracula(g, def_de_dracula(1156))
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.jugar(aliado.uid))
        g.state.tp = TP.FASE_FINAL_LIBRE
        g._disparar_ventana("fase_final")
        responder_dracula(g, elegir=[c.uid for c in cementerio])
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.DESTIERRO)), 3)

    def test_c1113_fase_final_sin_otro_aliado_no_ofrece(self):
        g = partida_dracula(1113004)
        entra(g, KESHALYI)
        for _ in range(3):
            relleno(g, P0, Zone.CEMENTERIO, 1)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.FASE_FINAL_LIBRE
        g._disparar_ventana("fase_final")
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.DESTIERRO)), 0)

    def test_c1113_aliados_oponentes_pierden_uno(self):
        g = partida_dracula(1113005)
        entra(g, KESHALYI)
        rival = poner(g, P1, 1156, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(rival), 1)


class Rugiaevit1180(PlantillaDracula):
    def test_c1180_etb_convierte_carta_rival_y_gana_control(self):
        g = partida_dracula(1180001)
        objetivo = poner(g, P1, 1156, Zone.LINEA_DEFENSA)
        rugia = entra(g, RUGIAEVIT, etb=True)
        responder_dracula(g, elegir=[objetivo.uid])
        self.assertIs(g.state.tipo_efectivo(objetivo), CardType.TOTEM)
        self.assertEqual(objetivo.controller, P0)
        self.assertIs(objetivo.zona, Zone.LINEA_APOYO)
        self.assertEqual(g.state.definicion_efectiva(objetivo).habilidad, "")

    def test_c1180_etb_sin_carta_rival_no_hace_nada(self):
        g = partida_dracula(1180002)
        entra(g, RUGIAEVIT, etb=True)
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P0].linea_apoyo), 0)

    def test_c1180_cementerio_destruye_totem_y_sube(self):
        g = partida_dracula(1180003)
        rugia = colocar_dracula(g, P0, RUGIAEVIT, Zone.CEMENTERIO)
        totem = relleno(g, P0, Zone.LINEA_APOYO, 1, tipo=CardType.TOTEM)[0]
        activar_dracula(g, rugia)
        self.assertIs(rugia.zona, Zone.MANO)
        self.assertIs(totem.zona, Zone.CEMENTERIO)

    def test_c1180_sin_totem_la_activada_no_se_ofrece(self):
        g = partida_dracula(1180004)
        rugia = colocar_dracula(g, P0, RUGIAEVIT, Zone.CEMENTERIO)
        self.assertFalse(activaciones_dracula(g, rugia))

    def test_c1180_con_totem_se_ofrece(self):
        g = partida_dracula(1180005)
        rugia = colocar_dracula(g, P0, RUGIAEVIT, Zone.CEMENTERIO)
        relleno(g, P0, Zone.LINEA_APOYO, 1, tipo=CardType.TOTEM)
        self.assertTrue(activaciones_dracula(g, rugia))


if __name__ == "__main__":
    unittest.main()
