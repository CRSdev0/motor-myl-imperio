"""F1 Etapa 1: jugar Talismanes ordinarios sin objetivos desde la Mano.

Los fixtures de `game.habilidades[def_id]["resolucion_talisman"]` se inyectan
sobre definiciones reales (#169 Primer Sello u otro Talismán): no se amplía el
catálogo ni se toca `completo_carta`.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))

from auditar_partidas import Auditor  # noqa: E402
from myl.engine import Action, ActionType, CardType, GameError, Zone  # noqa: E402
from myl.engine.efectos import EFECTOS  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from tests.test_buscar_jugar_talismanes import (  # noqa: E402
    DB, buscar_jugar, declarar_resolucion, definicion, nueva, oros, poner,
)


def preparar(seed: int):
    game = nueva(seed)
    game.state.activo = 0
    game.state.inactivo = 1
    game.state.turno_de = 0
    for dueno in (0, 1):
        for _ in range(12):
            poner(game, definicion(CardType.ALIADO), dueno, Zone.CASTILLO)
    return game


def primer_sello():
    return next(d for d in DB.all() if d.nombre == "Primer Sello"
                and d.tipo is CardType.TALISMAN)


def talisman_en_mano(game, programa=None, *, owner=0, pagar=True, **extra):
    d = primer_sello()
    t = poner(game, d, owner, Zone.MANO)
    declarar_resolucion(
        game, t, programa or [{"v": "robar", "params": {"n": 1}}], **extra,
    )
    if pagar:
        oros(game, owner, int(d.coste_oro or 0))
    return t


def foto(game):
    st = game.state
    return (
        tuple((j.indice, z, tuple(c.uid for c in j.zona(z)))
              for j in st.jugadores for z in Zone),
        len(st.log), tuple(game.elecciones), game.rng.getstate(),
        tuple(j.jugadas_este_turno for j in st.jugadores),
    )


def jugables(game):
    return [a for a in game.acciones_legales()
            if a.tipo is ActionType.JUGAR_CARTA]


def _abortar(game, jugador, **_):
    return {"abortar": True, "motivo": "aborto sintético F1"}


class OfertaDeTalismanes(unittest.TestCase):
    def test_se_ofrece_con_resolucion_valida_y_coste_pagable(self):
        game = preparar(79001)
        t = talisman_en_mano(game)
        self.assertIn(Action.jugar(t.uid), jugables(game))

    def test_no_se_ofrece_sin_resolucion_talisman(self):
        game = preparar(79002)
        t = poner(game, primer_sello(), 0, Zone.MANO)
        oros(game, 0, int(primer_sello().coste_oro or 0))
        game.habilidades.pop(t.def_id, None)
        self.assertEqual(jugables(game), [])

    def test_no_se_ofrece_si_el_coste_no_es_pagable(self):
        game = preparar(79003)
        talisman_en_mano(game, pagar=False)
        self.assertEqual(jugables(game), [])

    def test_no_se_ofrece_con_objetivos_o_programa_vacio(self):
        game = preparar(79004)
        t = talisman_en_mano(game, objetivos_declaracion=[{
            "clave": "o1", "clase": "aliado", "zonas": ["en_juego"]}])
        self.assertEqual(jugables(game), [])
        declarar_resolucion(game, t, [])
        self.assertEqual(jugables(game), [])

    def test_no_se_ofrece_fuera_de_vigilia_libre(self):
        game = preparar(79005)
        t = talisman_en_mano(game)
        game.state.tp = TP.PONER_ORO
        self.assertNotIn(Action.jugar(t.uid), [
            a for a in game.acciones_legales()
            if a.tipo is ActionType.JUGAR_CARTA])
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.MANO)


class JugarDesdeMano(unittest.TestCase):
    def test_resuelve_cierra_al_cementerio_sin_etb(self):
        game = preparar(79010)
        # El ETB declarado en la misma carta NO debe dispararse: un Talismán
        # no entra al juego.
        t = talisman_en_mano(game, [{"v": "robar", "params": {"n": 1}}])
        game.habilidades[t.def_id]["programa"] = [{
            "evento": "etb", "clave": "fixture:etb_no_debe_correr",
            "op": "secuencia", "pasos": [{"v": "robar", "params": {"n": 4}}],
        }]
        mano_antes = len(game.state.jugadores[0].mano)
        game.aplicar(Action.jugar(t.uid))
        p = game.state.jugadores[0]
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertIn(t, p.cementerio)
        self.assertFalse(t.jugandose)
        # -1 (la carta jugada) +1 (robar 1); sin ETB (+4)
        self.assertEqual(len(p.mano), mano_antes - 1 + 1)
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 1)
        cj = game.state.log.of_type("carta_jugada")[0]
        self.assertEqual(cj.datos["tipo_carta"], CardType.TALISMAN.value)
        self.assertTrue(cj.datos["resolucion_completa"])
        self.assertEqual(
            [e.datos.get("razon") for e in game.state.log.of_type("mover")
             if e.datos.get("carta") == t.uid][-1:], ["talisman_resuelto"])
        self.assertEqual(len(p.oro_pagado),
                         int(primer_sello().coste_oro or 0))

    def test_destino_final_destierro(self):
        game = preparar(79011)
        t = talisman_en_mano(game, destino_final="destierro")
        game.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.DESTIERRO)

    def test_destino_final_del_duenio_si_lo_juega_otro_controlador_mano_propia(self):
        game = preparar(79012)
        t = talisman_en_mano(game)
        game.aplicar(Action.jugar(t.uid))
        self.assertIn(t, game.state.jugadores[t.owner].cementerio)

    def test_permanece_en_mano_jugandose_y_no_es_candidata_mientras_resuelve(self):
        game = preparar(79013)
        a = poner(game, definicion(CardType.ALIADO), 0, Zone.MANO)
        b = poner(game, definicion(CardType.ALIADO), 0, Zone.MANO)
        t = talisman_en_mano(game, [{"v": "descartar", "params": {"n": 1}}])
        game.aplicar(Action.jugar(t.uid))
        self.assertEqual(len(game.elecciones), 1)
        pend = game.elecciones[0]
        # la carta sigue físicamente en la Mano, protegida
        self.assertIs(t.zona, Zone.MANO)
        self.assertTrue(t.jugandose)
        self.assertNotIn(t.uid, pend.candidatos)
        self.assertEqual(set(pend.candidatos) & {a.uid, b.uid},
                         set(pend.candidatos))
        self.assertTrue(set(pend.candidatos) >= {a.uid, b.uid} - {t.uid})
        game.aplicar(Action.elegir_cartas([a.uid]))
        self.assertFalse(game.elecciones)
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertFalse(t.jugandose)

    def test_aborto_de_efecto_igual_cuenta_y_va_al_cementerio(self):
        EFECTOS["_f1_abortar"] = _abortar
        try:
            game = preparar(79014)
            t = talisman_en_mano(game, [{"v": "_f1_abortar", "params": {}}])
            game.aplicar(Action.jugar(t.uid))
        finally:
            EFECTOS.pop("_f1_abortar", None)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertFalse(t.jugandose)
        self.assertEqual(game.state.jugadores[0].jugadas_este_turno, 1)

    def test_pago_rechazado_no_muta_estado_log_ni_rng(self):
        game = preparar(79015)
        t = talisman_en_mano(game, pagar=False)
        antes = foto(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(t.uid))
        self.assertEqual(foto(game), antes)
        self.assertIs(t.zona, Zone.MANO)
        self.assertFalse(t.jugandose)
        self.assertEqual(game.state.log.of_type("jugada_declarada"), [])

    def test_rechazos_previos_no_mutan(self):
        game = preparar(79016)
        sin_decl = poner(game, primer_sello(), 0, Zone.MANO)
        game.habilidades.pop(sin_decl.def_id, None)
        oros(game, 0, 3)
        antes = foto(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(sin_decl.uid))
        self.assertEqual(foto(game), antes)

    def test_autorizacion_de_efecto_abre_la_mano_ecl026_p3(self):
        # ECL-026 P3 (cambio estructural autorizado): un efecto que nombra la
        # Mano (`jugar` con `origen: mano`, Miguel) SI puede jugar un Talisman
        # desde la Mano. La jugada ordinaria no cambia (tests vecinos).
        game = preparar(79017)
        t = talisman_en_mano(game)
        antes = foto(game)
        resolucion = game._validar_resolucion_talisman(
            t, 0, Zone.MANO, autorizado_por_efecto=True)
        self.assertIn("programa", resolucion)
        self.assertEqual(foto(game), antes)

    def test_el_rival_no_juega_un_talisman_de_la_mano_en_mi_turno(self):
        game = preparar(79018)
        t = talisman_en_mano(game, owner=1)
        antes = foto(game)
        with self.assertRaises(GameError):
            game._jugar_carta(1, t.uid, None)
        self.assertEqual(foto(game), antes)

    def test_buscar_jugar_desde_castillo_sigue_igual(self):
        game = preparar(79019)
        d = primer_sello()
        t = poner(game, d, 0, Zone.CASTILLO)
        poner(game, definicion(CardType.ALIADO), 0, Zone.CASTILLO)
        declarar_resolucion(game, t, [{"v": "robar", "params": {"n": 1}}])
        oros(game, 0, int(d.coste_oro or 0))
        buscar_jugar(game, 0, t)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertEqual(len(game.state.log.of_type("carta_jugada_declarada")), 1)


class EventoYContador(unittest.TestCase):
    def test_jugada_declarada_publico_con_carta_y_origen(self):
        game = preparar(79020)
        t = talisman_en_mano(game)
        game.aplicar(Action.jugar(t.uid))
        evs = game.state.log.of_type("jugada_declarada")
        self.assertEqual(len(evs), 1)
        ev = evs[0]
        self.assertEqual(ev.datos["carta"], t.uid)
        self.assertEqual(ev.datos["origen"], Zone.MANO.value)
        self.assertIsNone(ev.destinatarios_privados)
        tipos = [e.tipo for e in game.state.log.events]
        self.assertLess(tipos.index("jugada_declarada"),
                        tipos.index("carta_jugada"))

    def test_contador_cuenta_desde_el_paso_b_y_para_todas_las_jugadas(self):
        game = preparar(79021)
        p = game.state.jugadores[0]
        self.assertEqual(p.jugadas_este_turno, 0)
        t = talisman_en_mano(game)
        game.aplicar(Action.jugar(t.uid))
        self.assertEqual(p.jugadas_este_turno, 1)
        t2 = talisman_en_mano(game)
        game.aplicar(Action.jugar(t2.uid))
        self.assertEqual(p.jugadas_este_turno, 2)
        d = definicion(CardType.ALIADO)
        a = poner(game, d, 0, Zone.MANO)
        if not game.habilidades.get(d.id):
            oros(game, 0, int(d.coste_oro or 0))
            game.aplicar(Action.jugar(a.uid))
            self.assertEqual(p.jugadas_este_turno, 3)
        self.assertEqual(game.state.jugadores[1].jugadas_este_turno, 0)

    def test_un_pago_rechazado_no_cuenta(self):
        game = preparar(79022)
        t = talisman_en_mano(game, pagar=False)
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(t.uid))
        self.assertEqual(game.state.jugadores[0].jugadas_este_turno, 0)

    def test_se_reinicia_al_empezar_el_turno_propio(self):
        game = preparar(79023)
        t = talisman_en_mano(game)
        game.aplicar(Action.jugar(t.uid))
        p0 = game.state.jugadores[0]
        self.assertEqual(p0.jugadas_este_turno, 1)
        turno0 = game.state.turno

        def avanzar_hasta(turno):
            for _ in range(500):
                if game.state.turno >= turno:
                    return
                game.auto_avanzar()
                acc = game.acciones_legales()
                pref = [a for a in acc if a.tipo in (
                    ActionType.OMITIR_BATALLA, ActionType.CERRAR_VENTANA_ORO)]
                game.aplicar((pref or acc)[0])
            self.fail("no avanzó el turno")

        avanzar_hasta(turno0 + 1)
        # empieza el turno del rival: su contador es 0 y el mío se conserva
        self.assertEqual(game.state.jugadores[1].jugadas_este_turno, 0)
        self.assertEqual(p0.jugadas_este_turno, 1)
        avanzar_hasta(turno0 + 2)
        self.assertEqual(p0.jugadas_este_turno, 0)


class AuditorR20(unittest.TestCase):
    def test_el_auditor_acepta_un_talisman_jugado_que_va_al_cementerio(self):
        game = preparar(79030)
        t = talisman_en_mano(game)
        game.aplicar(Action.jugar(t.uid))
        a = Auditor()
        a.revisar(list(game.state.log.events))
        self.assertEqual([h for h in a.hallazgos if h.regla == "R20"], [])

    def test_el_auditor_marca_un_talisman_que_queda_en_juego(self):
        game = preparar(79031)
        t = talisman_en_mano(game)
        game.aplicar(Action.jugar(t.uid))
        eventos = list(game.state.log.events)
        for e in eventos:
            if e.tipo == "mover" and e.datos.get("carta") == t.uid:
                e.datos["a"] = Zone.LINEA_APOYO.value
        a = Auditor()
        a.revisar(eventos)
        self.assertTrue([h for h in a.hallazgos if h.regla == "R20"])


if __name__ == "__main__":
    unittest.main()
