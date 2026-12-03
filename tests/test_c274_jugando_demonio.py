"""F4 lote O: #274 Jugando con el Demonio (Talismán).

Texto impreso (DB): «Por el turno, tus Aliados ganan Imbloqueable, 1 de Fuerza
y no se puede cancelar el ataque. / Si en tu turno anterior atacaste con dos o
más Aliados, puedes pagar un Oro y Desterrarla de tu mano o Cementerio para que
no seas afectado por efectos oponentes este turno.»

Decisiones conservadoras (AMB-192): «no seas afectado» protege al JUGADOR
frente a efectos de OTRO jugador hasta el paso c del turno (Botar, Descartar,
Robar y Mirar lo consultan); no sustituye a `inmue_oponentes` de una carta.

Un test por cláusula (``test_c274_*``).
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

from myl.engine.cards import keywords_efectivas
from myl.engine.keywords import KW_IMBLOQUEABLE

P0, P1 = 0, 1
DEMONIO = 274


def montar(seed, *, turno_de=P0):
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 4
    g.state.turno_de = g.state.activo = turno_de
    g.state.inactivo = 1 - turno_de
    g.state.tp = TP.VIGILIA_LIBRE
    relleno(g, P0, Zone.CASTILLO, 8)
    relleno(g, P1, Zone.CASTILLO, 8)
    return g


def ataques_previos(g, jugador=P0, n=2):
    """Anota ``n`` ataques de Aliados en el turno anterior propio."""
    actual = g.state.turno
    previo = actual - (2 if g.state.turno_de == jugador else 1)
    g.state.turno = previo
    for _ in range(n):
        aliado = colocar(g, jugador, def_limpia(g, CardType.ALIADO).numero,
                         Zone.LINEA_DEFENSA)
        g.state.registrar_historial(jugador, "ataque", inst=aliado)
    g.state.turno = actual


def acciones_de(g, jugador, uid):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == uid]


def talisman_bota(g, dueno, *, n=2, a="rival"):
    """Talismán fixture que Bota ``n`` cartas a ``a`` (efecto real)."""
    from test_buscar_jugar_talismanes import declarar_resolucion, oros, poner

    d = def_limpia(g, CardType.TALISMAN)
    t = poner(g, d, dueno, Zone.MANO)
    declarar_resolucion(g, t, [
        {"v": "botar", "params": {"n": n, "a": a}},
    ])
    oros(g, dueno, int(d.coste_oro or 0))
    return t


def jugar_efecto(g, dueno, t):
    g.state.turno_de = g.state.activo = dueno
    g.state.inactivo = 1 - dueno
    g.state.tp = TP.VIGILIA_LIBRE
    g.aplicar(Action.jugar(t.uid))
    while g.elecciones:
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        else:
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos)[:e.maximo]))


class JugandoDemonio274(PlantillaCartas):
    def test_c274_entrada_completa(self):
        e = self.assert_entrada(DEMONIO, completo_carta=True)
        self.assertEqual(e["texto"], def_de(DEMONIO).habilidad)
        self.assertEqual(len(e["resolucion_talisman"]["programa"]), 3)
        act = e["activadas"][0]
        self.assertEqual(act["zona"], ["mano", "cementerio"])
        self.assertEqual(act["coste"], {
            "tipo": "accion", "accion": "desterrar", "fuente": True, "oro": 1})
        self.assertEqual(act["programa"][0]["v"], "proteger_jugador")

    def test_c274_por_el_turno_aliados_imbloqueables_mas1_y_sin_cancelar(self):
        g = montar(27401)
        a = colocar(g, P0, def_limpia(g, CardType.ALIADO).numero,
                    Zone.LINEA_DEFENSA)
        base = g.db.get(a.def_id).fuerza or 0
        t = colocar(g, P0, DEMONIO, Zone.MANO)
        g.state.generar_oro_virtual(P0, def_de(DEMONIO).coste_oro or 0)
        g.aplicar(Action.jugar(t.uid))
        while g.elecciones:
            e = g.elecciones[0]
            if e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            else:
                g.aplicar(Action.elegir_cartas(()))
        self.assertEqual(g.fuerza_efectiva(a), base + 1)
        self.assertTrue(keywords_efectivas(a) & KW_IMBLOQUEABLE)
        self.assertTrue(any(
            (ef.datos or {}).get("estado") == "no_cancelar_ataque"
            for ef in a.efectos_temporales))

    def test_c274_la_activada_exige_dos_ataques_en_tu_turno_anterior(self):
        g = montar(27402)
        t = colocar(g, P0, DEMONIO, Zone.MANO)
        g.state.oro_de_prueba(P0)
        self.assertEqual(acciones_de(g, P0, t.uid), [])
        ataques_previos(g, P0, 1)
        self.assertEqual(acciones_de(g, P0, t.uid), [])
        ataques_previos(g, P0, 2)
        self.assertEqual(len(acciones_de(g, P0, t.uid)), 1)

    def test_c274_la_activada_paga_oro_y_se_destierra_a_si_misma(self):
        g = montar(27403)
        ataques_previos(g, P0, 2)
        t = colocar(g, P0, DEMONIO, Zone.MANO)
        oro = g.state.oro_de_prueba(P0)
        g.aplicar(acciones_de(g, P0, t.uid)[0])
        self.assertIs(t.zona, Zone.DESTIERRO)
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertTrue(g.jugador_protegido(P0))
        self.assertFalse(g.jugador_protegido(P1))

    def test_c274_la_activada_se_ofrece_en_el_turno_del_oponente(self):
        # Regresión (auditoría 4b7af04): el texto no limita la activada a tu
        # turno; la protección es más útil en el turno del oponente.
        g = montar(27407, turno_de=P1)
        ataques_previos(g, P0, 2)
        t = colocar(g, P0, DEMONIO, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.state.tp = TP.GUERRA_TALISMANES
        g.state.prioridad = P0
        self.assertTrue(acciones_de(g, P0, t.uid))

    def test_c274_la_proteccion_omite_los_efectos_oponentes_del_turno(self):
        g = montar(27406)
        ataques_previos(g, P0, 2)
        t = colocar(g, P0, DEMONIO, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.aplicar(acciones_de(g, P0, t.uid)[0])
        castillo = len(g.state.jugadores[P0].castillo)
        # Efecto OPONENTE: el Talismán de P1 Bota a P0; el paso se omite.
        ajeno = talisman_bota(g, P1, n=2, a="rival")
        jugar_efecto(g, P1, ajeno)
        self.assertEqual(len(g.state.jugadores[P0].castillo), castillo)
        self.assertEqual([e.datos.get("paso") for e in g.state.log.events
                          if e.tipo == "proteccion_jugador_aplicada"],
                         ["botar"])
        # Efecto PROPIO: el mismo Botar del controlador sí se aplica.
        propio = talisman_bota(g, P0, n=2, a="propio")
        jugar_efecto(g, P0, propio)
        self.assertEqual(len(g.state.jugadores[P0].castillo), castillo - 2)

    def test_c274_la_activada_funciona_desde_el_cementerio(self):
        g = montar(27404)
        ataques_previos(g, P0, 2)
        t = colocar(g, P0, DEMONIO, Zone.CEMENTERIO)
        g.state.oro_de_prueba(P0)
        self.assertEqual(len(acciones_de(g, P0, t.uid)), 1)
        g.aplicar(acciones_de(g, P0, t.uid)[0])
        self.assertIs(t.zona, Zone.DESTIERRO)
        self.assertTrue(g.jugador_protegido(P0))

    def test_c274_la_proteccion_caduca_al_final_del_turno(self):
        g = montar(27405)
        ataques_previos(g, P0, 2)
        t = colocar(g, P0, DEMONIO, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.aplicar(acciones_de(g, P0, t.uid)[0])
        self.assertTrue(g.jugador_protegido(P0))
        g.state.turno += 1
        self.assertFalse(g.jugador_protegido(P0))


if __name__ == "__main__":
    unittest.main(verbosity=2)
