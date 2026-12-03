"""Lote 122 de la edicion Dracula: #1054 CAPITÁN DEL DEMETER.

Clausulas (texto impreso):
1. «Furia.» (palabra clave impresa).
2. «Reduce su coste en un Oro si controlas o jugaste Armas desde tu turno
   anterior».
3. «Cuando entra en juego o ataca, tu oponente muestra dos cartas al azar de su
   mano y no puede jugarlas hasta tu próximo turno».

(1) y (2) son data (`texto_flags` + `coste_propio` con condicion `alguna`).
(3) necesita `mostrar al_azar` (elegir N al azar de una Mano privada) y el verbo
`prohibir_jugar_mostradas` (prohibicion por NOMBRE hasta tu proximo turno).
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, Zone, colocar_dracula, eventos_dracula,
    jugar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)

P0, P1 = 0, 1
CAPITAN = 1054
ARMA = 1047        # Revolver Webley: Arma de coste 2


def base(seed):
    g = partida_dracula(seed)
    g.state.turno = 5
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    for j in (P0, P1):
        relleno_dracula(g, j, Zone.CASTILLO, 8, excluir=(CAPITAN, ARMA))
    return g


def con_capitan(g):
    cap = colocar_dracula(g, P0, CAPITAN, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(cap)
    return cap


def mano_rival(g, n):
    return [relleno_dracula(g, P1, Zone.MANO, 1, excluir=(CAPITAN, ARMA))[0]
            for _ in range(n)]


def disparar_etb(g, cap):
    g._registrar_y_disparar_etb(cap)
    responder_dracula(g)


class CapitanDelDemeter1054(PlantillaDracula):
    # --- catalogo -----------------------------------------------------
    def test_c1054_entrada_del_catalogo(self):
        e = self.assert_entrada(CAPITAN, completo_carta=True)
        coste = e["coste_propio"][0]
        self.assertEqual((coste["efecto"], coste["n"], coste["minimo"]),
                         ("reducir", 1, 1))
        self.assertEqual(coste["condicion"]["tipo"], "alguna")
        eventos = [p["evento"] for p in e["programa"]]
        self.assertEqual(eventos, ["etb", "ataque"])
        mostrar = e["programa"][0]["pasos"][0]["params"]
        self.assertEqual((mostrar["n"], mostrar["objetivo"],
                          mostrar["al_azar"],
                          mostrar["deja_referencia_conjunto"]),
                         (2, "mano_rival", True, True))
        self.assertEqual(e["programa"][0]["pasos"][1]["v"],
                         "prohibir_jugar_mostradas")

    def test_c1054_tiene_furia(self):
        g = base(122001)
        cap = con_capitan(g)
        self.assertTrue(g.es_con_furia(cap))

    # --- clausula 2: reduccion por Armas ------------------------------
    def test_c1054_sin_armas_cuesta_tres(self):
        g = base(122002)
        cap = con_capitan(g)
        self.assertEqual(g.coste_efectivo(cap), 3)

    def test_c1054_controlar_un_arma_reduce_uno(self):
        g = base(122003)
        cap = con_capitan(g)
        colocar_dracula(g, P0, ARMA, Zone.LINEA_APOYO)
        self.assertEqual(g.coste_efectivo(cap), 2)

    def test_c1054_arma_jugada_este_turno_reduce_uno(self):
        g = base(122004)
        cap = con_capitan(g)
        arma = colocar_dracula(g, P0, ARMA, Zone.MANO)
        g.state.registrar_historial(P0, "jugada", inst=arma)
        self.assertEqual(g.coste_efectivo(cap), 2)

    def test_c1054_arma_jugada_en_turno_anterior_reduce_uno(self):
        g = base(122005)
        cap = con_capitan(g)
        arma = colocar_dracula(g, P0, ARMA, Zone.MANO)
        g.state.registrar_historial(P0, "jugada", inst=arma)
        g.state.turno = 7                 # turno propio siguiente
        self.assertEqual(g.coste_efectivo(cap), 2)

    def test_c1054_arma_jugada_en_el_turno_del_rival_reduce_uno(self):
        g = base(122006)
        cap = con_capitan(g)
        arma = colocar_dracula(g, P0, ARMA, Zone.MANO)
        g.state.registrar_historial(P0, "jugada", inst=arma)
        g.state.turno = 6                 # el turno global anterior fue el 5
        self.assertEqual(g.coste_efectivo(cap), 2)

    # --- clausula 3: muestra 2 al azar y las prohibe ------------------
    def test_c1054_al_entrar_muestra_dos_al_azar(self):
        g = base(122010)
        cap = con_capitan(g)
        mano_rival(g, 3)
        disparar_etb(g, cap)
        mostradas = g._referencia_mostradas
        self.assertEqual(len(mostradas), 2)
        self.assertTrue(all(u in [c.uid for c in g.state.jugadores[P1].mano]
                            for u in mostradas))
        self.assertTrue(eventos_dracula(g, "mostrar_resuelto"))

    def test_c1054_las_mostradas_no_se_pueden_jugar(self):
        g = base(122011)
        cap = con_capitan(g)
        mano = mano_rival(g, 3)
        disparar_etb(g, cap)
        por_uid = {c.uid: c for c in mano}
        for uid in g._referencia_mostradas:
            self.assertTrue(g.jugada_prohibida_por_nombre(P1, por_uid[uid])[0])
            self.assertFalse(g.jugada_prohibida_por_nombre(P0, por_uid[uid])[0])
        no_mostrada = next(c for c in mano
                           if c.uid not in g._referencia_mostradas)
        self.assertFalse(g.jugada_prohibida_por_nombre(P1, no_mostrada)[0])

    def test_c1054_prohibe_por_nombre(self):
        g = base(122012)
        cap = con_capitan(g)
        mano = mano_rival(g, 2)
        disparar_etb(g, cap)
        mostrada = next(c for c in mano if c.uid in g._referencia_mostradas)
        numero = g.db.get(mostrada.def_id).numero
        copia = colocar_dracula(g, P1, numero, Zone.MANO)
        self.assertTrue(g.jugada_prohibida_por_nombre(P1, copia)[0])

    def test_c1054_menos_de_dos_cartas_no_rompe(self):
        g = base(122013)
        cap = con_capitan(g)
        mano_rival(g, 1)
        disparar_etb(g, cap)
        self.assertEqual(len(g._referencia_mostradas), 1)
        self.assertEqual(len(g.state.prohibiciones_jugar_por_nombre), 1)

    def test_c1054_sin_cartas_en_la_mano_no_rompe(self):
        g = base(122014)
        cap = con_capitan(g)
        disparar_etb(g, cap)
        self.assertEqual(tuple(getattr(g, "_referencia_mostradas", ())), ())
        self.assertEqual(g.state.prohibiciones_jugar_por_nombre, [])

    def test_c1054_al_atacar_tambien_muestra(self):
        g = base(122015)
        cap = con_capitan(g)
        cap.turno_entrada_juego = g.state.turno - 1
        mano_rival(g, 2)
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([cap.uid])
        responder_dracula(g)
        self.assertEqual(len(g._referencia_mostradas), 2)
        self.assertEqual(len(g.state.prohibiciones_jugar_por_nombre), 2)

    def test_c1054_caduca_en_tu_proximo_turno(self):
        g = base(122016)
        cap = con_capitan(g)
        mano = mano_rival(g, 2)
        disparar_etb(g, cap)
        mostrada = next(c for c in mano if c.uid in g._referencia_mostradas)
        self.assertTrue(g.jugada_prohibida_por_nombre(P1, mostrada)[0])
        g.state.turno += 1
        self.assertTrue(g.jugada_prohibida_por_nombre(P1, mostrada)[0])
        g.state.turno += 1
        self.assertFalse(g.jugada_prohibida_por_nombre(P1, mostrada)[0])


if __name__ == "__main__":
    unittest.main()
