"""Lote 16 de Libertadores: Los Pincheira, Chashkel, La Esmeralda, Kotaix y
María Cornelia."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    jugar_libertadores, partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores16(unittest.TestCase):
    # ------------------------------------------------------------ 2182
    def test_c2182_destierra_aliado_barato_y_roba_su_coste(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2182, Zone.MANO)
        objetivo = colocar_libertadores(g, P1, 2025, Zone.LINEA_DEFENSA)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, talisman)
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)
        self.assertIs(talisman.zona, Zone.CEMENTERIO)

    def test_c2182_no_puede_ser_anulado(self):
        e = entrada_de_libertadores(2182)
        self.assertEqual(e["inmunidades"], ["anular"])
        from myl.engine.timing import TP
        from myl.engine import Action
        # El contrato declarativo está en la resolución del Talismán, no en la raíz.
        momentos = e.get("resolucion_talisman", {}).get("momentos", e.get("momentos_jugar"))
        self.assertEqual(momentos, ["cualquier_fase"])
        for j in (0, 1):
            for comienzo in (True, False):
                with self.subTest(j=j, comienzo=comienzo):
                    g = partida_libertadores(1)
                    tal = colocar_libertadores(g, j, 2182, Zone.MANO)
                    atacante=colocar_libertadores(g, j, 2018, Zone.LINEA_DEFENSA)
                    atacante.turno_entrada_juego=g.state.turno-1
                    colocar_libertadores(g, 1-j, 2022, Zone.LINEA_DEFENSA)
                    colocar_libertadores(g, 1-j, 2018, Zone.MANO)
                    for _ in range(8):
                        g.state.oro_de_prueba(j)
                        colocar_libertadores(g, j, 2001, Zone.CASTILLO)
                        colocar_libertadores(g, 1-j, 2001, Zone.CASTILLO)
                    g.state.turno_de = g.state.activo = j
                    g.state.inactivo = 1-j
                    # Snapshot válido de C1 anterior/posterior a la ventana,
                    # igual a sondas momentos-controles-v3 y startatk:
                    # atacar es legal, una carta de comienzo de fase ya no.
                    g.state.tp = TP.INICIO_ATAQUE if comienzo else TP.DECLARAR_ATAQUE
                    if comienzo:
                        g.auto_avanzar()
                        self.assertEqual(g.state.ventana_fase, "ataque_inicio")
                    else:
                        atacante.turno_entrada_juego=0
                        self.assertIsNone(g.state.ventana_fase)
                        ataque=Action.atacar((atacante.uid,))
                        self.assertIn(ataque,g.acciones_legales())
                        from myl.engine import GameError
                        def snap():
                            return (g.rng.getstate(), g.state.tp, g.quien_decide(),
                                    tuple((c.uid,c.zona,c.controller) for p in g.state.jugadores for c in p.todas()),
                                    tuple(p.oro_virtual for p in g.state.jugadores))
                        anterior=snap()
                        with self.assertRaises(GameError):
                            g.aplicar(Action.jugar(tal.uid))
                        self.assertEqual(snap(),anterior)
                        self.assertIn(ataque,g.acciones_legales())
                    self.assertEqual(g.quien_decide(), j)
                    ofrecidas = [a for a in g.acciones_legales() if a.tipo == Action.jugar(tal.uid).tipo and a.uid == tal.uid]
                    self.assertEqual(bool(ofrecidas), comienzo)

    # ------------------------------------------------------------ 2213
    def test_c2213_etb_bota_tres_y_baraja_oponente_barato(self):
        g = partida_libertadores(1)
        chashkel = colocar_libertadores(g, P0, 2213, Zone.MANO)
        objetivo = colocar_libertadores(g, P1, 2022, Zone.LINEA_DEFENSA)
        for _ in range(6):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, chashkel)
        responder_libertadores(g)
        self.assertIs(objetivo.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)), 3)

    def test_c2213_activa_busca_en_un_castillo(self):
        g = partida_libertadores(1)
        chashkel = colocar_libertadores(g, P0, 2213, Zone.LINEA_DEFENSA)
        carta = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        self.assertTrue(activaciones_libertadores(g, chashkel))
        g.aplicar(activaciones_libertadores(g, chashkel)[0])
        g.aplicar(Action.elegir_opcion("propio"))
        responder_libertadores(g, elegir=[carta.uid])
        self.assertIs(carta.zona, Zone.CEMENTERIO)

    # ------------------------------------------------------------ 2193
    def test_c2193_portador_gana_fuerza_y_furia(self):
        g = partida_libertadores(1)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2193, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        self.assertEqual(g.fuerza_efectiva(portador), 5 + 3)
        self.assertTrue(C.keywords_con_auras(g, portador) & KW_FURIA)

    def test_c2193_etb_genera_oro(self):
        g = partida_libertadores(1)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2193, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, arma, objetivo=portador.uid)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)

    def test_c2193_comienzo_de_turno(self):
        e = entrada_de_libertadores(2193)
        eventos = [p.get("evento") for p in e["programa"]]
        self.assertIn("comienzo_turno", eventos)

    # ------------------------------------------------------------ 2217
    def test_c2217_aliados_mas2_y_furia(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2217, Zone.LINEA_DEFENSA)
        aliado = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(aliado), 5 + 2)
        self.assertTrue(C.keywords_con_auras(g, aliado) & KW_FURIA)

    def test_c2217_no_afectado_por_talismanes(self):
        e = entrada_de_libertadores(2217)
        r = e["restricciones"][0]
        self.assertEqual(r["prohibe"], "ser_afectado")
        self.assertEqual(r["fuentes_bloqueadas"], "talisman")

    def test_c2217_activa_roba_dos_y_baraja_uno(self):
        g = partida_libertadores(1)
        kotaix = colocar_libertadores(g, P0, 2217, Zone.LINEA_DEFENSA)
        oponente = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.aplicar(activaciones_libertadores(g, kotaix)[0])
        g.aplicar(Action.elegir_opcion("1"))
        responder_libertadores(g, elegir=[oponente.uid])
        self.assertIs(oponente.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    # ------------------------------------------------------------ 2148
    def test_c2148_reduce_coste_por_tipos_en_destierro(self):
        g = partida_libertadores(1)
        maria = colocar_libertadores(g, P0, 2148, Zone.MANO)
        colocar_libertadores(g, P0, 2001, Zone.DESTIERRO)  # Aliado
        colocar_libertadores(g, P0, 2034, Zone.DESTIERRO)  # Tótem
        self.assertEqual(g.coste_efectivo(maria, jugador=P0), 4 - 2)

    def test_c2148_etb_reparte_y_roba(self):
        e = entrada_de_libertadores(2148)
        pasos = e["programa"][0]["pasos"]
        self.assertEqual(pasos[0]["op"], "repartir")
        self.assertEqual(pasos[0]["n"], 3)
        self.assertEqual(pasos[1]["v"], "robar")


if __name__ == "__main__":
    unittest.main()
