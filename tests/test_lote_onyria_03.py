"""Lote 03 de Onyria (F0): reimpresiones exactas, 9 fichas.

* 3295 Tetramorfo (Vigilantes #212)
* 3293 Compendium Maleficarum (Vigilantes #210)
* 3290 Huitzilin (Vigilantes #207)
* 3302 Directorium Inquisitorum (Vigilantes #219)
* 3300 Flor de Lis (Vigilantes #217)
* 3315 Dulce Canasta (Vigilantes #236)
* 3304 Was (Vigilantes #221)
* 3014 / 3015 Dracula (Libertadores #2247)
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activar_onyria, colocar_onyria, entrada_de_onyria, eventos_onyria,
    partida_onyria, poner_oro_onyria, responder_onyria,
)

P0, P1 = 0, 1
ALIADO = 3265
TALISMAN = 3322


def _activo(g, jugador=0):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False


class LoteOnyria03(unittest.TestCase):
    # ------------------------------------------------------------ 3295
    def test_c3295_etb_roba_una(self):
        g = partida_onyria(1)
        tet = colocar_onyria(g, P0, 3295, Zone.MANO)
        for _ in range(3):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        poner_oro_onyria(g, tet)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c3295_silencia_la_carta_y_sus_copias_hasta_la_fase_final(self):
        g = partida_onyria(1)
        tet = colocar_onyria(g, P0, 3295, Zone.RESERVA_ORO)
        coste = colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
        objetivo = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        copia = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        _activo(g)
        acc = [a for a in g.acciones_legales(P0)
               if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == tet.uid]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        responder_onyria(g)
        self.assertIs(coste.zona, Zone.DESTIERRO)
        self.assertTrue(C.silenciada(g, objetivo))
        self.assertTrue(C.silenciada(g, copia))
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(C.silenciada(g, objetivo))

    # ------------------------------------------------------------ 3293
    def test_c3293_etb_nombra_y_prohibe_jugar(self):
        g = partida_onyria(1)
        en_mano = colocar_onyria(g, P1, ALIADO, Zone.MANO)
        comp = colocar_onyria(g, P0, 3293, Zone.RESERVA_ORO)
        _activo(g)
        g._registrar_y_disparar_etb(comp)
        responder_onyria(g, opcion=g.state.nombre_de(en_mano))
        for _ in range(3):
            g.state.oro_de_prueba(P1)
        self.assertFalse(g.puede_jugar_carta(P1, en_mano)[0])

    def test_c3293_comienzo_vigilia_desterrar_otra_para_subir(self):
        g = partida_onyria(1)
        comp = colocar_onyria(g, P0, 3293, Zone.CEMENTERIO)
        otra = colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
        g.registrar_habilidades_de(comp)
        _activo(g)
        g._disparar_ventana("comienzo_vigilia")
        responder_onyria(g, elegir=[otra.uid])
        self.assertIs(otra.zona, Zone.DESTIERRO)
        self.assertIs(comp.zona, Zone.MANO)

    # ------------------------------------------------------------ 3290
    def test_c3290_una_copia_y_barajarlo_para_cancelar(self):
        e = entrada_de_onyria(3290)
        self.assertEqual(e["limites"], [{"tipo": "controlar_copias", "n": 1}])
        act = e["activadas"][0]
        self.assertEqual(act["coste"]["accion"], "barajar")
        self.assertIs(act["coste"]["fuente"], True)
        self.assertEqual(act["respuesta"], {"categoria": "cancelar"})
        self.assertIs(act["programa"][0]["params"]["no_reutilizable"],
                      True)

    # ------------------------------------------------------------ 3302
    def test_c3302_etb_desde_mano_busca_un_oro(self):
        g = partida_onyria(1)
        directorium = colocar_onyria(g, P0, 3302, Zone.MANO)
        oro = colocar_onyria(g, P0, 3296, Zone.CASTILLO)
        poner_oro_onyria(g, directorium)
        responder_onyria(g, elegir=[oro.uid])
        self.assertIs(oro.zona, Zone.MANO)

    def test_c3302_desde_cementerio_en_vez_de_eso_roba_dos(self):
        e = entrada_de_onyria(3302)
        self.assertEqual(e["jugable_desde"], ["cementerio"])
        eventos = [p["evento"] for p in e["programa"]]
        self.assertEqual(eventos, ["etb", "etb"])
        self.assertIs(e["programa"][0]["condiciones"][0]["negar"], True)
        self.assertEqual(
            e["programa"][1]["condiciones"][0],
            {"tipo": "fuente_entro_desde", "zonas": ["cementerio"]})

    # ------------------------------------------------------------ 3300
    def test_c3300_etb_muestra_hasta_un_oro(self):
        g = partida_onyria(1)
        fl = colocar_onyria(g, P0, 3300, Zone.MANO)
        oro = colocar_onyria(g, P0, 3296, Zone.CASTILLO)
        poner_oro_onyria(g, fl)
        self.assertIs(oro.zona, Zone.MANO)
        self.assertTrue(eventos_onyria(g, "mostrar_resuelto"))

    def test_c3300_descarta_oro_para_cancelar_dos_ataques(self):
        e = entrada_de_onyria(3300)
        act = e["activadas"][0]
        self.assertEqual(act["coste"]["accion"], "descartar")
        self.assertEqual(act["coste"]["filtro"], "oro")
        self.assertEqual(act["objetivos_declaracion"][0]["n"], 2)
        self.assertEqual(act["objetivos_declaracion"][0]["filtro"],
                         "coste_2_o_menos")
        self.assertEqual(act["programa"][0]["v"], "cancelar_ataque")

    # ------------------------------------------------------------ 3315
    def test_c3315_etb_busca_un_oro_en_castillo_o_cementerio(self):
        g = partida_onyria(1)
        dc = colocar_onyria(g, P0, 3315, Zone.MANO)
        oro = colocar_onyria(g, P0, 3296, Zone.CEMENTERIO)
        poner_oro_onyria(g, dc)
        responder_onyria(g, opcion="cementerio_propio", elegir=[oro.uid])
        self.assertIs(oro.zona, Zone.MANO)

    def test_c3315_un_aliado_gana_o_pierde_dos_permanente(self):
        g = partida_onyria(1)
        dc = colocar_onyria(g, P0, 3315, Zone.RESERVA_ORO)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        base = g.fuerza_efectiva(aliado)
        activar_onyria(g, dc, 0, aliado.uid)
        self.assertEqual(g.fuerza_efectiva(aliado), base + 2)
        # El modo "pierde" es una opcion distinta.
        g2 = partida_onyria(2)
        dc2 = colocar_onyria(g2, P0, 3315, Zone.RESERVA_ORO)
        otro = colocar_onyria(g2, P0, ALIADO, Zone.LINEA_DEFENSA)
        base2 = g2.fuerza_efectiva(otro)
        activar_onyria(g2, dc2, 1, otro.uid)
        self.assertEqual(g2.fuerza_efectiva(otro), base2 - 2)

    def test_c3315_en_reserva_aliados_coste_1_no_desterrables(self):
        g = partida_onyria(1)
        colocar_onyria(g, P0, 3315, Zone.RESERVA_ORO)
        barato = colocar_onyria(g, P0, 3269, Zone.LINEA_DEFENSA)  # coste 1
        fuente = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        self.assertEqual(
            E.desterrar(g, P0, carta=barato.uid, fuente=fuente), [])
        self.assertIs(barato.zona, Zone.LINEA_DEFENSA)

    # ------------------------------------------------------------ 3304
    def test_c3304_etb_muestra_dos_no_talismanes(self):
        g = partida_onyria(1)
        was = colocar_onyria(g, P0, 3304, Zone.MANO)
        a = colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        b = colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        tal = colocar_onyria(g, P0, TALISMAN, Zone.CASTILLO)
        poner_oro_onyria(g, was)
        if g.elecciones:
            responder_onyria(g)
        self.assertIs(a.zona, Zone.MANO)
        self.assertIs(b.zona, Zone.MANO)
        self.assertIs(tal.zona, Zone.CASTILLO)
        self.assertTrue(eventos_onyria(g, "mostrar_resuelto"))

    def test_c3304_fase_final_si_tres_aliados_desterrar_dos(self):
        g = partida_onyria(1)
        was = colocar_onyria(g, P0, 3304, Zone.RESERVA_ORO)
        for _ in range(3):
            colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        a = colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
        b = colocar_onyria(g, P1, ALIADO, Zone.CEMENTERIO)
        _activo(g)
        g.state.tp = TP.FASE_FINAL_LIBRE
        acts = [x for x in g.acciones_legales(P0)
                if x.tipo.name == "ACTIVAR_HABILIDAD" and x.uid == was.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        responder_onyria(g)
        self.assertTrue(a.zona is Zone.DESTIERRO or b.zona is Zone.DESTIERRO)

    def test_c3304_habilidad_no_cancelable(self):
        e = entrada_de_onyria(3304)
        r = e["restricciones"][0]
        self.assertEqual(r["prohibe"], "ser_cancelado")
        self.assertEqual(r["habilidad"],
                         "activada:was_fase_final_desterrar_dos")

    # ------------------------------------------------------------ 3014
    def _dracula_etb(self, numero):
        g = partida_onyria(1)
        dracula = colocar_onyria(g, P0, numero, Zone.MANO)
        for _ in range(3):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        poner_oro_onyria(g, dracula)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    def _dracula_previene(self, numero):
        e = entrada_de_onyria(numero)
        act = e["activadas"][0]
        self.assertEqual(len(act["opciones"]), 2)
        for op in act["opciones"]:
            self.assertEqual(op["programa"][0]["v"], "convertir")
            self.assertEqual(op["programa"][0]["params"]["a"], "oro")
            self.assertIs(op["programa"][0]["params"]["sin_habilidad"], True)
            self.assertEqual(op["programa"][1]["v"], "prevenir")

    def _dracula_cancela_ataques(self, numero):
        e = entrada_de_onyria(numero)
        act = e["activadas"][1]
        self.assertEqual(act["zona"], ["mano", "cementerio"])
        self.assertEqual(act["coste"]["accion"], "desterrar")
        self.assertEqual(act["objetivos_declaracion"][0]["n"], 2)
        self.assertEqual(act["programa"][0]["v"], "cancelar_ataque")

    def _dracula_no_cancelable(self, numero):
        r = entrada_de_onyria(numero)["restricciones"][0]
        self.assertEqual(r["prohibe"], "ser_cancelado")
        self.assertEqual(r["objetivo"], "habilidades_de_si_misma")

    def test_c3014_etb_roba_dos(self):
        self._dracula_etb(3014)

    def test_c3014_previene_cancelacion_o_anulacion(self):
        self._dracula_previene(3014)

    def test_c3014_desterrarlo_para_cancelar_dos_ataques(self):
        self._dracula_cancela_ataques(3014)

    def test_c3014_sus_habilidades_no_pueden_ser_canceladas(self):
        self._dracula_no_cancelable(3014)

    def test_c3015_etb_roba_dos(self):
        self._dracula_etb(3015)

    def test_c3015_previene_cancelacion_o_anulacion(self):
        self._dracula_previene(3015)

    def test_c3015_desterrarlo_para_cancelar_dos_ataques(self):
        self._dracula_cancela_ataques(3015)

    def test_c3015_sus_habilidades_no_pueden_ser_canceladas(self):
        self._dracula_no_cancelable(3015)


if __name__ == "__main__":
    unittest.main()
