"""Lote 2 de Libertadores: cartas data-only y respuestas.

Cartas:

* 2159 Lanza de Madera — Exhumar y continua del portador.
* 2104 San Bruno — Furia, robo al atacar y recuperación desde el Cementerio.
* 2183 Duelo a Siete Pasos - SP — respuesta que Anula un Talismán de coste 2
  o menos, lo Destierra y Roba una carta.
* 2147 Ignacio de la Carrera — Indestructible, búsqueda de Aliado y Oro
  condicionado a un Carrera.
* 2163 Reni — sube hasta dos Aliados y aura de Fuerza por costes distintos.
* 2154 Chivateo del Mandinga — destruye en masa Aliados de Fuerza 3 o más y
  cada controlador roba por los suyos.
* 2118 Bajo el Traiguén — baraja una carta oponente barata y se baraja al
  Castillo; Escudo de daño impreso.
* 2205 Cruz de Borgoña — ETB de búsqueda (segunda cláusula parcial).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, GameError, TP, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_IMBLOQUEABLE  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activar_libertadores, colocar_libertadores, entrada_de_libertadores,
    eventos_libertadores, jugar_libertadores, partida_libertadores,
    poner_oro_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores02(unittest.TestCase):
    # ------------------------------------------------------------ 2159
    def test_c2159_portador_gana_fuerza_imbloqueable_y_destierro(self):
        g = partida_libertadores(1)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2159, Zone.LINEA_DEFENSA)
        portador.armas.append(arma.uid)
        self.assertEqual(g.fuerza_efectiva(portador), 6)
        self.assertTrue(
            C.keywords_con_auras(g, portador) & KW_IMBLOQUEABLE)
        self.assertEqual(C.destino_dano_combate(g, portador), "destierro")

    # ------------------------------------------------------------ 2104
    def test_c2104_ataque_opcional_roba_dos(self):
        g = partida_libertadores(1)
        san = colocar_libertadores(g, P0, 2104, Zone.LINEA_DEFENSA)
        [colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
         for _ in range(5)]
        g.state.tp = TP.DECLARAR_ATAQUE
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.aplicar(Action.atacar([san.uid]))
        self.assertEqual(g.elecciones[0].parametro, "declaracion_disparadores")
        g.aplicar(Action.elegir_cartas(
            tuple(g.elecciones[0].candidatos)))
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    def test_c2104_ataque_opcional_declina_no_roba(self):
        g = partida_libertadores(1)
        san = colocar_libertadores(g, P0, 2104, Zone.LINEA_DEFENSA)
        [colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
         for _ in range(5)]
        g.state.tp = TP.DECLARAR_ATAQUE
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.aplicar(Action.atacar([san.uid]))
        g.aplicar(Action.elegir_cartas(()))
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 0)

    def test_c2104_cementerio_descarta_dos_y_sube(self):
        g = partida_libertadores(1)
        san = colocar_libertadores(g, P0, 2104, Zone.CEMENTERIO)
        colocar_libertadores(g, P0, 2001, Zone.MANO)
        colocar_libertadores(g, P0, 2045, Zone.MANO)
        activar_libertadores(g, san)
        responder_libertadores(g)
        self.assertIs(san.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 2)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    # ------------------------------------------------------------ 2183
    def _preparar_respuesta_2183(self, coste_objetivo: int):
        g = partida_libertadores(1)
        duelo = colocar_libertadores(g, P1, 2183, Zone.MANO)
        objetivo = colocar_libertadores(g, P0, coste_objetivo, Zone.MANO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        coste = g.db.get(objetivo.def_id).coste_oro or 0
        for _ in range(coste):
            g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P1)
        return g, duelo, objetivo

    def test_c2183_entrada_del_catalogo(self):
        e = entrada_de_libertadores(2183)
        res = e["resolucion_talisman"]
        self.assertEqual(res["destino_final"], "destierro")
        self.assertEqual(res["respuesta"]["categoria"], "anular")
        self.assertEqual(res["respuesta"]["filtro"], "talisman_coste_2_o_menos")

    def test_c2183_anula_talisman_barato_y_roba(self):
        g, duelo, objetivo = self._preparar_respuesta_2183(2117)
        jugar_libertadores(g, objetivo)
        acciones = [a for a in g.acciones_legales(P1)
                    if a.tipo.name == "JUGAR_CARTA" and a.uid == duelo.uid]
        self.assertTrue(acciones, "no se ofrecio la respuesta")
        g.aplicar(acciones[0])
        responder_libertadores(g)
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertIs(duelo.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.MANO)), 1)
        self.assertTrue(eventos_libertadores(g, "jugada_anulada"))

    def test_c2183_no_se_ofrece_contra_una_carta_que_no_es_talisman(self):
        # Un Aliado de coste 3 tampoco es objetivo: ni por tipo ni por coste.
        g, duelo, objetivo = self._preparar_respuesta_2183(2003)
        jugar_libertadores(g, objetivo)
        self.assertFalse(
            [a for a in g.acciones_legales(P1)
             if a.tipo.name == "JUGAR_CARTA" and a.uid == duelo.uid])

    # ------------------------------------------------------------ 2147
    def test_c2147_busca_carrera_y_genera_oro_condicionado(self):
        g = partida_libertadores(1)
        ignacio = colocar_libertadores(g, P0, 2147, Zone.MANO)
        carrera = colocar_libertadores(g, P0, 2024, Zone.CASTILLO)
        colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, ignacio)
        responder_libertadores(g, elegir=[carrera.uid])
        mano = g.state.jugadores[P0].zona(Zone.MANO)
        self.assertIn(carrera.uid, [c.uid for c in mano])
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)
        credito = g.state.jugadores[P0].creditos_oro_virtual[0]
        self.assertEqual(credito.restriccion.tipos, ("Aliados",))
        self.assertEqual(credito.restriccion.coste_impreso_min, 2)
        self.assertTrue(g.es_indestructible(ignacio))

    def test_c2147_si_no_es_carrera_no_genera_oro(self):
        g = partida_libertadores(1)
        ignacio = colocar_libertadores(g, P0, 2147, Zone.MANO)
        otro = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, ignacio)
        responder_libertadores(g, elegir=[otro.uid])
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 0)

    # ------------------------------------------------------------ 2163
    def test_c2163_sube_hasta_dos_aliados_del_cementerio(self):
        g = partida_libertadores(1)
        reni = colocar_libertadores(g, P0, 2163, Zone.MANO)
        a = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        b = colocar_libertadores(g, P0, 2045, Zone.CEMENTERIO)
        colocar_libertadores(g, P0, 2022, Zone.CEMENTERIO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, reni)
        responder_libertadores(g, elegir=[a.uid, b.uid])
        mano = [c.uid for c in g.state.jugadores[P0].zona(Zone.MANO)]
        self.assertEqual(sorted(mano), sorted([a.uid, b.uid]))

    def test_c2163_fuerza_por_cada_coste_distinto(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2163, Zone.LINEA_APOYO)
        c1 = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)  # coste 1
        c2 = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)  # coste 2
        c2b = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)  # coste 2
        self.assertEqual(g.fuerza_efectiva(c1), 3 + 2)
        self.assertEqual(g.fuerza_efectiva(c2), 5 + 2)
        self.assertEqual(g.fuerza_efectiva(c2b), 5 + 2)

    def test_c2163_un_solo_coste_distinto_da_uno(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2163, Zone.LINEA_APOYO)
        c2 = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        c2b = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(c2), 5 + 1)
        self.assertEqual(g.fuerza_efectiva(c2b), 5 + 1)

    # ------------------------------------------------------------ 2154
    def test_c2154_destruye_fuerza_3_y_cada_controlador_roba(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2154, Zone.MANO)
        a = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        b = colocar_libertadores(g, P0, 2001, Zone.LINEA_ATAQUE)
        c = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        for _ in range(5):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, talisman)
        responder_libertadores(g)
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertIs(b.zona, Zone.CEMENTERIO)
        self.assertIs(c.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.MANO)), 1)

    def test_c2154_indestructible_sobrevive(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2154, Zone.MANO)
        coquena = colocar_libertadores(g, P0, 2136, Zone.LINEA_DEFENSA)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, talisman)
        responder_libertadores(g)
        self.assertTrue(g.es_indestructible(coquena))
        self.assertIs(coquena.zona, Zone.LINEA_DEFENSA)

    # ------------------------------------------------------------ 2118
    def test_c2118_baraja_carta_oponente_y_se_baraja_al_castillo(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2118, Zone.MANO)
        objetivo = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, talisman)
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 4)
        self.assertIs(talisman.zona, Zone.CASTILLO)

    def test_c2118_no_se_ofrece_sin_carta_oponente_barata(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2118, Zone.MANO)
        colocar_libertadores(g, P1, 2003, Zone.LINEA_DEFENSA)  # coste 3
        g.state.oro_de_prueba(P0)
        with self.assertRaises(GameError):
            jugar_libertadores(g, talisman)

    # ------------------------------------------------------------ 2205
    def test_c2205_etb_busca_aliado_de_fuerza_2_o_menos(self):
        g = partida_libertadores(1)
        oro = colocar_libertadores(g, P0, 2205, Zone.MANO)
        pincoya = colocar_libertadores(g, P0, 2022, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        poner_oro_libertadores(g, oro)
        responder_libertadores(g, elegir=[pincoya.uid])
        mano = [c.uid for c in g.state.jugadores[P0].zona(Zone.MANO)]
        self.assertIn(pincoya.uid, mano)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)

    def test_c2205_configuracion_peaje(self):
        e = entrada_de_libertadores(2205)
        self.assertTrue(e["completo_carta"])
        restr = e["restricciones"][0]
        self.assertEqual(restr["prohibe"], "ser_barajado")
        self.assertEqual(restr["escape"], {
            "accion": "barajar", "desde": "mano", "n": 1})


if __name__ == "__main__":
    unittest.main()
