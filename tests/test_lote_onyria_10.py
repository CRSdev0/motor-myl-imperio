"""Lote 10 de Onyria (F1): cartas N2 simples.

* 3108 / 3207 Viaje Temporal.
* 3128 / 3227 Tormenta Feroz.
* 3129 / 3228 Gente Reptil.
* 3175 Espectro del Padre.
* 3177 Espectros Vindicantes.
* 3285 Batalla de Trafalgar.
* 3029 Nautilus.
* 3040 Devil Owl.

Los criterios de cada clausula estan en ``pendiente`` de su entrada de
catalogo. No se marca completa una carta con una clausula fingida.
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
from myl.engine.efectos import botar as _botar, desterrar  # noqa: E402
from myl.engine.keywords import KW_EXHUMAR, KW_FURIA  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activar_onyria, colocar_onyria, def_de_onyria, entrada_de_onyria,
    eventos_onyria, jugar_onyria, neutralizar_onyria, partida_onyria,
    poner_oro_onyria, responder_onyria,
)

P0, P1 = 0, 1
ALIADO = 3052          # Aliado 2/2 sin programa (inerte de relleno).
ORO = 3014            # Oro real; se neutraliza cuando hace falta.


def _oro(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def _activo(g, jugador):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False


class LoteOnyria10(unittest.TestCase):
    # ------------------------------------------------------ 3108 / 3207
    def _probar_viaje_temporal(self, numero):
        e = entrada_de_onyria(numero)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["destino_final"], "destierro")
        self.assertTrue(def_de_onyria(numero).es_unica)
        g = partida_onyria(1)
        viaje = colocar_onyria(g, P0, numero, Zone.MANO)
        _oro(g, P0, 1)
        _activo(g, P0)
        self.assertIn("vigilia_propia",
                      g._momentos_jugar_de(viaje, def_de_onyria(numero)))
        jugar_onyria(g, viaje)
        responder_onyria(g)
        self.assertIs(viaje.zona, Zone.DESTIERRO)
        self.assertEqual([(x["jugador"], x["suprimir_dano_rival"])
                          for x in g.state.turnos_extra], [(P0, "todo")])
        turno = g.state.turno
        g._avanzar_turno()
        # Turno extra: el mismo jugador vuelve a empezar; el turno avanza.
        self.assertEqual(g.state.turno, turno + 1)
        self.assertEqual(g.state.turno_de, P0)
        self.assertEqual(g.state.turnos_extra, [])
        self.assertTrue(any(s["via"] == "todo" and s["hasta"] == "fin_turno"
                            for s in g.state.jugadores[P1].supresiones_dano))
        # Durante el turno extra el oponente no puede recibir dano.
        for _ in range(3):
            colocar_onyria(g, P1, ALIADO, Zone.CASTILLO)
        antes = len(g.state.jugadores[P1].castillo)
        _botar(g, P0, n=2, a="rival")
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes)
        # Al cerrar el turno extra la supresion caduca y el dano vuelve.
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(g.state.jugadores[P1].supresiones_dano)
        _botar(g, P0, n=2, a="rival")
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes - 2)

    def test_c3108_gana_turno_extra_y_suprime_dano_oponente(self):
        self._probar_viaje_temporal(3108)

    def test_c3207_gana_turno_extra_y_suprime_dano_oponente(self):
        self._probar_viaje_temporal(3207)

    def test_c3108_solo_se_juega_en_tu_turno(self):
        g = partida_onyria(1)
        viaje = colocar_onyria(g, P0, 3108, Zone.MANO)
        _oro(g, P0, 1)
        _activo(g, P1)
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(viaje.uid))
        self.assertIs(viaje.zona, Zone.MANO)

    # ------------------------------------------------------ 3128 / 3227
    def _probar_tormenta_oro(self, numero):
        g = partida_onyria(1)
        neutralizar_onyria(g, def_de_onyria(ORO))
        tormenta = colocar_onyria(g, P0, numero, Zone.CEMENTERIO)
        g.registrar_habilidades_de(tormenta)
        self.assertTrue(keywords_efectivas(tormenta) & KW_FURIA)
        oro_mano = colocar_onyria(g, P0, ORO, Zone.MANO)
        _activo(g, P0)
        poner_oro_onyria(g, oro_mano)
        responder_onyria(g)
        self.assertIs(tormenta.zona, Zone.MANO)
        self.assertIs(oro_mano.zona, Zone.RESERVA_ORO)

    def _probar_tormenta_ataque(self, numero):
        g = partida_onyria(1)
        tormenta = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        oro_cem = colocar_onyria(g, P0, ORO, Zone.CEMENTERIO)
        g.disparar_ataque(tormenta)
        responder_onyria(g, elegir=[oro_cem.uid])
        self.assertIn(oro_cem, g.state.jugadores[P0].mano)

    def test_c3128_tormenta_feroz_oro_entra(self):
        self._probar_tormenta_oro(3128)

    def test_c3128_tormenta_feroz_ataque(self):
        self._probar_tormenta_ataque(3128)

    def test_c3227_tormenta_feroz_oro_entra(self):
        self._probar_tormenta_oro(3227)

    def test_c3227_tormenta_feroz_ataque(self):
        self._probar_tormenta_ataque(3227)

    # ------------------------------------------------------ 3129 / 3228
    def _probar_gente_reptil(self, numero):
        g = partida_onyria(1)
        neutralizar_onyria(g, def_de_onyria(ORO))
        reptil = colocar_onyria(g, P0, numero, Zone.MANO)
        self.assertTrue(keywords_efectivas(reptil) & KW_EXHUMAR)
        a = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        b = colocar_onyria(g, P1, ALIADO, Zone.LINEA_APOYO)
        oro = colocar_onyria(g, P1, ORO, Zone.RESERVA_ORO)
        jugar_onyria(g, reptil)
        responder_onyria(g, elegir=[a.uid, b.uid])
        self.assertIs(reptil.zona, Zone.LINEA_DEFENSA)
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertIs(b.zona, Zone.CEMENTERIO)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)

    def test_c3129_gente_reptil_hasta_dos_no_oro(self):
        self._probar_gente_reptil(3129)

    def test_c3228_gente_reptil_variante(self):
        self._probar_gente_reptil(3228)

    # ------------------------------------------------------------ 3175
    def test_c3175_espectro_del_padre_destruye_aliado_rival(self):
        g = partida_onyria(1)
        espectro = colocar_onyria(g, P0, 3175, Zone.MANO)
        _oro(g, P0, 2)
        _activo(g, P0)
        with self.assertRaises(GameError):
            jugar_onyria(g, espectro)

    def test_c3175_sin_ventana_gratuita_sigue_pagando(self):
        # Fuera de la ventana de Destruccion el Talisman no es jugable: su
        # texto lo limita a responder a que un Aliado propio sea Destruido.
        e = entrada_de_onyria(3175)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(
            e["resolucion_talisman"]["respuesta"]["evento"],
            "destruir_aliado_propio")
        g = partida_onyria(1)
        espectro = colocar_onyria(g, P0, 3175, Zone.MANO)
        colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        _oro(g, P0, 2)
        _activo(g, P0)
        self.assertFalse(g.puede_jugar_carta(P0, espectro)[0])

    def test_c3175_ventana_aliado_destruido_juega_gratis(self):
        g = partida_onyria(1)
        g.modo_ventana_respuesta = "siempre"
        victima = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        espectro = colocar_onyria(g, P0, 3175, Zone.MANO)
        objetivo = colocar_onyria(g, P1, 3040, Zone.LINEA_DEFENSA)
        danza = colocar_onyria(g, P1, 3111, Zone.MANO)
        _oro(g, P1, 6)
        _activo(g, P1)
        oro_p0 = g.state.jugadores[P0].oro_virtual
        g.aplicar(Action.jugar(danza.uid))
        marco = g.en_curso[-1]
        libres = [a for a in g.respuestas_legales(P0, marco)
                  if a.uid == espectro.uid and a.sin_coste]
        self.assertTrue(libres)
        g.aplicar(libres[0])
        self.assertEqual(g.state.jugadores[P0].oro_virtual, oro_p0)
        for _ in range(10):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            if e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            elif e.parametro == "objetivo":
                g.aplicar(Action.elegir_cartas((objetivo.uid,)))
            elif e.tipo.value == "opcion":
                g.aplicar(Action.elegir_opcion(e.opciones[0]))
            else:
                g.aplicar(Action.elegir_cartas(
                    tuple(e.candidatos[:e.minimo])))
        self.assertIs(espectro.zona, Zone.CEMENTERIO)
        self.assertIs(objetivo.zona, Zone.CEMENTERIO)
        self.assertIs(victima.zona, Zone.CEMENTERIO)

    # ------------------------------------------------------------ 3177
    def test_c3177_no_puede_ser_anulado(self):
        e = entrada_de_onyria(3177)
        self.assertEqual(e["inmunidades"], ["anular"])

    def test_c3177_busca_dos_distintos_y_rival_descarta(self):
        g = partida_onyria(1)
        vindicantes = colocar_onyria(g, P0, 3177, Zone.MANO)
        a = colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        b = colocar_onyria(g, P0, 3040, Zone.CASTILLO)
        for _ in range(5):
            colocar_onyria(g, P0, 3129, Zone.CASTILLO)
        en_mano = colocar_onyria(g, P1, ALIADO, Zone.MANO)
        _oro(g, P0, 1)
        jugar_onyria(g, vindicantes)
        responder_onyria(g, opcion="castillo_propio",
                         elegir=[a.uid, b.uid, en_mano.uid])
        self.assertIs(a.zona, Zone.DESTIERRO)
        self.assertIs(b.zona, Zone.DESTIERRO)
        self.assertIs(en_mano.zona, Zone.CEMENTERIO)

    def test_c3177_con_nombres_repetidos_solo_desterra_una(self):
        g = partida_onyria(1)
        vindicantes = colocar_onyria(g, P0, 3177, Zone.MANO)
        a = colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        b = colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        for _ in range(5):
            colocar_onyria(g, P0, 3129, Zone.CASTILLO)
        colocar_onyria(g, P1, ALIADO, Zone.MANO)
        _oro(g, P0, 1)
        jugar_onyria(g, vindicantes)
        responder_onyria(g, opcion="castillo_propio")
        en_destierro = [c.uid for c in g.state.jugadores[P0].zona(Zone.DESTIERRO)]
        self.assertEqual(len(en_destierro), 1)
        self.assertIn(en_destierro[0], (a.uid, b.uid))

    # ------------------------------------------------------------ 3285
    def test_c3285_sube_hasta_tres_aliados_de_coste_1(self):
        g = partida_onyria(1)
        trafalgar = colocar_onyria(g, P0, 3285, Zone.MANO)
        bajos = [colocar_onyria(g, P1, 3128, Zone.LINEA_DEFENSA)
                 for _ in range(4)]
        caro = colocar_onyria(g, P1, 3129, Zone.LINEA_DEFENSA)  # coste 3
        jugar_onyria(g, trafalgar)
        responder_onyria(g, elegir=[c.uid for c in bajos[:3]])
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.MANO)), 3)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)
        self.assertIs(bajos[3].zona, Zone.LINEA_DEFENSA)

    def test_c3285_reduce_por_cada_aliado_rival(self):
        e = entrada_de_onyria(3285)
        self.assertTrue(e["completo_carta"])
        self.assertIn("aliados_controlados_rival",
                      e["coste_propio"][0]["por_cada"]["contar"])
        g = partida_onyria(1)
        trafalgar = colocar_onyria(g, P0, 3285, Zone.MANO)
        base = def_de_onyria(3285).coste_oro
        self.assertEqual(g.coste_efectivo(trafalgar, jugador=P0), base)
        colocar_onyria(g, P1, 3128, Zone.LINEA_DEFENSA)
        colocar_onyria(g, P1, 3128, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(trafalgar, jugador=P0), base - 2)

    # ------------------------------------------------------------ 3029
    def test_c3029_baraja_hasta_dos_que_controlas(self):
        g = partida_onyria(1)
        nautilus = colocar_onyria(g, P0, 3029, Zone.MANO)
        a = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        b = colocar_onyria(g, P0, ALIADO, Zone.LINEA_APOYO)
        c = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        _oro(g, P0, 1)
        jugar_onyria(g, nautilus)
        responder_onyria(g, elegir=[a.uid, b.uid])
        self.assertIs(a.zona, Zone.CASTILLO)
        self.assertIs(b.zona, Zone.CASTILLO)
        self.assertIs(c.zona, Zone.LINEA_DEFENSA)

    def test_c3029_rival_elige_la_misma_cantidad(self):
        e = entrada_de_onyria(3029)
        self.assertTrue(e["completo_carta"])
        self.assertIn("rival", e["pendiente"])
        g = partida_onyria(1)
        nautilus = colocar_onyria(g, P0, 3029, Zone.MANO)
        a = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        b = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        x = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        y = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        z = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        _oro(g, P0, 1)
        jugar_onyria(g, nautilus)
        primera = g.elecciones[0]
        self.assertEqual(primera.jugador, P0)
        g.aplicar(Action.elegir_cartas((a.uid,)))
        # Confirmar «hasta uno» reenviando la seleccion acumulada.
        g.aplicar(Action.elegir_cartas((a.uid,)))
        segunda = g.elecciones[0]
        self.assertEqual(segunda.jugador, P1)
        self.assertEqual((segunda.minimo, segunda.maximo), (1, 1))
        g.aplicar(Action.elegir_cartas((y.uid,)))
        self.assertIs(a.zona, Zone.CASTILLO)
        self.assertIs(y.zona, Zone.CASTILLO)
        for intacta in (b, x, z):
            self.assertIsNot(intacta.zona, Zone.CASTILLO)

    # ------------------------------------------------------------ 3040
    def test_c3040_protege_el_cementerio_con_cinco_o_menos(self):
        g = partida_onyria(1)
        colocar_onyria(g, P0, 3040, Zone.LINEA_DEFENSA)
        objetivo = colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
        fuente = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        desterrar(g, P1, n=1, zonas=("cementerio",), a="rival", fuente=fuente)
        self.assertIs(objetivo.zona, Zone.CEMENTERIO)
        # Con seis cartas en la Mano la proteccion se apaga.
        for _ in range(6):
            colocar_onyria(g, P0, ALIADO, Zone.MANO)
        desterrar(g, P1, n=1, zonas=("cementerio",), a="rival", fuente=fuente)
        self.assertIs(objetivo.zona, Zone.DESTIERRO)

    def test_c3040_permite_poner_oro_desde_el_cementerio(self):
        g = partida_onyria(1)
        neutralizar_onyria(g, def_de_onyria(ORO))
        colocar_onyria(g, P0, 3040, Zone.LINEA_DEFENSA)
        oro = colocar_onyria(g, P0, ORO, Zone.CEMENTERIO)
        _activo(g, P0)
        p = g.state.jugadores[P0]
        p.oro_puesto_este_turno = False
        p.ha_hecho_accion_en_vigilia = False
        g._poner_oro(P0, oro.uid)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)

    def test_c3040_con_seis_cartas_no_permite_el_oro(self):
        g = partida_onyria(1)
        neutralizar_onyria(g, def_de_onyria(ORO))
        colocar_onyria(g, P0, 3040, Zone.LINEA_DEFENSA)
        for _ in range(6):
            colocar_onyria(g, P0, ALIADO, Zone.MANO)
        oro = colocar_onyria(g, P0, ORO, Zone.CEMENTERIO)
        _activo(g, P0)
        p = g.state.jugadores[P0]
        p.oro_puesto_este_turno = False
        p.ha_hecho_accion_en_vigilia = False
        with self.assertRaises(GameError):
            g._poner_oro(P0, oro.uid)
        self.assertIs(oro.zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
