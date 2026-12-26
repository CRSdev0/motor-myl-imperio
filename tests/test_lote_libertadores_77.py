"""Lote 77 de Libertadores: Mocha Dick (dos impresiones)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activar_libertadores, activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores77(unittest.TestCase):
    # ------------------------------------------------------------ 2001
    def test_c2001_dos_aliados_del_cementerio_sin_habilidad(self):
        g = partida_libertadores(1)
        mocha = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        uno = colocar_libertadores(g, P0, 2018, Zone.CEMENTERIO)
        otro = colocar_libertadores(g, P0, 2048, Zone.CEMENTERIO)
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.habilidad(mocha.uid, 0))
        if g.elecciones:
            responder_libertadores(g, elegir=[uno.uid, otro.uid])
        self.assertTrue(uno.zona.en_juego)
        self.assertTrue(otro.zona.en_juego)
        self.assertTrue(C.silenciada(g, uno))
        self.assertTrue(C.silenciada(g, otro))

    def test_c2001_destruye_aliado_y_bota_su_fuerza(self):
        g = partida_libertadores(1)
        aliado = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        mocha = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        for _ in range(6):
            colocar_libertadores(g, P1, 2018, Zone.CASTILLO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        # "Destruye ... para": seleccion exacta del sacrificio y
        # del jugador antes de D, no una eleccion tardia en E.
        g.modo_ventana_respuesta = "siempre"
        idx = next(i for i, d in enumerate(g._activadas_de(mocha))
                   if d.get("opcion") == "destruir_rival")
        aa = [a for a in activaciones_libertadores(g, mocha) if a.objetivo == idx]
        self.assertTrue(aa)
        a = next((a for a in aa if tuple(a.uids)==(aliado.uid,)), None)
        if a is None:
            a = next(a for a in aa if not a.uids)
        g.aplicar(a)
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas((aliado.uid,)))
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
        # El coste sacrifica Camahueto (#2018): antes de abrir D de Mocha,
        # se resuelve la habilidad propia de salida (muestra Mano rival y
        # descarta un Talismán). En esta mesa la Mano rival está vacía.
        # No drenar a ciegas ni omitir esta ventana independiente.
        s = g._marco_por_id(g.elecciones[0].marco)
        self.assertEqual(s.fuente, aliado.uid)
        self.assertEqual(s.clave, "salida:camahueto_descarta_talisman")
        self.assertIs(aliado.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P1].castillo),6)
        self.assertEqual(len(g.state.jugadores[P1].mano),0)
        self.assertEqual(len(g.state.jugadores[P1].cementerio),0)
        self.assertEqual(len(g.state.jugadores[P0].mano),0)
        for _ in range(10):
            self.assertTrue(g.elecciones,"Falta D de Mocha tras el coste")
            self.assertEqual(g.elecciones[0].tipo.value,"respuesta")
            m = g._marco_por_id(g.elecciones[0].marco)
            if m.fuente==mocha.uid:break
            self.assertIs(m,s)
            g.aplicar(Action.no_responder())
        self.assertEqual(m.fuente, mocha.uid)
        self.assertTrue(s.en_e or s not in g.en_curso)
        self.assertIs(aliado.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P1].castillo),6)
        self.assertEqual(len(g.state.jugadores[P0].mano),0)
        self.assertIs(mocha.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(any(p.get("v")=="botar" and p["params"]["a"]=="rival"
                            for p in g._pasos_previstos(m)))
        responder_libertadores(g)
        self.assertIs(aliado.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 3)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 3)

    def test_c2001_descarta_aliado_y_bota_su_fuerza(self):
        g = partida_libertadores(1)
        mocha = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        descartado = colocar_libertadores(g, P0, 2048, Zone.MANO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        g.modo_ventana_respuesta = "siempre"
        idx = next(i for i,d in enumerate(g._activadas_de(mocha))
                   if d.get("opcion") == "descartar_propio")
        aa = [a for a in activaciones_libertadores(g,mocha) if a.objetivo==idx]
        self.assertTrue(aa)
        a = next((a for a in aa if tuple(a.uids)==(descartado.uid,)),None)
        if a is None:
            a = next(a for a in aa if not a.uids)
        g.aplicar(a)
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas((descartado.uid,)))
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
        m = g._marco_por_id(g.elecciones[0].marco)
        self.assertEqual(m.fuente, mocha.uid)
        self.assertIs(descartado.zona, Zone.CEMENTERIO)
        self.assertTrue(any(p.get("v")=="botar" and p["params"]["a"]=="propio"
                            for p in g._pasos_previstos(m)))
        responder_libertadores(g)
        self.assertIs(descartado.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 3)

    def test_c2001_configuracion(self):
        e = entrada_de_libertadores(2001)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(len(e["activadas"]), 2)
        # La cardinalidad reside ahora en la ranura de A; la prueba de
        # comportamiento de ambas impresiones valida las conversiones reales.
        for numero in (2001,2167):
            g=partida_libertadores(1)
            mocha=colocar_libertadores(g,P0,numero,Zone.LINEA_DEFENSA)
            uno=colocar_libertadores(g,P0,2018,Zone.CEMENTERIO)
            dos=colocar_libertadores(g,P0,2048,Zone.CEMENTERIO)
            tres=colocar_libertadores(g,P0,2018,Zone.CEMENTERIO)
            ajeno=colocar_libertadores(g,P1,2018,Zone.CEMENTERIO)
            g.state.tp=TP.VIGILIA_LIBRE
            g.modo_ventana_respuesta="siempre"
            self.assertIn(Action.habilidad(mocha.uid,0),g.acciones_legales())
            g.aplicar(Action.habilidad(mocha.uid,0))
            self.assertTrue(g.elecciones)
            pend=g.elecciones[0]
            self.assertEqual(pend.tipo.value,"cartas")
            self.assertEqual((pend.minimo,pend.maximo),(0,2))
            self.assertEqual(set(pend.candidatos),{uno.uid,dos.uid,tres.uid})
            self.assertNotIn(Action.elegir_cartas((uno.uid,dos.uid,tres.uid)),g.acciones_legales())
            g.aplicar(Action.elegir_cartas((uno.uid,dos.uid)))
            self.assertEqual(g.elecciones[0].tipo.value,"respuesta")
            m=g._marco_por_id(g.elecciones[0].marco)
            self.assertEqual(m.fuente,mocha.uid)
            self.assertEqual({x["uid"] for x in m.objetivos},{uno.uid,dos.uid})
            self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in (uno,dos,tres,ajeno)))
            responder_libertadores(g)
            self.assertTrue(all(c.zona.en_juego and C.silenciada(g,c) for c in (uno,dos)))
            self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in (tres,ajeno)))
            self.assertNotIn(Action.habilidad(mocha.uid,0),g.acciones_legales())

    # ------------------------------------------------------------ 2167
    def test_c2167_dos_aliados_del_cementerio(self):
        g = partida_libertadores(1)
        mocha = colocar_libertadores(g, P0, 2167, Zone.LINEA_DEFENSA)
        uno = colocar_libertadores(g, P0, 2018, Zone.CEMENTERIO)
        otro = colocar_libertadores(g, P0, 2048, Zone.CEMENTERIO)
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.habilidad(mocha.uid, 0))
        if g.elecciones:
            responder_libertadores(g, elegir=[uno.uid, otro.uid])
        self.assertTrue(uno.zona.en_juego)
        self.assertTrue(otro.zona.en_juego)
        self.assertTrue(C.silenciada(g, uno))

    def test_c2167_destruye_y_bota(self):
        g = partida_libertadores(1)
        aliado = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        mocha = colocar_libertadores(g, P0, 2167, Zone.LINEA_DEFENSA)
        for _ in range(6):
            colocar_libertadores(g, P1, 2018, Zone.CASTILLO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        # "Destruye ... para": seleccion exacta del sacrificio y
        # del jugador antes de D, no una eleccion tardia en E.
        g.modo_ventana_respuesta = "siempre"
        idx = next(i for i, d in enumerate(g._activadas_de(mocha))
                   if d.get("opcion") == "destruir_rival")
        aa = [a for a in activaciones_libertadores(g, mocha) if a.objetivo == idx]
        self.assertTrue(aa)
        a = next((a for a in aa if tuple(a.uids)==(aliado.uid,)), None)
        if a is None:
            a = next(a for a in aa if not a.uids)
        g.aplicar(a)
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas((aliado.uid,)))
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
        # El coste sacrifica Camahueto (#2018): antes de abrir D de Mocha,
        # se resuelve la habilidad propia de salida (muestra Mano rival y
        # descarta un Talismán). En esta mesa la Mano rival está vacía.
        # No drenar a ciegas ni omitir esta ventana independiente.
        s = g._marco_por_id(g.elecciones[0].marco)
        self.assertEqual(s.fuente, aliado.uid)
        self.assertEqual(s.clave, "salida:camahueto_descarta_talisman")
        self.assertIs(aliado.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P1].castillo),6)
        self.assertEqual(len(g.state.jugadores[P1].mano),0)
        self.assertEqual(len(g.state.jugadores[P1].cementerio),0)
        self.assertEqual(len(g.state.jugadores[P0].mano),0)
        for _ in range(10):
            self.assertTrue(g.elecciones,"Falta D de Mocha tras el coste")
            self.assertEqual(g.elecciones[0].tipo.value,"respuesta")
            m = g._marco_por_id(g.elecciones[0].marco)
            if m.fuente==mocha.uid:break
            self.assertIs(m,s)
            g.aplicar(Action.no_responder())
        self.assertEqual(m.fuente, mocha.uid)
        self.assertTrue(s.en_e or s not in g.en_curso)
        self.assertIs(aliado.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P1].castillo),6)
        self.assertEqual(len(g.state.jugadores[P0].mano),0)
        self.assertIs(mocha.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(any(p.get("v")=="botar" and p["params"]["a"]=="rival"
                            for p in g._pasos_previstos(m)))
        responder_libertadores(g)
        self.assertIs(aliado.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 3)

    def test_c2167_replica_la_misma_entrada(self):
        self.assertEqual(entrada_de_libertadores(2167)["activadas"],
                         entrada_de_libertadores(2001)["activadas"])


if __name__ == "__main__":
    unittest.main()
