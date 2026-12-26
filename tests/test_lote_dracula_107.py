"""Lote 107 de la edicion Dracula: #1232 MALDICION VUDU.

Clausulas:
1. Solo se juega durante tu turno.
2. Cancela una habilidad (respuesta) o una carta en juego pierde su
   habilidad por el turno (modo libre).
3. En tu Fase Final, desde el Cementerio, mueve tus Oros al Oro Pagado.
4. Desde el Cementerio, se destierra como coste para Barajar o Desterrar una
   carta de un Cementerio.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, CardType, PlantillaDracula, TP, Zone, activaciones_dracula,
    activar_dracula, colocar_dracula, def_de_dracula, eventos_dracula,
    jugar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402

P0, P1 = 0, 1
VUDU = 1232
ALIADO = 1152
ORO = 1014
FIXTURE = 1152


def montar(seed):
    g = partida_dracula(seed)
    tal = colocar_dracula(g, P0, VUDU, Zone.MANO)
    g.registrar_habilidades_de(tal)
    relleno_dracula(g, P0, Zone.CASTILLO, 6)
    relleno_dracula(g, P1, Zone.CASTILLO, 6)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    return g, tal


def ofertas_jugar(g, jugador, tal):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "JUGAR_CARTA" and a.uid == tal.uid]


def fixture_activada(g, jugador):
    d = def_de_dracula(FIXTURE)
    g.habilidades[d.id] = {"activadas": [{
        "clave": "t:act", "texto": "prueba",
        "programa": [{"v": "robar", "params": {"n": 1}}],
    }]}
    inst = colocar_dracula(g, jugador, FIXTURE, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(inst)
    return inst


def a_fase_final(g):
    g.state.tp = TP.INICIO_FASE_FINAL
    g.auto_avanzar()


class MaldicionVudu1232(PlantillaDracula):
    def test_c1232_entrada_del_catalogo(self):
        e = self.assert_entrada(VUDU, completo_carta=True)
        self.assertEqual(e["condicion_jugar"], {"tipo": "turno_propio"})
        res = e["resolucion_talisman"]
        self.assertEqual(res["destino_final"], "cementerio")
        self.assertEqual(res["elige"], 1)
        cancelar, libre = res["modos_declaracion"]
        self.assertEqual(cancelar["id"], "cancelar_habilidad")
        self.assertEqual(cancelar["respuesta"], {"categoria": "cancelar"})
        self.assertEqual(libre["id"], "perder_habilidad")
        # FAQ Imperio Nyssara vs Maldicion Vudu: es un efecto ya resuelto,
        # no una disparada del Talismán abandonado en un Cementerio.
        self.assertFalse(e.get("programa"))
        (act,) = e["activadas"]
        self.assertEqual(act["zona"], "cementerio")
        self.assertEqual(act["coste"],
                         {"tipo": "accion", "accion": "desterrar",
                          "fuente": True})
        self.assertEqual([o["id"] for o in act["opciones"]],
                         ["barajar_propio", "barajar_rival",
                          "desterrar_propio", "desterrar_rival"])


    def test_c1232_solo_en_turno_propio(self):
        g, tal = montar(1071001)
        colocar_dracula(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        self.assertTrue(ofertas_jugar(g, P0, tal))
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        self.assertEqual(ofertas_jugar(g, P0, tal), [])


    def test_c1232_modo_libre_pierde_habilidad_y_caduca(self):
        g, tal = montar(1071002)
        objetivo = colocar_dracula(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(objetivo)
        jugar_dracula(g, tal)
        responder_dracula(g, opcion="perder_habilidad", elegir=[objetivo.uid])
        self.assertTrue(C.silenciada(g, objetivo))
        self.assertIs(tal.zona, Zone.CEMENTERIO)
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(C.silenciada(g, objetivo))


    def test_c1232_modo_libre_sin_candidatas_no_se_ofrece(self):
        g, tal = montar(1071003)
        self.assertEqual(ofertas_jugar(g, P0, tal), [])


    def test_c1232_modo_cancelar_en_respuesta(self):
        g, tal = montar(1071004)
        fixture = fixture_activada(g, P1)
        g.state.prioridad = P1
        g.state.tp = TP.GUERRA_TALISMANES
        acc = [a for a in g.acciones_legales(P1)
               if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fixture.uid]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        ofertas = ofertas_jugar(g, P0, tal)
        self.assertEqual(len(ofertas), 1)
        g.aplicar(ofertas[0])
        responder_dracula(g)
        self.assertEqual(len(eventos_dracula(g, "habilidad_cancelada")), 1)
        self.assertIs(tal.zona, Zone.CEMENTERIO)

    def test_c1232_modo_cancelar_no_en_turno_rival(self):
        g, tal = montar(1071005)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        self.assertEqual(ofertas_jugar(g, P0, tal), [])

    def test_c1232_fase_final_sin_jugar_no_mueve(self):
        g = partida_dracula(1071006)
        tal = colocar_dracula(g, P0, VUDU, Zone.CEMENTERIO)
        o1 = colocar_dracula(g, P0, ORO, Zone.RESERVA_ORO)
        o2 = colocar_dracula(g, P0, ORO, Zone.RESERVA_ORO)
        ya = colocar_dracula(g, P0, ORO, Zone.ORO_PAGADO)
        relleno_dracula(g, P0, Zone.CASTILLO, 4)
        relleno_dracula(g, P1, Zone.CASTILLO, 4)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        a_fase_final(g)
        self.assertEqual({c.uid for c in g.state.jugadores[P0].reserva_oro},
                         {o1.uid, o2.uid})
        self.assertEqual({c.uid for c in g.state.jugadores[P0].oro_pagado},
                         {ya.uid})
        self.assertIs(tal.zona, Zone.CEMENTERIO)

    def test_c1232_resuelta_mueve_en_final_incluso_si_sale(self):
        g, tal = montar(1071013)
        objetivo = colocar_dracula(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(objetivo)
        o1 = colocar_dracula(g, P0, ORO, Zone.RESERVA_ORO)
        o2 = colocar_dracula(g, P0, ORO, Zone.RESERVA_ORO)
        jugar_dracula(g, tal)
        responder_dracula(g, opcion="perder_habilidad", elegir=[objetivo.uid])
        self.assertIs(tal.zona, Zone.CEMENTERIO)
        self.assertIs(o1.zona, Zone.RESERVA_ORO)
        self.assertIs(o2.zona, Zone.RESERVA_ORO)
        g.state.mover(tal, Zone.DESTIERRO, razon="fixture fuente sale")
        a_fase_final(g)
        self.assertIs(tal.zona, Zone.DESTIERRO)
        self.assertIs(o1.zona, Zone.ORO_PAGADO)
        self.assertIs(o2.zona, Zone.ORO_PAGADO)

    def test_c1232_fase_final_sin_oros(self):
        g = partida_dracula(1071007)
        colocar_dracula(g, P0, VUDU, Zone.CEMENTERIO)
        relleno_dracula(g, P0, Zone.CASTILLO, 4)
        relleno_dracula(g, P1, Zone.CASTILLO, 4)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        a_fase_final(g)
        self.assertEqual(g.state.jugadores[P0].oro_pagado, [])

    def test_c1232_fase_final_no_en_turno_rival(self):
        g = partida_dracula(1071008)
        colocar_dracula(g, P0, VUDU, Zone.CEMENTERIO)
        oro = colocar_dracula(g, P0, ORO, Zone.RESERVA_ORO)
        relleno_dracula(g, P0, Zone.CASTILLO, 4)
        relleno_dracula(g, P1, Zone.CASTILLO, 4)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        a_fase_final(g)
        self.assertIn(oro, g.state.jugadores[P0].reserva_oro)

    def test_c1232_fase_final_tras_desterrarse_no_dispara(self):
        g = partida_dracula(1071009)
        colocar_dracula(g, P0, VUDU, Zone.DESTIERRO)
        oro = colocar_dracula(g, P0, ORO, Zone.RESERVA_ORO)
        relleno_dracula(g, P0, Zone.CASTILLO, 4)
        relleno_dracula(g, P1, Zone.CASTILLO, 4)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        a_fase_final(g)
        self.assertIn(oro, g.state.jugadores[P0].reserva_oro)

    def _en_cementerio(self, seed):
        g = partida_dracula(seed)
        tal = colocar_dracula(g, P0, VUDU, Zone.CEMENTERIO)
        c1 = colocar_dracula(g, P0, ALIADO, Zone.CEMENTERIO)
        c2 = colocar_dracula(g, P1, ALIADO, Zone.CEMENTERIO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        return g, tal, c1, c2

    def test_c1232_activada_barajar_desde_el_cementerio(self):
        g, tal, c1, c2 = self._en_cementerio(1071010)
        self.assertEqual(sorted(a.objetivo for a in
                                activaciones_dracula(g, tal)), [0, 1, 2, 3])
        activar_dracula(g, tal, 0, elegir=[c1.uid])
        self.assertIs(tal.zona, Zone.DESTIERRO)
        self.assertIs(c1.zona, Zone.CASTILLO)
        self.assertIs(c2.zona, Zone.CEMENTERIO)

    def test_c1232_activada_desterrar_desde_el_cementerio(self):
        g, tal, c1, c2 = self._en_cementerio(1071011)
        activar_dracula(g, tal, 3, elegir=[c2.uid])
        self.assertIs(tal.zona, Zone.DESTIERRO)
        self.assertIs(c2.zona, Zone.DESTIERRO)

    def test_c1232_activada_solo_desde_el_cementerio(self):
        g = partida_dracula(1071012)
        tal = colocar_dracula(g, P0, VUDU, Zone.DESTIERRO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(activaciones_dracula(g, tal), [])


if __name__ == "__main__":
    unittest.main()
