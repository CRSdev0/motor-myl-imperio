"""ECL-019 (adoptado 2026-10-12; Q1 y Q2 del usuario, Q3 del director):
objetivos en el Paso A.

* Q2 / CP-060: una disparada con una ranura de objetivos obligatoria en juego
  sin candidatas legales NO se utiliza (no abre Paso D, no aplica el resto, no
  paga el coste y no cuenta como usada). Se exceptúan «hasta» (``minimo`` 0) y
  las ranuras fuera del juego (en la medida de lo posible).
* Q1: #144 Magog (activada con parte con objetivo) no se ofrece sin Aliado
  legal; #124 Castiel declara su objetivo en el Paso A.
* Q3: la carta que el coste de la misma habilidad va a mover (#233 Miguel
  Grau, «Barajarlo») no puede ser su propio objetivo.
* Semyazza (#016/#031): el aviso CP-046 solo se emite si la opción tiene coste
  propio.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, CardType, GameError, Zone  # noqa: E402
from tests import test_talismanes_objetivos as O  # noqa: E402
from tests.test_buscar_jugar_talismanes import poner  # noqa: E402
from tests.test_paso_d_disparadas import (  # noqa: E402
    ROBAR, aliado_etb, correr, declaracion_etb, eventos, foto, jugar_aliado,
    ordenar, preparar, ventana,
)
from tests.test_u1_objetivos import SILENCIAR, avisos_cp060  # noqa: E402
import plantilla_cartas as PC  # noqa: E402

P0, P1 = 0, 1
DESTRUIR = {"v": "destruir", "params": {"carta": {"ref": "o1"}}}
BARAJAR = {"v": "barajar", "params": {"carta": {"ref": "o1"}}}


def _etb(game, ranura=None, *, clave="fix:etb", coste=None, pasos=None):
    decl = declaracion_etb(
        pasos or [SILENCIAR, ROBAR], clave, coste=coste,
        una_vez=coste is not None)
    decl["objetivos_declaracion"] = [ranura or O.ranura("o1")]
    return aliado_etb(game, P0, decl)


class DisparadaSinObjetivoNoSeUtiliza(unittest.TestCase):
    """Q2 (CP-060 reescrito)."""

    def test_no_abre_paso_d_ni_aplica_el_resto(self):
        game = preparar(98101, modo="siempre")
        fuente = _etb(game)
        jugar_aliado(game, fuente)
        self.assertIsNone(ventana(game))
        self.assertFalse(game.elecciones)
        self.assertEqual(eventos(game, "robar"), [])          # el resto, no
        self.assertEqual(eventos(game, "objetivos_declarados"), [])

    def test_no_paga_el_coste_ni_cuenta_como_usada(self):
        game = preparar(98102, modo="siempre")
        descartable = poner(game, O.def_limpia(game, CardType.ALIADO), P0,
                            Zone.MANO)
        fuente = _etb(
            game, coste={"tipo": "accion", "accion": "descartar", "n": 1},
            pasos=[{"op": "pagar_coste_disparador"}, SILENCIAR, ROBAR])
        jugar_aliado(game, fuente)
        self.assertIs(descartable.zona, Zone.MANO)            # nada pagado
        self.assertEqual(eventos(game, "robar"), [])
        identidad = game.state.identidad_copia(fuente)
        self.assertEqual(
            game._usos_disparador_en_copia(identidad, "fix:etb"), 0)

    def test_el_aviso_cp060_se_emite_una_vez_solo_auditoria(self):
        game = preparar(98103, modo="siempre")
        jugar_aliado(game, _etb(game))
        avisos = avisos_cp060(game)
        self.assertEqual(len(avisos), 1)
        self.assertEqual(avisos[0].datos["escenario"],
                         "DISPARADA-SIN-OBJETIVO-LEGAL-NO-SE-UTILIZA")
        for jugador in (P0, P1):
            self.assertFalse([e for e in game.eventos_para(jugador)
                              if "CP-060" in str(e)])

    def test_la_consulta_de_acciones_no_emite_el_aviso(self):
        game = preparar(98104, modo="siempre")
        _etb(game)
        game.acciones_legales(P0)
        self.assertEqual(avisos_cp060(game), [])

    def test_hasta_sin_candidatas_si_se_utiliza(self):
        game = preparar(98105, modo="siempre")
        jugar_aliado(game, _etb(game, O.ranura("o1", minimo=0)))
        correr(game)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(avisos_cp060(game), [])

    def test_ranura_fuera_del_juego_vacia_si_se_utiliza(self):
        game = preparar(98106, modo="siempre")
        ranura = O.ranura("o1", zonas=["cementerio"], de="cualquiera")
        jugar_aliado(game, _etb(game, ranura, pasos=[BARAJAR, ROBAR]))
        correr(game)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(avisos_cp060(game), [])

    def test_con_candidata_si_se_utiliza(self):
        game = preparar(98107, modo="siempre")
        O.aliado(game, P1, 1)
        jugar_aliado(game, _etb(game))
        correr(game)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(avisos_cp060(game), [])

    def test_la_segunda_del_bloque_no_se_utiliza_si_la_primera_quita_la_unica_candidata(self):
        game = preparar(98108, modo="siempre")
        objetivo = O.aliado(game, P1, 1)
        a = declaracion_etb([DESTRUIR], "fix:a")
        a["objetivos_declaracion"] = [O.ranura("o1")]
        b = declaracion_etb([SILENCIAR, ROBAR], "fix:b")
        b["objetivos_declaracion"] = [O.ranura("o1")]
        fuente = aliado_etb(game, P0, a, b)
        game.aplicar(Action.jugar(fuente.uid))
        # Paso D de la jugada del Aliado y orden del bloque (a primero).
        guardia = 0
        while game.elecciones and guardia < 40:
            guardia += 1
            e = game.elecciones[0]
            if e.tipo.value == "orden":
                ordenar(game, "fix:a", "fix:b")
            else:
                game.aplicar(Action.no_responder())
        self.assertIs(objetivo.zona, Zone.CEMENTERIO)          # a se utilizó
        self.assertEqual(eventos(game, "robar"), [])           # b, no
        self.assertEqual(len(avisos_cp060(game)), 1)


class MagogPasoA(unittest.TestCase):
    """Q1: #144 Magog, «puedes Destruir un Aliado ... y Robar»."""

    def _montar(self, seed):
        g = PC.partida(seed)
        g.primer_turno = False
        g.state.turno = 2
        for j in (0, 1):
            PC.relleno(g, j, Zone.CASTILLO, 14)
        magog = PC.colocar(g, 0, 144, Zone.LINEA_APOYO)
        return g, magog

    @staticmethod
    def _acciones(g, magog, indice=1):
        return [a for a in g.acciones_legales(0)
                if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == magog.uid
                and a.objetivo == indice]

    def test_c144_sin_aliado_legal_no_se_ofrece_y_la_consulta_es_pura(self):
        g, magog = self._montar(98201)
        antes = foto(g)
        self.assertEqual(self._acciones(g, magog), [])
        self.assertEqual(foto(g), antes)

    def test_c144_aliado_de_coste_4_no_es_objetivo_legal(self):
        from tests.test_cartas_F3_agrupar_exhumar import poner_aliado

        g, magog = self._montar(98202)
        poner_aliado(g, 1, 4)
        self.assertEqual(self._acciones(g, magog), [])

    def test_c144_un_aliado_propio_basta_y_se_destruye_y_se_roba(self):
        from tests.test_cartas_F3_agrupar_exhumar import (
            poner_aliado, responder)

        g, magog = self._montar(98203)
        propio = poner_aliado(g, 0, 2)
        mano = len(g.state.jugadores[0].mano)
        acc = self._acciones(g, magog)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        responder(g)
        self.assertIs(propio.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[0].mano), mano + 1)

    def test_c144_aliado_indestructible_se_ofrece_roba_y_sigue_en_juego(self):
        from myl.engine.keywords import KW_INDESTRUCTIBLE
        from tests.test_cartas_F3_agrupar_exhumar import (
            poner_aliado, responder)

        g, magog = self._montar(98204)
        solo = poner_aliado(g, 1, 3)
        solo.texto_flags |= KW_INDESTRUCTIBLE
        mano = len(g.state.jugadores[0].mano)
        acc = self._acciones(g, magog)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        responder(g)
        self.assertIs(solo.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[0].mano), mano + 1)

    def test_c144_el_objetivo_se_elige_en_el_paso_a_antes_de_usar_la_habilidad(self):
        from tests.test_cartas_F3_agrupar_exhumar import poner_aliado

        g, magog = self._montar(98205)
        a = poner_aliado(g, 1, 3)
        b = poner_aliado(g, 1, 2)
        g.aplicar(self._acciones(g, magog)[0])
        e = g.elecciones[0]
        self.assertTrue(e.clave.startswith("habilidad_objetivo:"))
        self.assertEqual(set(e.candidatos), {a.uid, b.uid})
        self.assertEqual(eventos(g, "habilidad_activada"), [])
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)


class GrauNoEsSuPropioObjetivo(unittest.TestCase):
    """Q3: #233 Miguel Grau; el coste «Barajarlo» la mueve en el Paso B."""

    def _montar(self, seed, otras):
        g = PC.partida(seed)
        PC.relleno(g, 0, Zone.CASTILLO, 3)
        grau = PC.colocar(g, 0, 233, Zone.LINEA_DEFENSA)
        baratas = []
        if otras:
            # Fixture barato SIN keywords (un Indestructible desplazado por el
            # crecimiento del catalogo cambiaria la seleccion del Paso A).
            for d in PC.candidatas_fixture(CardType.ALIADO, g=g):
                if len(baratas) >= otras:
                    break
                if d.texto_flags or (d.coste_oro or 0) > 2:
                    continue
                PC.neutralizar(g, d)
                baratas.append(
                    PC.colocar(g, 1, d.numero, Zone.LINEA_DEFENSA))
        return g, grau, baratas

    def _acciones(self, g, grau):
        return [a for a in g.acciones_legales(0)
                if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == grau.uid]

    def test_c233_sola_como_candidata_la_activada_no_se_ofrece(self):
        g, grau, _ = self._montar(98301, 0)
        # Fuera de juego solo queda ella: no hay otra carta de coste <= 2.
        for c in list(g.state.jugadores[1].linea_defensa):
            g.state.jugadores[1].linea_defensa.remove(c)
        self.assertEqual(self._acciones(g, grau), [])

    def test_c233_el_paso_a_no_ofrece_a_miguel_grau(self):
        g, grau, baratas = self._montar(98302, 2)
        self.assertEqual(len(baratas), 2)
        g.aplicar(self._acciones(g, grau)[0])
        e = g.elecciones[0]
        self.assertTrue(e.clave.startswith("habilidad_objetivo:"))
        self.assertNotIn(grau.uid, e.candidatos)
        self.assertTrue({c.uid for c in baratas} <= set(e.candidatos))
        self.assertIs(grau.zona, Zone.LINEA_DEFENSA)           # B aún no
        g.aplicar(Action.elegir_cartas((baratas[0].uid,)))
        self.assertIs(grau.zona, Zone.CASTILLO)                # Barajada
        self.assertIs(baratas[0].zona, Zone.CEMENTERIO)        # y E destruye

    def test_c233_elegir_a_miguel_grau_se_rechaza_sin_mutar(self):
        g, grau, baratas = self._montar(98303, 2)
        g.aplicar(self._acciones(g, grau)[0])
        antes = foto(g)
        with self.assertRaises(GameError):
            g.aplicar(Action.elegir_cartas((grau.uid,)))
        self.assertEqual(foto(g), antes)
        self.assertIs(grau.zona, Zone.LINEA_DEFENSA)


class CastielPasoA(unittest.TestCase):
    """Q1: #124 Castiel declara su objetivo en el Paso A (tras la declaración
    opcional); sin Aliado/carta oponente de coste 3 o menos no se utiliza."""

    def _jugar(self, g):
        from tests.test_cartas_F3_agrupar_exhumar import Castiel124

        return Castiel124._jugar(Castiel124(), g)

    def test_c124_etb_publica_el_objetivo_en_el_paso_a(self):
        from tests.test_cartas_F3_agrupar_exhumar import (
            declarar, montar_turno, poner_aliado)

        g = montar_turno(98501)
        ok1 = poner_aliado(g, 1, 2)
        ok2 = poner_aliado(g, 1, 3)
        self._jugar(g)
        declarar(g)
        e = g.elecciones[0]
        self.assertTrue(e.clave.startswith("habilidad_objetivo:"))
        self.assertEqual(set(e.candidatos), {ok1.uid, ok2.uid})
        g.aplicar(Action.elegir_cartas((ok2.uid,)))
        decl = eventos(g, "objetivos_declarados")
        self.assertEqual(decl[0].datos["objetivos"][0]["uid"], ok2.uid)
        self.assertIs(ok2.zona, Zone.CASTILLO)

    def test_c124_etb_sin_objetivo_legal_no_se_utiliza(self):
        from tests.test_cartas_F3_agrupar_exhumar import (
            montar_turno, poner_aliado)

        g = montar_turno(98502)
        poner_aliado(g, 1, 4)                       # coste 4: no es objetivo
        self._jugar(g)
        # Complemento (a): una opcional sin objetivo legal ni se ofrece.
        self.assertFalse(g.elecciones)
        self.assertEqual(len(avisos_cp060(g)), 1)
        self.assertEqual(eventos(g, "objetivos_declarados"), [])
        self.assertEqual(len(eventos(g, "disparada_no_utilizada")), 1)


class Cp046SoloConCostePropio(unittest.TestCase):
    """Las opciones sin coste propio (Semyazza) no emiten CP-046."""

    def _montar(self, n, seed):
        g = PC.partida(seed)
        g.primer_turno = False
        sem = PC.colocar(g, 0, n, Zone.LINEA_DEFENSA)
        return g, sem

    def _activar(self, g, sem, indice):
        acc = [a for a in g.acciones_legales(0)
               if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == sem.uid
               and a.objetivo == indice]
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])

    @staticmethod
    def _cp046(g):
        return [e for e in g.state.log.events
                if e.tipo == "criterio_provisional_aplicado"
                and e.datos.get("criterio") == "CP-046"]

    def test_c016_buscar_sin_coste_no_emite_cp046(self):
        g, sem = self._montar(16, 98401)
        al = PC.relleno(g, 0, Zone.CASTILLO, 3)
        self._activar(g, sem, 1)
        g.aplicar(Action.elegir_cartas((al[1].uid,)))
        self.assertEqual(self._cp046(g), [])

    def test_c031_barajar_sin_coste_no_emite_cp046(self):
        g, sem = self._montar(31, 98402)
        PC.relleno(g, 1, Zone.CASTILLO, 3)
        rival = PC.relleno(g, 1, Zone.LINEA_DEFENSA, 1)[0]
        self._activar(g, sem, 0)
        g.aplicar(Action.elegir_cartas((rival.uid,)))
        self.assertEqual(self._cp046(g), [])


if __name__ == "__main__":
    unittest.main()
