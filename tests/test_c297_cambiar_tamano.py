"""F4 lote O: #297 Cambiar de Tamaño (Talismán).

Texto impreso (DB): «Durante este y el siguiente turno, los jugadores no
reciben daño de combate. Tu oponente Destierra tantas cartas del tope de su
Castillo como Fuerza tengan hasta dos Aliados que hayan atacado este turno y tú
Barajas hasta dos Aliados de tu Destierro en tu Castillo.»

Decisiones conservadoras (AMB-195): «hasta dos Aliados que hayan atacado este
turno» es una ranura de carta (0..2) con filtro `ataco_este_turno` (historial
D.HIST, cualquier controlador); la cantidad es la suma de su Fuerza EFECTIVA
(`fuerza_total`) y el Destierro toma del TOPE del Castillo rival.

Un test por cláusula (``test_c297_*``).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (
    TP,
    Action,
    CardType,
    PlantillaCartas,
    Zone,
    colocar,
    def_de,
    partida,
    relleno,
)
from test_talismanes_objetivos import def_limpia

P0, P1 = 0, 1
TAMANO = 297


def montar(seed, *, turno_de=P0, castillos=(10, 10)):
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 4
    g.state.turno_de = g.state.activo = turno_de
    g.state.inactivo = 1 - turno_de
    g.state.tp = TP.VIGILIA_LIBRE
    for jugador, n in zip((P0, P1), castillos):
        if n:
            relleno(g, jugador, Zone.CASTILLO, n)
    return g


def aliado_de(g, jugador, coste, *, excluir=()):
    d = def_limpia(g, CardType.ALIADO, coste=coste, excluir=excluir)
    return colocar(g, jugador, d.numero, Zone.LINEA_DEFENSA)


def jugar_tamano(g, *, objetivos=(), barajar=()):
    t = colocar(g, P0, TAMANO, Zone.MANO)
    g.state.generar_oro_virtual(P0, def_de(TAMANO).coste_oro or 0)
    g.aplicar(Action.jugar(t.uid))
    while g.elecciones:
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        elif e.tipo.value == "cartas" and "atacantes" in e.clave:
            g.aplicar(Action.elegir_cartas(tuple(objetivos)))
        elif e.tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas(tuple(barajar)))
        else:
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos)[:e.maximo]))
    return t


class CambiarTamano297(PlantillaCartas):
    def test_c297_entrada_completa(self):
        e = self.assert_entrada(TAMANO, completo_carta=True)
        self.assertEqual(e["texto"], def_de(TAMANO).habilidad)
        programa = e["resolucion_talisman"]["programa"]
        self.assertEqual([p["v"] for p in programa],
                         ["suprimir_dano", "desterrar", "barajar"])
        ranura = e["resolucion_talisman"]["objetivos_declaracion"][0]
        self.assertEqual(ranura["filtro"], "ataco_este_turno")
        self.assertEqual((ranura["n"], ranura["minimo"]), (2, 0))

    def test_c297_suprime_el_dano_de_combate_de_dos_turnos(self):
        g = montar(29701)
        jugar_tamano(g)
        self.assertTrue(g.state.dano_suprimido(P0, "combate"))
        self.assertTrue(g.state.dano_suprimido(P1, "combate"))
        # El daño directo de un efecto no queda suprimido.
        self.assertFalse(g.state.dano_suprimido(P0, "directo"))
        # Sigue vigente en el turno ordinal siguiente y vence al concluirlo.
        g.state.turno += 1
        self.assertTrue(g.state.dano_suprimido(P0, "combate"))
        g._concluir_efectos_de_turno()
        self.assertFalse(g.state.dano_suprimido(P0, "combate"))

    def test_c297_destierra_del_tope_tantas_como_fuerza_de_hasta_dos_atacantes(self):
        g = montar(29702)
        a = aliado_de(g, P0, 1)
        b = aliado_de(g, P0, 2, excluir=[a.def_id])
        c = aliado_de(g, P0, 3, excluir=[a.def_id, b.def_id])
        g.state.registrar_historial(P0, "ataque", inst=a)
        g.state.registrar_historial(P0, "ataque", inst=b)
        g.state.registrar_historial(P0, "ataque", inst=c)
        tope = list(g.state.jugadores[P1].castillo)[:5]
        total = g.fuerza_efectiva(a) + g.fuerza_efectiva(b)
        self.assertGreater(total, 0)
        jugar_tamano(g, objetivos=(a.uid, b.uid))
        desterradas = g.state.jugadores[P1].zona(Zone.DESTIERRO)
        self.assertEqual(len(desterradas), total)
        self.assertEqual({x.uid for x in desterradas},
                         {x.uid for x in tope[:total]})

    def test_c297_sin_atacantes_no_destierra_nada(self):
        g = montar(29703)
        no_ataco = aliado_de(g, P0, 2)
        antes = len(g.state.jugadores[P1].castillo)
        jugar_tamano(g, objetivos=())
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes)
        self.assertEqual(g.state.jugadores[P1].zona(Zone.DESTIERRO), [])
        # Un Aliado que no atacó tampoco es candidato de la ranura.
        self.assertIs(no_ataco.zona, Zone.LINEA_DEFENSA)

    def test_c297_solo_ofrece_aliados_que_hayan_atacado_este_turno(self):
        g = montar(29704)
        ataco = aliado_de(g, P0, 1)
        quieto = aliado_de(g, P0, 1, excluir=[ataco.def_id])
        g.state.registrar_historial(P0, "ataque", inst=ataco)
        t = colocar(g, P0, TAMANO, Zone.MANO)
        g.state.generar_oro_virtual(P0, def_de(TAMANO).coste_oro or 0)
        g.aplicar(Action.jugar(t.uid))
        e = g.elecciones[0]
        self.assertEqual(tuple(e.candidatos), (ataco.uid,))
        self.assertNotIn(quieto.uid, e.candidatos)
        esperado = g.fuerza_efectiva(ataco)
        g.aplicar(Action.elegir_cartas((ataco.uid,)))
        while g.elecciones:
            g.elecciones[0]
            g.aplicar(Action.elegir_cartas(()))
        self.assertEqual(
            len(g.state.jugadores[P1].zona(Zone.DESTIERRO)), esperado)

    def test_c297_baraja_hasta_dos_aliados_del_destierro(self):
        g = montar(29705)
        d1 = colocar(g, P0, def_limpia(g, CardType.ALIADO).numero,
                     Zone.DESTIERRO)
        d2 = colocar(g, P0, def_limpia(
            g, CardType.ALIADO, excluir=[d1.def_id]).numero, Zone.DESTIERRO)
        jugar_tamano(g, objetivos=(), barajar=(d1.uid, d2.uid))
        self.assertIs(d1.zona, Zone.CASTILLO)
        self.assertIs(d2.zona, Zone.CASTILLO)


if __name__ == "__main__":
    unittest.main(verbosity=2)
