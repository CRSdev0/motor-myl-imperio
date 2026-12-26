"""Lote 12 de Onyria (F1): Aliados, Oro y Talismanes.

* 3373 Haquika Tasherit.
* 3037 / 3076 En las Montanas de la Locura.
* 3054 Cheshire.
* 3060 Hombre Invisible.
* 3065 Jack.
* 3080 / 3120 / 3219 La Isla del Tesoro.
* 3083 / 3182 Gabriel-Ernest (parcial: falta jugarlo del Cementerio con -2).
* 3112 / 3211 Ataque Feerico (parcial: falta jugar sin coste al revelar).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import (  # noqa: E402
    EFECTO_NO_AGRUPABLE, EXP_TURNO_ORDINAL, keywords_efectivas,
)
from myl.engine.keywords import KW_IMBLOQUEABLE  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activar_onyria, colocar_onyria, def_de_onyria, entrada_de_onyria,
    jugar_onyria, neutralizar_onyria, partida_onyria, responder_onyria,
)

P0, P1 = 0, 1
ALIADO = 3052          # 2/2 sin programa (inerte de relleno).
ALIADO_1 = 3128        # coste 1.
ALIADO_2 = 3050        # coste 2.
ALIADO_3 = 3129        # coste 3, fuerza 4.
ORO = 3014             # Oro real; se neutraliza cuando hace falta.
TALISMAN = 3029        # Talisman de coste 1 con resolucion ya implementada.


def _oro(g, jugador, n=1):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def _activo(g, jugador):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.primer_turno = False


class LoteOnyria12(unittest.TestCase):
    # ------------------------------------------------------------ 3373
    def test_c3373_etb_dos_sacerdotes_a_mano_y_uno_al_destierro(self):
        g = partida_onyria(1)
        haquika = colocar_onyria(g, P0, 3373, Zone.MANO)
        for _ in range(4):
            colocar_onyria(g, P0, 3373, Zone.CASTILLO)
        for _ in range(5):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _oro(g, P0, 1)
        jugar_onyria(g, haquika)
        elegido = g.elecciones[0].candidatos[0]
        g.aplicar(Action.elegir_cartas((elegido,)))
        responder_onyria(g)
        self.assertIs(haquika.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.DESTIERRO)), 1)
        self.assertTrue(keywords_efectivas(haquika) & KW_IMBLOQUEABLE)

    def test_c3373_no_recibe_dano_de_combate_hasta_su_proximo_turno(self):
        g = partida_onyria(1)
        haquika = colocar_onyria(g, P0, 3373, Zone.MANO)
        _oro(g, P0, 1)
        jugar_onyria(g, haquika)
        self.assertTrue(g.state.jugadores[P0].supresiones_dano)

    # ------------------------------------------------------ 3037 / 3076
    def _probar_montanas_activada(self, numero):
        e = entrada_de_onyria(numero)
        self.assertTrue(e["completo_carta"])
        act = e["activadas"][0]
        self.assertEqual(act["coste"]["accion"], "barajar")
        self.assertIs(act["coste"]["fuente"], True)
        buscar = act["programa"][0]
        self.assertEqual(buscar["v"], "buscar")
        self.assertEqual(buscar["params"]["tope"], 4)
        self.assertIs(buscar["params"]["todas"], True)
        self.assertIs(buscar["params"]["revelar"], True)
        g = partida_onyria(1)
        montanas = colocar_onyria(g, P0, numero, Zone.RESERVA_ORO)
        colocar_onyria(g, P0, 3052, Zone.CASTILLO)
        colocar_onyria(g, P0, 3007, Zone.CASTILLO)
        for _ in range(2):
            colocar_onyria(g, P0, 3052, Zone.CASTILLO)
        _activo(g, P0)
        activar_onyria(g, montanas, 0)
        if g.elecciones:
            g.aplicar(Action.elegir_cartas(
                tuple(g.elecciones[0].candidatos)))
        self.assertIs(montanas.zona, Zone.CASTILLO)
        self.assertGreaterEqual(len(g.state.jugadores[P0].mano), 1)

    def _probar_montanas_observer(self, numero):
        e = entrada_de_onyria(numero)
        disparo = e["programa"][0]
        self.assertEqual(disparo["evento"], "afectado")
        self.assertEqual(disparo["veces_por_turno"], 2)
        self.assertEqual(disparo["params"]["n"], 2)
        g = partida_onyria(2)
        colocar_onyria(g, P0, numero, Zone.LINEA_APOYO)
        victima = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        for _ in range(4):
            colocar_onyria(g, P1, ALIADO_1, Zone.CASTILLO)
            neutralizar_onyria(g, def_de_onyria(ALIADO_1))
        danza = colocar_onyria(g, P1, 3111, Zone.MANO)
        jugar_onyria(g, danza)
        responder_onyria(g, aceptar=True, elegir=[victima.uid])
        self.assertIs(victima.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 2)
        self.assertEqual(
            len(g.state.jugadores[P1].zona(Zone.DESTIERRO)), 2)

    def test_c3037_barajarlo_muestra_cuatro(self):
        self._probar_montanas_activada(3037)

    def test_c3037_observa_afectados_y_destierra_dos(self):
        self._probar_montanas_observer(3037)

    def test_c3076_barajarlo_muestra_cuatro(self):
        self._probar_montanas_activada(3076)

    def test_c3076_observa_afectados_y_destierra_dos(self):
        self._probar_montanas_observer(3076)

    # ------------------------------------------------------------ 3054
    def _probar_cheshire_nautilus(self, origen):
        g = partida_onyria(1)
        cheshire = colocar_onyria(g, P0, 3054, Zone.MANO)
        talisman = colocar_onyria(g, P0, TALISMAN, origen)
        # Nautilus ahora declara una carta propia en A (no resolver 0%).
        # Elegir otra carta, no Cheshire, y verificar el efecto concreto.
        mia = colocar_onyria(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        rival = colocar_onyria(g, P1, ALIADO_1, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO_1))
        _oro(g, P0, 2)
        jugar_onyria(g, cheshire)
        disponible = g.state.jugadores[P0].n_oro_disponible
        responder_onyria(g, opcion="mano" if origen is Zone.MANO else "cementerio",
                         elegir=[talisman.uid,mia.uid,rival.uid])
        self.assertIs(talisman.zona, Zone.DESTIERRO)
        self.assertIs(cheshire.zona, Zone.LINEA_DEFENSA)
        self.assertIs(mia.zona, Zone.CASTILLO)
        self.assertIs(rival.zona, Zone.CASTILLO)
        self.assertEqual(g.state.jugadores[P0].n_oro_disponible,disponible)

    def test_c3054_etb_juega_talisman_de_la_mano_y_lo_destierra(self):
        self._probar_cheshire_nautilus(Zone.MANO)

    def test_c3054_etb_juega_talisman_del_cementerio(self):
        self._probar_cheshire_nautilus(Zone.CEMENTERIO)

    def test_c3054_salida_baraja_carta_oponente_de_coste_3(self):
        g = partida_onyria(1)
        cheshire = colocar_onyria(g, P0, 3054, Zone.LINEA_DEFENSA)
        objetivo = colocar_onyria(g, P1, ALIADO_3, Zone.LINEA_DEFENSA)
        g.destruir_varias([cheshire], razon="destruida")
        responder_onyria(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.CASTILLO)

    # ------------------------------------------------------------ 3060
    def test_c3060_imbloqueable_y_aliado_gana_dos(self):
        g = partida_onyria(1)
        hombre = colocar_onyria(g, P0, 3060, Zone.LINEA_DEFENSA)
        objetivo = colocar_onyria(g, P0, ALIADO_3, Zone.LINEA_DEFENSA)
        self.assertTrue(keywords_efectivas(hombre) & KW_IMBLOQUEABLE)
        _activo(g, P0)
        activar_onyria(g, hombre, 0, objetivo.uid)
        self.assertEqual(g.fuerza_efectiva(objetivo), 6)  # 4 + 2

    def test_c3060_ataque_con_otro_aliado_sustituye(self):
        e = entrada_de_onyria(3060)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        hombre = colocar_onyria(g, P0, 3060, Zone.LINEA_DEFENSA)
        atacante = colocar_onyria(g, P0, ALIADO_3, Zone.LINEA_DEFENSA)
        sustituto = colocar_onyria(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        for n in (ALIADO, ALIADO_2, ALIADO_3, ALIADO_1, 3055, 3059):
            colocar_onyria(g, P1, n, Zone.CASTILLO)
        _activo(g, P0)
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([atacante.uid])
        responder_onyria(g, elegir=[sustituto.uid])
        self.assertEqual(g.atacantes, [sustituto.uid])
        self.assertIs(atacante.zona, Zone.LINEA_DEFENSA)
        self.assertIs(sustituto.zona, Zone.LINEA_ATAQUE)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 2)
        self.assertTrue(keywords_efectivas(hombre) & KW_IMBLOQUEABLE)

    def test_c3060_sustituto_con_mareo_objetivo_valido_agrupa_y_bota(self):
        g = partida_onyria(1)
        hombre = colocar_onyria(g, P0, 3060, Zone.LINEA_DEFENSA)
        sustituto = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        sustituto.turno_entrada_juego = g.state.turno
        for n in (ALIADO, ALIADO_2, ALIADO_3, ALIADO_1):
            colocar_onyria(g, P1, n, Zone.CASTILLO)
        _activo(g, P0)
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([hombre.uid])
        # FAQ nominal Hombre Invisible: puede seleccionar al Aliado que
        # no tenga Furia en su turno de entrada, y resolver el resto.
        self.assertTrue(g.elecciones)
        responder_onyria(g, elegir=[sustituto.uid])
        self.assertEqual(g.atacantes, [])
        self.assertIs(hombre.zona, Zone.LINEA_DEFENSA)
        self.assertIs(sustituto.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 2)

    def test_c3060_atacante_no_agrupable_no_sustituye_ni_bota(self):
        g = partida_onyria(1)
        hombre = colocar_onyria(g, P0, 3060, Zone.LINEA_DEFENSA)
        atacante = colocar_onyria(g, P0, ALIADO_3, Zone.LINEA_DEFENSA)
        sustituto = colocar_onyria(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        g.state.agregar_efecto_temporal(
            atacante, EFECTO_NO_AGRUPABLE, fuente=hombre.uid,
            expiracion=EXP_TURNO_ORDINAL, hasta_turno=g.state.turno,
        )
        for n in (ALIADO, ALIADO_2, ALIADO_3, ALIADO_1):
            colocar_onyria(g, P1, n, Zone.CASTILLO)
        _activo(g, P0)
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([atacante.uid])
        self.assertFalse(g.elecciones)
        self.assertEqual(g.atacantes, [atacante.uid])
        self.assertIs(atacante.zona, Zone.LINEA_ATAQUE)
        self.assertIs(sustituto.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 4)

    def test_c3060_sustituto_inmune_no_es_elegible(self):
        g = partida_onyria(1)
        hombre = colocar_onyria(g, P0, 3060, Zone.LINEA_DEFENSA)
        sustituto = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        g.restricciones_declaradas[sustituto.def_id] = [C._Declaracion(
            clave="fixture:c3060_inmune_aliados",
            texto="No puede ser afectado por habilidades de Aliados.",
            objetivo="propia",
            prohibe="ser_afectado",
            fuentes_bloqueadas="aliado",
        )]
        for n in (ALIADO, ALIADO_2, ALIADO_3, ALIADO_1):
            colocar_onyria(g, P1, n, Zone.CASTILLO)
        _activo(g, P0)
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([hombre.uid])
        self.assertFalse(g.elecciones)
        self.assertEqual(g.atacantes, [hombre.uid])
        self.assertIs(hombre.zona, Zone.LINEA_ATAQUE)
        self.assertIs(sustituto.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 4)

    # ------------------------------------------------------------ 3065
    def test_c3065_etb_convierte_y_gana_control(self):
        g = partida_onyria(1)
        jack = colocar_onyria(g, P0, 3065, Zone.MANO)
        objetivo = colocar_onyria(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_onyria(g, P1, ALIADO, Zone.DESTIERRO)
        _oro(g, P0, 1)
        jugar_onyria(g, jack)
        responder_onyria(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.controller, P0)
        self.assertEqual(g.fuerza_efectiva(objetivo), 1)
        self.assertEqual(g.raza_efectiva(objetivo)[1], "sombra")
        self.assertTrue(C.silenciada(g, objetivo))

    def test_c3065_sin_tres_en_destierro_no_convierte(self):
        g = partida_onyria(1)
        jack = colocar_onyria(g, P0, 3065, Zone.MANO)
        objetivo = colocar_onyria(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        for _ in range(2):
            colocar_onyria(g, P1, ALIADO, Zone.DESTIERRO)
        _oro(g, P0, 1)
        jugar_onyria(g, jack)
        self.assertIs(objetivo.controller, P1)
        self.assertEqual(g.fuerza_efectiva(objetivo), 2)

    def test_c3065_atacantes_pierden_uno(self):
        g = partida_onyria(1)
        colocar_onyria(g, P0, 3065, Zone.LINEA_DEFENSA)
        atacante = colocar_onyria(g, P0, ALIADO_3, Zone.LINEA_ATAQUE)
        defensor = colocar_onyria(g, P0, ALIADO_3, Zone.LINEA_DEFENSA)
        g.atacantes = [atacante.uid]
        self.assertEqual(g.fuerza_efectiva(atacante), 3)
        self.assertEqual(g.fuerza_efectiva(defensor), 4)

    # ------------------------------------------------------ 3080 / 3120 / 3219
    def _probar_isla_tesoro(self, numero):
        g = partida_onyria(1)
        isla = colocar_onyria(g, P0, numero, Zone.RESERVA_ORO)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        for _ in range(8):
            colocar_onyria(g, P1, ALIADO, Zone.DESTIERRO)
        self.assertTrue(C.protegida(g, aliado))
        self.assertFalse(C.protegida(g, isla))
        self.assertTrue(entrada_de_onyria(numero)["completo_carta"])

    def _probar_isla_pago(self, numero):
        g = partida_onyria(1)
        isla = colocar_onyria(g, P0, numero, Zone.RESERVA_ORO)
        for c in list(g.state.jugadores[P0].zona(Zone.RESERVA_ORO)):
            if c is not isla:
                g.state.jugadores[P0].zona(Zone.RESERVA_ORO).remove(c)
        aliado = colocar_onyria(g, P0, ALIADO_1, Zone.MANO)
        neutralizar_onyria(g, def_de_onyria(ALIADO_1))
        for _ in range(3):
            colocar_onyria(g, P1, ALIADO, Zone.CEMENTERIO)
        cementerio = list(g.state.jugadores[P1].zona(Zone.CEMENTERIO))
        jugar_onyria(g, aliado)
        coste = def_de_onyria(ALIADO_1).coste_oro
        responder_onyria(g, elegir=[c.uid for c in cementerio[:coste]])
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertIs(isla.zona, Zone.ORO_PAGADO)
        desterradas = [c for c in cementerio if c.zona is Zone.DESTIERRO]
        self.assertEqual(len(desterradas), coste)

    def test_c3080_protege_las_demas_cartas_con_ocho_en_destierro(self):
        self._probar_isla_tesoro(3080)

    def test_c3080_pago_destierra_cementerio_oponente(self):
        self._probar_isla_pago(3080)

    def test_c3120_protege_las_demas_cartas_con_ocho_en_destierro(self):
        self._probar_isla_tesoro(3120)

    def test_c3120_pago_destierra_cementerio_oponente(self):
        self._probar_isla_pago(3120)

    def test_c3219_protege_las_demas_cartas_con_ocho_en_destierro(self):
        self._probar_isla_tesoro(3219)

    def test_c3219_pago_destierra_cementerio_oponente(self):
        self._probar_isla_pago(3219)

    # ------------------------------------------------------ 3083 / 3182
    def _probar_gabriel(self, numero):
        g = partida_onyria(1)
        gabriel = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        descarte = colocar_onyria(g, P0, ALIADO_3, Zone.MANO)
        buscado = colocar_onyria(g, P0, ALIADO_1, Zone.CASTILLO)
        for _ in range(4):
            colocar_onyria(g, P0, ALIADO_3, Zone.CASTILLO)
        _oro(g, P0, 1)
        _activo(g, P0)
        activar_onyria(g, gabriel, 0, descarte.uid, buscado.uid)
        self.assertIs(descarte.zona, Zone.CEMENTERIO)
        self.assertIs(buscado.zona, Zone.LINEA_DEFENSA)

    def test_c3083_descarta_para_buscar_y_jugar(self):
        self._probar_gabriel(3083)

    def test_c3182_descarta_para_buscar_y_jugar(self):
        self._probar_gabriel(3182)

    def _probar_gabriel_cementerio(self, numero):
        e = entrada_de_onyria(numero)
        self.assertIs(e["completo_carta"], True)
        g = partida_onyria(1)
        gabriel = colocar_onyria(g, P0, numero, Zone.CEMENTERIO)
        g.registrar_habilidades_de(gabriel)
        for _ in range(4):
            colocar_onyria(g, P0, ALIADO_3, Zone.MANO)
        _oro(g, P0, 1)  # coste 3 reducido en 2
        _activo(g, P0)
        acts = [a for a in g.acciones_legales(P0)
                if a.uid == gabriel.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        self.assertIs(gabriel.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 1)
        decl = next(
            ev for ev in g.state.log.events
            if ev.tipo == "jugada_declarada"
            and ev.datos.get("carta") == gabriel.uid
        )
        self.assertTrue(decl.datos.get("desde_cementerio"))
        self.assertFalse(decl.datos.get("exhumada"))

    def test_c3083_jugarlo_del_cementerio(self):
        self._probar_gabriel_cementerio(3083)

    def test_c3182_jugarlo_del_cementerio(self):
        self._probar_gabriel_cementerio(3182)

    # ------------------------------------------------------ 3112 / 3211
    def _probar_ataque_feerico(self, numero):
        g = partida_onyria(1)
        ataque = colocar_onyria(g, P0, numero, Zone.CEMENTERIO)
        objetivo = colocar_onyria(g, P1, ALIADO_3, Zone.LINEA_DEFENSA)
        _activo(g, P0)
        activar_onyria(g, ataque, 0, objetivo.uid)
        self.assertIs(ataque.zona, Zone.DESTIERRO)
        self.assertEqual(g.fuerza_efectiva(objetivo), 2)  # 4 - 2 permanente

    def test_c3112_desterrarlo_para_que_un_aliado_pierda_dos(self):
        self._probar_ataque_feerico(3112)

    def test_c3211_desterrarlo_para_que_un_aliado_pierda_dos(self):
        self._probar_ataque_feerico(3211)

    def _probar_ataque_feerico_revela(self, numero):
        e = entrada_de_onyria(numero)
        self.assertTrue(e["completo_carta"])
        self.assertIn("jugar_mostradas", e["pendiente"])
        g = partida_onyria(1)
        ataque = colocar_onyria(g, P0, numero, Zone.MANO)
        uno = colocar_onyria(g, P0, ALIADO_2, Zone.CASTILLO)   # coste 2
        otro = colocar_onyria(g, P0, 3005, Zone.CASTILLO)      # coste 2
        neutralizar_onyria(g, def_de_onyria(ALIADO_2))
        neutralizar_onyria(g, def_de_onyria(3005))
        for _ in range(2):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _activo(g, P0)
        jugar_onyria(g, ataque)
        responder_onyria(g, elegir=[uno.uid])
        self.assertIs(uno.zona, Zone.LINEA_DEFENSA)
        self.assertIs(otro.zona, Zone.MANO)
        self.assertIs(ataque.zona, Zone.CEMENTERIO)

    def test_c3112_revela_dos_y_juega_uno_sin_coste(self):
        self._probar_ataque_feerico_revela(3112)

    def test_c3211_revela_dos_y_juega_uno_sin_coste(self):
        self._probar_ataque_feerico_revela(3211)


if __name__ == "__main__":
    unittest.main()
