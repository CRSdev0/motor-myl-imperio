"""F3 paso b de la Fase Final (DAR 5.D.b) con ECL-020 (adoptado 2026-10-12):
«Se pueden jugar cartas que puedan jugarse "Al comienzo de la Fase Final" o
"En la Fase Final"». Punto de decision propio (TP.FASE_FINAL_LIBRE) entre los
disparadores del paso a y la expiracion del paso c.

* Actuan AMBOS jugadores, solo con cartas cuyo texto (programa) da permiso:
  `momentos: fase_final_propia` / `fase_final_oponente` en la resolucion de un
  Talisman, `momentos_jugar` en el programa de un Aliado, Totem o Arma.
* Prioridad alternada que EMPIEZA por el jugador activo (CP-061, confianza
  baja) y cierre con dos pases consecutivos (patron ECL-004 Q2).
* Sin ofertas de ninguno, el paso no pide decision.
* No se activan habilidades en el paso b; Exhumar no abre el paso."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (  # noqa: E402
    Action, DB, TP, Zone, colocar, partida, relleno,
)
from myl.engine import ActionType, GameError  # noqa: E402
from myl.engine.cards import (  # noqa: E402
    EFECTO_KEYWORDS, EXP_FIN_TURNO,
)
from myl.engine.keywords import KW_FURIA  # noqa: E402

ROBAR = {"v": "robar", "params": {"n": 1}}
XANADU = 202      # Totem coste 1
ANFIBIOS = 195    # Talisman coste 1
LEGION = 100      # Talisman coste 1
TURIEL = 125      # Aliado coste 0
SEM = 130         # Aliado coste 2
BAPHOMET = 68     # Aliado coste 2, Exhumar impreso
CERRAR = ActionType.CERRAR_FASE_FINAL
JUGAR = ActionType.JUGAR_CARTA


def montar(seed=7, turno_de=0):
    g = partida(seed)
    g.primer_turno = False
    st = g.state
    st.turno = 4
    st.turno_de = st.activo = turno_de
    st.inactivo = 1 - turno_de
    for j in (0, 1):
        relleno(g, j, Zone.CASTILLO, 14)
    return g


def oro(g, jugador, n):
    for _ in range(n):
        colocar(g, jugador, 227, Zone.RESERVA_ORO)


def activada(g, jugador, momentos, numero=XANADU, zona=Zone.LINEA_APOYO):
    f = colocar(g, jugador, numero, zona)
    decl = {"clave": "fix:ff", "una_vez_por_turno": True,
            "programa": [ROBAR]}
    if momentos is not None:
        decl["momentos"] = momentos
    g.habilidades[f.def_id] = {"activadas": [decl]}
    return f


def talisman(g, jugador, momentos, numero=ANFIBIOS):
    t = colocar(g, jugador, numero, Zone.MANO)
    res = {"objetivos_declaracion": [], "programa": [ROBAR]}
    if momentos is not None:
        res["momentos"] = momentos
    g.habilidades[t.def_id] = {"resolucion_talisman": res}
    oro(g, jugador, int(DB.get(t.def_id).coste_oro or 0))
    return t


def permiso(g, jugador, momentos, numero, zona=Zone.MANO):
    """Aliado/Totem real con `momentos_jugar` en su programa (fixture)."""
    c = colocar(g, jugador, numero, zona)
    decl = {"sin_habilidades": True}
    if momentos is not None:
        decl["momentos_jugar"] = momentos
    g.habilidades[c.def_id] = decl
    oro(g, jugador, int(DB.get(c.def_id).coste_oro or 0))
    return c


def a_fase_final(g):
    g.state.tp = TP.INICIO_FASE_FINAL
    g._resolver_no_decision(TP.INICIO_FASE_FINAL)


def tipos(g, j):
    return [a.tipo for a in g.acciones_legales(j)]


def jugadas(g, j, carta):
    return [a for a in g.acciones_legales(j)
            if a.tipo is JUGAR and a.uid == carta.uid]


def pasar(g):
    g.aplicar(Action(CERRAR))
    g.auto_avanzar()


def cp061(g):
    return [e for e in g.state.log.events
            if e.tipo == "criterio_provisional_aplicado"
            and "CP-061" in str(e.datos)]


def foto(g):
    st = g.state
    return (
        tuple((p.indice, z, tuple((c.uid, c.jugandose) for c in p.zona(z)))
              for p in st.jugadores for z in Zone),
        len(st.log.events), len(g.elecciones), st.tp,
        st.prioridad, st.pases_consecutivos,
        g.rng.getstate(), st.rng.getstate(),
        tuple(tuple(sorted(c.habilidades_usadas.items()))
              for p in st.jugadores for z in Zone for c in p.zona(z)),
    )


class PasoB(unittest.TestCase):
    def test_sin_ofertas_el_paso_no_pide_decision(self):
        g = montar()
        a_fase_final(g)
        self.assertIs(g.state.tp, TP.FIN_DE_TURNO)
        g2 = montar(8)
        g2.state.tp = TP.FASE_FINAL_LIBRE
        g2.auto_avanzar()
        self.assertNotIn(g2.state.tp, (TP.FASE_FINAL_LIBRE, TP.FIN_DE_TURNO))

    def test_sin_ofertas_no_emite_cp061(self):
        g = montar()
        a_fase_final(g)
        self.assertFalse(cp061(g))

    # --- ECL-020 Q3, con la excepcion textual de #077 Moloch --------------
    def test_activada_con_fase_final_propia_solo_en_la_fase_final_propia(self):
        # «En TU Vigilia o Fase Final»: el texto AUTORIZA la activacion en el
        # paso b (excepcion expresa a ECL-020 Q3), pero solo al jugador del
        # turno.
        g = montar()
        f = activada(g, 0, ["fase_final_propia"])
        a_fase_final(g)
        self.assertIs(g.state.tp, TP.FASE_FINAL_LIBRE)
        decl = g.habilidades[f.def_id]["activadas"][0]
        self.assertTrue(g._ventana_activacion(0, decl)[0])
        self.assertFalse(g._ventana_activacion(1, decl)[0])

    def test_activada_con_fase_final_oponente_no_es_un_momento_valido(self):
        g = montar()
        activada(g, 0, ["fase_final_oponente"])
        a_fase_final(g)
        self.assertIs(g.state.tp, TP.FIN_DE_TURNO)

    def test_activada_sin_indicacion_no_se_ofrece_en_b(self):
        g = montar()
        activada(g, 0, None)
        talisman(g, 0, ["fase_final_propia"])
        a_fase_final(g)
        self.assertIs(g.state.tp, TP.FASE_FINAL_LIBRE)
        self.assertNotIn(ActionType.ACTIVAR_HABILIDAD, tipos(g, 0))

    # --- Q1: ambos jugadores, prioridad desde el activo, dos pases --------
    def test_cerrar_pasa_al_paso_c_y_el_efecto_de_turno_sigue_vigente_en_b(self):
        g = montar()
        talisman(g, 0, ["fase_final_propia"])
        c = relleno(g, 0, Zone.LINEA_DEFENSA, 1)[0]
        g.state.agregar_efecto_temporal(
            c, EFECTO_KEYWORDS, expiracion=EXP_FIN_TURNO, flags=KW_FURIA)
        a_fase_final(g)
        self.assertIs(g.state.tp, TP.FASE_FINAL_LIBRE)
        self.assertEqual(len(c.efectos_temporales), 1)
        g.aplicar(Action(CERRAR))         # A pasa; sigue abierto (1 pase)
        self.assertIs(g.state.tp, TP.FASE_FINAL_LIBRE)
        self.assertEqual(g.quien_decide(), 1)
        g.aplicar(Action(CERRAR))         # B pasa: dos pases consecutivos
        self.assertIs(g.state.tp, TP.FIN_DE_TURNO)
        self.assertEqual(len(c.efectos_temporales), 1)
        g._resolver_no_decision(TP.FIN_DE_TURNO)
        self.assertEqual(c.efectos_temporales, [])

    def test_caso1_el_rival_juega_su_carta_de_fase_final_oponente(self):
        g = montar(turno_de=0)
        t = talisman(g, 1, ["fase_final_oponente"])
        a_fase_final(g)
        self.assertIs(g.state.tp, TP.FASE_FINAL_LIBRE)
        # empieza el jugador activo, que solo puede pasar
        self.assertEqual(g.quien_decide(), 0)
        self.assertEqual([a.tipo for a in g.acciones_legales(0)], [CERRAR])
        self.assertEqual(g.acciones_legales(1), [])
        g.aplicar(Action(CERRAR))
        self.assertEqual(g.quien_decide(), 1)
        self.assertEqual(len(jugadas(g, 1, t)), 1)
        self.assertIn(CERRAR, tipos(g, 1))
        self.assertEqual(g.acciones_legales(0), [])
        mano = len(g.state.jugadores[1].mano)
        g.aplicar(jugadas(g, 1, t)[0])
        self.assertEqual(t.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[1].mano), mano - 1 + 1)
        # tras jugar, el contador se reinicia y no quedan ofertas: se cierra
        g.auto_avanzar()
        self.assertIsNot(g.state.tp, TP.FASE_FINAL_LIBRE)

    def test_caso2_oponente_no_se_ofrece_en_la_fase_final_propia(self):
        g = montar(turno_de=1)
        talisman(g, 1, ["fase_final_oponente"])
        a_fase_final(g)
        self.assertIs(g.state.tp, TP.FIN_DE_TURNO)
        g2 = montar(turno_de=0)
        talisman(g2, 0, ["fase_final_oponente"])
        a_fase_final(g2)
        self.assertIs(g2.state.tp, TP.FIN_DE_TURNO)

    def test_propia_no_se_ofrece_en_la_fase_final_rival(self):
        g = montar(turno_de=0)
        talisman(g, 1, ["fase_final_propia"])
        a_fase_final(g)
        self.assertIs(g.state.tp, TP.FIN_DE_TURNO)

    def test_caso3_jugar_cede_la_prioridad_y_el_cierre_exige_dos_pases(self):
        g = montar(turno_de=0)
        tx = talisman(g, 0, ["fase_final_propia"])
        ty = talisman(g, 1, ["fase_final_oponente"], LEGION)
        a_fase_final(g)
        self.assertEqual(g.quien_decide(), 0)
        g.aplicar(jugadas(g, 0, tx)[0])          # A juega: cede a B
        self.assertEqual(g.quien_decide(), 1)
        self.assertEqual(g.state.pases_consecutivos, 0)
        g.aplicar(Action(CERRAR))                # B pasa (1)
        self.assertIs(g.state.tp, TP.FASE_FINAL_LIBRE)
        self.assertEqual(g.quien_decide(), 0)    # A recupera la prioridad
        self.assertEqual([a.tipo for a in g.acciones_legales(0)], [CERRAR])
        g.aplicar(Action(CERRAR))                # A pasa (2): cierra
        self.assertIs(g.state.tp, TP.FIN_DE_TURNO)
        self.assertEqual(ty.zona, Zone.MANO)

    def test_jugar_reinicia_el_contador_de_pases(self):
        g = montar(turno_de=0)
        tx = talisman(g, 0, ["fase_final_propia"])
        ty = talisman(g, 1, ["fase_final_oponente"], LEGION)
        a_fase_final(g)
        g.aplicar(Action(CERRAR))                # A pasa (1)
        self.assertEqual(g.state.pases_consecutivos, 1)
        g.aplicar(jugadas(g, 1, ty)[0])          # B juega: contador a 0
        self.assertEqual(g.state.pases_consecutivos, 0)
        self.assertIs(g.state.tp, TP.FASE_FINAL_LIBRE)
        self.assertEqual(g.quien_decide(), 0)    # cede al rival de quien jugo
        g.aplicar(Action(CERRAR))                # A pasa (1)
        self.assertIs(g.state.tp, TP.FASE_FINAL_LIBRE)
        g.aplicar(Action(CERRAR))                # B pasa (2)
        self.assertIs(g.state.tp, TP.FIN_DE_TURNO)
        self.assertEqual(tx.zona, Zone.MANO)

    def test_quien_no_tiene_la_prioridad_no_puede_jugar(self):
        g = montar(turno_de=0)
        talisman(g, 0, ["fase_final_propia"])
        ty = talisman(g, 1, ["fase_final_oponente"], LEGION)
        a_fase_final(g)
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(ty.uid))      # actua A (prioridad)
        self.assertEqual(ty.zona, Zone.MANO)

    def test_cp061_una_vez_al_abrirse_el_paso(self):
        g = montar(turno_de=0)
        talisman(g, 1, ["fase_final_oponente"])
        a_fase_final(g)
        self.assertEqual(len(cp061(g)), 1)
        for j in (0, 1, None):
            g.acciones_legales(j)
        g.auto_avanzar()
        self.assertEqual(len(cp061(g)), 1)
        g.aplicar(Action(CERRAR))
        self.assertEqual(len(cp061(g)), 1)

    # --- compatibilidad con los momentos ya existentes --------------------
    def test_momentos_por_defecto_y_vigilia_no_abren_el_paso(self):
        for momentos in (None, ["vigilia_propia"], ["guerra"]):
            g = montar()
            talisman(g, 0, momentos)
            a_fase_final(g)
            self.assertIs(g.state.tp, TP.FIN_DE_TURNO, momentos)

    def test_fase_final_propia_no_se_ofrece_en_la_vigilia(self):
        g = montar()
        t = talisman(g, 0, ["fase_final_propia"])
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertFalse(jugadas(g, 0, t))
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(t.uid))

    def test_talisman_con_momento_fase_final_propia_se_juega_en_b(self):
        g = montar()
        t = talisman(g, 0, ["fase_final_propia"])
        a_fase_final(g)
        self.assertIs(g.state.tp, TP.FASE_FINAL_LIBRE)
        self.assertEqual(len(jugadas(g, 0, t)), 1)
        g.aplicar(jugadas(g, 0, t)[0])
        self.assertIs(g.state.tp, TP.FASE_FINAL_LIBRE)
        self.assertEqual(t.zona, Zone.CEMENTERIO)

    def test_talisman_sin_momentos_se_juega_en_vigilia_y_no_en_el_paso_b(self):
        g = montar()
        t = talisman(g, 0, None)
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertTrue(jugadas(g, 0, t))
        a_fase_final(g)
        self.assertIs(g.state.tp, TP.FIN_DE_TURNO)

    def test_talisman_con_momentos_vigilia_y_final(self):
        g = montar()
        t = talisman(g, 0, ["vigilia_propia", "fase_final_propia"])
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertTrue(jugadas(g, 0, t))
        a_fase_final(g)
        self.assertIs(g.state.tp, TP.FASE_FINAL_LIBRE)

    def test_talisman_con_momentos_mal_formados_no_se_ofrece(self):
        for mal in ([], "fase_final_propia", ["nope"], [1]):
            g = montar()
            talisman(g, 0, mal)
            a_fase_final(g)
            self.assertIs(g.state.tp, TP.FIN_DE_TURNO, mal)

    # --- Q4 / U-b: cualquier tipo cuyo texto lo permita -------------------
    def test_aliado_con_permiso_se_juega_en_la_fase_final_propia(self):
        g = montar()
        a = permiso(g, 0, ["fase_final_propia"], TURIEL)
        a_fase_final(g)
        self.assertIs(g.state.tp, TP.FASE_FINAL_LIBRE)
        self.assertEqual(len(jugadas(g, 0, a)), 1)
        g.aplicar(jugadas(g, 0, a)[0])
        self.assertTrue(a.zona.en_juego)
        self.assertEqual(a.controller, 0)

    def test_totem_con_permiso_se_juega_en_la_fase_final_propia(self):
        g = montar()
        t = permiso(g, 0, ["fase_final_propia"], XANADU)
        a_fase_final(g)
        self.assertEqual(len(jugadas(g, 0, t)), 1)
        g.aplicar(jugadas(g, 0, t)[0])
        self.assertTrue(t.zona.en_juego)

    def test_u_b_el_aliado_con_permiso_propio_no_se_juega_en_la_fase_rival(self):
        g = montar(turno_de=0)
        permiso(g, 1, ["fase_final_propia"], TURIEL)
        a_fase_final(g)
        self.assertIs(g.state.tp, TP.FIN_DE_TURNO)

    def test_aliado_con_momento_oponente_se_ofrece_al_rival(self):
        g = montar(turno_de=0)
        a = permiso(g, 1, ["fase_final_oponente"], SEM)
        a_fase_final(g)
        g.aplicar(Action(CERRAR))
        self.assertEqual(len(jugadas(g, 1, a)), 1)

    def test_aliado_sin_permiso_se_rechaza_en_b(self):
        g = montar()
        permiso(g, 0, ["fase_final_propia"], XANADU)     # abre el paso
        sin = colocar(g, 0, SEM, Zone.MANO)
        g.habilidades[sin.def_id] = {"sin_habilidades": True}
        oro(g, 0, 2)
        a_fase_final(g)
        self.assertIs(g.state.tp, TP.FASE_FINAL_LIBRE)
        self.assertFalse(jugadas(g, 0, sin))
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(sin.uid))
        self.assertEqual(sin.zona, Zone.MANO)

    def test_momentos_jugar_mal_formados_no_se_ofrecen(self):
        for mal in ([], "fase_final_propia", ["nope"], [1]):
            g = montar()
            permiso(g, 0, mal, TURIEL)
            a_fase_final(g)
            self.assertIs(g.state.tp, TP.FIN_DE_TURNO, mal)

    def test_vocabulario_de_momentos_de_fase(self):
        """D.MOMENTOS M1: las claves de ventana de fase son válidas; una
        desconocida sigue siendo un error declarativo."""
        g = montar()
        for clave in ("agrupacion_propia", "vigilia_inicio", "bloqueo",
                      "cualquier_fase"):
            self.assertIsNotNone(g._momentos_de({"momentos": [clave]}), clave)
            self.assertIsNotNone(
                g._momentos_de({"momentos": [clave]}, jugada=True), clave)
        for mal in ([], ["nope"], "cualquier_fase", [1]):
            self.assertIsNone(g._momentos_de({"momentos": mal}), mal)
        self.assertIn("cualquier_fase", g.MOMENTOS_JUGADA)

    def test_momentos_de_fase_no_abren_ventana_todavia(self):
        """M1 no cambia comportamiento: sin ventana (M2-M5), una activada con
        momento de fase no se ofrece."""
        g = montar()
        f = activada(g, 0, ["agrupacion_propia"])
        g.state.tp = TP.AGRUPACION
        decl = g.habilidades[f.def_id]["activadas"][0]
        self.assertFalse(g._ventana_activacion(0, decl)[0])

    def test_momentos_jugar_no_cambia_la_vigilia(self):
        g = montar()
        a = permiso(g, 0, ["fase_final_propia"], SEM)
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertTrue(jugadas(g, 0, a))

    def test_exhumar_por_si_solo_no_abre_el_paso_b(self):
        g = montar()
        b = colocar(g, 0, BAPHOMET, Zone.CEMENTERIO)
        oro(g, 0, 2)
        a_fase_final(g)
        self.assertIs(g.state.tp, TP.FIN_DE_TURNO)
        # y con el paso abierto por otra carta, Exhumar no se ofrece
        g2 = montar()
        b2 = colocar(g2, 0, BAPHOMET, Zone.CEMENTERIO)
        talisman(g2, 0, ["fase_final_propia"])
        oro(g2, 0, 2)
        a_fase_final(g2)
        self.assertIs(g2.state.tp, TP.FASE_FINAL_LIBRE)
        self.assertEqual(g2.exhumables(0), [])
        self.assertFalse(jugadas(g2, 0, b2))
        self.assertIsNotNone(b)

    # --- invariantes -------------------------------------------------------
    def test_pureza_de_la_consulta(self):
        g = montar()
        talisman(g, 0, ["fase_final_propia"])
        talisman(g, 1, ["fase_final_oponente"], LEGION)
        permiso(g, 0, ["fase_final_propia"], TURIEL)
        a_fase_final(g)
        antes = foto(g)
        for j in (0, 1, None):
            g.acciones_legales(j)
        g._hay_ofertas_paso_b()
        self.assertEqual(antes, foto(g))
        g.aplicar(Action(CERRAR))
        antes = foto(g)
        for j in (0, 1, None):
            g.acciones_legales(j)
        self.assertEqual(antes, foto(g))

    def test_cerrar_fuera_del_paso_b_se_rechaza(self):
        g = montar()
        g.state.tp = TP.VIGILIA_LIBRE
        with self.assertRaises(GameError):
            g.aplicar(Action(CERRAR))

    def test_el_paso_b_se_juega_hasta_el_final_con_jugar_bots(self):
        g = montar(turno_de=0)
        talisman(g, 0, ["fase_final_propia"])
        talisman(g, 1, ["fase_final_oponente"], LEGION)
        a_fase_final(g)
        pasos = 0
        while g.state.tp is TP.FASE_FINAL_LIBRE and pasos < 20:
            j = g.quien_decide()
            legales = g.acciones_legales(j)
            self.assertTrue(legales)
            g.aplicar(legales[-1])              # CERRAR va el ultimo
            g.auto_avanzar()
            pasos += 1
        self.assertIsNot(g.state.tp, TP.FASE_FINAL_LIBRE)


if __name__ == "__main__":
    unittest.main()
