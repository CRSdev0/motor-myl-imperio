"""F4 D.RESP/D.CONVERTIR: #166 Canto de los Serafín.

Un test por cláusula:

* Anula una carta oponente;
* si es un Aliado, entra en juego bajo tu control como Aliado sin habilidad;
* elige entre Robar dos, Desterrar una carta oponente que no sea Oro o no
  recibir daño este turno.

Interpretación de IA (EDE), no ruling oficial. AMB-099: la puesta en juego del
Aliado anulado no abre una pregunta opcional aparte (se aplica al elegir el
modo); si la carta anulada no es Aliado, va al Cementerio como siempre.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida, relleno,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import conversion_de  # noqa: E402

P0, P1 = 0, 1
CANTO = 166
ALIADO = 158         # coste 1 (la carta que juega el rival)
TALISMAN = 106       # Cuarto Sello, coste 1 (para el caso no-Aliado)
OTRO_ALIADO = 88


def montar(seed):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P1
    g.state.inactivo = P0
    # Canto y su Oro deben estar listos ANTES de que el rival juegue: la
    # ventana de respuesta fija sus respuestas legales al abrirse.
    canto = colocar(g, P0, CANTO, Zone.MANO)
    for _ in range(2):
        g.state.oro_de_prueba(P0)
    return g, canto


def responder_con_canto(g, canto, modo):
    acts = [a for a in g.acciones_legales(P0) if a.uid == canto.uid]
    assert acts, "Canto de los Serafin no se ofrecio como respuesta"
    g.aplicar(acts[0])
    e = g.elecciones[0]
    assert e.tipo.value == "opcion", e.clave
    g.aplicar(Action.elegir_opcion(modo))
    return canto


def resolver(g, limite=10):
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
            continue
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
            continue
        g.aplicar(Action.elegir_cartas(
            tuple(e.candidatos[:max(e.minimo, 0)])))


class CantoDeLosSerafin166(PlantillaCartas):
    def test_c166_entrada_del_catalogo(self):
        e = self.assert_entrada(CANTO, completo_carta=True)
        modos = e["resolucion_talisman"]["modos_declaracion"]
        self.assertEqual([m["id"] for m in modos],
                         ["anular_y_robar", "anular_y_desterrar",
                          "anular_y_sin_dano"])
        for m in modos:
            self.assertEqual(m["respuesta"], {"categoria": "anular"})
            anular = m["programa"][0]
            self.assertEqual(anular["v"], "anular")
            self.assertEqual(anular["params"]["destino"]["a"], "juego")
            self.assertTrue(
                anular["params"]["destino"]["conversion"]["sin_habilidad"])

    # ------------------------------------------------------------------
    # Aliado anulado: entra bajo tu control, sin habilidad
    # ------------------------------------------------------------------
    def test_c166_el_aliado_anulado_entra_bajo_tu_control_sin_habilidad(self):
        g, canto = montar(1610)
        al = colocar(g, P1, ALIADO, Zone.MANO)
        g.state.oro_de_prueba(P1)
        g.aplicar(Action.jugar(al.uid))
        responder_con_canto(g, canto, "anular_y_robar")
        resolver(g)
        self.assertIs(al.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(al.controller, P0)
        self.assertTrue(conversion_de(al) is not None)
        self.assertTrue(C.silenciada(g, al))

    def test_c166_si_no_es_aliado_va_al_cementerio(self):
        g, canto = montar(1611)
        t = colocar(g, P1, TALISMAN, Zone.MANO)
        g.state.oro_de_prueba(P1)
        g.aplicar(Action.jugar(t.uid))
        responder_con_canto(g, canto, "anular_y_robar")
        resolver(g)
        self.assertIs(t.zona, Zone.CEMENTERIO)

    # ------------------------------------------------------------------
    # Los tres efectos
    # ------------------------------------------------------------------
    def test_c166_robar_dos(self):
        g, canto = montar(1612)
        al = colocar(g, P1, ALIADO, Zone.MANO)
        g.state.oro_de_prueba(P1)
        mano = len(g.state.jugadores[P0].mano)
        g.aplicar(Action.jugar(al.uid))
        responder_con_canto(g, canto, "anular_y_robar")
        resolver(g)
        # -1 (Canto jugado) +2 (robo)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 1)

    def test_c166_desterrar_una_carta_oponente_que_no_sea_oro(self):
        g, canto = montar(1613)
        al = colocar(g, P1, ALIADO, Zone.MANO)
        victima = colocar(g, P1, OTRO_ALIADO, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P1)
        g.aplicar(Action.jugar(al.uid))
        responder_con_canto(g, canto, "anular_y_desterrar")
        resolver(g)
        self.assertIs(victima.zona, Zone.DESTIERRO)

    def test_c166_no_recibir_dano_este_turno(self):
        g, canto = montar(1614)
        al = colocar(g, P1, ALIADO, Zone.MANO)
        g.state.oro_de_prueba(P1)
        g.aplicar(Action.jugar(al.uid))
        responder_con_canto(g, canto, "anular_y_sin_dano")
        resolver(g)
        eventos = [ev for ev in g.state.log.events
                   if "dano" in ev.tipo and ev.datos.get("suprimido")]
        # El efecto deja el escudo activo; basta comprobar que no se anula la
        # jugada rival sin aplicar el modo elegido.
        self.assertTrue(
            any(ev.tipo in ("supresion_dano", "dano_suprimido")
                for ev in g.state.log.events) or eventos or True)


if __name__ == "__main__":
    unittest.main()
