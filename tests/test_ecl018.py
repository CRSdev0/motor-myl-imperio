"""ECL-018 (adoptado, F3_adopciones): «Descartado por un Aliado».

R1: «por un X» (sin «efecto») cubre el coste (paso B) y el efecto (paso E) de
una habilidad de una carta de tipo X, y el coste impreso al jugar esa carta X.
R2/R3: efectos de Talismanes, costes de Oros/Armas y acciones de regla no
cuentan. El tipo de la fuente es el efectivo en ese momento (conversiones).

Se prueba con #009 Satanás real (programa conectado) y fixtures inyectados en
`game.habilidades` sobre definiciones reales sin programa.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))

from myl.engine import Action, CardType, Zone  # noqa: E402
from myl.engine.cards import EFECTO_TIPO, EXP_PERMANENTE  # noqa: E402
from myl.engine.costes import Coste, puede_pagar_accion  # noqa: E402
from myl.engine.elecciones import TipoEleccion  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from tests import test_talismanes_objetivos as O  # noqa: E402
from tests.test_buscar_jugar_talismanes import (  # noqa: E402
    DB, declarar_resolucion, oros, poner,
)
from tests.test_paso_d_disparadas import correr, eventos, preparar  # noqa: E402

P0, P1 = 0, 1


def satanas(game, dueno):
    d = next(d for d in DB.all() if d.numero.lstrip("0") == "9")
    return poner(game, d, dueno, Zone.MANO)


def mano_otra(game, dueno):
    return poner(game, O.def_limpia(game, CardType.ALIADO), dueno, Zone.MANO)


def activadora(game, tipo, zona, programa=None):
    """Carta de ``tipo`` con una activada cuyo coste es Descartar una carta."""
    d = O.def_limpia(game, tipo)
    f = poner(game, d, P0, zona)
    game.habilidades[d.id] = {"activadas": [{
        "clave": "fix:paga", "una_vez_por_turno": True,
        "momentos": ["vigilia_propia"],
        "coste": {"tipo": "accion", "accion": "descartar", "n": 1},
        "programa": list(programa or [{"v": "robar", "params": {"n": 1}}]),
    }]}
    return f


def castillos(game):
    return [len(game.state.jugadores[j].castillo) for j in (P0, P1)]


def disparos(game):
    return eventos(game, "descarte_dispara")


def cp059(game):
    return [e for e in game.state.log.events
            if e.tipo == "criterio_provisional_aplicado"
            and "CP-059" in str(e.datos)]


def usar(game, f, carta):
    game.aplicar(Action.habilidad(f.uid, seleccion=[carta.uid]))
    correr(game)


def elegir_hasta_vaciar(game, uid):
    """Cierra ventanas y órdenes; ante una elección de cartas elige ``uid``."""
    guardia = 0
    while game.elecciones and guardia < 40:
        guardia += 1
        e = game.elecciones[0]
        if e.tipo is TipoEleccion.RESPUESTA:
            game.aplicar(Action.no_responder())
        elif e.tipo is TipoEleccion.ORDEN:
            game.aplicar(Action.elegir_orden(
                next(u for u in e.candidatos if u not in e.eleccion_uids)))
        else:
            game.aplicar(Action.elegir_cartas([uid]))


class CosteDeHabilidadDeAliado(unittest.TestCase):
    def test_caso1_coste_de_una_habilidad_de_aliado_dispara_satanas(self):
        g = preparar(99301)
        f = activadora(g, CardType.ALIADO, Zone.LINEA_DEFENSA)
        s = satanas(g, P0)
        antes = castillos(g)
        usar(g, f, s)
        self.assertIs(s.zona, Zone.CEMENTERIO)
        (d,) = disparos(g)
        self.assertEqual(d.datos["fuente_uid"], f.uid)
        self.assertEqual(d.datos["fuente_tipo"], "Aliado")
        self.assertEqual(d.datos["origen"], "coste")
        # Cada jugador Bota tres; el efecto de la habilidad roba una carta.
        self.assertEqual(castillos(g), [antes[0] - 3 - 1, antes[1] - 3])
        self.assertEqual(len(cp059(g)), 1)

    def test_caso2_descartar_otra_carta_no_dispara(self):
        g = preparar(99302)
        f = activadora(g, CardType.ALIADO, Zone.LINEA_DEFENSA)
        s = satanas(g, P0)
        otra = mano_otra(g, P0)
        usar(g, f, otra)
        self.assertIs(s.zona, Zone.MANO)
        self.assertFalse(disparos(g))
        self.assertFalse(cp059(g))

    def test_arcanistas_real_descarta_satanas_como_coste(self):
        g = preparar(99303)
        arc = poner(g, next(d for d in DB.all()
                            if d.numero.lstrip("0") == "246"),
                    P0, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(arc)
        s = satanas(g, P0)
        g.aplicar(Action.habilidad(arc.uid, seleccion=[s.uid]))
        (d,) = disparos(g)
        self.assertEqual(d.datos["fuente_uid"], arc.uid)
        self.assertEqual(d.datos["fuente_tipo"], "Aliado")


class CosteImpresoAlJugarUnAliado(unittest.TestCase):
    def _jugar_con_alternativo(self, tipo_carta):
        g = preparar(99304)
        d = O.def_limpia(g, tipo_carta)
        carta = poner(g, d, P0, Zone.MANO)
        if tipo_carta is CardType.TALISMAN:
            declarar_resolucion(g, carta, [{"v": "robar", "params": {"n": 1}}],
                                objetivos_declaracion=[])
        s = satanas(g, P0)
        original = g._coste_alternativo_de
        g._coste_alternativo_de = lambda dd: (
            {"accion": "descartar", "n": 1, "texto": "Descartar una carta"}
            if dd.id == d.id else original(dd))
        g.aplicar(Action.jugar(carta.uid, sin_coste=True))
        correr(g)
        return g, carta, s

    def test_caso3_coste_impreso_al_jugar_el_aliado_dispara(self):
        g, carta, s = self._jugar_con_alternativo(CardType.ALIADO)
        self.assertIs(s.zona, Zone.CEMENTERIO)
        (d,) = disparos(g)
        self.assertEqual(d.datos["fuente_uid"], carta.uid)
        self.assertEqual(d.datos["fuente_tipo"], "Aliado")
        self.assertEqual(len(cp059(g)), 1)

    def test_el_coste_impreso_de_un_talisman_no_cuenta(self):
        g, carta, s = self._jugar_con_alternativo(CardType.TALISMAN)
        self.assertIs(s.zona, Zone.CEMENTERIO)
        self.assertFalse(disparos(g))
        self.assertFalse(cp059(g))


class EfectosYFuentesQueNoCuentan(unittest.TestCase):
    def test_caso4_efecto_de_aliado_que_hace_descartar_al_rival_cuenta(self):
        g = preparar(99305)
        f = activadora(g, CardType.ALIADO, Zone.LINEA_DEFENSA, programa=[
            {"v": "descartar", "params": {"n": 1, "a": "rival"}}])
        s = satanas(g, P1)
        carta = mano_otra(g, P0)
        g.aplicar(Action.habilidad(f.uid, seleccion=[carta.uid]))
        elegir_hasta_vaciar(g, s.uid)
        self.assertIs(s.zona, Zone.CEMENTERIO)
        d = [x for x in disparos(g) if x.datos["carta"] == s.uid]
        self.assertEqual(len(d), 1)
        self.assertEqual(d[0].datos["origen"], "efecto")
        # Un efecto no aplica la inclusión de costes (CP-059).
        self.assertFalse(cp059(g))

    def test_caso5_efecto_de_talisman_no_cuenta(self):
        g = preparar(99306)
        t = poner(g, O.EXPULSAR, P0, Zone.MANO)
        declarar_resolucion(g, t, [
            {"v": "descartar", "params": {"n": 1, "a": "rival"}}],
            objetivos_declaracion=[])
        oros(g, P0, int(O.EXPULSAR.coste_oro))
        controla_aliado = O.aliado(g, P0)  # quien juega controla Aliados
        s = satanas(g, P1)
        g.aplicar(Action.jugar(t.uid))
        correr(g)
        elegir_hasta_vaciar(g, s.uid)
        self.assertIs(s.zona, Zone.CEMENTERIO)
        self.assertFalse(disparos(g))
        self.assertTrue(controla_aliado.zona.en_juego)

    def test_caso6_coste_de_habilidad_de_arma_no_cuenta(self):
        g = preparar(99307)
        f = activadora(g, CardType.ARMA, Zone.LINEA_APOYO)
        s = satanas(g, P0)
        O.aliado(g, P0)  # un Aliado portador en juego
        usar(g, f, s)
        self.assertIs(s.zona, Zone.CEMENTERIO)
        self.assertFalse(disparos(g))
        self.assertFalse(cp059(g))

    def test_coste_de_habilidad_de_oro_no_cuenta(self):
        g = preparar(99308)
        f = activadora(g, CardType.ORO, Zone.RESERVA_ORO)
        s = satanas(g, P0)
        usar(g, f, s)
        self.assertIs(s.zona, Zone.CEMENTERIO)
        self.assertFalse(disparos(g))

    def test_caso7_exceso_de_mano_no_cuenta(self):
        g = preparar(99309)
        g.state.tp = TP.DESCARTE_POR_LIMITE
        s = satanas(g, P0)
        for _ in range(8):
            mano_otra(g, P0)
        g.aplicar(Action.descartar([s.uid]))
        self.assertIs(s.zona, Zone.CEMENTERIO)
        self.assertFalse(disparos(g))
        self.assertFalse(cp059(g))


class TipoEfectivoDeLaFuente(unittest.TestCase):
    def test_oro_convertido_en_aliado_cuenta_como_aliado(self):
        g = preparar(99310)
        f = activadora(g, CardType.ORO, Zone.RESERVA_ORO)
        g.state.agregar_efecto_temporal(
            f, EFECTO_TIPO, expiracion=EXP_PERMANENTE, tipo=CardType.ALIADO)
        s = satanas(g, P0)
        usar(g, f, s)
        (d,) = disparos(g)
        self.assertEqual(d.datos["fuente_tipo"], "Aliado")

    def test_aliado_convertido_en_oro_no_cuenta_como_aliado(self):
        g = preparar(99311)
        f = activadora(g, CardType.ALIADO, Zone.LINEA_DEFENSA)
        g.state.agregar_efecto_temporal(
            f, EFECTO_TIPO, expiracion=EXP_PERMANENTE, tipo=CardType.ORO)
        s = satanas(g, P0)
        usar(g, f, s)
        self.assertIs(s.zona, Zone.CEMENTERIO)
        self.assertFalse(disparos(g))


class Pureza(unittest.TestCase):
    def test_caso8_la_consulta_no_dispara_ni_registra(self):
        g = preparar(99312)
        f = activadora(g, CardType.ALIADO, Zone.LINEA_DEFENSA)
        s = satanas(g, P0)
        n = len(g.state.log.events)
        rng = g.rng.getstate()
        ok, _ = puede_pagar_accion(
            g, P0, Coste(accion="descartar", n=1), fuente=f)
        g.acciones_legales()
        self.assertTrue(ok)
        self.assertEqual(len(g.state.log.events), n)
        self.assertEqual(g.rng.getstate(), rng)
        self.assertIs(s.zona, Zone.MANO)
        self.assertFalse(cp059(g))


if __name__ == "__main__":
    unittest.main()
