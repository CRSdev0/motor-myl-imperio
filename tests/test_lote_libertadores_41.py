"""Lote 41 de Libertadores: El Mandinga y Húsares de la Muerte."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, def_de_libertadores,
    entrada_de_libertadores, neutralizar_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores41(unittest.TestCase):
    # ------------------------------------------------------------ 2070
    def test_c2070_busca_en_cada_castillo_al_cementerio(self):
        g = partida_libertadores(1)
        mandinga = colocar_libertadores(g, P0, 2070, Zone.LINEA_DEFENSA)
        propio = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        rival = colocar_libertadores(g, P1, 2057, Zone.CASTILLO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2045, Zone.CASTILLO)
            colocar_libertadores(g, P1, 2045, Zone.CASTILLO)
        g.aplicar(activaciones_libertadores(g, mandinga)[0])
        g.aplicar(Action.elegir_cartas((propio.uid,)))
        responder_libertadores(g, elegir=[rival.uid])
        self.assertIs(propio.zona, Zone.CEMENTERIO)
        self.assertIs(rival.zona, Zone.CEMENTERIO)

    def test_c2070_con_otro_exhumar_debilita_oponentes(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2070, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P0, 2016, Zone.LINEA_DEFENSA)
        neutralizar_libertadores(g, def_de_libertadores(2045))
        rival = colocar_libertadores(g, P1, 2045, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(rival), 6 - 1)

    def test_c2070_sin_otro_exhumar_no_debilita(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2070, Zone.LINEA_DEFENSA)
        neutralizar_libertadores(g, def_de_libertadores(2045))
        rival = colocar_libertadores(g, P1, 2045, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(rival), 6)

    # ------------------------------------------------------------ 2106
    def test_c2106_etb_busca_aliado(self):
        g = partida_libertadores(1)
        husares = colocar_libertadores(g, P0, 2106, Zone.LINEA_DEFENSA)
        aliado = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2045, Zone.CASTILLO)
        g.disparar_evento_lote("etb", (husares,))
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.MANO)

    def test_c2106_permite_jugar_aliados_en_bloqueo(self):
        e = entrada_de_libertadores(2106)
        efecto = e["continuas"][0]["efectos"][0]
        self.assertEqual(efecto["tipo"], "permite_jugar")
        self.assertEqual(efecto["ventana"], "bloqueo")
        self.assertEqual(efecto["carta_tipo"], "aliado")

    def test_c2106_aliados_no_anulados(self):
        e = entrada_de_libertadores(2106)
        r = next(r for r in e["restricciones"]
                 if r["prohibe"] == "ser_anulado")
        self.assertEqual(r["alcance"], "controlador")

    def test_c2106_heroes_no_salen_en_guerra(self):
        e = entrada_de_libertadores(2106)
        r = next(r for r in e["restricciones"]
                 if r["prohibe"] == "salir_del_juego")
        self.assertEqual(r["filtro"], {"raza": "heroe"})
        # Nombre de prueba historico: la carta impresa dice Batalla
        # Mitologica, no solo Guerra de Talismanes (LTD-097-157 C).
        self.assertEqual(r["condiciones"][0]["ventana"], "batalla")

    def test_c2106_batalla_no_solo_guerra_conducta(self):
        from myl.engine import TP
        from myl.engine import efectos as FX
        # Prueba de efecto por fase, no una partida completa. La sonda
        # RestP1-v3 cubre por separado juego real al comienzo de Bloqueo.
        for j in (0,1):
            for phase in (TP.VIGILIA_LIBRE,TP.DECLARAR_ATAQUE,
                          TP.DECLARAR_BLOQUEO,TP.GUERRA_TALISMANES,
                          TP.ASIGNACION_DANO):
                for verbo in ("destruir","desterrar"):
                    with self.subTest(j=j,phase=phase,verbo=verbo):
                        g=partida_libertadores(1)
                        g.state.turno_de=g.state.activo=1-j
                        g.state.inactivo=j
                        g.state.tp=phase
                        poner=lambda k,n:colocar_libertadores(
                            g,k,n,Zone.LINEA_DEFENSA)
                        poner(j,2106)
                        heroe=poner(j,2105)
                        no_heroe=poner(j,2018)
                        rival_heroe=poner(1-j,2105)
                        fuente=poner(1-j,2001)
                        for c in (heroe,no_heroe,rival_heroe):
                            if verbo=="destruir":
                                FX.destruir(g,1-j,carta=c.uid,a="todos",fuente=fuente)
                            else:
                                FX.desterrar(g,1-j,carta=c.uid,a="ambos",fuente=fuente)
                        self.assertEqual(heroe.zona.en_juego,
                                         phase is not TP.VIGILIA_LIBRE)
                        self.assertFalse(no_heroe.zona.en_juego)
                        self.assertFalse(rival_heroe.zona.en_juego)



if __name__ == "__main__":
    unittest.main()
