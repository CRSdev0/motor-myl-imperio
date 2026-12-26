"""Lote 13 de Libertadores: Brujo Mendigo, Javiera Carrera y Sumpall.

2110 y 2107 completas; 2140 queda parcial por el observador global de
movimientos (solo se prueba su ETB).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, TP, Zone, cards  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, jugar_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores13(unittest.TestCase):
    # ------------------------------------------------------------ 2110
    def test_c2110_no_puede_portar_armas(self):
        g = partida_libertadores(1)
        brujo = colocar_libertadores(g, P0, 2110, Zone.LINEA_DEFENSA)
        self.assertIsNotNone(g._prohibicion_portar_arma(brujo))

    def test_c2110_al_atacar_gana_fuerza_por_aliados_en_destierro(self):
        g = partida_libertadores(1)
        brujo = colocar_libertadores(g, P0, 2110, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P0, 2001, Zone.DESTIERRO)
        colocar_libertadores(g, P0, 2045, Zone.DESTIERRO)
        g.state.tp = TP.DECLARAR_ATAQUE
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.aplicar(Action.atacar([brujo.uid]))
        responder_libertadores(g)
        self.assertEqual(g.fuerza_efectiva(brujo), 1 + 2)

    # ------------------------------------------------------------ 2107
    def test_c2107_duplica_fuerza_de_un_aliado(self):
        g = partida_libertadores(1)
        javiera = colocar_libertadores(g, P0, 2107, Zone.LINEA_DEFENSA)
        aliado = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        self.assertIn(0, [a.objetivo for a in
                          activaciones_libertadores(g, javiera)])
        g.aplicar([a for a in activaciones_libertadores(g, javiera)
                   if a.objetivo == 0][0])
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertEqual(g.fuerza_efectiva(aliado), 5 * 2)

    def test_c2107_triplica_y_no_sale_si_es_carrera(self):
        g = partida_libertadores(1)
        javiera = colocar_libertadores(g, P0, 2107, Zone.LINEA_DEFENSA)
        carrera = colocar_libertadores(g, P0, 2024, Zone.LINEA_DEFENSA)
        g.aplicar([a for a in activaciones_libertadores(g, javiera)
                   if a.objetivo == 0][0])
        responder_libertadores(g, elegir=[carrera.uid])
        self.assertEqual(g.fuerza_efectiva(carrera), 4 * 3)
        self.assertTrue(cards.estado_temporal(carrera, "no_sale"))

    def test_c2107_vigilia_destierra_tres_y_roba(self):
        from myl.engine.marcos import MarcoHabilidad
        for j in (P0,P1):
            for rival in (False, True):
                with self.subTest(j=j, rival=rival):
                    g=partida_libertadores(1)
                    g.modo_ventana_respuesta="siempre"
                    g.state.turno_de=g.state.activo=j
                    g.state.inactivo=1-j
                    javiera=colocar_libertadores(g,j,2107,Zone.LINEA_DEFENSA)
                    dueno=1-j if rival else j
                    cartas=[colocar_libertadores(g,dueno,2001,Zone.CEMENTERIO) for _ in range(3)]
                    otra=colocar_libertadores(g,1-dueno,2001,Zone.CEMENTERIO)
                    for _ in range(4):
                        colocar_libertadores(g,j,2001,Zone.CASTILLO)
                        colocar_libertadores(g,1-j,2018,Zone.CASTILLO)
                    indice=2 if rival else 1
                    a=next(a for a in activaciones_libertadores(g,javiera,j) if a.objetivo==indice)
                    g.aplicar(a)
                    self.assertTrue(g.elecciones)
                    selec=g.elecciones[0]
                    self.assertEqual(selec.tipo.value,"cartas")
                    self.assertNotIn(otra.uid,selec.candidatos)
                    self.assertEqual(set(selec.candidatos),{c.uid for c in cartas})
                    objetivos=tuple(c.uid for c in cartas[:2])
                    esperados=set(objetivos)
                    for _ in range(4):
                        if not g.elecciones or g.elecciones[0] is not selec:
                            break
                        opciones=g.acciones_legales()
                        directa=next((a for a in opciones if a.tipo.name=="ELEGIR_CARTAS" and set(a.uids)==esperados),None)
                        if directa is None:
                            directa=next((a for a in opciones if a.tipo.name=="ELEGIR_CARTAS"
                                and set(selec.eleccion_uids)<set(a.uids)<=esperados),None)
                        self.assertIsNotNone(directa)
                        g.aplicar(directa)
                    self.assertIsNot(g.elecciones[0],selec)
                    self.assertEqual(g.elecciones[0].tipo.value,"respuesta")
                    m=g._marco_por_id(g.elecciones[0].marco)
                    self.assertIsInstance(m,MarcoHabilidad)
                    self.assertEqual({c["uid"] for c in m.objetivos},set(objetivos))
                    self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in cartas))
                    self.assertEqual(len(g.state.jugadores[j].mano),0)
                    responder_libertadores(g)
                    self.assertTrue(all(c.zona is Zone.DESTIERRO for c in cartas[:2]))
                    self.assertIs(cartas[2].zona, Zone.CEMENTERIO)
                    self.assertIs(otra.zona, Zone.CEMENTERIO)
                    self.assertEqual(len(g.state.jugadores[j].mano),1)
                    self.assertFalse(any(a.objetivo in (1,2) for a in activaciones_libertadores(g,javiera,j)))

    # ------------------------------------------------------------ 2140
    def test_c2140_etb_dos_aliados_oponentes_fuerza_0(self):
        g = partida_libertadores(1)
        sumpall = colocar_libertadores(g, P0, 2140, Zone.MANO)
        a = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        b = colocar_libertadores(g, P1, 2045, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, sumpall)
        responder_libertadores(g, elegir=[a.uid, b.uid])
        self.assertEqual(g.fuerza_efectiva(a), 0)
        self.assertEqual(g.fuerza_efectiva(b), 0)

    def test_c2140_observa_aliado_barajado_de_la_mano(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2140, Zone.LINEA_DEFENSA)
        fuente = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        barajada = colocar_libertadores(g, P0, 2045, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        for _ in range(2):
            colocar_libertadores(g, P1, 2001, Zone.CEMENTERIO)
        E.barajar(g, P0, carta=barajada.uid, fuente=fuente)
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_opcion("propio"))
        responder_libertadores(g)
        self.assertEqual(
            len(g.state.jugadores[P0].zona(Zone.DESTIERRO)), 2)
        self.assertEqual(
            len(g.state.jugadores[P1].zona(Zone.DESTIERRO)), 0)


    def test_c2140_barajado_de_mesa_fuente_propia_y_rival(self):
        # Fixture de efecto real, observador salida_aliado. Reproducido
        # por VAR-2140 en DisparosP0-v3 candidata3, no duplicar movida Mano.
        for j in (0,1):
            for kind in ("propio","mesa_rival","fuente_rival","solo_uno"):
                with self.subTest(j=j,kind=kind):
                    g=partida_libertadores(1);r=1-j
                    colocar_libertadores(g,j,2140,Zone.LINEA_DEFENSA)
                    fuente=colocar_libertadores(g,r if kind=="fuente_rival" else j,2018,Zone.LINEA_DEFENSA)
                    barajada=colocar_libertadores(g,r if kind=="mesa_rival" else j,2001,Zone.LINEA_DEFENSA)
                    c1=colocar_libertadores(g,r,2001,Zone.CEMENTERIO)
                    c2=colocar_libertadores(g,r,2045,Zone.CEMENTERIO) if kind!="solo_uno" else None
                    decoy=colocar_libertadores(g,j,2001,Zone.CEMENTERIO)
                    g.state.turno_de=g.state.activo=j;g.state.inactivo=r
                    g.state.tp=TP.VIGILIA_LIBRE
                    E.barajar(g,r if kind=="fuente_rival" else j,carta=barajada.uid,objetivo="en_juego",de="cualquiera",fuente=fuente)
                    responder_libertadores(g,opcion="rival",elegir=[c.uid for c in (c1,c2) if c])
                    self.assertIs(barajada.zona,Zone.CASTILLO)
                    if kind in ("propio","mesa_rival"):
                        self.assertIs(c1.zona,Zone.DESTIERRO);self.assertIs(c2.zona,Zone.DESTIERRO)
                    elif kind=="solo_uno":
                        # DAR, movimientos en medida posible: una carta
                        # en el Cementerio elegido se destierra, nunca
                        # complementar con otro Cementerio.
                        self.assertIs(c1.zona,Zone.DESTIERRO)
                    else:self.assertIs(c1.zona,Zone.CEMENTERIO)
                    self.assertIs(decoy.zona,Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
