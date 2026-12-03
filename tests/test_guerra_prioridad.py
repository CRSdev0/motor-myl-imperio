"""F1 Etapa 2: Guerra de Talismanes con jugadas (ECL-004 Q2/Q4).

Cubre los casos de prueba 6-11 y 19-24 del dictamen ECL-004, adaptados a lo
implementable hoy (no hay Paso D ni `anular`: etapas 4-5). Los fixtures de
Talismanes (`resolucion_talisman`) y de habilidades activadas se inyectan en
`game.habilidades` sobre definiciones reales: no se amplía el catálogo, no se
toca `datos/programas_6b.json` ni `completo_carta`.

Contrato adoptado (F1_adopciones.md, «Contrato técnico adoptado»):
  - `st.activo == st.turno_de` durante toda la Guerra; la prioridad vive en
    `st.prioridad`.
  - Entrada: prioridad = defensor, pases = 0. Pasar: pases += 1; con 2 termina;
    si no, la prioridad pasa al rival.
  - Jugar/activar con prioridad: pases = 0; al cerrar por completo la jugada
    (aunque se suspendiera por elecciones) la prioridad pasa al rival de quien
    jugó.
  - `momentos` en una activada: sin `momentos` = Vigilia propia y Guerra
    (ECL-014 Q2 / CP-055).
  - `limite`: "por_turno" (por defecto) o "en_tu_turno" (controlador == dueño
    del turno).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plantilla_cartas import definicion_libre  # noqa: E402

from myl.engine import Action, ActionType, CardType, GameError, Zone  # noqa: E402
from myl.engine.efectos import EFECTOS  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from myl.engine.triggers import Disparador  # noqa: E402
from tests.test_buscar_jugar_talismanes import (  # noqa: E402
    DB, declarar_resolucion, definicion, nueva, oros, poner,
)

ATACANTE = 0
DEFENSOR = 1
_SIN = object()


def primer_sello():
    return next(d for d in DB.all() if d.nombre == "Primer Sello"
                and d.tipo is CardType.TALISMAN)


def preparar(seed: int):
    game = nueva(seed)
    st = game.state
    st.turno = max(2, st.turno)
    st.activo, st.inactivo, st.turno_de = ATACANTE, DEFENSOR, ATACANTE
    for dueno in (0, 1):
        for _ in range(12):
            poner(game, definicion(CardType.ALIADO), dueno, Zone.CASTILLO)
    return game


def entrar_en_guerra(game):
    game.state.tp = TP.INICIO_GUERRA_TALISMANES
    game._resolver_no_decision(TP.INICIO_GUERRA_TALISMANES)


def guerra(seed: int):
    """Partida con turno de P0 en la Guerra de Talismanes (entrada real)."""
    game = preparar(seed)
    entrar_en_guerra(game)
    return game


def talisman(game, owner, programa=None, *, pagar=True, **extra):
    d = primer_sello()
    t = poner(game, d, owner, Zone.MANO)
    declarar_resolucion(
        game, t, programa or [{"v": "robar", "params": {"n": 1}}], **extra)
    if pagar:
        oros(game, owner, int(d.coste_oro or 0))
    return t


def activada(game, fuente, *, momentos=_SIN, limite=_SIN, una_vez=True,
             programa=None, clave="fixture:guerra"):
    decl = {
        "clave": clave, "una_vez_por_turno": una_vez,
        "programa": list(programa or [{"v": "robar", "params": {"n": 1}}]),
    }
    if momentos is not _SIN:
        decl["momentos"] = momentos
    if limite is not _SIN:
        decl["limite"] = limite
    game.habilidades[fuente.def_id] = {"activadas": [decl]}
    return decl


def fuente_en_juego(game, jugador, tipo=CardType.TOTEM):
    zona = Zone.LINEA_APOYO if tipo is CardType.TOTEM else Zone.LINEA_DEFENSA
    d = definicion_libre(game, tipo)
    return poner(game, d, jugador, zona)


def pasar(game):
    game.aplicar(Action.pasar())


def foto(game):
    st = game.state
    return (
        tuple((j.indice, z, tuple((c.uid, c.jugandose) for c in j.zona(z)))
              for j in st.jugadores for z in Zone),
        len(st.log), tuple(game.elecciones), game.rng.getstate(),
        st.rng.getstate(), st.tp, st.turno_de, st.activo, st.prioridad,
        st.pases_consecutivos,
        tuple(tuple(sorted(c.habilidades_usadas.items()))
              for j in st.jugadores for z in Zone for c in j.zona(z)),
    )


def acciones(game, tipo, jugador=None):
    return [a for a in game.acciones_legales(jugador) if a.tipo is tipo]


def activables(game):
    return [a.uid for a in acciones(game, ActionType.ACTIVAR_HABILIDAD)]


class EntradaYPases(unittest.TestCase):
    # ECL-004 caso 6
    def test_entrada_prioridad_defensor_pases_cero_activo_es_el_turno(self):
        game = guerra(81001)
        st = game.state
        self.assertIs(st.tp, TP.GUERRA_TALISMANES)
        self.assertEqual(game.quien_decide(), DEFENSOR)
        self.assertEqual(st.prioridad, DEFENSOR)
        self.assertEqual(st.pases_consecutivos, 0)
        self.assertEqual(st.activo, st.turno_de)
        self.assertEqual(st.turno_de, ATACANTE)
        self.assertEqual(st.inactivo, DEFENSOR)

    # caso 7
    def test_dos_pases_cierran_la_guerra(self):
        game = guerra(81002)
        st = game.state
        pasar(game)
        self.assertFalse(st.guerra_terminada)
        self.assertEqual(st.prioridad, ATACANTE)
        self.assertEqual(game.quien_decide(), ATACANTE)
        self.assertEqual(st.activo, ATACANTE)
        pasar(game)
        self.assertTrue(st.guerra_terminada)
        self.assertIs(st.tp, TP.INICIO_ASIGNACION_DANO)
        self.assertEqual(st.activo, st.turno_de)

    def test_log_de_pasar_identifica_a_quien_tenia_la_prioridad(self):
        game = guerra(81003)
        pasar(game)
        ev = game.state.log.of_type("pasar_prioridad")[0]
        self.assertEqual(ev.jugador, DEFENSOR)
        self.assertEqual(ev.datos["pases"], 1)

    def test_solo_quien_tiene_la_prioridad_tiene_acciones(self):
        game = guerra(81004)
        self.assertEqual(game.acciones_legales(ATACANTE), [])
        self.assertTrue(game.acciones_legales(DEFENSOR))
        with self.assertRaises(GameError):
            game._jugar_carta(ATACANTE, talisman(game, ATACANTE).uid, None)


class JugarConPrioridad(unittest.TestCase):
    # caso 20
    def test_el_defensor_con_prioridad_puede_jugar_un_talisman(self):
        game = guerra(81010)
        t = talisman(game, DEFENSOR)
        self.assertIn(Action.jugar(t.uid),
                      acciones(game, ActionType.JUGAR_CARTA))
        t_atq = talisman(game, ATACANTE)
        self.assertEqual(game.acciones_legales(ATACANTE), [])
        self.assertNotIn(Action.jugar(t_atq.uid),
                         acciones(game, ActionType.JUGAR_CARTA))

    def test_aliados_no_se_ofrecen_ni_se_juegan_en_la_guerra(self):
        game = guerra(81011)
        d = definicion(CardType.ALIADO)
        a = poner(game, d, DEFENSOR, Zone.MANO)
        oros(game, DEFENSOR, int(d.coste_oro or 0))
        self.assertNotIn(Action.jugar(a.uid),
                         acciones(game, ActionType.JUGAR_CARTA))
        antes = foto(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(a.uid))
        self.assertEqual(foto(game), antes)

    # caso 8
    def test_jugar_reinicia_pases_cede_la_prioridad_y_dos_pases_cierran(self):
        game = guerra(81012)
        st = game.state
        t = talisman(game, DEFENSOR)
        game.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertEqual(st.pases_consecutivos, 0)
        self.assertEqual(st.prioridad, ATACANTE)
        self.assertEqual(st.activo, ATACANTE)
        self.assertIs(st.tp, TP.GUERRA_TALISMANES)
        pasar(game)                       # atacante: 1
        self.assertEqual(st.pases_consecutivos, 1)
        self.assertFalse(st.guerra_terminada)
        self.assertEqual(game.quien_decide(), DEFENSOR)
        pasar(game)                       # defensor: 2
        self.assertTrue(st.guerra_terminada)

    # caso 9
    def test_quien_paso_puede_volver_a_actuar_al_recuperar_la_prioridad(self):
        game = guerra(81013)
        st = game.state
        pasar(game)                                   # defensor pasa (1)
        t = talisman(game, ATACANTE)
        game.aplicar(Action.jugar(t.uid))             # atacante juega (0)
        self.assertEqual(st.pases_consecutivos, 0)
        self.assertEqual(st.prioridad, DEFENSOR)
        t2 = talisman(game, DEFENSOR)
        self.assertIn(Action.jugar(t2.uid),
                      acciones(game, ActionType.JUGAR_CARTA))
        pasar(game)                                   # defensor pasa (1)
        self.assertEqual(st.prioridad, ATACANTE)
        pasar(game)                                   # atacante pasa (2)
        self.assertTrue(st.guerra_terminada)
        self.assertIs(t2.zona, Zone.MANO)

    def test_una_accion_por_prioridad_no_se_encadena(self):
        game = guerra(81014)
        t1 = talisman(game, DEFENSOR)
        game.aplicar(Action.jugar(t1.uid))
        t2 = talisman(game, DEFENSOR)
        # la prioridad ya es del atacante: el defensor no tiene acciones
        self.assertEqual(game.acciones_legales(DEFENSOR), [])
        antes = foto(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(t2.uid))   # actor = atacante: t2 no es suya
        self.assertEqual(foto(game), antes)

    def test_turno_y_contador_de_jugadas_son_del_jugador_que_juega(self):
        game = guerra(81015)
        st = game.state
        t = talisman(game, DEFENSOR)
        game.aplicar(Action.jugar(t.uid))
        self.assertEqual(st.jugadores[DEFENSOR].jugadas_este_turno, 1)
        self.assertEqual(st.jugadores[ATACANTE].jugadas_este_turno, 0)
        self.assertEqual(st.turno_de, ATACANTE)
        ev = game.state.log.of_type("jugada_declarada")[0]
        self.assertEqual(ev.jugador, DEFENSOR)

    def test_pago_rechazado_en_guerra_no_muta_ni_cede(self):
        game = guerra(81016)
        t = talisman(game, DEFENSOR, pagar=False)
        antes = foto(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(t.uid))
        self.assertEqual(foto(game), antes)
        self.assertEqual(game.state.prioridad, DEFENSOR)
        self.assertEqual(game.state.pases_consecutivos, 0)

    def test_aborto_de_efecto_igual_cede_la_prioridad(self):
        EFECTOS["_f1_abortar_g"] = lambda game, jugador, **_: {
            "abortar": True, "motivo": "aborto sintético F1 etapa 2"}
        try:
            game = guerra(81017)
            t = talisman(game, DEFENSOR, [{"v": "_f1_abortar_g", "params": {}}])
            game.aplicar(Action.jugar(t.uid))
        finally:
            EFECTOS.pop("_f1_abortar_g", None)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertEqual(game.state.prioridad, ATACANTE)
        self.assertEqual(game.state.pases_consecutivos, 0)

    # caso 10 (adaptado: sin Paso D, la cesión se liga a quien jugó, no a
    # quien resuelve una elección dentro de su jugada)
    def test_eleccion_suspendida_cede_al_rival_de_quien_jugo_al_cerrar(self):
        game = preparar(81018)
        for _ in range(2):
            poner(game, definicion(CardType.ALIADO), DEFENSOR, Zone.MANO)
        t = talisman(game, DEFENSOR, [{"v": "descartar", "params": {"n": 1}}])
        entrar_en_guerra(game)
        st = game.state
        game.aplicar(Action.jugar(t.uid))
        self.assertEqual(len(game.elecciones), 1)
        # mientras la jugada sigue abierta no hay cesión ni cambio de pases
        self.assertEqual(st.prioridad, DEFENSOR)
        self.assertEqual(st.pases_consecutivos, 0)
        self.assertEqual(st.activo, ATACANTE)
        self.assertTrue(t.jugandose)
        self.assertIs(t.zona, Zone.MANO)
        pend = game.elecciones[0]
        # pasar no es una acción legal con una elección pendiente
        with self.assertRaises(GameError):
            pasar(game)
        game.aplicar(Action.elegir_cartas([pend.candidatos[0]]))
        self.assertFalse(game.elecciones)
        self.assertEqual(st.prioridad, ATACANTE)
        self.assertEqual(st.pases_consecutivos, 0)
        self.assertEqual(game.quien_decide(), ATACANTE)

    def test_eleccion_de_un_jugador_ajeno_no_altera_la_cesion(self):
        game = preparar(81019)
        for _ in range(2):
            poner(game, definicion(CardType.ALIADO), ATACANTE, Zone.MANO)
        t = talisman(game, DEFENSOR, [
            {"v": "descartar", "params": {"n": 1, "a": "rival"}}])
        entrar_en_guerra(game)
        st = game.state
        game.aplicar(Action.jugar(t.uid))
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(st.prioridad, DEFENSOR)
        game.aplicar(Action.elegir_cartas([game.elecciones[0].candidatos[0]]))
        self.assertFalse(game.elecciones)
        # cede al rival de quien jugó (el atacante), sea quien sea el que eligió
        self.assertEqual(st.prioridad, ATACANTE)

    # caso 11
    def test_disparadas_de_ambos_resuelven_primero_las_del_dueno_del_turno(self):
        game = preparar(81020)
        obs_atq = poner(game, definicion(CardType.ALIADO), ATACANTE,
                        Zone.LINEA_DEFENSA)
        obs_def = poner(game, definicion(CardType.ALIADO), DEFENSOR,
                        Zone.LINEA_DEFENSA)
        for obs, clave in ((obs_def, "def"), (obs_atq, "atq")):
            game.registro.registrar(obs.uid, Disparador(
                evento="descarte", clave=f"fixture:{clave}", verbos=[],
                params={"programa": [{"v": "robar", "params": {"n": 1}}]},
            ))
        poner(game, definicion(CardType.ALIADO), DEFENSOR, Zone.MANO)
        t = talisman(game, DEFENSOR, [{"v": "descartar", "params": {"n": 1}}])
        entrar_en_guerra(game)
        game.aplicar(Action.jugar(t.uid))
        if game.elecciones:
            game.aplicar(Action.elegir_cartas([game.elecciones[0].candidatos[0]]))
        disparos = game.state.log.of_type("descarte_dispara")
        self.assertEqual([e.datos["carta"] for e in disparos],
                         [obs_atq.uid, obs_def.uid])

    def test_activo_nunca_cambia_durante_la_guerra(self):
        game = guerra(81021)
        st = game.state
        vistos = {st.activo}
        t = talisman(game, DEFENSOR)
        game.aplicar(Action.jugar(t.uid))
        vistos.add(st.activo)
        pasar(game)
        vistos.add(st.activo)
        pasar(game)
        vistos.add(st.activo)
        self.assertEqual(vistos, {ATACANTE})


class ActivadasEnGuerra(unittest.TestCase):
    def _fuente(self, game, jugador, **kw):
        f = fuente_en_juego(game, jugador)
        activada(game, f, **kw)
        return f

    def test_sin_momentos_vale_vigilia_propia_y_guerra(self):
        # ECL-014 Q2 / CP-055: el defecto incluye la Guerra con prioridad.
        game = guerra(81030)
        f = self._fuente(game, DEFENSOR)
        self.assertEqual(activables(game), [f.uid])

    def test_vigilia_propia_explicita_no_se_ofrece_en_guerra(self):
        game = guerra(81030)
        f = self._fuente(game, DEFENSOR, momentos=["vigilia_propia"])
        self.assertEqual(activables(game), [])
        with self.assertRaises(GameError):
            game.aplicar(Action.habilidad(f.uid))
        # misma declaración en la Vigilia propia: se ofrece
        st = game.state
        st.tp = TP.VIGILIA_LIBRE
        st.turno_de = st.activo = st.prioridad = DEFENSOR
        st.inactivo = ATACANTE
        self.assertEqual(activables(game), [f.uid])

    def test_con_momento_guerra_se_ofrece_a_quien_tiene_prioridad(self):
        game = guerra(81031)
        f_def = self._fuente(game, DEFENSOR, momentos=["guerra"])
        self.assertEqual(activables(game), [f_def.uid])

    def test_momentos_solo_guerra_no_se_ofrece_en_vigilia(self):
        game = guerra(81032)
        self._fuente(game, ATACANTE, momentos=["guerra"])
        game.state.tp = TP.VIGILIA_LIBRE
        game.state.prioridad = ATACANTE
        self.assertEqual(activables(game), [])

    def test_activar_en_guerra_reinicia_pases_y_cede(self):
        game = guerra(81033)
        st = game.state
        pasar(game)                                  # defensor: 1
        f = self._fuente(game, ATACANTE, momentos=["guerra"])
        game.aplicar(Action.habilidad(f.uid))
        self.assertEqual(st.pases_consecutivos, 0)
        self.assertEqual(st.prioridad, DEFENSOR)
        self.assertEqual(st.activo, ATACANTE)
        self.assertIn("fixture:guerra", f.habilidades_usadas)
        self.assertEqual(len(game.state.log.of_type("robar")), 1)

    def test_activar_sin_prioridad_se_rechaza_sin_mutar(self):
        game = guerra(81034)
        f = self._fuente(game, ATACANTE, momentos=["guerra"])
        # el atacante no tiene la prioridad (la tiene el defensor)
        self.assertEqual(game.acciones_legales(ATACANTE), [])
        antes = foto(game)
        with self.assertRaises(GameError):
            game._activar_habilidad(ATACANTE, Action.habilidad(f.uid))
        self.assertEqual(foto(game), antes)

    # caso 21
    def test_en_tu_turno_no_se_ofrece_al_defensor_por_turno_si(self):
        game = guerra(81035)
        solo_turno = fuente_en_juego(game, DEFENSOR)
        activada(game, solo_turno, momentos=["guerra", "vigilia_propia"],
                 limite="en_tu_turno", clave="fixture:en_tu_turno")
        por_turno = fuente_en_juego(game, DEFENSOR, CardType.ALIADO)
        activada(game, por_turno, momentos=["guerra", "vigilia_propia"],
                 limite="por_turno", clave="fixture:por_turno")
        ofrecidas = activables(game)
        self.assertNotIn(solo_turno.uid, ofrecidas)
        self.assertIn(por_turno.uid, ofrecidas)
        antes = foto(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.habilidad(solo_turno.uid))
        self.assertEqual(foto(game), antes)

    # caso 22
    def test_por_turno_cuenta_en_turno_ajeno_y_propio_por_separado(self):
        game = guerra(81036)
        st = game.state
        f = self._fuente(game, DEFENSOR, momentos=["guerra", "vigilia_propia"],
                         limite="por_turno")
        game.aplicar(Action.habilidad(f.uid))        # turno T (de P0)
        self.assertEqual(f.habilidades_usadas["fixture:guerra"][0], st.turno)
        # turno T+1, del defensor: Vigilia propia
        st.turno += 1
        st.turno_de = st.activo = st.prioridad = DEFENSOR
        st.inactivo = ATACANTE
        st.tp = TP.VIGILIA_LIBRE
        self.assertIn(f.uid, activables(game))
        game.aplicar(Action.habilidad(f.uid))
        self.assertNotIn(f.uid, activables(game))
        antes = foto(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.habilidad(f.uid))
        self.assertEqual(foto(game), antes)

    # caso 23
    def test_en_tu_turno_una_vez_entre_vigilia_y_guerra_y_copia_nueva(self):
        game = preparar(81037)
        st = game.state
        f = fuente_en_juego(game, ATACANTE)
        activada(game, f, momentos=["vigilia_propia", "guerra"],
                 limite="en_tu_turno", clave="fixture:miguel")
        st.tp = TP.VIGILIA_LIBRE
        game.aplicar(Action.habilidad(f.uid))        # en la Vigilia
        entrar_en_guerra(game)
        pasar(game)                                  # defensor pasa
        self.assertEqual(game.quien_decide(), ATACANTE)
        self.assertNotIn(f.uid, activables(game))
        with self.assertRaises(GameError):
            game.aplicar(Action.habilidad(f.uid))
        # sale y vuelve a entrar (copia nueva, D3): se ofrece de nuevo
        st.mover(f, Zone.CEMENTERIO, razon="test")
        st.mover(f, Zone.LINEA_APOYO, razon="test")
        self.assertIn(f.uid, activables(game))

    # caso 19
    def test_el_jugador_sin_turno_no_actua_en_la_vigilia_rival_sin_marco(self):
        game = preparar(81039)
        f = self._fuente(game, DEFENSOR, momentos=["vigilia_propia", "guerra"])
        game.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(game.acciones_legales(DEFENSOR), [])
        antes = foto(game)
        with self.assertRaises(GameError):
            game._activar_habilidad(DEFENSOR, Action.habilidad(f.uid))
        self.assertEqual(foto(game), antes)

    def test_en_tu_turno_con_controlador_ajeno_al_turno_no_se_activa(self):
        game = guerra(81038)
        f = self._fuente(game, DEFENSOR, momentos=["guerra"],
                         limite="en_tu_turno")
        ok, motivo = game.puede_activar_habilidad(
            f, "fixture:guerra", game._activadas_de(f)[0])
        self.assertFalse(ok)
        self.assertIn("turno", motivo.lower())


class Pureza(unittest.TestCase):
    # caso 24
    def test_acciones_legales_es_pura_en_vigilia_y_en_guerra(self):
        game = guerra(81040)
        t = talisman(game, DEFENSOR)
        f = fuente_en_juego(game, DEFENSOR)
        activada(game, f, momentos=["guerra", "vigilia_propia"])
        antes = foto(game)
        for _ in range(3):
            game.acciones_legales()
            game.acciones_legales(DEFENSOR)
            game.acciones_legales(ATACANTE)
        self.assertEqual(foto(game), antes)
        game.state.tp = TP.VIGILIA_LIBRE
        game.state.prioridad = ATACANTE
        antes = foto(game)
        for jug in (None, ATACANTE, DEFENSOR):
            game.acciones_legales(jug)
        self.assertEqual(foto(game), antes)
        self.assertIs(t.zona, Zone.MANO)

    def test_auto_avanzar_no_sale_de_la_guerra_con_eleccion_pendiente(self):
        game = preparar(81041)
        for _ in range(2):
            poner(game, definicion(CardType.ALIADO), DEFENSOR, Zone.MANO)
        t = talisman(game, DEFENSOR, [{"v": "descartar", "params": {"n": 1}}])
        entrar_en_guerra(game)
        game.aplicar(Action.jugar(t.uid))
        game.auto_avanzar()
        self.assertIs(game.state.tp, TP.GUERRA_TALISMANES)


class Integracion(unittest.TestCase):
    def test_talismanes_en_ambos_bandos_alternan_y_la_guerra_termina(self):
        game = guerra(81050)
        st = game.state
        for jugador in (ATACANTE, DEFENSOR):
            for _ in range(3):
                talisman(game, jugador)
        guarda = 0
        while not st.guerra_terminada:
            guarda += 1
            self.assertLess(guarda, 50)
            acc = game.acciones_legales()
            jugar = [a for a in acc if a.tipo is ActionType.JUGAR_CARTA]
            game.aplicar((jugar or acc)[0])
        self.assertEqual(st.activo, st.turno_de)
        self.assertEqual(st.jugadores[ATACANTE].jugadas_este_turno, 3)
        self.assertEqual(st.jugadores[DEFENSOR].jugadas_este_turno, 3)


if __name__ == "__main__":
    unittest.main()
