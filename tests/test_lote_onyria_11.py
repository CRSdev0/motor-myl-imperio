"""Lote 11 de Onyria (F1): Aliados, Totem, Arma y Talismanes.

* 3050 Mana-Yood-Sushai (parcial: falta la restriccion de ataque por Totems).
* 3053 Humpty Dumpty (parcial: falta entrar bajo el control del oponente).
* 3075 Antartica.
* 3087 / 3186 Serpiente Verde.
* 3101 / 3200 Profesor Challenger.
* 3111 / 3210 Danza del Cuchillo.
* 3146 / 3245 Mi-Go.
* 3153 / 3252 Guia del Guardian.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, GameError, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import keywords_efectivas  # noqa: E402
from myl.engine.keywords import KW_INDESTRUCTIBLE, KW_NO_ATAQUE  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activaciones_onyria, activar_onyria, colocar_onyria, def_de_onyria,
    entrada_de_onyria, jugar_onyria, neutralizar_onyria, partida_onyria,
    responder_onyria,
)

P0, P1 = 0, 1
ALIADO = 3052          # 2/2 sin programa (inerte de relleno).
ALIADO_1 = 3128        # Tormenta Feroz: Aliado de coste 1.
ALIADO_3 = 3129        # Gente Reptil: Aliado de coste 3, fuerza 4.
ORO = 3014             # Oro real; se neutraliza cuando hace falta.


def _oro(g, jugador, n=1):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def _activo(g, jugador):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False


def _rellenar_castillo(g, jugador, n=6, numero=ALIADO_3):
    return [colocar_onyria(g, jugador, numero, Zone.CASTILLO)
            for _ in range(n)]


class LoteOnyria11(unittest.TestCase):
    # ------------------------------------------------------------ 3050
    def test_c3050_busca_oro_y_carta_de_coste_2(self):
        g = partida_onyria(1)
        neutralizar_onyria(g, def_de_onyria(ORO))
        mana = colocar_onyria(g, P0, 3050, Zone.LINEA_DEFENSA)
        oro = colocar_onyria(g, P0, ORO, Zone.CASTILLO)
        caro = colocar_onyria(g, P0, ALIADO_3, Zone.CASTILLO)
        _rellenar_castillo(g, P0, 4, ALIADO)
        _activo(g, P0)
        activar_onyria(g, mana, 0, oro.uid, caro.uid)
        mano = g.state.jugadores[P0].zona(Zone.MANO)
        self.assertIn(oro, mano)
        self.assertIn(caro, mano)
        self.assertTrue(keywords_efectivas(mana) & KW_INDESTRUCTIBLE)
        self.assertEqual(activaciones_onyria(g, mana, P0), [])

    def test_c3050_restriccion_de_ataque_por_totems(self):
        e = entrada_de_onyria(3050)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        colocar_onyria(g, P0, 3050, Zone.LINEA_DEFENSA)
        for _ in range(2):
            colocar_onyria(g, P0, 3155, Zone.LINEA_APOYO)
        barato = colocar_onyria(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        caro = colocar_onyria(g, P0, ALIADO_3, Zone.LINEA_DEFENSA)
        self.assertFalse(C.puede_atacar_con(g, barato)[0])
        self.assertTrue(C.puede_atacar_con(g, caro)[0])
        for _ in range(2):
            colocar_onyria(g, P1, 3155, Zone.LINEA_APOYO)
        rival = colocar_onyria(g, P1, ALIADO_1, Zone.LINEA_DEFENSA)
        self.assertFalse(C.puede_atacar_con(g, rival)[0])

    # ------------------------------------------------------------ 3053
    def test_c3053_auras_de_fuerza_y_obligacion_de_atacar(self):
        g = partida_onyria(1)
        humpty = colocar_onyria(g, P0, 3053, Zone.LINEA_DEFENSA)
        propio = colocar_onyria(g, P0, ALIADO_3, Zone.LINEA_DEFENSA)
        rival = colocar_onyria(g, P1, ALIADO_3, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(humpty), 1)
        self.assertEqual(g.fuerza_efectiva(propio), 3)   # 4 - 1
        self.assertEqual(g.fuerza_efectiva(rival), 5)    # 4 + 1
        self.assertTrue(keywords_efectivas(humpty) & KW_INDESTRUCTIBLE)

    def test_c3053_indestructible(self):
        g = partida_onyria(1)
        humpty = colocar_onyria(g, P0, 3053, Zone.LINEA_DEFENSA)
        self.assertTrue(keywords_efectivas(humpty) & KW_INDESTRUCTIBLE)

    def test_c3053_auras_de_fuerza(self):
        g = partida_onyria(1)
        colocar_onyria(g, P0, 3053, Zone.LINEA_DEFENSA)
        propio = colocar_onyria(g, P0, ALIADO_3, Zone.LINEA_DEFENSA)
        rival = colocar_onyria(g, P1, ALIADO_3, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(propio), 3)   # 4 - 1
        self.assertEqual(g.fuerza_efectiva(rival), 5)    # 4 + 1

    def test_c3053_no_puede_anularse_ni_perder_habilidad(self):
        g = partida_onyria(1)
        humpty = colocar_onyria(g, P0, 3053, Zone.LINEA_DEFENSA)
        e = entrada_de_onyria(3053)
        self.assertEqual(e["inmunidades"], ["anular"])
        self.assertTrue(C.protegida(g, humpty))

    def test_c3053_entra_bajo_control_del_oponente(self):
        e = entrada_de_onyria(3053)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        humpty = colocar_onyria(g, P0, 3053, Zone.MANO)
        jugar_onyria(g, humpty)
        self.assertIs(humpty.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(humpty.controller, P1)

    def test_c3053_aliados_de_fuerza_1_deben_atacar(self):
        g = partida_onyria(1)
        humpty = colocar_onyria(g, P0, 3053, Zone.MANO)
        jugar_onyria(g, humpty)
        uno = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        dos = colocar_onyria(g, P1, ALIADO_3, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        neutralizar_onyria(g, def_de_onyria(ALIADO_3))
        self.assertEqual(g.fuerza_efectiva(uno), 1)
        self.assertTrue(C.obliga_atacar(g, uno))
        self.assertEqual(g.fuerza_efectiva(dos), 3)
        self.assertFalse(C.obliga_atacar(g, dos))

    # ------------------------------------------------------------ 3075
    def test_c3075_genera_oro_si_ataco_en_turno_anterior(self):
        g = partida_onyria(1)
        antarctica = colocar_onyria(g, P0, 3075, Zone.LINEA_APOYO)
        _activo(g, P0)
        self.assertEqual(activaciones_onyria(g, antarctica, P0), [])
        g.state.jugadores[P0].ataco_turno_anterior = True
        acts = activaciones_onyria(g, antarctica, P0)
        self.assertTrue(acts)
        g.aplicar(acts[0])
        responder_onyria(g)
        p = g.state.jugadores[P0]
        self.assertEqual(p.oro_virtual, 1)
        credito = p.creditos_oro_virtual[0]
        self.assertEqual(credito.restriccion.tipos, ("Aliados",))
        self.assertIsNotNone(credito.efecto_al_usar)

    def test_c3075_tus_aliados_ganan_dos_de_fuerza(self):
        g = partida_onyria(1)
        colocar_onyria(g, P0, 3075, Zone.LINEA_APOYO)
        propio = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(propio), 4)  # 2 + 2

    def test_c3075_cementerio_rival_pierde_habilidad(self):
        g = partida_onyria(1)
        colocar_onyria(g, P0, 3075, Zone.LINEA_APOYO)
        del_rival = colocar_onyria(g, P1, ALIADO_3, Zone.CEMENTERIO)
        self.assertTrue(C.silenciada(g, del_rival))

    # ------------------------------------------------------ 3087 / 3186
    def _probar_serpiente_genera_oro(self, numero):
        g = partida_onyria(1)
        serpiente = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        _activo(g, P0)
        acc = activaciones_onyria(g, serpiente, P0)[0]
        g.aplicar(acc)
        responder_onyria(g, aceptar=False)
        self.assertIs(serpiente.zona, Zone.CEMENTERIO)
        p = g.state.jugadores[P0]
        self.assertEqual(p.oro_virtual, 1)
        self.assertEqual(
            p.creditos_oro_virtual[0].restriccion.coste_impreso_min, 3)

    def _probar_serpiente_trigger_cementerio(self, numero):
        g = partida_onyria(1)
        serpiente = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        en_cem = [colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
                  for _ in range(5)]
        _activo(g, P0)
        g.destruir_varias([serpiente], razon="destruida")
        g.despachar_cementerio_pendientes()
        responder_onyria(g, elegir=[c.uid for c in en_cem[:4]])
        self.assertIs(serpiente.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)), 4)

    def test_c3087_genera_oro_para_aliados_coste_3(self):
        self._probar_serpiente_genera_oro(3087)

    def test_c3087_al_cementerio_baraja_hasta_cuatro(self):
        self._probar_serpiente_trigger_cementerio(3087)

    def test_c3186_genera_oro_para_aliados_coste_3(self):
        self._probar_serpiente_genera_oro(3186)

    def test_c3087_no_dispara_si_controlas_coste_1(self):
        g = partida_onyria(1)
        serpiente = colocar_onyria(g, P0, 3087, Zone.LINEA_DEFENSA)
        colocar_onyria(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        g.destruir_varias([serpiente], razon="destruida")
        g.despachar_cementerio_pendientes()
        self.assertEqual(g.elecciones, [])
        self.assertIs(serpiente.zona, Zone.CEMENTERIO)

    def test_c3186_al_cementerio_baraja_hasta_cuatro(self):
        self._probar_serpiente_trigger_cementerio(3186)

    def test_c3186_no_dispara_si_controlas_coste_1(self):
        g = partida_onyria(1)
        serpiente = colocar_onyria(g, P0, 3186, Zone.LINEA_DEFENSA)
        colocar_onyria(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        g.destruir_varias([serpiente], razon="destruida")
        g.despachar_cementerio_pendientes()
        self.assertEqual(g.elecciones, [])
        self.assertIs(serpiente.zona, Zone.CEMENTERIO)

    # ------------------------------------------------------ 3101 / 3200
    def _probar_challenger_keywords(self, numero):
        g = partida_onyria(1)
        prof = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        self.assertTrue(keywords_efectivas(prof) & KW_NO_ATAQUE)
        self.assertTrue(g.es_no_atacable(prof))
        self.assertTrue(C.puede_bloquear_imbloqueables(g, prof))

    def _probar_challenger_oro(self, numero):
        g = partida_onyria(1)
        prof = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        _activo(g, P0)
        activar_onyria(g, prof, 0)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)
        self.assertEqual(activaciones_onyria(g, prof, P0), [])

    def _probar_challenger_salida(self, numero):
        e = entrada_de_onyria(numero)
        self.assertIs(e["completo_carta"], True)
        self.assertEqual(e["programa"][0]["condiciones"],
                         [{"tipo": "turno_oponente"}])
        g = partida_onyria(1)
        prof = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.destruir_varias([prof], razon="test")
        responder_onyria(g)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    def test_c3101_keywords(self):
        self._probar_challenger_keywords(3101)

    def test_c3101_genera_un_oro(self):
        self._probar_challenger_oro(3101)

    def test_c3101_salida_en_turno_rival(self):
        self._probar_challenger_salida(3101)

    def test_c3200_keywords(self):
        self._probar_challenger_keywords(3200)

    def test_c3200_genera_un_oro(self):
        self._probar_challenger_oro(3200)

    def test_c3200_salida_en_turno_rival(self):
        self._probar_challenger_salida(3200)

    # ------------------------------------------------------ 3111 / 3210
    def _probar_danza_resolucion(self, numero):
        g = partida_onyria(1)
        neutralizar_onyria(g, def_de_onyria(ORO))
        danza = colocar_onyria(g, P0, numero, Zone.MANO)
        objetivo = colocar_onyria(g, P1, ALIADO_3, Zone.LINEA_DEFENSA)
        oro = colocar_onyria(g, P0, ORO, Zone.CASTILLO)
        _rellenar_castillo(g, P0, 4, ALIADO)
        jugar_onyria(g, danza, objetivo=objetivo.uid)
        responder_onyria(g, elegir=[oro.uid])
        self.assertIs(objetivo.zona, Zone.CEMENTERIO)
        self.assertIn(oro, g.state.jugadores[P0].zona(Zone.MANO))

    def _probar_danza_cementerio(self, numero):
        g = partida_onyria(1)
        danza = colocar_onyria(g, P0, numero, Zone.CEMENTERIO)
        _rellenar_castillo(g, P0, 3)
        _oro(g, P0, 1)
        _activo(g, P0)
        activar_onyria(g, danza, 0)
        self.assertIs(danza.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    def test_c3111_resolucion_destruye_y_busca_oro(self):
        self._probar_danza_resolucion(3111)

    def test_c3111_desde_cementerio_roba_dos(self):
        self._probar_danza_cementerio(3111)

    def test_c3210_resolucion_destruye_y_busca_oro(self):
        self._probar_danza_resolucion(3210)

    def test_c3210_desde_cementerio_roba_dos(self):
        self._probar_danza_cementerio(3210)

    # ------------------------------------------------------ 3146 / 3245
    def _probar_migo_silencia(self, numero):
        g = partida_onyria(1)
        migo = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        objetivo = colocar_onyria(g, P1, ALIADO_3, Zone.LINEA_DEFENSA)
        for _ in range(8):
            colocar_onyria(g, P1, ALIADO, Zone.DESTIERRO)
        _activo(g, P0)
        activar_onyria(g, migo, 0, objetivo.uid)
        self.assertTrue(C.silenciada(g, objetivo))

    def _probar_migo_vigilia(self, numero):
        g = partida_onyria(1)
        migo = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        tope = colocar_onyria(g, P1, ALIADO, Zone.CASTILLO)
        _rellenar_castillo(g, P1, 3, ALIADO_3)
        _activo(g, P0)
        activar_onyria(g, migo, 1)
        self.assertIs(tope.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 3)

    def test_c3146_silencia_con_ocho_en_destierro_rival(self):
        self._probar_migo_silencia(3146)

    def test_c3146_en_tu_vigilia_destierra_el_tope_rival(self):
        self._probar_migo_vigilia(3146)

    def test_c3245_silencia_con_ocho_en_destierro_rival(self):
        self._probar_migo_silencia(3245)

    def test_c3146_sin_ocho_en_destierro_no_se_ofrece(self):
        g = partida_onyria(1)
        migo = colocar_onyria(g, P0, 3146, Zone.LINEA_DEFENSA)
        for _ in range(7):
            colocar_onyria(g, P1, ALIADO, Zone.DESTIERRO)
        _activo(g, P0)
        self.assertEqual(
            [a for a in activaciones_onyria(g, migo, P0) if a.objetivo == 0],
            [])

    def test_c3245_en_tu_vigilia_destierra_el_tope_rival(self):
        self._probar_migo_vigilia(3245)

    def test_c3245_sin_ocho_en_destierro_no_se_ofrece(self):
        g = partida_onyria(1)
        migo = colocar_onyria(g, P0, 3245, Zone.LINEA_DEFENSA)
        for _ in range(7):
            colocar_onyria(g, P1, ALIADO, Zone.DESTIERRO)
        _activo(g, P0)
        self.assertEqual(
            [a for a in activaciones_onyria(g, migo, P0) if a.objetivo == 0],
            [])

    # ------------------------------------------------------ 3153 / 3252
    def _probar_guia_fuerza(self, numero):
        g = partida_onyria(1)
        portador = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        guia = colocar_onyria(g, P0, numero, Zone.MANO)
        _rellenar_castillo(g, P0, 2)
        jugar_onyria(g, guia, objetivo=portador.uid)
        responder_onyria(g)
        self.assertEqual(g.fuerza_efectiva(portador), 4)  # 2 + 2

    def _probar_guia_etb(self, numero):
        g = partida_onyria(1)
        portador = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        guia = colocar_onyria(g, P0, numero, Zone.MANO)
        subible = colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
        otro_cem = colocar_onyria(g, P1, ALIADO_3, Zone.CEMENTERIO)
        _rellenar_castillo(g, P0, 3)
        jugar_onyria(g, guia, objetivo=portador.uid)
        responder_onyria(g, elegir=[subible.uid, otro_cem.uid])
        self.assertIn(subible, g.state.jugadores[P0].zona(Zone.MANO))
        self.assertIs(otro_cem.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    def test_c3153_portador_gana_dos(self):
        self._probar_guia_fuerza(3153)

    def test_c3153_etb_roba_sube_y_destierra(self):
        self._probar_guia_etb(3153)

    def test_c3252_portador_gana_dos(self):
        self._probar_guia_fuerza(3252)

    def test_c3252_etb_roba_sube_y_destierra(self):
        self._probar_guia_etb(3252)


if __name__ == "__main__":
    unittest.main()
