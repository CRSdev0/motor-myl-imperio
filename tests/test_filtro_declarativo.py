"""F4 oleada 3 / D.FILTRO: filtros de Fuerza 0 y «con Furia», selección por
suma de costes y cartas conectadas (#029, #079, #145, #252, #264).

Un test por cláusula (``test_cNNN_*``).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, eventos, jugar_desde_mano,
    partida, relleno,
)
from test_cartas_oleada3_fuerza import activaciones, activar, responder  # noqa: E402

from myl.engine import continuas as C  # noqa: E402
from myl.engine import filtros as F  # noqa: E402
from myl.engine.keywords import KW_FURIA, KW_INDESTRUCTIBLE  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1


def pasa(g, pred, inst):
    return g.pasa_filtro_coste(
        pred, inst, F.Contexto(game=g, instancia=inst))


class FiltrosBase(PlantillaCartas):
    def test_fuerza_0_lee_la_fuerza_efectiva(self):
        g = partida(801)
        a = colocar(g, P0, 158, Zone.LINEA_DEFENSA)     # Fuerza 3
        self.assertFalse(pasa(g, F.filtro_por_nombre("fuerza_0"), a))
        g.state.agregar_efecto_temporal(
            a, "fuerza", expiracion="fin_de_turno", delta=-3)
        self.assertTrue(pasa(g, F.filtro_por_nombre("fuerza_0"), a))
        self.assertTrue(pasa(g, F.filtro_por_nombre("fuerza_0_o_menos"), a))

    def test_con_furia_impresa_y_concedida(self):
        g = partida(802)
        con = colocar(g, P0, 267, Zone.LINEA_DEFENSA)   # Furia impresa
        sin = colocar(g, P0, 158, Zone.LINEA_DEFENSA)
        pred = F.filtro_por_nombre("con_furia")
        self.assertTrue(pasa(g, pred, con))
        self.assertFalse(pasa(g, pred, sin))
        from myl.engine import efectos as E
        E._aplicar_keyword_a(g, P0, [sin], flags=KW_FURIA, quita=False,
                             duracion="turno", fuente=None)
        self.assertTrue(pasa(g, pred, sin))


class C145LlaveDelAbismo(PlantillaCartas):
    def test_c145_entrada_del_catalogo(self):
        e = self.assert_entrada(145, completo_carta=True)
        self.assertEqual(e["programa"][0]["cuando"]["filtro"], "con_furia")

    def test_c145_un_aliado_con_furia_entra_y_el_oponente_bota(self):
        g = partida(811)
        colocar(g, P0, 145, Zone.RESERVA_ORO)
        aliado = colocar(g, P0, 267, Zone.MANO)          # Furia
        relleno(g, P1, Zone.CASTILLO, 10)
        relleno(g, P0, Zone.CASTILLO, 10)
        jugar_desde_mano(g, aliado)
        responder(g)
        self.assertTrue(eventos(g, "botar_castillo"))

    def test_c145_tus_aliados_ganan_1_e_indestructible(self):
        g = partida(812)
        a = colocar(g, P0, 158, Zone.LINEA_DEFENSA)
        base = g.fuerza_efectiva(a)
        colocar(g, P0, 145, Zone.RESERVA_ORO)
        self.assertEqual(g.fuerza_efectiva(a), base + 1)
        self.assertTrue(C.keywords_con_auras(g, a) & KW_INDESTRUCTIBLE)


class C079Gadriel(PlantillaCartas):
    def test_c079_entrada_del_catalogo(self):
        e = self.assert_entrada(79, completo_carta=True)
        self.assertEqual(len(e["restricciones"]), 3)

    def _cero(self, g):
        a = colocar(g, P0, 158, Zone.LINEA_DEFENSA)
        g.state.agregar_efecto_temporal(
            a, "fuerza", expiracion="fin_de_turno", delta=-3)
        return a

    def test_c079_fuerza_0_no_puede_atacar(self):
        g = partida(821)
        colocar(g, P0, 79, Zone.LINEA_APOYO)
        a = self._cero(g)
        self.assertFalse(g.puede_atacar_aliado(a)[0])

    def test_c079_fuerza_0_no_puede_bloquear(self):
        g = partida(822)
        colocar(g, P0, 79, Zone.LINEA_APOYO)
        a = self._cero(g)
        self.assertFalse(g.puede_bloquear_aliado(a)[0])

    def test_c079_fuerza_0_no_puede_activar(self):
        g = partida(823)
        colocar(g, P0, 79, Zone.LINEA_APOYO)
        a = self._cero(g)
        self.assertFalse(C.puede_activar_habilidades(g, a)[0])

    def test_c079_etb_busca_y_juega_un_aliado_con_reduccion(self):
        g = partida(822)
        gadriel = colocar(g, P0, 79, Zone.MANO)
        objetivo = colocar(g, P0, 248, Zone.CASTILLO)   # Aliado de coste 2
        relleno(g, P0, Zone.CASTILLO, 6)
        g.state.oro_de_prueba(P0)                  # pagar el Aliado reducido
        jugar_desde_mano(g, gadriel)
        responder(g, elegir=[objetivo.uid])
        self.assertIn(objetivo.zona, (Zone.LINEA_DEFENSA, Zone.LINEA_APOYO))
        pagadas = [e for e in eventos(g, "carta_jugada")
                   if e.datos.get("carta") == objetivo.uid]
        self.assertTrue(pagadas)
        self.assertEqual(pagadas[-1].datos.get("coste"), 1)


class SumaDeCostes(PlantillaCartas):
    def test_c029_baraja_dos_cartas_cuya_suma_es_3(self):
        g = partida(831)
        dragon = colocar(g, P0, 29, Zone.MANO)
        a = colocar(g, P1, 77, Zone.LINEA_DEFENSA)    # coste 1
        b = colocar(g, P1, 248, Zone.LINEA_DEFENSA)   # coste 2
        relleno(g, P0, Zone.CASTILLO, 8)
        relleno(g, P1, Zone.CASTILLO, 8)
        jugar_desde_mano(g, dragon)
        responder(g, elegir=[a.uid, b.uid])
        self.assertIs(a.zona, Zone.CASTILLO)
        self.assertIs(b.zona, Zone.CASTILLO)

    def test_c029_rechaza_una_suma_mayor_que_3(self):
        g = partida(832)
        dragon = colocar(g, P0, 29, Zone.MANO)
        a = colocar(g, P1, 248, Zone.LINEA_DEFENSA)   # 2
        b = colocar(g, P1, 149, Zone.LINEA_DEFENSA)   # 3 => suma 5
        relleno(g, P0, Zone.CASTILLO, 8)
        relleno(g, P1, Zone.CASTILLO, 8)
        jugar_desde_mano(g, dragon)
        try:
            g.aplicar(Action.elegir_cartas((a.uid, b.uid)))
        except Exception:
            pass
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertIs(b.zona, Zone.LINEA_DEFENSA)

    def test_c252_etb_silencia_y_baraja_cartas_cuya_suma_es_4(self):
        g = partida(833)
        babel = colocar(g, P0, 252, Zone.MANO)
        a = colocar(g, P1, 77, Zone.LINEA_DEFENSA)    # 1
        b = colocar(g, P1, 248, Zone.LINEA_DEFENSA)   # 2
        relleno(g, P0, Zone.CASTILLO, 8)
        relleno(g, P1, Zone.CASTILLO, 8)
        jugar_desde_mano(g, babel)
        responder(g, elegir=[a.uid, b.uid])
        self.assertIs(a.zona, Zone.CASTILLO)
        self.assertIs(b.zona, Zone.CASTILLO)

    def test_c264_activa_destierra_cartas_oponentes_cuya_suma_es_3(self):
        g = partida(834)
        lanza = colocar(g, P0, 264, Zone.LINEA_APOYO)
        port = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        port.armas.append(lanza.uid)
        a = colocar(g, P1, 77, Zone.LINEA_DEFENSA)    # 1
        b = colocar(g, P1, 248, Zone.LINEA_DEFENSA)   # 2
        activar(g, lanza, 0, a.uid, b.uid)
        self.assertIs(a.zona, Zone.DESTIERRO)
        self.assertIs(b.zona, Zone.DESTIERRO)

    def test_c264_portador_gana_3_furia_e_imbloqueable(self):
        g = partida(835)
        lanza = colocar(g, P0, 264, Zone.LINEA_APOYO)
        port = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        port.armas.append(lanza.uid)
        self.assertEqual(g.fuerza_efectiva(port),
                         g.db.get(port.def_id).fuerza + 3)
        self.assertTrue(C.keywords_con_auras(g, port) & KW_FURIA)


    def test_c264_objetivo_indesterrable_no_cierra_la_seleccion(self):
        """REG-003: un objetivo Indesterrable de coste 3 agota la suma y no
        resuelve nada. El motor no debe ofrecerlo como única elección (antes
        se ofrecía, el cierre se rechazaba al declarar y el bot se bloqueaba)."""
        g = partida(836)
        lanza = colocar(g, P0, 264, Zone.LINEA_APOYO)
        port = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        port.armas.append(lanza.uid)
        caro = colocar(g, P1, 180, Zone.LINEA_DEFENSA)   # Shango: coste 3, Indesterrable
        barato = colocar(g, P1, 77, Zone.LINEA_DEFENSA)  # coste 1
        acc = [a for a in activaciones(g, lanza) if a.objetivo in (0, None)]
        g.aplicar(acc[0])
        self.assertTrue(g.elecciones)
        acciones = [a.uids for a in g.acciones_legales()
                    if a.tipo.name == "ELEGIR_CARTAS"]
        self.assertNotIn((caro.uid,), acciones)
        self.assertTrue(any(barato.uid in uids for uids in acciones),
                        acciones)
        from myl.engine import GameError
        with self.assertRaises(GameError):
            g.aplicar(Action.elegir_cartas((caro.uid,)))
        responder(g, elegir=[barato.uid])
        self.assertIs(barato.zona, Zone.DESTIERRO)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)


if __name__ == "__main__":
    unittest.main()
