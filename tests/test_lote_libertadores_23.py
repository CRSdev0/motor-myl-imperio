"""Lote 23 de Libertadores: Combate Naval de Iquique, Monstruo de la Laguna,
Espada de O'Higgins y Combate de Punta Gruesa."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_INDESTERRABLE  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    eventos_libertadores, jugar_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores23(unittest.TestCase):
    # ------------------------------------------------------------ 2203
    def test_c2203_destierra_dos_arma_o_totem_suma_4(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2203, Zone.MANO)
        arma = colocar_libertadores(g, P1, 2012, Zone.LINEA_APOYO)
        totem = colocar_libertadores(g, P0, 2013, Zone.LINEA_APOYO)
        jugar_libertadores(g, talisman)
        responder_libertadores(g, elegir=[arma.uid, totem.uid])
        self.assertIs(arma.zona, Zone.DESTIERRO)
        self.assertIs(totem.zona, Zone.DESTIERRO)

    def test_c2203_no_puede_ser_anulado(self):
        self.assertEqual(entrada_de_libertadores(2203)["inmunidades"],
                         ["anular"])

    def test_c2203_cementerio_quita_habilidad_por_el_turno(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2203, Zone.CEMENTERIO)
        totem = colocar_libertadores(g, P1, 2013, Zone.LINEA_APOYO)
        g.state.oro_de_prueba(P0)
        g.aplicar(activaciones_libertadores(g, talisman)[0])
        responder_libertadores(g, elegir=[totem.uid])
        self.assertIs(talisman.zona, Zone.DESTIERRO)
        self.assertTrue(C.silenciada(g, totem))

    # ------------------------------------------------------------ 2157
    def test_c2157_roba_y_busca_aliado_a_la_mano(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2157, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        aliado = colocar_libertadores(g, P0, 2057, Zone.CASTILLO)
        jugar_libertadores(g, talisman)
        responder_libertadores(g, opcion="mano", elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.MANO)

    def test_c2157_busca_aliado_al_cementerio(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2157, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        aliado = colocar_libertadores(g, P0, 2057, Zone.CASTILLO)
        jugar_libertadores(g, talisman)
        responder_libertadores(g, opcion="cementerio", elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.CEMENTERIO)

    def test_c2157_clausula_dinosaurio_conectada(self):
        e = entrada_de_libertadores(2157)
        modos = e["resolucion_talisman"]["modos_declaracion"]
        condiciones = [paso["condicion"]
                       for modo in modos
                       for paso in modo["programa"]
                       if paso.get("op") == "si"]
        self.assertTrue(condiciones)
        # El literal Dinosaurio es nombre, no raza ni cualquier carta
        # que contenga ese término. El programa captura resultado de buscar.
        self.assertTrue(all(c["filtro"] == "nombre_dinosaurio"
                            for c in condiciones))

    def test_c2157_dinosaurio_buscado_segundo_aliado_ambos_modos(self):
        # Complementa la asercion estructural: la segunda busqueda depende
        # de la carta realmente buscada, no de otra presente en el Castillo.
        for j in (0,1):
            for modo in ("mano","cementerio"):
                for dino in (False,True):
                    with self.subTest(j=j,modo=modo,dino=dino):
                        g=partida_libertadores(1)
                        tal=colocar_libertadores(g,j,2157,Zone.MANO)
                        for _ in range(4):
                            colocar_libertadores(g,j,2001,Zone.CASTILLO)
                        primero=colocar_libertadores(g,j,2127 if dino else 2001,Zone.CASTILLO)
                        segundo=colocar_libertadores(g,j,2018,Zone.CASTILLO)
                        otro=colocar_libertadores(g,1-j,2018,Zone.CASTILLO)
                        colocar_libertadores(g,j,2001 if dino else 2127,Zone.CASTILLO)
                        jugar_libertadores(g,tal)
                        responder_libertadores(g,opcion=modo,elegir=[primero.uid,segundo.uid])
                        self.assertIs(primero.zona,Zone.MANO if modo=="mano" else Zone.CEMENTERIO)
                        self.assertIs(segundo.zona,Zone.CEMENTERIO if dino else Zone.CASTILLO)
                        self.assertIs(otro.zona,Zone.CASTILLO)


    # ------------------------------------------------------------ 2178
    def test_c2178_portador_mas2_e_indesterrable(self):
        g = partida_libertadores(1)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2178, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        self.assertEqual(g.fuerza_efectiva(portador), 5 + 2)
        self.assertTrue(
            C.keywords_con_auras(g, portador) & KW_INDESTERRABLE)

    def test_c2178_vigilia_busca_oro(self):
        g = partida_libertadores(1)
        arma = colocar_libertadores(g, P0, 2178, Zone.LINEA_APOYO)
        oro = colocar_libertadores(g, P0, 2035, Zone.CASTILLO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.aplicar(activaciones_libertadores(g, arma)[1])
        responder_libertadores(g, elegir=[oro.uid])
        self.assertIs(oro.zona, Zone.MANO)

    def test_c2178_vigilia_baraja_carta_no_oro(self):
        g = partida_libertadores(1)
        arma = colocar_libertadores(g, P0, 2178, Zone.LINEA_APOYO)
        objetivo = colocar_libertadores(g, P1, 2022, Zone.LINEA_DEFENSA)
        g.aplicar(activaciones_libertadores(g, arma)[0])
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.CASTILLO)

    def test_c2178_fase_final_destierra_y_roba(self):
        g = partida_libertadores(1)
        arma = colocar_libertadores(g, P0, 2178, Zone.LINEA_APOYO)
        uno = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        otro = colocar_libertadores(g, P1, 2057, Zone.CEMENTERIO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.disparar_evento_lote("fase_final", (arma,))
        responder_libertadores(g, elegir=[uno.uid, otro.uid])
        self.assertIs(uno.zona, Zone.DESTIERRO)
        self.assertIs(otro.zona, Zone.DESTIERRO)
        self.assertTrue([e for e in eventos_libertadores(g, "robar")
                         if e.datos.get("n") == 2])

    # ------------------------------------------------------------ 2196
    def test_c2196_descarta_no_oro_barato_y_roba(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2196, Zone.MANO)
        objetivo = colocar_libertadores(g, P1, 2057, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        jugar_libertadores(g, talisman)
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.CEMENTERIO)
        self.assertTrue([e for e in eventos_libertadores(g, "robar")
                         if e.datos.get("n") == 1])

    def test_c2196_carta_cara_no_roba(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2196, Zone.MANO)
        objetivo = colocar_libertadores(g, P1, 2047, Zone.MANO)  # coste 3
        jugar_libertadores(g, talisman)
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.CEMENTERIO)
        self.assertFalse([e for e in eventos_libertadores(g, "robar")
                          if e.datos.get("n") == 1])

    def test_c2196_jugable_al_comienzo_de_cualquier_fase(self):
        e = entrada_de_libertadores(2196)
        from myl.engine.timing import TP
        from myl.engine import Action
        # El contrato declarativo está en la resolución del Talismán, no en la raíz.
        momentos = e.get("resolucion_talisman", {}).get("momentos", e.get("momentos_jugar"))
        self.assertEqual(momentos, ["cualquier_fase"])
        for j in (0, 1):
            for comienzo in (True, False):
                with self.subTest(j=j, comienzo=comienzo):
                    g = partida_libertadores(1)
                    tal = colocar_libertadores(g, j, 2196, Zone.MANO)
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


if __name__ == "__main__":
    unittest.main()
