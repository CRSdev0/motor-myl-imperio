"""Lote 04 de Onyria (F1): cartas base y simples.

* 3265 Ventisca
* 3100 / 3199 Axel
* 3286 Planta de la Juventud
* 3384 Ciempiés SP
* 3062 Carnacki
* 3282 Momificar
* 3071 Forma de Niebla
* 3176 Maldición en la Tormenta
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
from myl.engine.keywords import KW_FURIA, KW_INDESTRUCTIBLE  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activaciones_onyria, activar_onyria, colocar_onyria, def_de_onyria,
    entrada_de_onyria, eventos_onyria, neutralizar_onyria, partida_onyria,
    responder_onyria,
)

P0, P1 = 0, 1
DRAGON = 3020          # Jabberwocky, Aliado Dragón 2/3
ALIADO = 3062          # Carnacki, Aliado Sacerdote
TOTEM = 3155           # Esfinge Antártica, Tótem de coste 1


def _oro(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def _activo(g, jugador=0, tp=TP.VIGILIA_LIBRE):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = tp
    g.primer_turno = False


class LoteOnyria04(unittest.TestCase):
    # ------------------------------------------------------------ 3265
    def _ventisca_fuerza(self, numero=3265):
        g = partida_onyria(1)
        ventisca = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        dragon = colocar_onyria(g, P0, DRAGON, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(DRAGON))
        otro = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        g2 = partida_onyria(2)
        dragon_base = colocar_onyria(g2, P0, DRAGON, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g2, def_de_onyria(DRAGON))
        otro_base = colocar_onyria(g2, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g2, def_de_onyria(ALIADO))
        self.assertEqual(g.fuerza_efectiva(dragon),
                         g2.fuerza_efectiva(dragon_base) + 1)
        self.assertEqual(g.fuerza_efectiva(otro),
                         g2.fuerza_efectiva(otro_base))
        self.assertEqual(g.fuerza_efectiva(ventisca), 3)

    def _ventisca_furia(self, numero=3265):
        g = partida_onyria(1)
        colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        dragon = colocar_onyria(g, P0, DRAGON, Zone.LINEA_DEFENSA)
        otro = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        self.assertTrue(C.keywords_con_auras(g, dragon) & KW_FURIA)
        self.assertFalse(C.keywords_con_auras(g, otro) & KW_FURIA)

    def test_c3265_dragones_ganan_fuerza(self):
        self._ventisca_fuerza(3265)

    def test_c3265_dragones_ganan_furia(self):
        self._ventisca_furia(3265)

    # ------------------------------------------------------------ 3100 / 3199
    def _axel_estructura(self, numero):
        e = entrada_de_onyria(numero)
        self.assertTrue(e.get("no_jugar_sin_coste"))
        self.assertTrue(e.get("no_jugable_sin_pagar"))
        efectos = e["continuas"][0]["efectos"]
        self.assertEqual(efectos[0]["tipo"], "recargo_jugar")
        self.assertEqual(efectos[0]["alcance"], "rival")

    def _axel_recargo(self, numero):
        g = partida_onyria(1)
        colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        carta = colocar_onyria(g, P1, ALIADO, Zone.MANO)
        self.assertEqual(C.recargos_jugar(g, carta, P1), 1)
        self.assertEqual(C.recargos_jugar(g, carta, P0), 0)

    def test_c3100_solo_se_juega_pagando_su_coste(self):
        self._axel_estructura(3100)

    def test_c3100_oponente_paga_un_oro_mas(self):
        self._axel_recargo(3100)

    def test_c3199_solo_se_juega_pagando_su_coste(self):
        self._axel_estructura(3199)

    def test_c3199_oponente_paga_un_oro_mas(self):
        self._axel_recargo(3199)

    # ------------------------------------------------------------ 3286
    def test_c3286_vigilia_juega_totem_del_cementerio(self):
        g = partida_onyria(1)
        planta = colocar_onyria(g, P0, 3286, Zone.LINEA_APOYO)
        totem = colocar_onyria(g, P0, TOTEM, Zone.CEMENTERIO)
        neutralizar_onyria(g, def_de_onyria(TOTEM))
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        _activo(g)
        activar_onyria(g, planta, 0, totem.uid)
        self.assertIs(totem.zona, Zone.LINEA_APOYO)
        self.assertEqual(totem.controller, P0)

    def test_c3286_una_vez_por_turno(self):
        g = partida_onyria(1)
        planta = colocar_onyria(g, P0, 3286, Zone.LINEA_APOYO)
        a = colocar_onyria(g, P0, TOTEM, Zone.CEMENTERIO)
        b = colocar_onyria(g, P0, 3074, Zone.CEMENTERIO)  # París, Tótem 1
        neutralizar_onyria(g, def_de_onyria(TOTEM))
        neutralizar_onyria(g, def_de_onyria(3074))
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        _activo(g)
        activar_onyria(g, planta, 0, a.uid)
        self.assertEqual(activaciones_onyria(g, planta, P0), [])
        self.assertIs(b.zona, Zone.CEMENTERIO)

    def test_c3286_no_juega_totem_sin_pagar(self):
        g = partida_onyria(1)
        planta = colocar_onyria(g, P0, 3286, Zone.LINEA_APOYO)
        totem = colocar_onyria(g, P0, TOTEM, Zone.CEMENTERIO)
        neutralizar_onyria(g, def_de_onyria(TOTEM))
        _activo(g)
        with self.assertRaises(Exception):
            activar_onyria(g, planta, 0, totem.uid)
        self.assertIs(totem.zona, Zone.CEMENTERIO)

    # ------------------------------------------------------------ 3384
    def test_c3384_anula_carta_de_coste_3_o_menos(self):
        e = entrada_de_onyria(3384)
        r = e["resolucion_talisman"]
        self.assertEqual(r["respuesta"], {"categoria": "anular"})
        objetivo = r["objetivos_declaracion"][0]
        self.assertEqual(objetivo["clase"], "jugada_en_curso")
        self.assertEqual(objetivo["filtro"], "coste_3_o_menos")
        self.assertEqual(r["programa"][0]["v"], "anular")

    def test_c3384_no_anula_carta_de_coste_4(self):
        g = partida_onyria(1)
        ciempies = colocar_onyria(g, P0, 3384, Zone.MANO)
        cara = colocar_onyria(g, P1, 3003, Zone.MANO)  # Padre Dagon, coste 4
        _oro(g, P1, 4)
        _activo(g, P1)
        g.aplicar(Action.jugar(cara.uid))
        respuestas = [a for a in g.acciones_legales(P0)
                      if a.uid == ciempies.uid]
        self.assertEqual(respuestas, [])
        responder_onyria(g)

    # ------------------------------------------------------------ 3062
    def test_c3062_etb_destierra_carta_coste_2_o_menos(self):
        g = partida_onyria(1)
        carnacki = colocar_onyria(g, P0, 3062, Zone.LINEA_DEFENSA)
        objetivo = colocar_onyria(g, P1, 3020, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(3020))
        g._registrar_y_disparar_etb(carnacki)
        responder_onyria(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.DESTIERRO)

    def test_c3062_salida_destierra_carta_coste_2_o_menos(self):
        g = partida_onyria(1)
        carnacki = colocar_onyria(g, P0, 3062, Zone.LINEA_DEFENSA)
        objetivo = colocar_onyria(g, P1, 3020, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(3020))
        g.destruir_varias([carnacki], razon="test")
        responder_onyria(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.DESTIERRO)

    def test_c3062_al_desterrarlo_paga_oro_y_silencia_un_oro(self):
        g = partida_onyria(1)
        carnacki = colocar_onyria(g, P0, 3062, Zone.LINEA_DEFENSA)
        aliado = colocar_onyria(g, P0, 3020, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(3020))
        oro_rival = colocar_onyria(g, P1, 3296, Zone.RESERVA_ORO)
        g.state.oro_de_prueba(P0)
        _activo(g)
        E.desterrar(g, P0, carta=carnacki.uid, fuente=aliado,
                    zonas=("en juego",))
        responder_onyria(g, elegir=[oro_rival.uid])
        self.assertIs(carnacki.zona, Zone.DESTIERRO)
        self.assertTrue(C.silenciada(g, oro_rival))

    def test_c3062_desterrado_desde_la_mano_tambien_dispara(self):
        g = partida_onyria(1)
        carnacki = colocar_onyria(g, P0, 3062, Zone.MANO)
        aliado = colocar_onyria(g, P0, 3020, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(3020))
        oro_rival = colocar_onyria(g, P1, 3296, Zone.RESERVA_ORO)
        g.state.oro_de_prueba(P0)
        _activo(g)
        E.desterrar(g, P0, carta=carnacki.uid, fuente=aliado,
                    zonas=("mano",))
        responder_onyria(g, elegir=[oro_rival.uid])
        self.assertIs(carnacki.zona, Zone.DESTIERRO)
        self.assertTrue(C.silenciada(g, oro_rival))

    # ------------------------------------------------------------ 3282
    def test_c3282_cada_jugador_pone_un_aliado_de_su_cementerio(self):
        g = partida_onyria(1)
        momificar = colocar_onyria(g, P0, 3282, Zone.MANO)
        propio = colocar_onyria(g, P0, 3020, Zone.CEMENTERIO)
        ajeno = colocar_onyria(g, P1, 3020, Zone.CEMENTERIO)
        neutralizar_onyria(g, def_de_onyria(3020))
        _oro(g, P0, 2)
        _activo(g)
        g.aplicar(Action.jugar(momificar.uid))
        responder_onyria(g, elegir=[propio.uid, ajeno.uid])
        self.assertIs(propio.zona, Zone.LINEA_DEFENSA)
        self.assertIs(ajeno.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(propio.controller, P0)
        self.assertEqual(ajeno.controller, P1)

    def test_c3282_sin_aliado_en_un_cementerio_solo_entra_el_otro(self):
        g = partida_onyria(1)
        momificar = colocar_onyria(g, P0, 3282, Zone.MANO)
        propio = colocar_onyria(g, P0, 3020, Zone.CEMENTERIO)
        neutralizar_onyria(g, def_de_onyria(3020))
        _oro(g, P0, 2)
        _activo(g)
        g.aplicar(Action.jugar(momificar.uid))
        responder_onyria(g, elegir=[propio.uid])
        self.assertIs(propio.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.LINEA_DEFENSA)),
                         0)

    # ------------------------------------------------------------ 3071
    def test_c3071_coste_alternativo_destruye_una_carta(self):
        e = entrada_de_onyria(3071)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["coste_alternativo"]["accion"], "destruir")
        g = partida_onyria(1)
        forma = colocar_onyria(g, P0, 3071, Zone.MANO)
        sacrificio = colocar_onyria(g, P0, DRAGON, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(DRAGON))
        _activo(g)
        accion = Action.jugar(
            forma.uid, sin_coste=True, seleccion_coste=(sacrificio.uid,))
        g.aplicar(accion)
        self.assertIs(sacrificio.zona, Zone.CEMENTERIO)
        self.assertIs(forma.zona, Zone.CEMENTERIO)

    def test_c3071_aliado_coste_2_pierde_habilidad_y_fuerza(self):
        g = partida_onyria(1)
        forma = colocar_onyria(g, P0, 3071, Zone.MANO)
        bajo = colocar_onyria(g, P0, DRAGON, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(DRAGON))
        ganador = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        _oro(g, P0, 1)
        _activo(g)
        g.aplicar(Action.jugar(forma.uid))
        for uid in (bajo.uid, ganador.uid):
            g.aplicar(Action.elegir_cartas((uid,)))
        self.assertEqual(g.fuerza_efectiva(bajo), 0)
        self.assertTrue(C.silenciada(g, bajo))
        self.assertEqual(g.fuerza_efectiva(ganador), 5)

    # ------------------------------------------------------------ 3176
    def test_c3176_baraja_una_carta_y_cancela_habilidad(self):
        e = entrada_de_onyria(3176)
        r = e["resolucion_talisman"]
        self.assertEqual(r["respuesta"], {"categoria": "cancelar"})
        self.assertEqual(r["objetivos_declaracion"][0]["clase"],
                         "habilidad_en_curso")
        self.assertEqual([p["v"] for p in r["programa"]], ["cancelar"])

    def test_c3176_estructura_de_coste_de_mano(self):
        e = entrada_de_onyria(3176)
        coste = e["coste_jugada"]
        self.assertEqual(coste["tipo"], "accion")
        self.assertEqual(coste["accion"], "barajar")
        self.assertEqual(coste["n"], 1)
        self.assertEqual(coste["zona"], "mano")

    def test_c3176_sin_carta_en_mano_no_se_ofrece(self):
        g = partida_onyria(1)
        hem = colocar_onyria(g, P1, 3306, Zone.RESERVA_ORO)
        objetivo = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        maldicion = colocar_onyria(g, P0, 3176, Zone.MANO)
        _oro(g, P0, 1)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        acts = [a for a in g.acciones_legales(P1) if a.uid == hem.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        respuestas = [a for a in g.acciones_legales(P0)
                      if a.uid == maldicion.uid]
        self.assertEqual(respuestas, [])
        self.assertIs(maldicion.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].reserva_oro), 1)

    def test_c3176_respuesta_con_dos_cartas_en_mano_cancela(self):
        g = partida_onyria(1)
        hem = colocar_onyria(g, P1, 3306, Zone.RESERVA_ORO)
        colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        maldicion = colocar_onyria(g, P0, 3176, Zone.MANO)
        c1 = colocar_onyria(g, P0, ALIADO, Zone.MANO)
        c2 = colocar_onyria(g, P0, ALIADO, Zone.MANO)
        _oro(g, P0, 1)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        acts = [a for a in g.acciones_legales(P1) if a.uid == hem.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        respuestas = [a for a in g.acciones_legales(P0)
                      if a.uid == maldicion.uid]
        self.assertEqual(len(respuestas), 2)
        self.assertEqual({a.uids for a in respuestas},
                         {(c1.uid,), (c2.uid,)})
        elegida = next(a for a in respuestas if a.uids == (c2.uid,))
        g.aplicar(elegida)
        responder_onyria(g)
        self.assertIs(c1.zona, Zone.MANO)
        self.assertIs(c2.zona, Zone.CASTILLO)
        self.assertIs(maldicion.zona, Zone.CEMENTERIO)
        self.assertTrue(
            any(ev.tipo == "habilidad_cancelada"
                for ev in g.state.log.events)
        )


if __name__ == "__main__":
    unittest.main()
