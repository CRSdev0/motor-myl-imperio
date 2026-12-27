"""Lote 28 de Libertadores: Ivi Atua, Horda Tenebris y Chilpilla."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_IMBLOQUEABLE  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    eventos_libertadores, jugar_libertadores, partida_libertadores,
    poner_oro_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores28(unittest.TestCase):
    # ------------------------------------------------------------ 2231
    def test_c2231_destierra_suma_2_y_roba_dos(self):
        g = partida_libertadores(1)
        ivi = colocar_libertadores(g, P0, 2231, Zone.LINEA_DEFENSA)
        uno = colocar_libertadores(g, P1, 2057, Zone.LINEA_DEFENSA)
        otro = colocar_libertadores(g, P1, 2092, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.aplicar(activaciones_libertadores(g, ivi)[0])
        responder_libertadores(g, elegir=[uno.uid, otro.uid])
        self.assertIs(uno.zona, Zone.DESTIERRO)
        self.assertIs(otro.zona, Zone.DESTIERRO)
        self.assertTrue([e for e in eventos_libertadores(g, "robar")
                         if e.datos.get("n") == 2])

    def test_c2231_baraja_mano_y_bloquea_ataque(self):
        g = partida_libertadores(1)
        ivi = colocar_libertadores(g, P0, 2231, Zone.LINEA_DEFENSA)
        carta = colocar_libertadores(g, P0, 2001, Zone.MANO)
        colocar_libertadores(g, P1, 2045, Zone.LINEA_DEFENSA)
        g.aplicar(activaciones_libertadores(g, ivi)[1])
        responder_libertadores(g, elegir=[carta.uid])
        self.assertIs(carta.zona, Zone.CASTILLO)
        self.assertEqual(g.limite_atacantes(P1), 0)

    def test_c2231_no_puede_ser_barajado(self):
        e = entrada_de_libertadores(2231)
        self.assertEqual(e["restricciones"][0]["prohibe"], "ser_barajado")

    # ------------------------------------------------------------ 2256
    def test_c2256_etb_pone_oro_en_juego(self):
        g = partida_libertadores(1)
        horda = colocar_libertadores(g, P0, 2256, Zone.MANO)
        oro = colocar_libertadores(g, P0, 2035, Zone.MANO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, horda)
        responder_libertadores(g, elegir=[oro.uid])
        self.assertIs(oro.zona, Zone.RESERVA_ORO)

    def test_c2256_bota_tres_y_sube_dos(self):
        g = partida_libertadores(1)
        horda = colocar_libertadores(g, P0, 2256, Zone.LINEA_DEFENSA)
        caro = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        otro = colocar_libertadores(g, P0, 2057, Zone.CEMENTERIO)
        for _ in range(5):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        from myl.engine import Action
        from myl.engine.marcos import MarcoHabilidad
        g.modo_ventana_respuesta = "siempre"
        g.aplicar(activaciones_libertadores(g, horda)[0])
        # Dos declaraciones antes de D. El helper de preferencias anterior
        # elige el primer UID elegible en ambas ranuras; no representa dos
        # elecciones distintas cuando los dos candidatos pertenecen al CEM.
        self.assertEqual(g.elecciones[0].tipo.value, "cartas")
        self.assertIn("horda_sube_mesa", g.elecciones[0].clave)
        self.assertIn(caro.uid, g.elecciones[0].candidatos)
        g.aplicar(Action.elegir_cartas((caro.uid,)))
        self.assertEqual(g.elecciones[0].tipo.value, "cartas")
        self.assertIn("horda_sube_cem_propio", g.elecciones[0].clave)
        self.assertIn(otro.uid, g.elecciones[0].candidatos)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)), 5)
        g.aplicar(Action.elegir_cartas((otro.uid,)))
        self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
        m = g._marco_por_id(g.elecciones[0].marco)
        self.assertIsInstance(m, MarcoHabilidad)
        self.assertEqual(m.fuente, horda.uid)
        self.assertEqual({x["ref"]: x["uid"] for x in m.objetivos},
                         {"horda_sube_mesa": caro.uid, "horda_sube_cem_propio": otro.uid})
        self.assertIs(caro.zona, Zone.CEMENTERIO)
        self.assertIs(otro.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)), 2)
        responder_libertadores(g)
        self.assertIs(caro.zona, Zone.MANO)
        self.assertIs(otro.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)), 2)

    # ------------------------------------------------------------ 2008/2174
    def test_c2008_aliado_al_destierro_baraja_y_roba(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2008, Zone.LINEA_DEFENSA)
        aliado = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        uno = colocar_libertadores(g, P0, 2057, Zone.CEMENTERIO)
        otro = colocar_libertadores(g, P1, 2045, Zone.CEMENTERIO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.desterrar_varias([aliado], razon="desterrada")
        g.despachar_destierro_pendientes()
        responder_libertadores(g, elegir=[uno.uid, otro.uid])
        self.assertIs(uno.zona, Zone.CASTILLO)
        self.assertIs(otro.zona, Zone.CASTILLO)
        self.assertTrue([e for e in eventos_libertadores(g, "robar")
                         if e.datos.get("n") == 1])

    def test_c2008_imbloqueable(self):
        g = partida_libertadores(1)
        chilpilla = colocar_libertadores(g, P0, 2008, Zone.LINEA_DEFENSA)
        self.assertTrue(
            C.keywords_con_auras(g, chilpilla) & KW_IMBLOQUEABLE)

    def test_c2008_aliados_sin_perder_habilidad_ni_anulados(self):
        e = entrada_de_libertadores(2008)
        prohibes = {r["prohibe"] for r in e["restricciones"]}
        self.assertIn("perder_habilidad", prohibes)
        self.assertIn("ser_anulado", prohibes)

    def test_c2008_aliados_no_barajados_por_oponente(self):
        e = entrada_de_libertadores(2008)
        r = next(r for r in e["restricciones"]
                 if r["prohibe"] == "ser_barajado")
        self.assertEqual(r["fuentes_bloqueadas"], "oponente")

    def test_c2008_sin_dano_de_combate(self):
        e = entrada_de_libertadores(2008)
        r = next(r for r in e["restricciones"]
                 if r["prohibe"] == "recibir_dano_combate")
        self.assertEqual(r["objetivo"], "jugador")

    def test_c2174_reimpresion_aliado_al_destierro(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2174, Zone.LINEA_DEFENSA)
        aliado = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        uno = colocar_libertadores(g, P0, 2057, Zone.CEMENTERIO)
        otro = colocar_libertadores(g, P1, 2045, Zone.CEMENTERIO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.desterrar_varias([aliado], razon="desterrada")
        g.despachar_destierro_pendientes()
        responder_libertadores(g, elegir=[uno.uid, otro.uid])
        self.assertIs(uno.zona, Zone.CASTILLO)
        self.assertIs(otro.zona, Zone.CASTILLO)

    def test_c2174_imbloqueable(self):
        g = partida_libertadores(1)
        chilpilla = colocar_libertadores(g, P0, 2174, Zone.LINEA_DEFENSA)
        self.assertTrue(
            C.keywords_con_auras(g, chilpilla) & KW_IMBLOQUEABLE)

    def test_c2174_aliados_sin_perder_habilidad_ni_anulados(self):
        e = entrada_de_libertadores(2174)
        prohibes = {r["prohibe"] for r in e["restricciones"]}
        self.assertIn("perder_habilidad", prohibes)
        self.assertIn("ser_anulado", prohibes)

    def test_c2174_aliados_no_barajados_por_oponente(self):
        e = entrada_de_libertadores(2174)
        r = next(r for r in e["restricciones"]
                 if r["prohibe"] == "ser_barajado")
        self.assertEqual(r["fuentes_bloqueadas"], "oponente")

    def test_c2174_sin_dano_de_combate(self):
        e = entrada_de_libertadores(2174)
        r = next(r for r in e["restricciones"]
                 if r["prohibe"] == "recibir_dano_combate")
        self.assertEqual(r["objetivo"], "jugador")


if __name__ == "__main__":
    unittest.main()
