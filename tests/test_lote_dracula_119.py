"""Lote 119 de la edicion Dracula: #1214 AUBREY.

Clausulas (texto impreso):
1. «Furia.» (palabra clave impresa).
2. «Cuando ataques con un sólo Aliado, busca en tu Castillo un Aliado o Arma de
   coste 2 o menos y juégalo sin pagar su coste».
3. «Si es un Aliado, entra en juego atacando».
4. «En Guerra de Talismanes, puedes jugar Armas y afectar a tus Aliados cuesta
   un Oro adicional».

(2) reutiliza el observador `ataque_declarado` (lote 117) y el Buscar/Jugar
gratuito ya existente. (3) es el verbo nuevo `entrar_en_ataque`. (4) es una
continua `permite_jugar` (data) mas `recargo_afectar` con `fases: ["BATALLA"]`.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula,
    eventos_dracula, neutralizar_dracula, partida_dracula, relleno_dracula,
    responder_dracula,
)

P0, P1 = 0, 1
AUBREY = 1214
ALIADO2 = 1035       # Aliado de coste 2 (se neutraliza en las pruebas)
ALIADO3 = 1001       # Aliado de coste 3: fuera del filtro
TALISMAN2 = 1077     # Talisman de coste 2: fuera del filtro (no es Aliado/Arma)
ARMA2 = 1047         # Arma de coste 2


def base(seed, *, castillo=5):
    g = partida_dracula(seed)
    g.state.turno = 5
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    for numero in (ALIADO2, ALIADO3, TALISMAN2, ARMA2):
        neutralizar_dracula(g, def_de_dracula(numero))
    for j in (P0, P1):
        relleno_dracula(g, j, Zone.CASTILLO, castillo,
                        excluir=(AUBREY, ALIADO2, ALIADO3, TALISMAN2, ARMA2))
    return g


def con_aubrey(g):
    aub = colocar_dracula(g, P0, AUBREY, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(aub)
    return aub


def atacar(g, n=1, atacante=P0):
    if atacante != P0:
        g.state.turno_de = g.state.activo = atacante
        g.state.inactivo = 1 - atacante
    atacantes = []
    for _ in range(n):
        a = relleno_dracula(g, atacante, Zone.LINEA_DEFENSA, 1,
                            excluir=(AUBREY, ALIADO2, ALIADO3, TALISMAN2,
                                     ARMA2))[0]
        a.turno_entrada_juego = g.state.turno - 1
        atacantes.append(a)
    g.state.tp = TP.DECLARAR_ATAQUE
    g._declarar_ataque([a.uid for a in atacantes])
    return atacantes


def jugables(g, uid, jugador=P0):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "JUGAR_CARTA" and a.uid == uid]


class Aubrey1214(PlantillaDracula):
    # --- catalogo -----------------------------------------------------
    def test_c1214_entrada_del_catalogo(self):
        e = self.assert_entrada(AUBREY, completo_carta=True)
        (trig,) = e["programa"]
        self.assertEqual(trig["evento"], "ataque_declarado")
        self.assertEqual(trig["cuando"],
                         {"jugador": "propio", "n_atacantes": 1})
        self.assertEqual([p.get("v") or p.get("op") for p in trig["pasos"]],
                         ["registro_pasos", "buscar", "registro_pasos",
                          "entrar_en_ataque"])
        buscar = trig["pasos"][1]["params"]
        self.assertEqual(buscar["filtro"], "aliado_o_arma_coste_2_o_menos")
        self.assertEqual((buscar["destino"], buscar["sin_pagar_coste_impreso"],
                          buscar["autorizar_jugar_desde_origen"]),
                         ("jugar", True, True))
        self.assertEqual(trig["pasos"][3]["params"]["carta"],
                         {"paso": "buscado"})
        claves = {c["clave"]: c for c in e["continuas"]}
        self.assertEqual(
            claves["cont:aubrey_armas_en_guerra"]["efectos"],
            [{"tipo": "permite_jugar", "carta_tipo": "arma",
              "ventana": "guerra"}])
        self.assertEqual(
            claves["cont:aubrey_afectar_aliados_cuesta_uno"]["efectos"],
            [{"tipo": "recargo_afectar", "n": 1, "fases": ["BATALLA"]}])

    # --- clausula 1: Furia --------------------------------------------
    def test_c1214_tiene_furia(self):
        g = base(119001)
        aub = con_aubrey(g)
        self.assertTrue(g.es_con_furia(aub))

    # --- clausula 2: busca y juega gratis con un solo atacante --------
    def test_c1214_con_un_solo_atacante_busca_y_juega_gratis(self):
        g = base(119002)
        con_aubrey(g)
        aliado = colocar_dracula(g, P0, ALIADO2, Zone.CASTILLO)
        atacar(g, 1)
        self.assertTrue(g.elecciones)
        responder_dracula(g, elegir=[aliado.uid])
        self.assertTrue(aliado.zona.en_juego)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.RESERVA_ORO)), 0)

    def test_c1214_con_dos_atacantes_no_se_ofrece(self):
        g = base(119003)
        con_aubrey(g)
        colocar_dracula(g, P0, ALIADO2, Zone.CASTILLO)
        atacar(g, 2)
        self.assertEqual(g.elecciones, [])

    def test_c1214_no_se_ofrece_al_atacar_el_rival(self):
        g = base(119004)
        con_aubrey(g)                      # Aubrey la controla P0
        colocar_dracula(g, P0, ALIADO2, Zone.CASTILLO)
        atacar(g, 1, atacante=P1)
        self.assertEqual(g.elecciones, [])

    def test_c1214_el_filtro_solo_admite_aliado_o_arma_de_coste_2(self):
        g = base(119005, castillo=0)
        con_aubrey(g)
        valido = colocar_dracula(g, P0, ALIADO2, Zone.CASTILLO)
        caro = colocar_dracula(g, P0, ALIADO3, Zone.CASTILLO)
        talisman = colocar_dracula(g, P0, TALISMAN2, Zone.CASTILLO)
        atacar(g, 1)
        e = g.elecciones[0]
        self.assertIn(valido.uid, e.candidatos)
        self.assertNotIn(caro.uid, e.candidatos)
        self.assertNotIn(talisman.uid, e.candidatos)

    def test_c1214_sin_candidatas_no_rompe(self):
        g = base(119006, castillo=0)
        con_aubrey(g)
        colocar_dracula(g, P0, ALIADO3, Zone.CASTILLO)
        colocar_dracula(g, P0, TALISMAN2, Zone.CASTILLO)
        atacar(g, 1)
        responder_dracula(g)
        self.assertFalse(g.elecciones)
        self.assertEqual(len(g.atacantes), 1)
        resueltos = eventos_dracula(g, "buscar_resuelto")
        self.assertTrue(resueltos)
        self.assertIn(resueltos[-1].datos.get("motivo"),
                      {"sin_candidatas", "sin_candidatas_legales"})

    # --- clausula 3: si es Aliado, entra atacando ---------------------
    def test_c1214_si_es_aliado_entra_atacando(self):
        g = base(119010)
        con_aubrey(g)
        aliado = colocar_dracula(g, P0, ALIADO2, Zone.CASTILLO)
        atacar(g, 1)
        responder_dracula(g, elegir=[aliado.uid])
        self.assertEqual(aliado.zona, Zone.LINEA_ATAQUE)
        self.assertIn(aliado.uid, g.atacantes)
        self.assertEqual(len(g.atacantes), 2)

    def test_c1214_si_es_arma_no_entra_en_atacantes(self):
        g = base(119011)
        con_aubrey(g)
        arma = colocar_dracula(g, P0, ARMA2, Zone.CASTILLO)
        atacar(g, 1)
        responder_dracula(g, elegir=[arma.uid])
        self.assertEqual(arma.zona, Zone.LINEA_APOYO)   # equipada
        self.assertNotIn(arma.uid, g.atacantes)
        self.assertEqual(len(g.atacantes), 1)

    def test_c1214_el_aliado_entrante_dispara_su_ataque(self):
        g = base(119012)
        con_aubrey(g)
        aliado = colocar_dracula(g, P0, ALIADO2, Zone.CASTILLO)
        g.habilidades[aliado.def_id] = {
            "nombre": "Fixture ataque", "completo": False,
            "completo_carta": False,
            "programa": [{"evento": "ataque", "clave": "fix:ataque",
                          "op": "secuencia",
                          "pasos": [{"v": "robar", "params": {"n": 1}}]}]}
        atacar(g, 1)
        antes = len(eventos_dracula(g, "robar"))
        responder_dracula(g, elegir=[aliado.uid])
        self.assertEqual(len(eventos_dracula(g, "robar")), antes + 1)
        self.assertEqual(aliado.zona, Zone.LINEA_ATAQUE)

    # --- clausula 4: Armas en Guerra y afectar +1 ---------------------
    def test_c1214_en_guerra_puede_jugar_armas(self):
        g = base(119020)
        con_aubrey(g)
        arma = colocar_dracula(g, P0, ARMA2, Zone.MANO)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        g.state.tp = TP.GUERRA_TALISMANES
        self.assertTrue(jugables(g, arma.uid))

    def test_c1214_sin_aubrey_no_puede_jugar_armas_en_guerra(self):
        g = base(119021)
        arma = colocar_dracula(g, P0, ARMA2, Zone.MANO)
        relleno_dracula(g, P0, Zone.LINEA_DEFENSA, 1,
                        excluir=(AUBREY, ALIADO2, ALIADO3, TALISMAN2, ARMA2))
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        g.state.tp = TP.GUERRA_TALISMANES
        self.assertFalse(jugables(g, arma.uid))

    def test_c1214_afectar_a_tus_aliados_cuesta_uno_en_batalla(self):
        g = base(119022)
        aub = con_aubrey(g)
        g.state.tp = TP.GUERRA_TALISMANES
        self.assertEqual(g.recargo_por_afectar(P1, (aub.uid,)), 1)

    def test_c1214_el_recargo_no_aplica_fuera_de_batalla(self):
        g = base(119023)
        aub = con_aubrey(g)
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(g.recargo_por_afectar(P1, (aub.uid,)), 0)

    def test_c1214_el_recargo_cesa_al_salir_aubrey(self):
        from myl.engine import efectos as E
        g = base(119024)
        aub = con_aubrey(g)
        aliado = relleno_dracula(g, P0, Zone.LINEA_DEFENSA, 1,
                                 excluir=(AUBREY, ALIADO2, ALIADO3,
                                          TALISMAN2, ARMA2))[0]
        g.state.tp = TP.GUERRA_TALISMANES
        self.assertEqual(g.recargo_por_afectar(P1, (aliado.uid,)), 1)
        E.destruir(g, P1, carta=aub.uid, a="rival")
        responder_dracula(g)
        self.assertTrue(aliado.zona.en_juego)
        self.assertEqual(g.recargo_por_afectar(P1, (aliado.uid,)), 0)


if __name__ == "__main__":
    unittest.main()
