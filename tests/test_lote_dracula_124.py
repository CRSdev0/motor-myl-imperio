"""Lote 124 de la edicion Dracula: #1099 y #1212.

Clausulas compartidas:
- #1099 Senal de la Bestia (Talisman, coste 1): «Cuando lo juegues, elige un
  efecto: - Un Aliado pierde 3 de Fuerza, debe bloquear este turno y Robas una
  carta. - Tus Aliados ganan Furia y no se puede Botar ni Desterrar mas de diez
  cartas de cada Castillo este turno.»
- #1212 Pan de Muerto (Oro): «En tu Vigilia, una vez por turno, puedes pagarlo
  para buscar un Talisman o Totem de coste 2 o mas en tu Castillo y jugarlo
  reduciendo su coste en un Oro. Solo se puede Botar y/o Desterrar hasta quince
  cartas de cada Castillo por turno y tus Aliados son Indestructibles mientras
  bloquean.»

La unica primitiva compartida es el tope de Botar/Desterrar por Castillo y
turno. El resto es data: modos del Talisman, busqueda con reduccion y continua
de Indestructible.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, activaciones_dracula, colocar_dracula,
    def_de_dracula, jugar_dracula, neutralizar_dracula, partida_dracula,
    relleno_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import estado_temporal  # noqa: E402
from myl.engine.costes import (  # noqa: E402
    Coste, pagar_accion, puede_pagar_accion,
)
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
SENAL = 1099
PAN = 1212
TOTEM_2 = 1017       # Cementerio Maldito, Totem de coste 2
ALIADO = 1152        # Duque Godofredo, Aliado


def base(seed):
    g = partida_dracula(seed)
    for j in (P0, P1):
        for z in Zone:
            g.state.jugadores[j].zona(z).clear()
    g.state.turno = 5
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    return g


def jugar_senal(g, modo, elegir=()):
    senal = colocar_dracula(g, P0, SENAL, Zone.MANO)
    jugar_dracula(g, senal)
    responder_dracula(g, opcion=modo, elegir=elegir)
    return senal


def montar_pan(g, *, objetivo=True, oro=True):
    pan = colocar_dracula(g, P0, PAN, Zone.RESERVA_ORO)
    g.registrar_habilidades_de(pan)
    target = None
    if objetivo:
        target = colocar_dracula(g, P0, TOTEM_2, Zone.CASTILLO)
        neutralizar_dracula(g, def_de_dracula(TOTEM_2))
    if oro:
        g.state.oro_de_prueba(P0)
    return pan, target


class SenalDeLaBestia1099(PlantillaDracula):
    def test_c1099_entrada_del_catalogo(self):
        e = self.assert_entrada(SENAL, completo_carta=True)
        res = e["resolucion_talisman"]
        self.assertEqual(res["elige"], {"min": 1, "max": 1})
        ids = [m["id"] for m in res["modos_declaracion"]]
        self.assertEqual(ids, ["perder_fuerza_bloquear_robar",
                               "furia_tope_castillos"])
        modo1 = res["modos_declaracion"][0]
        self.assertEqual(modo1["objetivos_declaracion"][0]["de"], "cualquiera")
        self.assertEqual([p["v"] for p in modo1["programa"]],
                         ["modificar_fuerza", "conceder_estado", "robar"])
        modo2 = res["modos_declaracion"][1]["programa"]
        self.assertEqual(modo2[0]["v"], "conceder_keyword")
        self.assertEqual(modo2[0]["params"]["keyword"], "furia")
        self.assertTrue(modo2[0]["params"]["todas"])
        self.assertEqual(modo2[1]["v"], "limitar_botar_desterrar_castillo")
        self.assertEqual(modo2[1]["params"]["n"], 10)

    def test_c1099_modo1_un_aliado_pierde_tres_bloquea_y_roba(self):
        g = base(1241001)
        relleno_dracula(g, P0, Zone.CASTILLO, 2)
        aliado = colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        antes = g.fuerza_efectiva(aliado)
        mano_antes = {c.uid for c in g.state.jugadores[P0].mano}
        senal = jugar_senal(g, "perder_fuerza_bloquear_robar", [aliado.uid])
        mano_despues = {c.uid for c in g.state.jugadores[P0].mano}
        self.assertEqual(g.fuerza_efectiva(aliado), antes - 3)
        self.assertTrue(estado_temporal(aliado, "debe_bloquear"))
        self.assertNotIn(senal.uid, mano_despues)
        self.assertEqual(len(mano_despues - mano_antes), 1)
        self.assertIs(senal.zona, Zone.CEMENTERIO)

    def test_c1099_modo1_puede_afectar_a_un_aliado_rival(self):
        g = base(1241002)
        relleno_dracula(g, P0, Zone.CASTILLO, 2)
        rival = colocar_dracula(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        antes = g.fuerza_efectiva(rival)
        jugar_senal(g, "perder_fuerza_bloquear_robar", [rival.uid])
        self.assertEqual(g.fuerza_efectiva(rival), antes - 3)
        self.assertTrue(estado_temporal(rival, "debe_bloquear"))

    def test_c1099_modo2_aliados_propios_ganan_furia(self):
        g = base(1241003)
        propio = colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        otro = colocar_dracula(g, P0, ALIADO, Zone.LINEA_APOYO)
        rival = colocar_dracula(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        jugar_senal(g, "furia_tope_castillos")
        self.assertTrue(g.es_con_furia(propio))
        self.assertTrue(g.es_con_furia(otro))
        self.assertFalse(g.es_con_furia(rival))

    def test_c1099_modo2_aplica_el_tope_diez(self):
        g = base(1241004)
        colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        jugar_senal(g, "furia_tope_castillos")
        self.assertEqual(C.limite_botar_desterrar_castillo(g), 10)

    def test_c1099_la_furia_es_solo_para_los_aliados_actuales(self):
        g = base(1241005)
        colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        jugar_senal(g, "furia_tope_castillos")
        tarde = colocar_dracula(g, P0, ALIADO, Zone.LINEA_APOYO)
        self.assertFalse(g.es_con_furia(tarde))

    def test_c1099_sin_aliado_resuelve_el_modo_del_tope(self):
        g = base(1241006)
        jugar_senal(g, "perder_fuerza_bloquear_robar")
        self.assertEqual(C.limite_botar_desterrar_castillo(g), 10)

    def test_c1099_el_tope_caduca_al_siguiente_turno(self):
        g = base(1241007)
        colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        jugar_senal(g, "furia_tope_castillos")
        self.assertEqual(C.limite_botar_desterrar_castillo(g), 10)
        g.state.turno += 1
        self.assertIsNone(C.limite_botar_desterrar_castillo(g))


class PanDeMuerto1212(PlantillaDracula):
    def test_c1212_entrada_del_catalogo(self):
        e = self.assert_entrada(PAN, completo_carta=True)
        act = e["activadas"][0]
        self.assertEqual(act["momentos"], ["vigilia_propia"])
        self.assertTrue(act["una_vez_por_turno"])
        self.assertEqual(act["coste"],
                         {"tipo": "accion", "accion": "pagar",
                          "fuente": True})
        buscar = act["programa"][0]["params"]
        self.assertEqual(buscar["destino"], "jugar")
        self.assertEqual(buscar["filtro"], "talisman_o_totem_coste_2_o_mas")
        self.assertEqual(buscar["reduccion_coste"],
                         {"cantidad": 1, "minimo": 0})
        restr = e["restricciones"][0]
        self.assertEqual(restr["prohibe"], "limite_botar_desterrar_castillo")
        self.assertEqual(restr["n"], 15)
        self.assertEqual(restr["alcance"], "ambos")
        cont = e["continuas"][0]
        self.assertEqual(cont["ambito"], "aliados_propios")
        self.assertEqual(cont["filtro"], {"estado": "bloqueando"})
        self.assertEqual(cont["efectos"],
                         [{"tipo": "keyword", "keyword": "indestructible"}])

    def test_c1212_activa_en_vigilia_y_juega_totem_reducido(self):
        g = base(1242001)
        pan, target = montar_pan(g)
        acc = activaciones_dracula(g, pan, P0)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        responder_dracula(g, elegir=[target.uid])
        self.assertIs(pan.zona, Zone.ORO_PAGADO)
        self.assertTrue(target.zona.en_juego)
        self.assertEqual(g.state.jugadores[P0].reserva_oro, [])
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 0)
        self.assertEqual(C.limite_botar_desterrar_castillo(g), 15)

    def test_c1212_no_se_activa_fuera_de_la_vigilia(self):
        g = base(1242002)
        pan, _ = montar_pan(g)
        g.state.tp = TP.FASE_FINAL_LIBRE
        self.assertEqual(activaciones_dracula(g, pan, P0), [])

    def test_c1212_una_vez_por_turno(self):
        g = base(1242003)
        pan, target = montar_pan(g)
        g.aplicar(activaciones_dracula(g, pan, P0)[0])
        responder_dracula(g, elegir=[target.uid])
        self.assertEqual(activaciones_dracula(g, pan, P0), [])

    def test_c1212_el_jugar_desde_el_castillo_no_consume_el_tope(self):
        g = base(1242004)
        pan, target = montar_pan(g)
        g.aplicar(activaciones_dracula(g, pan, P0)[0])
        responder_dracula(g, elegir=[target.uid])
        self.assertEqual(
            g.state.jugadores[P0].botadas_desterradas_castillo_este_turno, 0)

    def test_c1212_indestructible_mientras_bloquea(self):
        g = base(1242005)
        colocar_dracula(g, P0, PAN, Zone.RESERVA_ORO)
        propio = colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        libre = colocar_dracula(g, P0, ALIADO, Zone.LINEA_APOYO)
        rival = colocar_dracula(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        atacante = colocar_dracula(g, P1, ALIADO, Zone.LINEA_ATAQUE)
        self.assertFalse(g.es_indestructible(propio))
        g.bloqueos[propio.uid] = atacante.uid
        self.assertTrue(g.es_indestructible(propio))
        self.assertFalse(g.es_indestructible(libre))
        self.assertFalse(g.es_indestructible(rival))

    def test_c1212_tope_quince_y_por_cada_castillo(self):
        g = base(1242006)
        colocar_dracula(g, P0, PAN, Zone.RESERVA_ORO)
        relleno_dracula(g, P0, Zone.CASTILLO, 16)
        relleno_dracula(g, P1, Zone.CASTILLO, 16)
        self.assertEqual(g.state.botar_castillo(
            P0, 16, es_dano=False), 15)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 1)
        self.assertEqual(
            g.state.jugadores[P0].botadas_desterradas_castillo_este_turno, 15)
        self.assertEqual(g.state.botar_castillo(
            P0, 1, es_dano=False), 0)
        self.assertEqual(g.state.botar_castillo(
            P1, 16, es_dano=False), 15)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 1)

    def test_c1212_tope_cuenta_el_dano_de_combate(self):
        g = base(1242007)
        colocar_dracula(g, P0, PAN, Zone.RESERVA_ORO)
        relleno_dracula(g, P1, Zone.CASTILLO, 5)
        g.conceder_limite_botar_desterrar_castillo(3)
        self.assertEqual(g.state.danar_castillo(P1, 5), 3)
        self.assertEqual(
            g.state.jugadores[P1].botadas_desterradas_castillo_este_turno, 3)
        self.assertEqual(g.state.danar_castillo(P1, 1), 0)

    def test_c1212_tope_bloquea_botar_de_coste(self):
        g = base(1242008)
        colocar_dracula(g, P0, PAN, Zone.RESERVA_ORO)
        relleno_dracula(g, P0, Zone.CASTILLO, 5)
        g.conceder_limite_botar_desterrar_castillo(2)
        coste = Coste(accion="botar", n=3)
        self.assertFalse(puede_pagar_accion(g, P0, coste)[0])
        g.state.limites_botar_desterrar_castillo.clear()
        g.conceder_limite_botar_desterrar_castillo(4)
        self.assertTrue(puede_pagar_accion(g, P0, coste)[0])
        pagar_accion(g, P0, coste)
        self.assertEqual(
            g.state.jugadores[P0].botadas_desterradas_castillo_este_turno, 3)

    def test_c1212_tope_bloquea_desterrar_de_coste(self):
        g = base(1242009)
        colocar_dracula(g, P0, PAN, Zone.RESERVA_ORO)
        relleno_dracula(g, P1, Zone.CASTILLO, 5)
        g.conceder_limite_botar_desterrar_castillo(1)
        coste = Coste(accion="desterrar_castillo", n=2, de="rival")
        self.assertFalse(puede_pagar_accion(g, P0, coste)[0])
        g.state.limites_botar_desterrar_castillo.clear()
        g.conceder_limite_botar_desterrar_castillo(2)
        self.assertTrue(puede_pagar_accion(g, P0, coste)[0])
        pagar_accion(g, P0, coste)
        self.assertEqual(
            g.state.jugadores[P1].botadas_desterradas_castillo_este_turno, 2)

    def test_c1212_tope_se_reinicia_al_comenzar_el_turno(self):
        g = base(1242010)
        colocar_dracula(g, P0, PAN, Zone.RESERVA_ORO)
        g.state.jugadores[P0].botadas_desterradas_castillo_este_turno = 3
        g._avanzar_turno()
        self.assertEqual(
            g.state.jugadores[P0].botadas_desterradas_castillo_este_turno, 0)
        self.assertEqual(
            g.state.jugadores[P1].botadas_desterradas_castillo_este_turno, 0)

    def test_c1212_tope_recorta_desterrar_de_efecto(self):
        g = base(1242012)
        colocar_dracula(g, P0, PAN, Zone.RESERVA_ORO)
        cartas = relleno_dracula(g, P1, Zone.CASTILLO, 4)
        g.conceder_limite_botar_desterrar_castillo(2)
        movidas = g.desterrar_varias(cartas, razon="desterrada")
        self.assertEqual(len(movidas), 2)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 2)
        self.assertEqual(
            g.state.jugadores[P1].botadas_desterradas_castillo_este_turno, 2)

    def test_c1212_tope_combina_botar_y_desterrar(self):
        g = base(1242013)
        colocar_dracula(g, P0, PAN, Zone.RESERVA_ORO)
        relleno_dracula(g, P0, Zone.CASTILLO, 6)
        g.conceder_limite_botar_desterrar_castillo(3)
        self.assertEqual(g.state.botar_castillo(P0, 2, es_dano=False), 2)
        cartas = relleno_dracula(g, P0, Zone.CASTILLO, 4)
        movidas = g.desterrar_varias(cartas, razon="desterrada")
        self.assertEqual(len(movidas), 1)
        self.assertEqual(
            g.state.jugadores[P0].botadas_desterradas_castillo_este_turno, 3)

    def test_c1212_tope_cuenta_lo_movido_antes_de_activarse(self):
        g = base(1242014)
        relleno_dracula(g, P0, Zone.CASTILLO, 4)
        self.assertEqual(g.state.botar_castillo(P0, 2, es_dano=False), 2)
        colocar_dracula(g, P0, PAN, Zone.RESERVA_ORO)
        self.assertEqual(g.restante_botar_desterrar_castillo(P0), 13)

    def test_c1212_el_tope_termina_al_salir_pan(self):
        g = base(1242015)
        pan = colocar_dracula(g, P0, PAN, Zone.RESERVA_ORO)
        self.assertEqual(C.limite_botar_desterrar_castillo(g), 15)
        g.state.mover(pan, Zone.CEMENTERIO, razon="destruida")
        self.assertIsNone(C.limite_botar_desterrar_castillo(g))

    def test_c1099_tope_diez_recorta_botar(self):
        g = base(1241008)
        colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        jugar_senal(g, "furia_tope_castillos")
        relleno_dracula(g, P0, Zone.CASTILLO, 11)
        self.assertEqual(g.state.botar_castillo(P0, 11, es_dano=False), 10)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 1)
        self.assertEqual(g.state.botar_castillo(P0, 1, es_dano=False), 0)

    def test_c1212_tambien_juega_un_talisman_de_coste_2(self):
        g = base(1242016)
        pan = colocar_dracula(g, P0, PAN, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(pan)
        target = colocar_dracula(g, P0, 1077, Zone.CASTILLO)  # Talisman coste 2
        g.state.oro_de_prueba(P0)
        g.aplicar(activaciones_dracula(g, pan, P0)[0])
        responder_dracula(g, elegir=[target.uid])
        self.assertNotIn(target, g.state.jugadores[P0].castillo)
        self.assertIs(target.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].reserva_oro), 0)

    def test_c1212_no_juega_un_totem_de_coste_1(self):
        g = base(1242017)
        pan = colocar_dracula(g, P0, PAN, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(pan)
        target = colocar_dracula(g, P0, 1048, Zone.CASTILLO)  # Totem coste 1
        neutralizar_dracula(g, def_de_dracula(1048))
        g.state.oro_de_prueba(P0)
        g.aplicar(activaciones_dracula(g, pan, P0)[0])
        responder_dracula(g)
        self.assertIs(target.zona, Zone.CASTILLO)
        self.assertIs(pan.zona, Zone.ORO_PAGADO)
        self.assertEqual(len(g.state.jugadores[P0].reserva_oro), 1)

    def test_c1099_y_c1212_comparten_el_tope_mas_estricto(self):
        g = base(1242011)
        colocar_dracula(g, P0, PAN, Zone.RESERVA_ORO)
        colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        jugar_senal(g, "furia_tope_castillos")
        self.assertEqual(C.limite_botar_desterrar_castillo(g), 10)
        g._avanzar_turno()
        self.assertEqual(C.limite_botar_desterrar_castillo(g), 15)


if __name__ == "__main__":
    unittest.main()
