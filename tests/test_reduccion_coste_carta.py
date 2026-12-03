"""Nucleo: reduccion B1 por copia `reducir_coste_jugar` (#1193).

El efecto vive en la copia (`cards.EFECTO_REDUCCION_JUGAR`), lo lee
`Game.coste_efectivo` y se combina con las demas reducciones B1 por el MENOR
de los minimos concurrentes (CP-088). Tambien cubre `conceder_keyword` con
`carta: {"paso": ...}` sobre el registro de un paso previo.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    TP, Zone, colocar_dracula, partida_dracula, relleno_dracula,
)
from myl.engine import efectos as E  # noqa: E402
from myl.engine.cards import tiene_exhumar  # noqa: E402

P0 = 0
TAL_2 = 1101
TAL_1 = 1012
TAL_0 = 1232
TAL_3 = 1100


def montar(seed, numero=TAL_2):
    g = partida_dracula(seed)
    relleno_dracula(g, P0, Zone.CASTILLO, 6)
    t = colocar_dracula(g, P0, numero, Zone.MANO)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = 1
    g.state.tp = TP.VIGILIA_LIBRE
    return g, t


class ReduccionCosteJugar(unittest.TestCase):
    def test_instala_y_reduce_el_coste(self):
        g, t = montar(1039101)
        self.assertEqual(g.coste_efectivo(t), 2)
        self.assertEqual(
            E.reducir_coste_jugar(g, P0, carta=t.uid, n=1, minimo=1),
            [t.uid])
        self.assertEqual(g.coste_efectivo(t), 1)

    def test_respeta_el_minimo(self):
        g, t = montar(1039102, TAL_1)
        E.reducir_coste_jugar(g, P0, carta=t.uid, n=1, minimo=1)
        self.assertEqual(g.coste_efectivo(t), 1)
        g2, t2 = montar(1039103, TAL_0)
        E.reducir_coste_jugar(g2, P0, carta=t2.uid, n=1, minimo=1)
        self.assertEqual(g2.coste_efectivo(t2), 0)

    def test_caduca_al_final_del_turno(self):
        g, t = montar(1039104)
        E.reducir_coste_jugar(g, P0, carta=t.uid, n=1, minimo=1)
        self.assertEqual(g.coste_efectivo(t), 1)
        g.state.expirar_efectos_fin_turno()
        self.assertEqual(g.coste_efectivo(t), 2)

    def test_acumula_y_gana_el_menor_suelo(self):
        g, t = montar(1039105, TAL_3)
        E.reducir_coste_jugar(g, P0, carta=t.uid, n=2, minimo=1)
        self.assertEqual(g.coste_efectivo(t), 1)
        E.reducir_coste_jugar(g, P0, carta=t.uid, n=1, minimo=0)
        self.assertEqual(g.coste_efectivo(t), 0)

    def test_valida_parametros(self):
        g, t = montar(1039106)
        for kwargs in ({"n": 0}, {"n": True}, {"minimo": -1},
                       {"duracion": "raro"}):
            with self.assertRaises(E.ErrorDeEfecto):
                E.reducir_coste_jugar(g, P0, carta=t.uid, **kwargs)

    def test_no_toca_log_ni_rng(self):
        g, t = montar(1039107)
        E.reducir_coste_jugar(g, P0, carta=t.uid, n=1, minimo=1)
        antes = (len(g.st.log.events), g.rng.estado if hasattr(g.rng, "estado")
                 else repr(g.rng))
        g.coste_efectivo(t)
        despues = (len(g.st.log.events), g.rng.estado
                   if hasattr(g.rng, "estado") else repr(g.rng))
        self.assertEqual(antes, despues)

    def _registro(self, g, fuente, uid, de, a):
        E._registro_pasos(
            g, {"op": "registro_pasos", "accion": "abrir", "clave": "k"},
            P0, {"fuente": fuente})
        g._registros_pasos[(fuente.uid, "k")]["movs"].append({
            "uid": uid, "de": de, "a": a,
            "def_id": g._buscar_instancia(uid).def_id,
        })

    def test_conceder_keyword_acepta_referencia_de_paso(self):
        g, _ = montar(1039108)
        t = colocar_dracula(g, P0, TAL_2, Zone.CEMENTERIO)
        fuente = colocar_dracula(g, P0, TAL_1, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(fuente)
        self._registro(g, fuente, t.uid, Zone.CASTILLO.value,
                       Zone.CEMENTERIO.value)
        self.assertEqual(
            E.conceder_keyword(
                g, P0, keyword="exhumar",
                carta={"paso": "k", "de_zona": ["Castillo"],
                       "a_zona": ["Cementerio"]},
                duracion="turno", fuente=fuente),
            [t.uid])
        self.assertTrue(tiene_exhumar(t))

    def test_reducir_coste_acepta_referencia_de_paso(self):
        g, _ = montar(1039109)
        t = colocar_dracula(g, P0, TAL_2, Zone.CEMENTERIO)
        fuente = colocar_dracula(g, P0, TAL_1, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(fuente)
        self._registro(g, fuente, t.uid, Zone.CASTILLO.value,
                       Zone.CEMENTERIO.value)
        self.assertEqual(
            E.reducir_coste_jugar(
                g, P0, carta={"paso": "k", "de_zona": ["Castillo"],
                              "a_zona": ["Cementerio"]},
                n=1, minimo=1, fuente=fuente),
            [t.uid])
        self.assertEqual(g.coste_efectivo(t), 1)


if __name__ == "__main__":
    unittest.main()
