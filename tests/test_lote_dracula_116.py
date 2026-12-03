"""Lote 116 de la edicion Dracula: #1039 REY DE LOS LOÇOLICOS.

Clausulas (texto impreso):
1. «Puedes jugarlo al comienzo de cualquier Fase».
2. «Cuando entra en juego, el proximo Talisman que juegues este turno reduce su
   coste en un Oro, hasta un minimo de 1 y no puede ser Anulado».
3. «Roba una carta y los jugadores Barajan una carta de su mano».
4. «Los Aliados oponentes pierden 1 de Fuerza».

(2) es la unica primitiva nueva: un bono de UN SOLO USO (el Talisman futuro no
existe cuando se resuelve el ETB). (1) es `momentos_jugar` (D.MOMENTOS), (3) son
`robar` + dos `barajar` (`mano` / `mano_rival`, precedente #1191 URSITOARE) y
(4) una continua `ambito: "aliados_oponentes"` (mismo precedente).
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, colocar_dracula, eventos_dracula,
    jugar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)

P0, P1 = 0, 1
REY = 1039
TAL2 = 1077          # DESTRUIR REFUGIO: Talisman de coste 2, sin objetivos
TAL1 = 1046          # SOMBRA ETEREA: Talisman de coste 1
ANULADOR = 1166      # MALOCCHIO: Talisman de respuesta que Anula


def base(seed, *, castillo=5):
    g = partida_dracula(seed)
    g.state.turno = 5
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    for j in (P0, P1):
        relleno_dracula(g, j, Zone.CASTILLO, castillo,
                        excluir=(REY, TAL2, TAL1, ANULADOR))
    return g


def entrar_rey(g, *, mano_p0=1, mano_p1=1, rival_en_juego=0):
    """Pone al Rey en juego y resuelve su ETB (sin barajar sus propias cartas
    de fixture en la Mano antes de tiempo)."""
    rey = colocar_dracula(g, P0, REY, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(rey)
    p0 = relleno_dracula(g, P0, Zone.MANO, mano_p0,
                         excluir=(REY, TAL2, TAL1, ANULADOR))
    p1 = relleno_dracula(g, P1, Zone.MANO, mano_p1,
                         excluir=(REY, TAL2, TAL1, ANULADOR))
    rival = relleno_dracula(g, P1, Zone.LINEA_DEFENSA, rival_en_juego,
                            excluir=(REY, TAL2, TAL1, ANULADOR))
    g._registrar_y_disparar_etb(rey)
    responder_dracula(g)
    return rey, p0, p1, rival


def jugar_talisman(g, numero, jugador=P0, *, oros=0):
    t = colocar_dracula(g, jugador, numero, Zone.MANO)
    for _ in range(oros):
        g.state.oro_de_prueba(jugador)
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.aplicar(Action.jugar(t.uid, None))
    return t


class ReyDeLosLocolicos1039(PlantillaDracula):
    # --- catalogo -----------------------------------------------------
    def test_c1039_entrada_del_catalogo(self):
        e = self.assert_entrada(REY, completo_carta=True)
        self.assertEqual(e["momentos_jugar"], ["cualquier_fase"])
        (etb,) = e["programa"]
        self.assertEqual(etb["evento"], "etb")
        self.assertEqual([p.get("v") for p in etb["pasos"]],
                         ["bonificar_proximo_talisman", "robar",
                          "barajar", "barajar"])
        bono = etb["pasos"][0]["params"]
        self.assertEqual((bono["reduccion"], bono["minimo"],
                          bono["no_anulable"]), (1, 1, True))
        self.assertEqual(etb["pasos"][1]["params"]["n"], 1)
        self.assertEqual([p["params"]["objetivo"] for p in etb["pasos"][2:]],
                         ["mano", "mano_rival"])
        (cont,) = e["continuas"]
        self.assertEqual(cont["ambito"], "aliados_oponentes")
        self.assertEqual(cont["efectos"], [{"tipo": "fuerza", "valor": -1}])

    # --- (a) al comienzo de cualquier Fase -----------------------------
    def test_c1039_se_ofrece_al_comienzo_de_cualquier_fase(self):
        g = base(116001)
        rey = colocar_dracula(g, P0, REY, Zone.MANO)
        g.state.oro_de_prueba(P0)
        for clave in ("agrupacion_propia", "vigilia_inicio", "bloqueo",
                      "batalla_inicio", "fase_final_inicio"):
            g.state.ventana_fase = clave
            g.state.ventana_fase_jugador = P0
            self.assertIn(Action.jugar(rey.uid), g.acciones_legales(P0), clave)

    def test_c1039_no_se_ofrece_en_la_ventana_del_rival(self):
        g = base(116002)
        rey = colocar_dracula(g, P0, REY, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.state.ventana_fase = "bloqueo"
        g.state.ventana_fase_jugador = P1
        self.assertNotIn(Action.jugar(rey.uid), g.acciones_legales(P0))

    def test_c1039_sin_oro_no_se_ofrece(self):
        g = base(116003)
        rey = colocar_dracula(g, P0, REY, Zone.MANO)
        self.assertNotIn(Action.jugar(rey.uid), g.acciones_legales(P0))

    # --- (b) proximo Talisman: -1 Oro, minimo 1, no Anulable -----------
    def test_c1039_etb_al_entrar_en_juego(self):
        """El disparo real (jugar la carta) registra el bono y resuelve (c)."""
        g = base(116009)
        relleno_dracula(g, P0, Zone.MANO, 1, excluir=(REY, TAL2, TAL1,
                                                      ANULADOR))
        relleno_dracula(g, P1, Zone.MANO, 1, excluir=(REY, TAL2, TAL1,
                                                      ANULADOR))
        rey = colocar_dracula(g, P0, REY, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(rey.uid))
        responder_dracula(g)
        self.assertEqual(rey.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.bonos_proximo_talisman), 1)
        t = colocar_dracula(g, P0, TAL2, Zone.MANO)
        self.assertEqual(g.coste_efectivo(t), 1)

    def test_c1039_el_proximo_talisman_cuesta_un_oro_menos(self):
        g = base(116010)
        entrar_rey(g)
        g.state.log.clear()
        t = colocar_dracula(g, P0, TAL2, Zone.MANO)
        self.assertEqual(g.coste_efectivo(t), 1)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(t.uid, None))
        responder_dracula(g)
        self.assertEqual(t.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.RESERVA_ORO)), 0)

    def test_c1039_el_bono_es_de_un_solo_uso(self):
        g = base(116011)
        entrar_rey(g)
        jugar_talisman(g, TAL2, oros=1)
        responder_dracula(g)
        t2 = colocar_dracula(g, P0, TAL2, Zone.MANO)
        self.assertEqual(g.coste_efectivo(t2), 2)

    def test_c1039_minimo_uno(self):
        g = base(116012)
        entrar_rey(g)
        t1 = colocar_dracula(g, P0, TAL1, Zone.MANO)
        self.assertEqual(g.coste_efectivo(t1), 1)   # impreso 1, suelo 1
        self.assertNotIn(Action.jugar(t1.uid), g.acciones_legales(P0))
        g.state.oro_de_prueba(P0)
        self.assertIn(Action.jugar(t1.uid), g.acciones_legales(P0))

    def test_c1039_no_puede_ser_anulado(self):
        g = base(116013)
        entrar_rey(g)
        anul = colocar_dracula(g, P1, ANULADOR, Zone.MANO)
        g.state.oro_de_prueba(P1)
        t = jugar_talisman(g, TAL2, oros=1)
        # Inmune: no se abre ventana de respuesta (el anulador ni se ofrece).
        self.assertEqual(g.acciones_legales(P1), [])
        self.assertEqual(t.zona, Zone.DESTIERRO)
        responder_dracula(g)
        # Control dentro de la MISMA partida: agotado el bono, el segundo
        # Talisman si abre ventana y el anulador se ofrece.
        jugar_talisman(g, TAL2, oros=2)
        self.assertIn(Action.jugar(anul.uid), g.acciones_legales(P1))
        responder_dracula(g)

    def test_c1039_sin_bono_si_puede_ser_anulado(self):
        """Control del anterior: el mismo anulador SI se ofrece sin el bono."""
        g = base(116014)
        anul = colocar_dracula(g, P1, ANULADOR, Zone.MANO)
        g.state.oro_de_prueba(P1)
        jugar_talisman(g, TAL2, oros=2)
        self.assertIn(Action.jugar(anul.uid), g.acciones_legales(P1))
        responder_dracula(g)

    def test_c1039_un_aliado_no_consume_el_bono(self):
        g = base(116015)
        entrar_rey(g)
        aliado = relleno_dracula(g, P0, Zone.MANO, 1,
                                 excluir=(REY, TAL2, TAL1, ANULADOR))[0]
        jugar_dracula(g, aliado)
        responder_dracula(g)
        self.assertEqual(len(g.state.bonos_proximo_talisman), 1)
        t = colocar_dracula(g, P0, TAL2, Zone.MANO)
        self.assertEqual(g.coste_efectivo(t), 1)

    def test_c1039_el_bono_caduca_con_el_turno(self):
        g = base(116016)
        entrar_rey(g)
        t = colocar_dracula(g, P0, TAL2, Zone.MANO)
        g.state.turno += 1
        self.assertEqual(g.coste_efectivo(t), 2)
        g.state.expirar_reglas_turno()
        self.assertEqual(g.state.bonos_proximo_talisman, [])

    def test_c1039_el_bono_no_alcanza_al_rival(self):
        g = base(116017)
        entrar_rey(g)
        t_rival = colocar_dracula(g, P1, TAL2, Zone.MANO)
        self.assertEqual(g.coste_efectivo(t_rival), 2)
        self.assertEqual(len(g.state.bonos_proximo_talisman), 1)

    # --- (c) robar una y barajar una de cada mano ----------------------
    def test_c1039_roba_una_y_los_dos_barajan_una_de_su_mano(self):
        g = base(116020)
        rey, p0, p1, _ = entrar_rey(g)
        self.assertEqual(p0[0].zona, Zone.CASTILLO)
        self.assertEqual(p1[0].zona, Zone.CASTILLO)
        robos = eventos_dracula(g, "robar")
        self.assertEqual(robos[-1].datos.get("n"), 1)

    def test_c1039_mano_vacia_no_rompe(self):
        g = base(116021)
        _, p0, p1, _ = entrar_rey(g, mano_p0=0, mano_p1=1)
        self.assertEqual(p0, [])
        self.assertEqual(p1[0].zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.bonos_proximo_talisman), 1)

    # --- (d) Aliados oponentes pierden 1 de Fuerza ---------------------
    def test_c1039_aliados_oponentes_pierden_uno(self):
        g = base(116030)
        _, _, _, rival = entrar_rey(g, rival_en_juego=1)
        aliado = rival[0]
        impresa = g.db.get(aliado.def_id).fuerza or 0
        self.assertEqual(g.fuerza_efectiva(aliado), impresa - 1)

    def test_c1039_no_alcanza_a_los_aliados_propios(self):
        g = base(116031)
        rey, _, _, _ = entrar_rey(g)
        propio = relleno_dracula(g, P0, Zone.LINEA_DEFENSA, 1,
                                 excluir=(REY, TAL2, TAL1, ANULADOR))[0]
        impresa = g.db.get(propio.def_id).fuerza or 0
        self.assertEqual(g.fuerza_efectiva(propio), impresa)

    def test_c1039_al_salir_el_rey_recuperan_la_fuerza(self):
        g = base(116032)
        rey, _, _, rival = entrar_rey(g, rival_en_juego=1)
        aliado = rival[0]
        impresa = g.db.get(aliado.def_id).fuerza or 0
        g.state.mover(rey, Zone.CEMENTERIO, razon="test_c1039")
        self.assertEqual(g.fuerza_efectiva(aliado), impresa)


if __name__ == "__main__":
    unittest.main()
