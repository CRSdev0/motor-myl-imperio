"""Lote 07 de Onyria (F1): 8 disenos base/simple.

* 3122 / 3221 Hibridos
* 3133 / 3232 Ziroonderel
* 3151 / 3250 Los Descarnados
* 3157 / 3256 Ciudad sin Nombre
* 3269 Dodomeki
* 3284 Escorpion de Seth
* 3292 Hervidero de Sangre
* 3327 Y Vivieron Felices

Las variantes comparten el programa del representante y se prueban con el
mismo helper.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activaciones_onyria, activar_onyria, colocar_onyria, def_de_onyria,
    entrada_de_onyria,
    jugar_onyria, neutralizar_onyria, partida_onyria, poner_oro_onyria,
    relleno_onyria, responder_onyria,
)

P0, P1 = 0, 1
ALIADO = 3052  # Aliado 2/2 sin programa (inerte de relleno)


def _activo(g, jugador=P0):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False


class LoteOnyria07(unittest.TestCase):
    def assert_entrada(self, numero, *, completo_carta):
        d = def_de_onyria(numero)
        e = entrada_de_onyria(numero)
        self.assertEqual(e["nombre"], d.nombre)
        self.assertIs(e["completo_carta"], completo_carta)
        if any(e.get(k) for k in (
                "programa", "activadas", "continuas", "restricciones",
                "resolucion_talisman", "coste_propio", "modificadores_coste",
                "limites")):
            self.assertIn(d.id, partida_onyria().habilidades)
        return e

    # ----------------------------------------------------------- 3122/3221
    def _probar_hibridos(self, numero):
        e = self.assert_entrada(numero, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 2)

        g = partida_onyria(1)
        hibridos = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        aliado = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        descartada = colocar_onyria(g, P0, ALIADO, Zone.MANO)
        base = g.fuerza_efectiva(aliado)
        _activo(g, P0)
        activar_onyria(g, hibridos, 0, aliado.uid)
        self.assertIs(descartada.zona, Zone.CEMENTERIO)
        self.assertEqual(g.fuerza_efectiva(aliado), base + 2)

        g = partida_onyria(1)
        hibridos = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        propio = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        for _ in range(4):
            colocar_onyria(g, P0, ALIADO, Zone.MANO)
        _activo(g, P0)
        base = g.fuerza_efectiva(propio)
        activar_onyria(g, hibridos, 1, propio.uid)
        self.assertEqual(g.fuerza_efectiva(propio), base + 2)

    def test_c3122_descarta_para_fuerza_y_mano_cuatro(self):
        self._probar_hibridos(3122)

    def test_c3221_descarta_para_fuerza_y_mano_cuatro(self):
        self._probar_hibridos(3221)

    def test_c3221_mano_cinco_no_ofrece_la_segunda(self):
        g = partida_onyria(1)
        hibridos = colocar_onyria(g, P0, 3221, Zone.LINEA_DEFENSA)
        for _ in range(5):
            colocar_onyria(g, P0, ALIADO, Zone.MANO)
        _activo(g, P0)
        indices = {a.objetivo for a in g.acciones_legales(P0)
                   if a.uid == hibridos.uid
                   and a.tipo.name == "ACTIVAR_HABILIDAD"}
        self.assertNotIn(1, indices)

    def test_c3122_mano_cinco_no_ofrece_la_segunda(self):
        g = partida_onyria(1)
        hibridos = colocar_onyria(g, P0, 3122, Zone.LINEA_DEFENSA)
        for _ in range(5):
            colocar_onyria(g, P0, ALIADO, Zone.MANO)
        _activo(g, P0)
        indices = {a.objetivo for a in g.acciones_legales(P0)
                   if a.uid == hibridos.uid and a.tipo.name == "ACTIVAR_HABILIDAD"}
        self.assertNotIn(1, indices)
        self.assertIn(0, indices)

    # ----------------------------------------------------------- 3133/3232
    def _probar_ziroonderel(self, numero):
        e = self.assert_entrada(numero, completo_carta=True)
        self.assertEqual(e["activadas"][0]["programa"][0]["v"], "mostrar")
        self.assertEqual(
            e["activadas"][0]["programa"][0]["params"]["requisitos"][0]
            ["suma_fuerza_max"], 4)

        g = partida_onyria(1)
        ziro = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        oro = colocar_onyria(g, P0, 3292, Zone.CASTILLO)   # no es Aliado
        a1 = colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)  # Fuerza 2
        a2 = colocar_onyria(g, P0, 3135, Zone.CASTILLO)    # Fuerza 2
        a3 = colocar_onyria(g, P0, 3128, Zone.CASTILLO)    # Fuerza 3
        _activo(g, P0)
        activar_onyria(g, ziro, 0)
        mano = g.state.jugadores[P0].zona(Zone.MANO)
        self.assertIn(a1, mano)
        self.assertIn(a2, mano)
        self.assertNotIn(a3, mano)
        self.assertNotIn(oro, mano)
        self.assertEqual(sum(g.fuerza_efectiva(c) for c in mano), 4)

    def _probar_ziroonderel_control_oponente(self, numero):
        g = partida_onyria(1)
        ziro = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        descarte = colocar_onyria(g, P1, ALIADO, Zone.MANO)
        _activo(g, P1)
        acc = activaciones_onyria(g, ziro, P1)
        self.assertTrue(acc)
        g.aplicar(Action.habilidad(
            ziro.uid, 1, seleccion=(descarte.uid,)))
        responder_onyria(g)
        self.assertEqual(ziro.controller, P1)
        self.assertIs(descarte.zona, Zone.CEMENTERIO)

    def test_c3133_muestra_aliados_fuerza_acumulada_cuatro(self):
        self._probar_ziroonderel(3133)

    def test_c3133_oponente_descarta_y_gana_control(self):
        self._probar_ziroonderel_control_oponente(3133)

    def test_c3232_muestra_aliados_fuerza_acumulada_cuatro(self):
        self._probar_ziroonderel(3232)

    def test_c3232_oponente_descarta_y_gana_control(self):
        self._probar_ziroonderel_control_oponente(3232)

    # ----------------------------------------------------------- 3151/3250
    def _probar_descarnados(self, numero):
        e = self.assert_entrada(numero, completo_carta=True)
        self.assertTrue(e["resolucion_talisman"])
        self.assertEqual(len(e["activadas"]), 1)

        g = partida_onyria(1)
        talisman = colocar_onyria(g, P0, numero, Zone.MANO)
        objetivo = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        _activo(g, P0)
        jugar_onyria(g, talisman, objetivo=objetivo.uid)
        responder_onyria(g)
        self.assertIs(objetivo.zona, Zone.MANO)
        self.assertEqual(objetivo.owner, P1)

        g = partida_onyria(1)
        talisman = colocar_onyria(g, P0, numero, Zone.MANO)
        for _ in range(2):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _activo(g, P0)
        activar_onyria(g, talisman, 0)
        self.assertIs(talisman.zona, Zone.CASTILLO)
        self.assertIs(list(g.state.jugadores[P0].castillo)[-1], talisman)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c3151_sube_coste_tres_y_fondo_para_robar(self):
        self._probar_descarnados(3151)

    def test_c3151_en_mano_fondo_y_roba(self):
        g = partida_onyria(1)
        talisman = colocar_onyria(g, P0, 3151, Zone.MANO)
        for _ in range(3):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _activo(g, P0)
        activar_onyria(g, talisman, 0)
        self.assertIs(talisman.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c3250_sube_coste_tres_y_fondo_para_robar(self):
        self._probar_descarnados(3250)

    def test_c3250_en_mano_fondo_y_roba(self):
        g = partida_onyria(1)
        talisman = colocar_onyria(g, P0, 3250, Zone.MANO)
        for _ in range(3):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _activo(g, P0)
        activar_onyria(g, talisman, 0)
        self.assertIs(talisman.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    # ----------------------------------------------------------- 3157/3256
    def _probar_ciudad(self, numero):
        e = self.assert_entrada(numero, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 2)

        g = partida_onyria(1)
        ciudad = colocar_onyria(g, P0, numero, Zone.LINEA_APOYO)
        aliado = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        _activo(g, P0)
        base = g.fuerza_efectiva(aliado)
        activar_onyria(g, ciudad, 0, aliado.uid)
        self.assertEqual(g.fuerza_efectiva(aliado), base + 5)

        g = partida_onyria(1)
        ciudad = colocar_onyria(g, P0, numero, Zone.LINEA_APOYO)
        cem1 = colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
        colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
        d1 = colocar_onyria(g, P0, ALIADO, Zone.MANO)
        d2 = colocar_onyria(g, P0, ALIADO, Zone.MANO)
        _activo(g, P0)
        activar_onyria(g, ciudad, 1, cem1.uid)
        responder_onyria(g, elegir=[cem1.uid])
        self.assertIs(cem1.zona, Zone.MANO)
        self.assertIs(d1.zona, Zone.CEMENTERIO)
        self.assertIs(d2.zona, Zone.CEMENTERIO)

    def test_c3157_gana_cinco_y_descarta_dos_para_subir(self):
        self._probar_ciudad(3157)

    def test_c3157_gana_cinco(self):
        g = partida_onyria(1)
        ciudad = colocar_onyria(g, P0, 3157, Zone.LINEA_APOYO)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        _activo(g, P0)
        base = g.fuerza_efectiva(aliado)
        activar_onyria(g, ciudad, 0, aliado.uid)
        self.assertEqual(g.fuerza_efectiva(aliado), base + 5)

    def test_c3256_gana_cinco_y_descarta_dos_para_subir(self):
        self._probar_ciudad(3256)

    def test_c3256_gana_cinco(self):
        g = partida_onyria(1)
        ciudad = colocar_onyria(g, P0, 3256, Zone.LINEA_APOYO)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        _activo(g, P0)
        base = g.fuerza_efectiva(aliado)
        activar_onyria(g, ciudad, 0, aliado.uid)
        self.assertEqual(g.fuerza_efectiva(aliado), base + 5)

    # ------------------------------------------------------------- 3269
    def test_c3269_pierde_dos(self):
        e = self.assert_entrada(3269, completo_carta=True)
        self.assertIn("Fuerza 0", e["pendiente"])
        g = partida_onyria(1)
        dodomeki = colocar_onyria(g, P0, 3269, Zone.LINEA_DEFENSA)
        objetivo = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        _activo(g, P0)
        activar_onyria(g, dodomeki, 0, objetivo.uid)
        self.assertEqual(g.fuerza_efectiva(objetivo), 0)

    def test_c3269_si_queda_a_cero_roba_una(self):
        g = partida_onyria(1)
        dodomeki = colocar_onyria(g, P0, 3269, Zone.LINEA_DEFENSA)
        objetivo = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        relleno_onyria(g, P0, Zone.CASTILLO, 2)
        mano = len(g.state.jugadores[P0].zona(Zone.MANO))
        _activo(g, P0)
        activar_onyria(g, dodomeki, 0, objetivo.uid)
        self.assertEqual(g.fuerza_efectiva(objetivo), 0)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), mano + 1)

    def test_c3269_si_conserva_fuerza_no_roba(self):
        g = partida_onyria(1)
        dodomeki = colocar_onyria(g, P0, 3269, Zone.LINEA_DEFENSA)
        objetivo = colocar_onyria(g, P1, 3376, Zone.LINEA_DEFENSA)  # 4/4
        neutralizar_onyria(g, def_de_onyria(3376))
        relleno_onyria(g, P0, Zone.CASTILLO, 2)
        mano = len(g.state.jugadores[P0].zona(Zone.MANO))
        _activo(g, P0)
        activar_onyria(g, dodomeki, 0, objetivo.uid)
        self.assertEqual(g.fuerza_efectiva(objetivo), 2)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), mano)

    # ------------------------------------------------------------- 3284
    def test_c3284_destierro_inmunidad_y_baraja_no_oros(self):
        e = self.assert_entrada(3284, completo_carta=True)
        self.assertEqual(e["destino_final"], "destierro")
        self.assertIn("anular", e["inmunidades"])
        g = partida_onyria(1)
        escorpion = colocar_onyria(g, P0, 3284, Zone.MANO)
        aliado = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        totem = colocar_onyria(g, P1, 3157, Zone.LINEA_APOYO)
        oro = colocar_onyria(g, P1, 3292, Zone.RESERVA_ORO)
        _activo(g, P0)
        jugar_onyria(g, escorpion)
        responder_onyria(g)
        self.assertIs(escorpion.zona, Zone.DESTIERRO)
        self.assertIs(aliado.zona, Zone.CASTILLO)
        self.assertIs(totem.zona, Zone.CASTILLO)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)

    # ------------------------------------------------------------- 3292
    def test_c3292_intercambia_control_con_oro_oponente(self):
        self.assert_entrada(3292, completo_carta=True)
        g = partida_onyria(1)
        hervidero = colocar_onyria(g, P0, 3292, Zone.MANO)
        oro_rival = colocar_onyria(g, P1, 3292, Zone.RESERVA_ORO)
        _activo(g, P0)
        poner_oro_onyria(g, hervidero)
        responder_onyria(g, elegir=[oro_rival.uid])
        self.assertEqual(hervidero.controller, P1)
        self.assertEqual(oro_rival.controller, P0)

    def test_c3292_puede_rechazar_el_intercambio(self):
        g = partida_onyria(1)
        hervidero = colocar_onyria(g, P0, 3292, Zone.MANO)
        oro_rival = colocar_onyria(g, P1, 3292, Zone.RESERVA_ORO)
        _activo(g, P0)
        poner_oro_onyria(g, hervidero)
        responder_onyria(g, aceptar=False)
        self.assertEqual(hervidero.controller, P0)
        self.assertEqual(oro_rival.controller, P1)

    # ------------------------------------------------------------- 3327
    def test_c3327_elige_tipo_no_oro_y_baraja(self):
        e = self.assert_entrada(3327, completo_carta=True)
        g = partida_onyria(1)
        talisman = colocar_onyria(g, P0, 3327, Zone.MANO)
        aliado = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        oro = colocar_onyria(g, P1, 3292, Zone.RESERVA_ORO)
        _activo(g, P0)
        jugar_onyria(g, talisman)
        responder_onyria(g, opcion="aliado")
        self.assertIs(talisman.zona, Zone.DESTIERRO)
        self.assertIs(aliado.zona, Zone.CASTILLO)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)

    def test_c3327_no_desterrar_castillo_desde_destierro(self):
        g = partida_onyria(1)
        talisman = colocar_onyria(g, P0, 3327, Zone.MANO)
        _activo(g, P0)
        jugar_onyria(g, talisman)
        responder_onyria(g, opcion="aliado")
        self.assertIs(talisman.zona, Zone.DESTIERRO)
        self.assertTrue(C.prohibe_desterrar_del_castillo(g, P0))
        self.assertFalse(C.prohibe_desterrar_del_castillo(g, P1))

    def test_c3327_fase_final_roba_una(self):
        g = partida_onyria(1)
        talisman = colocar_onyria(g, P0, 3327, Zone.MANO)
        _activo(g, P0)
        jugar_onyria(g, talisman)
        responder_onyria(g, opcion="aliado")
        relleno_onyria(g, P0, Zone.CASTILLO, 1)
        mano = len(g.state.jugadores[P0].zona(Zone.MANO))
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.FASE_FINAL_LIBRE
        g.disparar_evento_lote("fase_final", [talisman])
        responder_onyria(g)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), mano + 1)


if __name__ == "__main__":
    unittest.main()
