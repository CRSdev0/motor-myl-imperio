"""F4 lote K: #042 Septimo Sello (Talisman).

Texto impreso (DB): Â«No puede ser Anulado. Convierte un Oro y otra carta
oponente en cartas del mismo tipo, de Fuerza 0 y sin habilidad. Una carta que
controles gana Indestructible e Indesterrable. Roba dos cartas o tu oponente
Bota dos cartas por cada otro Sello que hayas jugado este turno.Â»

Decisiones conservadoras (AMB-172): Â«un OroÂ» sin calificador es de cualquier
jugador; Â«otra carta oponenteÂ» es una segunda carta no Oro del rival (asi no
se convierten dos Oros); Â«del mismo tipoÂ» = conserva el tipo (un Oro sigue
siendo Oro); la ultima clausula se repite por cada OTRO Sello del turno y con
cero no hace nada; el modo (Robar/Botar) se declara en el Paso A (CP-081).

Un test por clausula (``test_c042_*``).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ayudas_lote_k import (  # noqa: E402
    P0,
    P1,
    aliado,
    historial_jugada,
    jugar,
    montar,
    tiene,
)
from plantilla_cartas import (  # noqa: E402
    Action,
    CardType,
    PlantillaCartas,
    Zone,
    colocar,
)
from test_cartas_F3_convertir import oro_con_habilidad, sin_habilidad  # noqa: E402

from myl.engine import GameError  # noqa: E402
from myl.engine.keywords import KW_INDESTERRABLE, KW_INDESTRUCTIBLE  # noqa: E402


def escena(seed, *, sellos_previos=0, oro_propio=False):
    """Oro rival con habilidad + una carta rival no Oro + una carta propia."""
    g = montar(seed)
    el_oro = oro_con_habilidad(g, P1)
    otra = aliado(g, P1, 3)
    propia = aliado(g, P0, 2)
    if oro_propio:
        oro_con_habilidad(g, P0)
    for numero in ("061", "107")[:sellos_previos]:
        previo = colocar(g, P0, numero, Zone.CEMENTERIO)
        historial_jugada(g, P0, previo, "talisman")
    return g, el_oro, otra, propia


class SeptimoSello042(PlantillaCartas):
    def test_c042_entrada_completa(self):
        e = self.assert_entrada(42, completo_carta=True)
        self.assertEqual(e["inmunidades"], ["anular"])
        r = e["resolucion_talisman"]
        self.assertEqual(r["elige"], 1)
        self.assertEqual([m["id"] for m in r["modos_declaracion"]],
                         ["robar", "botar"])
        for modo in r["modos_declaracion"]:
            conversiones = [p["params"] for p in modo["programa"]
                            if p.get("v") == "convertir"]
            self.assertEqual(len(conversiones), 2)
            self.assertTrue(all(c["sin_habilidad"] for c in conversiones))
            self.assertEqual(conversiones[0]["a"], "mismo_tipo")
            self.assertEqual(conversiones[1]["fuerza"], 0)

    def test_c042_convierte_un_oro_en_oro_sin_habilidad(self):
        g, el_oro, *_ = escena(31001)
        self.assertFalse(sin_habilidad(g, el_oro))
        t = colocar(g, P0, 42, Zone.MANO)
        jugar(g, t, respuestas=["robar"])
        self.assertIs(g.state.tipo_efectivo(el_oro), CardType.ORO)
        self.assertTrue(sin_habilidad(g, el_oro))

    def test_c042_otra_carta_oponente_queda_con_fuerza_0(self):
        g, _, otra, propia = escena(31002)
        fuerza_impresa = g.fuerza_efectiva(otra)
        self.assertGreater(fuerza_impresa, 0)
        t = colocar(g, P0, 42, Zone.MANO)
        jugar(g, t, respuestas=["robar"])
        self.assertEqual(g.fuerza_efectiva(otra), 0)
        self.assertIs(g.state.tipo_efectivo(otra), CardType.ALIADO)
        self.assertFalse(sin_habilidad(g, propia))

    def test_c042_carta_propia_gana_indestructible_e_indesterrable(self):
        g, _, _, propia = escena(31003)
        self.assertFalse(tiene(propia, KW_INDESTRUCTIBLE))
        self.assertFalse(tiene(propia, KW_INDESTERRABLE))
        t = colocar(g, P0, 42, Zone.MANO)
        jugar(g, t, respuestas=["robar"])
        self.assertTrue(tiene(propia, KW_INDESTRUCTIBLE))
        self.assertTrue(tiene(propia, KW_INDESTERRABLE))

    def test_c042_keywords_concedidas_son_indefinidas(self):
        # CP-098: sin duracion expresa, la palabra clave concedida es
        # indefinida; el cierre del turno no la retira.
        g, _, _, propia = escena(31004)
        t = colocar(g, P0, 42, Zone.MANO)
        jugar(g, t, respuestas=["robar"])
        g._concluir_efectos_de_turno()
        self.assertTrue(tiene(propia, KW_INDESTRUCTIBLE))
        self.assertTrue(tiene(propia, KW_INDESTERRABLE))

    def test_c042_roba_dos_por_cada_otro_sello(self):
        for previos, esperadas in ((1, 2), (2, 4)):
            g, *_ = escena(31010 + previos,
                                             sellos_previos=previos)
            mano_antes = len(g.state.jugadores[P0].mano)
            t = colocar(g, P0, 42, Zone.MANO)
            jugar(g, t, respuestas=["robar"])
            # El Talisman entra en la Mano y sale al jugarse: no altera la
            # cuenta; solo suman las cartas robadas.
            self.assertEqual(len(g.state.jugadores[P0].mano),
                             mano_antes + esperadas,
                             f"{previos} Sello(s) previo(s)")

    def test_c042_sin_otros_sellos_no_roba(self):
        g, *_ = escena(31020, sellos_previos=0)
        mano_antes = len(g.state.jugadores[P0].mano)
        castillo_rival = len(g.state.jugadores[P1].castillo)
        t = colocar(g, P0, 42, Zone.MANO)
        jugar(g, t, respuestas=["robar"])
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes)
        self.assertEqual(len(g.state.jugadores[P1].castillo), castillo_rival)

    def test_c042_oponente_bota_dos_por_cada_otro_sello(self):
        g, *_ = escena(31030, sellos_previos=1)
        mano_antes = len(g.state.jugadores[P0].mano)
        castillo_antes = len(g.state.jugadores[P1].castillo)
        cementerio_antes = len(g.state.jugadores[P1].cementerio)
        t = colocar(g, P0, 42, Zone.MANO)
        jugar(g, t, respuestas=["botar"])
        self.assertEqual(len(g.state.jugadores[P1].castillo),
                         castillo_antes - 2)
        self.assertEqual(len(g.state.jugadores[P1].cementerio),
                         cementerio_antes + 2)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes)

    def test_c042_elige_el_modo_en_el_paso_a(self):
        g, *_ = escena(31040)
        t = colocar(g, P0, 42, Zone.MANO)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = __import__("myl.engine.timing", fromlist=["TP"]).TP.VIGILIA_LIBRE
        g.state.generar_oro_virtual(P0, 2)
        g.aplicar(Action.jugar(t.uid))
        self.assertTrue(g.elecciones)
        eleccion = g.elecciones[0]
        self.assertEqual(eleccion.tipo.value, "opcion")
        self.assertEqual(tuple(eleccion.opciones), ("robar", "botar"))
        g.aplicar(Action.elegir_opcion("botar"))
        self.assertFalse(g.elecciones)
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_c042_sin_oro_oponente_no_se_puede_jugar(self):
        # Invalido: la ranura del Oro es obligatoria (minimo 1).
        g = montar(31050)
        aliado(g, P1, 3)
        aliado(g, P0, 2)
        t = colocar(g, P0, 42, Zone.MANO)
        self.assertNotIn(Action.jugar(t.uid), g.acciones_legales(P0))
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.MANO)

    def test_c042_sin_otra_carta_oponente_no_se_puede_jugar(self):
        # Invalido: Â«otra carta oponenteÂ» es un segundo objetivo obligatorio.
        g = montar(31051)
        oro_con_habilidad(g, P1)
        aliado(g, P0, 2)
        t = colocar(g, P0, 42, Zone.MANO)
        self.assertNotIn(Action.jugar(t.uid), g.acciones_legales(P0))
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.MANO)


if __name__ == "__main__":
    unittest.main(verbosity=2)
