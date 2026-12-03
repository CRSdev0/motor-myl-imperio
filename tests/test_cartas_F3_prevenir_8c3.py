"""F3 etapa 8C-3: cartas conectadas (``test_cNNN_*``, un test por cláusula).

* #245 Custodios: completa. La activada previene pagando «Barajar un Arma que
  controles o de tu mano» (``Coste.o_en_juego``). Su ETB y las palabras clave ya
  se probaban en ``test_cartas_F3_jugar.py``.
* #102 Dos de cada uno: ver ``Documentacion/jugabilidad/F3_etapa_8C3.md``.
* #032 Cain (prevención contra su ETB modal): ``test_prevenir_8c3.py``.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, DB, PlantillaCartas, Zone, colocar, def_de, entrada_de,
    eventos,
)
from test_jugar_verbo import (  # noqa: E402
    aliado, arma, foto, montar, quitar_oro_de_prueba,
)
from tests import test_talismanes_objetivos as O  # noqa: E402
from tests.test_cartas_F3_prevenir import (  # noqa: E402
    activar, atacante, cerrar, cp, en_mesa, lanzar, oro_real, prevenidas,
)

P0, P1 = 0, 1


class Custodios245(PlantillaCartas):
    def _montar(self, seed):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        cu = en_mesa(g, P1, 245, Zone.LINEA_DEFENSA)
        propio = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        return g, cu, propio

    def test_c245_entrada_del_catalogo_es_completa(self):
        e = self.assert_entrada(245, completo_carta=True)
        coste = e["activadas"][0]["opciones"][0]["coste"]
        self.assertTrue(coste["o_en_juego"])
        self.assertEqual(coste["filtro"], "arma")

    def test_c245_furia_e_imbloqueable_son_palabras_clave_impresas(self):
        from myl.engine.keywords import KW_FURIA, KW_IMBLOQUEABLE
        d = def_de(245)
        self.assertTrue(d.texto_flags & KW_FURIA)
        self.assertTrue(d.texto_flags & KW_IMBLOQUEABLE)

    def test_c245_prevencion_baraja_un_arma_que_controlas(self):
        g, cu, propio = self._montar(41)
        w = arma(g, P1, 1, Zone.LINEA_APOYO)
        x = atacante(g)
        lanzar(g, x, propio)
        acc = activar(g, P1, cu)
        self.assertEqual(len(acc), 1)                 # una sola alternativa
        g.aplicar(acc[0])
        cerrar(g)
        self.assertIs(propio.zona, Zone.LINEA_DEFENSA)   # prevenida
        self.assertIs(w.zona, Zone.CASTILLO)             # coste: barajada
        self.assertEqual(prevenidas(g), [propio.uid])

    def test_c245_con_arma_en_juego_y_en_la_mano_se_elige_cual_barajar(self):
        g, cu, propio = self._montar(42)
        w_mesa = arma(g, P1, 1, Zone.LINEA_APOYO)
        w_mano = arma(g, P1, 1, Zone.MANO)
        x = atacante(g)
        lanzar(g, x, propio)
        acc = activar(g, P1, cu)
        self.assertEqual(len(acc), 2)
        elegida = next(a for a in acc if w_mesa.uid in (a.uids or ()))
        g.aplicar(elegida)
        cerrar(g)
        self.assertIs(w_mesa.zona, Zone.CASTILLO)
        self.assertIs(w_mano.zona, Zone.MANO)
        self.assertIs(propio.zona, Zone.LINEA_DEFENSA)

    def test_c245_un_arma_del_oponente_no_sirve_de_coste(self):
        g, cu, propio = self._montar(43)
        arma(g, P0, 1, Zone.LINEA_APOYO)
        x = atacante(g)
        lanzar(g, x, propio)
        self.assertEqual(activar(g, P1, cu), [])

    def test_c245_solo_un_arma_no_otra_carta_en_juego(self):
        g, cu, propio = self._montar(44)
        aliado(g, P1, 2, Zone.LINEA_ATAQUE)
        x = atacante(g)
        lanzar(g, x, propio)
        self.assertEqual(activar(g, P1, cu), [])

    def test_c245_el_arma_equipada_se_baraja_y_el_portador_sigue(self):
        g, cu, propio = self._montar(45)
        w = arma(g, P1, 1, Zone.LINEA_APOYO)
        propio.armas.append(w.uid)
        x = atacante(g)
        lanzar(g, x, propio)
        g.aplicar(activar(g, P1, cu)[0])
        cerrar(g)
        self.assertIs(w.zona, Zone.CASTILLO)
        self.assertNotIn(w.uid, propio.armas)
        self.assertIs(propio.zona, Zone.LINEA_DEFENSA)

    def test_c245_una_vez_por_turno_tambien_con_armas_en_juego(self):
        g, cu, propio = self._montar(46)
        arma(g, P1, 1, Zone.LINEA_APOYO)
        arma(g, P1, 1, Zone.LINEA_APOYO)
        x = atacante(g)
        lanzar(g, x, propio)
        g.aplicar(activar(g, P1, cu)[0])
        cerrar(g)
        y = atacante(g)
        lanzar(g, y, propio)
        self.assertEqual(activar(g, P1, cu), [])

    def test_c245_la_consulta_de_acciones_legales_es_pura(self):
        g, cu, propio = self._montar(47)
        arma(g, P1, 1, Zone.LINEA_APOYO)
        arma(g, P1, 1, Zone.MANO)
        x = atacante(g)
        lanzar(g, x, propio)
        antes = foto(g)
        g.acciones_legales(P1)
        self.assertEqual(foto(g), antes)


# ======================================================================
# #102 Dos de cada uno
# ======================================================================
class DosDeCadaUno102(PlantillaCartas):
    def _castillo(self, seed):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        p = g.state.jugadores[P0]
        p.castillo.clear()
        self.a1 = aliado(g, P0, 1, Zone.CASTILLO)
        self.a2 = aliado(g, P0, 2, Zone.CASTILLO)
        self.w = arma(g, P0, 1, Zone.CASTILLO)
        self.tl = colocar(g, P0, def_de(41).numero, Zone.CASTILLO)
        self.t = colocar(g, P0, 102, Zone.MANO)
        oro_real(g, P0, 1)
        return g

    def test_c102_entrada_del_catalogo(self):
        e = self.assert_entrada(102, completo_carta=True)
        self.assertEqual(e["resolucion_talisman"]["programa"][0]["params"]["n"], 2)
        act = e["activadas"][0]
        self.assertEqual(act["zona"], "mano")
        self.assertEqual(act["coste"], {"tipo": "accion", "accion": "desterrar",
                                        "fuente": True, "oro": 1})
        self.assertEqual(act["objetivos_declaracion"][0]["n"], 2)

    def test_c102_busca_dos_cartas_del_mismo_tipo_y_las_pone_en_la_mano(self):
        g = self._castillo(61)
        g.aplicar(Action.jugar(self.t.uid))
        e = g.elecciones[0]
        self.assertEqual((e.minimo, e.maximo), (0, 2))
        self.assertNotIn(self.tl.uid, e.candidatos)        # no un Talisman
        g.aplicar(Action.elegir_cartas((self.a1.uid, self.a2.uid)))
        self.assertIs(self.a1.zona, Zone.MANO)
        self.assertIs(self.a2.zona, Zone.MANO)
        self.assertIs(self.w.zona, Zone.CASTILLO)

    def test_c102_dos_cartas_de_distinto_tipo_se_rechazan(self):
        from myl.engine import GameError
        g = self._castillo(62)
        g.aplicar(Action.jugar(self.t.uid))
        with self.assertRaises(GameError):
            g.aplicar(Action.elegir_cartas((self.a1.uid, self.w.uid)))
        self.assertIs(self.a1.zona, Zone.CASTILLO)
        self.assertIs(self.w.zona, Zone.CASTILLO)

    def test_c102_un_talisman_no_es_candidato(self):
        from myl.engine import GameError
        g = self._castillo(63)
        g.aplicar(Action.jugar(self.t.uid))
        with self.assertRaises(GameError):
            g.aplicar(Action.elegir_cartas((self.tl.uid,)))

    def test_c102_busqueda_privada_puede_fallar(self):
        g = self._castillo(64)
        g.aplicar(Action.jugar(self.t.uid))
        g.aplicar(Action.elegir_cartas(()))
        self.assertIs(self.a1.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)

    def test_c102_una_sola_carta_tambien_vale(self):
        g = self._castillo(65)
        g.aplicar(Action.jugar(self.t.uid))
        g.aplicar(Action.elegir_cartas((self.w.uid,)))
        g.aplicar(Action.elegir_cartas((self.w.uid,)))     # «listo»
        self.assertIs(self.w.zona, Zone.MANO)
        self.assertIs(self.a1.zona, Zone.CASTILLO)

    # -- activada desde la Mano ------------------------------------------
    def _prevencion(self, seed, costes=(1, 1)):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        self.mios = [aliado(g, P1, c, Zone.LINEA_DEFENSA) for c in costes]
        self.t = colocar(g, P1, 102, Zone.MANO)
        oro_real(g, P1, 1)
        x = atacante(g, ranuras=[O.ranura(n=len(costes), minimo=len(costes),
                                          filtro="aliado")])
        g.aplicar(Action.jugar(x.uid))
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas(tuple(m.uid for m in self.mios)))
        return g

    def test_c102_previene_hasta_dos_cartas_de_coste_1_o_menos(self):
        g = self._prevencion(66)
        oro = g.state.jugadores[P1].n_oro_total("")
        acc = activar(g, P1, self.t)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        e = g.elecciones[0]
        self.assertEqual((e.minimo, e.maximo), (1, 2))
        g.aplicar(Action.elegir_cartas(tuple(m.uid for m in self.mios)))
        cerrar(g)
        for m in self.mios:
            self.assertIs(m.zona, Zone.LINEA_DEFENSA)
        self.assertCountEqual(prevenidas(g), [m.uid for m in self.mios])
        self.assertIs(self.t.zona, Zone.DESTIERRO)
        self.assertEqual(g.state.jugadores[P1].n_oro_total(""), oro - 1)

    def test_c102_puede_prevenir_solo_una_de_las_dos(self):
        g = self._prevencion(67)
        g.aplicar(activar(g, P1, self.t)[0])
        g.aplicar(Action.elegir_cartas((self.mios[0].uid,)))
        g.aplicar(Action.elegir_cartas((self.mios[0].uid,)))     # «listo»
        cerrar(g)
        self.assertIs(self.mios[0].zona, Zone.LINEA_DEFENSA)
        self.assertIs(self.mios[1].zona, Zone.CEMENTERIO)

    def test_c102_una_carta_de_coste_2_no_es_prevenible(self):
        g = self._prevencion(68, costes=(1, 2))
        g.aplicar(activar(g, P1, self.t)[0])
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            self.assertEqual(list(g.elecciones[0].candidatos),
                             [self.mios[0].uid])
            g.aplicar(Action.elegir_cartas((self.mios[0].uid,)))
        cerrar(g)
        self.assertIs(self.mios[0].zona, Zone.LINEA_DEFENSA)
        self.assertIs(self.mios[1].zona, Zone.CEMENTERIO)

    def test_c102_sin_ninguna_carta_de_coste_1_o_menos_no_se_ofrece(self):
        g = self._prevencion(69, costes=(2, 3))
        self.assertEqual(activar(g, P1, self.t), [])

    def test_c102_elegir_cero_objetos_se_rechaza(self):
        from myl.engine import GameError
        g = self._prevencion(70)
        g.aplicar(activar(g, P1, self.t)[0])
        with self.assertRaises(GameError):
            g.aplicar(Action.elegir_cartas(()))

    def test_c102_exige_pagar_un_oro(self):
        g = self._prevencion(71)
        for c in list(g.state.jugadores[P1].zona(Zone.RESERVA_ORO)):
            g.state.jugadores[P1].zona(Zone.RESERVA_ORO).remove(c)
        self.assertEqual(activar(g, P1, self.t), [])

    def test_c102_solo_contra_un_efecto_oponente(self):
        g = montar(72)
        quitar_oro_de_prueba(g)
        propia = aliado(g, P0, 1, Zone.LINEA_DEFENSA)
        self.t = colocar(g, P0, 102, Zone.MANO)
        oro_real(g, P0, 1)
        x = atacante(g, P0, ranuras=[O.ranura(de="propio", filtro="aliado")])
        g.aplicar(Action.jugar(x.uid))
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas((propia.uid,)))
        while g.elecciones and g.elecciones[0].tipo.value == "respuesta":
            self.assertEqual(activar(g, g.elecciones[0].jugador, self.t), [])
            g.aplicar(Action.no_responder())


if __name__ == "__main__":
    unittest.main()
