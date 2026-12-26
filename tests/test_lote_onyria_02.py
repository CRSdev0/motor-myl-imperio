"""Lote 02 de Onyria (F0): reimpresiones exactas, 9 fichas.

* 3299 Legion de Honor (Vigilantes #216)
* 3307 / 3381 Abu Simbel (Vigilantes #224)
* 3296 Salmon del Saber (Vigilantes #213)
* 3291 Camino del Inca (Vigilantes #208)
* 3303 Grimorio (Vigilantes #220)
* 3308 Onsen (Vigilantes #225)
* 3298 Yelmo Jepresh (Vigilantes #215)
* 3305 Udjat (Vigilantes #222)
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activar_onyria, colocar_onyria, def_de_onyria, entrada_de_onyria,
    eventos_onyria, partida_onyria, poner_oro_onyria, responder_onyria,
)

P0, P1 = 0, 1
ALIADO = 3265
TALISMAN = 3322


def _activo(g, jugador):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False


class LoteOnyria02(unittest.TestCase):
    # ------------------------------------------------------------ 3299
    def test_c3299_pagar_para_mover_un_oro_oponente_a_pagado(self):
        g = partida_onyria(1)
        legion = colocar_onyria(g, P0, 3299, Zone.RESERVA_ORO)
        oro = colocar_onyria(g, P1, 3296, Zone.RESERVA_ORO)
        _activo(g, P0)
        activar_onyria(g, legion, 0)
        self.assertIs(legion.zona, Zone.ORO_PAGADO)
        self.assertIs(oro.zona, Zone.ORO_PAGADO)

    def test_c3299_en_reserva_aliados_propios_mas_uno(self):
        g = partida_onyria(1)
        colocar_onyria(g, P0, 3299, Zone.RESERVA_ORO)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        ajeno = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        base = g.fuerza_efectiva(aliado)
        self.assertEqual(g.fuerza_efectiva(aliado), base)
        # La copia en Reserva ya da +1; se comprueba contra una partida sin
        # la Legion.
        g2 = partida_onyria(2)
        sin_legion = colocar_onyria(g2, P0, ALIADO, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(aliado),
                         g2.fuerza_efectiva(sin_legion) + 1)
        self.assertEqual(g.fuerza_efectiva(ajeno),
                         g2.fuerza_efectiva(sin_legion))
        self.assertEqual(base, g.fuerza_efectiva(aliado))

    # ------------------------------------------------------------ 3307/3381
    def _abu_etb(self, numero):
        g = partida_onyria(1)
        abu = colocar_onyria(g, P0, numero, Zone.MANO)
        prestada = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA,
                                  controlador=P1)
        poner_oro_onyria(g, abu)
        self.assertEqual(prestada.controller, P0)

    def _abu_fuerza(self, numero):
        g = partida_onyria(1)
        colocar_onyria(g, P0, numero, Zone.RESERVA_ORO)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        g2 = partida_onyria(2)
        base = colocar_onyria(g2, P0, ALIADO, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(aliado),
                         g2.fuerza_efectiva(base) + 1)

    def _abu_no_pierde_habilidad(self, numero):
        g = partida_onyria(1)
        colocar_onyria(g, P0, numero, Zone.RESERVA_ORO)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        self.assertEqual(E.perder_habilidad(g, P0, carta=aliado.uid), [])
        self.assertFalse(any(e.clave == "silencio"
                             for e in aliado.efectos_temporales))

    def _abu_no_gana_control_ajeno(self, numero):
        g = partida_onyria(1)
        colocar_onyria(g, P0, numero, Zone.RESERVA_ORO)
        ajeno = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        E.ganar_control(g, P0, carta=ajeno.uid)
        self.assertEqual(ajeno.controller, P1)

    def test_c3307_etb_devuelve_el_control_al_dueno(self):
        self._abu_etb(3307)

    def test_c3307_tus_aliados_ganan_uno(self):
        self._abu_fuerza(3307)

    def test_c3307_tus_aliados_no_pierden_habilidad(self):
        self._abu_no_pierde_habilidad(3307)

    def test_c3307_no_se_gana_control_de_cartas_ajenas(self):
        self._abu_no_gana_control_ajeno(3307)

    def test_c3381_etb_devuelve_el_control_al_dueno(self):
        self._abu_etb(3381)

    def test_c3381_tus_aliados_ganan_uno(self):
        self._abu_fuerza(3381)

    def test_c3381_tus_aliados_no_pierden_habilidad(self):
        self._abu_no_pierde_habilidad(3381)

    def test_c3381_no_se_gana_control_de_cartas_ajenas(self):
        self._abu_no_gana_control_ajeno(3381)

    # ------------------------------------------------------------ 3296
    def test_c3296_oro_inicial_y_un_talisman_no_lo_desterrar(self):
        self.assertTrue(def_de_onyria(3296).es_oro_inicial)
        g = partida_onyria(1)
        salmon = colocar_onyria(g, P0, 3296, Zone.RESERVA_ORO)
        talisman = colocar_onyria(g, P1, TALISMAN, Zone.LINEA_APOYO)
        self.assertEqual(
            E.desterrar(g, P0, carta=salmon.uid, fuente=talisman), [])
        self.assertIs(salmon.zona, Zone.RESERVA_ORO)

    def test_c3296_comienzo_de_juego_roba_si_menos_de_ocho(self):
        g = partida_onyria(1)
        salmon = colocar_onyria(g, P0, 3296, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(salmon)
        for _ in range(7):
            colocar_onyria(g, P0, ALIADO, Zone.MANO)
        for _ in range(6):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        g._disparar_ventana("comienzo_juego")
        self.assertEqual(len(g.state.jugadores[P0].mano), 8)

    def test_c3296_vigilia_roba_hasta_dos(self):
        for inicial, esperado in ((0, 2), (2, 2), (5, 5)):
            g = partida_onyria(1 + inicial)
            colocar_onyria(g, P0, 3296, Zone.RESERVA_ORO)
            for _ in range(inicial):
                colocar_onyria(g, P0, ALIADO, Zone.MANO)
            for _ in range(6):
                colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
            g.state.tp = TP.INICIO_DE_VIGILIA
            g.auto_avanzar()
            self.assertEqual(len(g.state.jugadores[P0].mano), esperado,
                             f"mano inicial {inicial}")

    # ------------------------------------------------------------ 3291
    def test_c3291_una_copia_y_recargo_de_jugar_sin_pagar(self):
        e = entrada_de_onyria(3291)
        self.assertEqual(e["limites"], [{"tipo": "controlar_copias"}])
        mod = e["modificadores_coste"][0]
        self.assertEqual(mod["aplica"], "jugar")
        self.assertEqual(mod["efecto"], "aumentar")
        self.assertEqual(mod["n"], 1)
        self.assertEqual(mod["jugada"], "sin_pagar_coste")
        self.assertEqual(mod["zonas"], ["reserva_oro"])

    # ------------------------------------------------------------ 3303
    def test_c3303_paga_oro_baraja_y_destierra_todas_las_copias(self):
        e = entrada_de_onyria(3303)
        act = e["activadas"][0]
        self.assertIs(act["coste"]["pagar_fuente"], True)
        self.assertIs(act["coste"]["deja_referencia"], True)
        pasos = act["programa"]
        self.assertEqual(pasos[1]["v"], "buscar")
        self.assertEqual(pasos[1]["params"]["origen"], "castillo_rival")
        self.assertEqual(pasos[1]["params"]["filtro"],
                         {"tipo": "@referencia_coste.tipo"})
        self.assertEqual(pasos[3]["v"], "desterrar_copias")

    # ------------------------------------------------------------ 3308
    def test_c3308_etb_busca_no_aliado_ni_talisman(self):
        g = partida_onyria(1)
        onsen = colocar_onyria(g, P0, 3308, Zone.MANO)
        objetivo = colocar_onyria(g, P0, 3296, Zone.CASTILLO)
        poner_oro_onyria(g, onsen)
        responder_onyria(g)
        self.assertIs(objetivo.zona, Zone.MANO)

    def test_c3308_destruirlo_para_mover_cinco_de_los_cementerios(self):
        g = partida_onyria(1)
        onsen = colocar_onyria(g, P0, 3308, Zone.RESERVA_ORO)
        propio = colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
        ajeno = colocar_onyria(g, P1, ALIADO, Zone.CEMENTERIO)
        activar_onyria(g, onsen, 0)
        responder_onyria(g)
        self.assertNotIn(onsen.zona, (Zone.RESERVA_ORO, Zone.ORO_PAGADO))
        self.assertTrue(
            propio.zona is Zone.CASTILLO or propio.zona is Zone.DESTIERRO
            or ajeno.zona is Zone.CASTILLO or ajeno.zona is Zone.DESTIERRO)

    # ------------------------------------------------------------ 3298
    def test_c3298_descarta_para_mostrar_mismo_tipo(self):
        e = entrada_de_onyria(3298)
        act = e["activadas"][0]
        self.assertEqual(act["coste"]["accion"], "descartar")
        self.assertIs(act["coste"]["deja_referencia"], True)
        mostrar = act["programa"][0]
        self.assertEqual(mostrar["params"]["filtro"], "tipo_actual")
        self.assertEqual(mostrar["params"]["tipo_actual"],
                         "@referencia_coste.tipo")
        self.assertIs(mostrar["params"]["barajar_resto"], True)

    def test_c3298_desterrarlo_baraja_dos_y_roba_dos(self):
        g = partida_onyria(1)
        yelmo = colocar_onyria(g, P0, 3298, Zone.RESERVA_ORO)
        cartas = [colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
                  for _ in range(3)]
        for _ in range(3):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        activar_onyria(g, yelmo, 1, *[c.uid for c in cartas[:2]])
        self.assertIs(yelmo.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 1)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    # ------------------------------------------------------------ 3305
    def test_c3305_dos_aliados_ganan_fuerza_por_el_turno(self):
        g = partida_onyria(1)
        udjat = colocar_onyria(g, P0, 3305, Zone.RESERVA_ORO)
        a = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        b = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        base = (g.fuerza_efectiva(a), g.fuerza_efectiva(b))
        activar_onyria(g, udjat, 0, a.uid, b.uid)
        self.assertEqual((g.fuerza_efectiva(a), g.fuerza_efectiva(b)),
                         (base[0] + 1, base[1] + 1))

    def test_c3305_fase_final_desterrar_para_desterrar_dos(self):
        from myl.engine import Action
        from myl.engine.marcos import MarcoHabilidad
        e = entrada_de_onyria(3305)
        trig = e["programa"][0]
        self.assertEqual(trig["evento"], "fase_final")
        self.assertEqual(trig["turno"], "propio")
        self.assertEqual(trig["coste"]["accion"], "desterrar")
        self.assertEqual(trig["coste"]["zona"], "cementerio")
        ranura, = trig["objetivos_declaracion"]
        self.assertEqual(ranura["de"], "rival")
        self.assertEqual(ranura["zonas"], ["cementerio"])
        self.assertEqual((ranura["n"], ranura["minimo"]), (2, 0))
        self.assertEqual(trig["pasos"][0], {"op": "pagar_coste_disparador"})
        self.assertEqual(trig["pasos"][1],
                         {"v":"desterrar", "params":{"carta":{"ref": ranura["clave"]}}})
        # Además de estructura, demostrar pago propio antes D y dos blancos
        # rivales exactos; la tercera carta no se toca.
        for jugador in (P0, P1):
            with self.subTest(jugador=jugador):
                rival = 1-jugador
                g = partida_onyria(1)
                g.modo_ventana_respuesta = "siempre"
                udjat = colocar_onyria(g, jugador, 3305, Zone.ORO_PAGADO)
                pago = colocar_onyria(g, jugador, ALIADO, Zone.CEMENTERIO)
                cartas = [colocar_onyria(g, rival, ALIADO, Zone.CEMENTERIO) for _ in range(3)]
                objetivos = {c.uid for c in cartas[:2]}
                _activo(g, jugador)
                g.state.tp = TP.FASE_FINAL_LIBRE
                g.disparar_evento_lote("fase_final", [udjat])
                encontrado = False
                for _ in range(40):
                    self.assertTrue(g.elecciones)
                    e = g.elecciones[0]
                    if e.tipo.value == "respuesta":
                        m = g._marco_por_id(e.marco)
                        if isinstance(m, MarcoHabilidad) and m.fuente == udjat.uid:
                            self.assertEqual({q["uid"] for q in m.objetivos}, objetivos)
                            self.assertIs(pago.zona, Zone.DESTIERRO)
                            self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in cartas))
                            encontrado = True
                            break
                        g.aplicar(Action.no_responder())
                    elif e.parametro in ("declaracion_disparadores", "declaracion_salida"):
                        g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
                    elif e.tipo.value == "cartas":
                        if pago.uid in e.candidatos:
                            g.aplicar(Action.elegir_cartas((pago.uid,)))
                        else:
                            self.assertTrue(objetivos <= set(e.candidatos))
                            g.aplicar(Action.elegir_cartas(tuple(sorted(objetivos))))
                    elif e.tipo.value == "opcion":
                        g.aplicar(Action.elegir_opcion(e.opciones[0]))
                    else:
                        self.fail(f"selector inesperado {e.tipo}")
                self.assertTrue(encontrado, "no llegó a D de Udjat")
                responder_onyria(g)
                self.assertIs(pago.zona, Zone.DESTIERRO)
                self.assertTrue(all(c.zona is Zone.DESTIERRO for c in cartas[:2]))
                self.assertIs(cartas[2].zona, Zone.CEMENTERIO)

if __name__ == "__main__":
    unittest.main()
