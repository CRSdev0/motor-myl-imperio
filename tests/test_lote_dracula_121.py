"""Lote 121 de la edicion Dracula: #1075 COMER INSECTOS.

Clausulas (texto impreso):
1. «Exhumar.» (palabra clave impresa).
2. «Destruye hasta dos cartas con habilidad de coste 1 o más que controles».
3. «Tus Aliados ganan tanta Fuerza como cartas hayas Destruido de esta forma».
4. «y su daño no puede ser prevenido».

(1)-(3) son data (Exhumar impresa, Destruir 0..2 con filtro, Fuerza por
`resultado_paso`). (4) es el unico nucleo: el estado `dano_no_prevenible`, que
`dano_recibido` respeta (porcion exenta frente a `suprimir_dano` y
restricciones `recibir_dano`) y `_aporte` ignora en la prevencion de ventana de
combate. Las reducciones numericas siguen aplicandose (AMB-260).
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula,
    jugar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)

from myl.engine import efectos as E  # noqa: E402
from myl.engine.cards import EXP_PERMANENTE, EXP_FIN_TURNO, estado_temporal  # noqa: E402
from myl.engine import filtros as F  # noqa: E402

P0, P1 = 0, 1
COMER = 1075
CON_HAB1 = 1189     # Vukodlak: Aliado coste 1 con habilidad
CON_HAB2 = 1046     # Sombra Eterea: Talisman coste 1 con habilidad
COSTE0 = 1016       # Transformacion de Lucy: Talisman coste 0 con habilidad


def base(seed, *, castillo=8):
    g = partida_dracula(seed)
    g.state.turno = 5
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    for j in (P0, P1):
        relleno_dracula(g, j, Zone.CASTILLO, castillo,
                        excluir=(COMER, CON_HAB1, CON_HAB2, COSTE0))
    return g


def resolver(g, *, elegir=(), vaciar=False):
    tal = colocar_dracula(g, P0, COMER, Zone.MANO)
    jugar_dracula(g, tal)
    responder_dracula(g, elegir=elegir, vaciar=vaciar)
    return tal


def con_candidatas(g, *, tercero=True):
    """Dos/tres cartas con habilidad de coste 1 + una de coste 0."""
    a1 = colocar_dracula(g, P0, CON_HAB1, Zone.LINEA_DEFENSA)
    a1.turno_entrada_juego = g.state.turno - 1
    a2 = colocar_dracula(g, P0, CON_HAB2, Zone.LINEA_DEFENSA)
    a3 = colocar_dracula(g, P0, COSTE0, Zone.LINEA_APOYO) if tercero else None
    return a1, a2, a3


class ComerInsectos1075(PlantillaDracula):
    # --- catalogo -----------------------------------------------------
    def test_c1075_entrada_del_catalogo(self):
        e = self.assert_entrada(COMER, completo_carta=True)
        prog = e["resolucion_talisman"]["programa"]
        self.assertEqual([p.get("v") or p.get("op") for p in prog],
                         ["registro_pasos", "destruir", "registro_pasos",
                          "modificar_fuerza", "conceder_estado"])
        destruir = prog[1]["params"]
        (ranura,) = e["resolucion_talisman"]["objetivos_declaracion"]
        self.assertEqual(ranura, {"clave":"comer1075_destruir_propias",
            "clase":"carta",
            "zonas":["linea_defensa","linea_ataque","linea_apoyo",
                     "reserva_oro","oro_pagado"],
            "de":"propio","filtro":"con_habilidad_coste_1_o_mas",
            "n":2,"minimo":0})
        self.assertEqual(destruir, {"carta":{"ref":ranura["clave"]}})
        self.assertEqual(prog[3]["params"]["n"],
                         {"tipo": "resultado_paso", "clave": "destruidas",
                          "medida": "cartas"})
        self.assertEqual(prog[4]["params"]["estado"], "dano_no_prevenible")

    def test_c1075_exhumar_impreso(self):
        g = base(121001)
        tal = colocar_dracula(g, P0, COMER, Zone.MANO)
        self.assertTrue(g._tiene_exhumar(tal))

    # --- clausula 2: destruye hasta dos con habilidad de coste 1+ -----
    def test_c1075_destruye_hasta_dos_con_habilidad_coste_1(self):
        g = base(121002)
        a1, a2, a3 = con_candidatas(g)
        resolver(g, elegir=[a1.uid, a2.uid])
        self.assertEqual(a1.zona, Zone.CEMENTERIO)
        self.assertEqual(a2.zona, Zone.CEMENTERIO)
        self.assertEqual(a3.zona, Zone.LINEA_APOYO)

    def test_c1075_coste_0_no_es_candidata(self):
        g = base(121003)
        a1, a2, a3 = con_candidatas(g)
        tal = colocar_dracula(g, P0, COMER, Zone.MANO)
        jugar_dracula(g, tal)
        e = g.elecciones[0]
        self.assertIn(a1.uid, e.candidatos)
        self.assertIn(a2.uid, e.candidatos)
        self.assertNotIn(a3.uid, e.candidatos)
        responder_dracula(g, elegir=[a1.uid, a2.uid])

    def test_c1075_puede_destruir_una(self):
        g = base(121004)
        a1, a2, _a3 = con_candidatas(g)
        testigo = relleno_dracula(g, P0, Zone.LINEA_DEFENSA, 1,
                                  excluir=(COMER, CON_HAB1, CON_HAB2,
                                           COSTE0))[0]
        impresa = g.db.get(testigo.def_id).fuerza or 0
        resolver(g, elegir=[a1.uid])
        self.assertEqual(a1.zona, Zone.CEMENTERIO)
        self.assertEqual(a2.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(testigo), impresa + 1)

    def test_c1075_puede_no_destruir_ninguna(self):
        g = base(121005)
        a1, a2, _a3 = con_candidatas(g)
        testigo = relleno_dracula(g, P0, Zone.LINEA_DEFENSA, 1,
                                  excluir=(COMER, CON_HAB1, CON_HAB2,
                                           COSTE0))[0]
        impresa = g.db.get(testigo.def_id).fuerza or 0
        resolver(g, vaciar=True)
        self.assertEqual(a1.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(a2.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(testigo), impresa)
        self.assertTrue(estado_temporal(testigo, "dano_no_prevenible"))

    def test_c1075_el_filtro_con_habilidad(self):
        from dataclasses import replace
        filtro = F.filtro_por_nombre("con_habilidad")
        con_texto = def_de_dracula(CON_HAB1)
        self.assertTrue(filtro(con_texto, None))
        sin_texto = replace(con_texto, habilidad="")
        self.assertFalse(filtro(sin_texto, None))

    # --- clausula 3: Fuerza por el turno; nombre historico de test ----
    def test_c1075_fuerza_permanente_por_cada_destruida(self):
        g = base(121006)
        a1, a2, _a3 = con_candidatas(g)
        testigo = relleno_dracula(g, P0, Zone.LINEA_DEFENSA, 1,
                                  excluir=(COMER, CON_HAB1, CON_HAB2,
                                           COSTE0))[0]
        impresa = g.db.get(testigo.def_id).fuerza or 0
        resolver(g, elegir=[a1.uid, a2.uid])
        self.assertEqual(g.fuerza_efectiva(testigo), impresa + 2)
        efectos = [e for e in testigo.efectos_temporales if e.clave == "fuerza"]
        self.assertTrue(efectos)
        self.assertEqual(efectos[-1].expiracion, EXP_FIN_TURNO)

    def test_c1075_marca_solo_a_tus_aliados(self):
        g = base(121007)
        a1, a2, _a3 = con_candidatas(g)
        propio = relleno_dracula(g, P0, Zone.LINEA_DEFENSA, 1,
                                 excluir=(COMER, CON_HAB1, CON_HAB2,
                                          COSTE0))[0]
        rival = relleno_dracula(g, P1, Zone.LINEA_DEFENSA, 1,
                                excluir=(COMER, CON_HAB1, CON_HAB2,
                                         COSTE0))[0]
        resolver(g, elegir=[a1.uid, a2.uid])
        self.assertTrue(estado_temporal(propio, "dano_no_prevenible"))
        self.assertFalse(estado_temporal(rival, "dano_no_prevenible"))

    # --- clausula 4: su daño no puede ser prevenido -------------------
    def test_c1075_el_dano_directo_marcado_ignora_suprimir_dano(self):
        g = base(121010)
        a1, a2, _a3 = con_candidatas(g)
        marcado = relleno_dracula(g, P0, Zone.LINEA_DEFENSA, 1,
                                  excluir=(COMER, CON_HAB1, CON_HAB2,
                                           COSTE0))[0]
        resolver(g, elegir=[a1.uid, a2.uid])
        sin_marca = relleno_dracula(g, P0, Zone.LINEA_DEFENSA, 1,
                                    excluir=(COMER, CON_HAB1, CON_HAB2,
                                             COSTE0))[0]
        relleno_dracula(g, P1, Zone.CASTILLO, 4, excluir=(COMER,))
        E.suprimir_dano(g, P1, via="directo", vigencia="fin_turno")
        # El Aliado marcado no es prevenido; el que no lleva la marca sí.
        self.assertEqual(len(E.botar(g, P0, n=1, a="rival",
                                    fuente=marcado)), 1)
        self.assertFalse(estado_temporal(sin_marca, "dano_no_prevenible"))
        self.assertEqual(E.botar(g, P0, n=1, a="rival", fuente=sin_marca), [])

    def test_c1075_el_dano_de_combate_marcado_no_se_suprime(self):
        g = base(121011)
        atacante = colocar_dracula(g, P0, CON_HAB1, Zone.LINEA_DEFENSA)
        atacante.turno_entrada_juego = g.state.turno - 1
        g.state.agregar_efecto_temporal(
            atacante, "estado", estado="dano_no_prevenible",
            expiracion=EXP_PERMANENTE)
        E.suprimir_dano(g, P1, via="combate", vigencia="fin_turno")
        antes = len(g.state.jugadores[P1].castillo)
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([atacante.uid])
        g._declarar_bloqueo([])
        g._asignar_dano()
        responder_dracula(g)
        self.assertLess(len(g.state.jugadores[P1].castillo), antes)

    def test_c1075_sin_marca_el_dano_de_combate_si_se_suprime(self):
        g = base(121012)
        atacante = colocar_dracula(g, P0, CON_HAB1, Zone.LINEA_DEFENSA)
        atacante.turno_entrada_juego = g.state.turno - 1
        self.assertFalse(estado_temporal(atacante, "dano_no_prevenible"))
        E.suprimir_dano(g, P1, via="combate", vigencia="fin_turno")
        antes = len(g.state.jugadores[P1].castillo)
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([atacante.uid])
        g._declarar_bloqueo([])
        g._asignar_dano()
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes)


if __name__ == "__main__":
    unittest.main()
