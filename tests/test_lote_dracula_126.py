"""Lote 126 de la edicion Dracula: #1086 HOSTIAS CONSAGRADAS y #1126 PERUGIA.

Clausulas de #1086:
1. «Oro Inicial.»
2. «No puede perder su habilidad.»
3. «Para jugar cartas, los jugadores deben Barajar una carta de su mano si ya
   jugo dos o mas cartas del mismo tipo en el turno.»
4. «Si controlas Eternos, Faeries o Sacerdotes, los Aliados oponentes deben
   atacar si pueden.»

Clausulas de #1126:
1. «Cuando entra en juego, durante los proximos dos turnos, los jugadores solo
   pueden jugar una carta de cada tipo por turno.»
2. «Cuando sea Desterrado por un Aliado, puedes pagar un Oro para buscar un
   Aliado en cada Castillo, Desterrarlos y Robar una carta.»

La clausula 3 de #1086 y la 1 de #1126 comparten el mismo contador por tipo y
turno del historial (`jugada` + `tipo_carta`), ya existente en el motor.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    CardType, PlantillaDracula, Zone, colocar_dracula, def_de_dracula,
    eventos_dracula, jugar_dracula, neutralizar_dracula, partida_dracula,
    relleno_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine import GameError  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
HOSTIAS = 1086
PERUGIA = 1126
ALIADO = 1152          # Duque Godofredo, Aliado 2/2
ETERNO = 1004          # Angel Jeremiel, Eterno
FAERIE = 1005          # Muma Padurii, Faerie
SACERDOTE = 1008       # Dr. Van Helsing, Sacerdote
TOTEM = 1048           # Abadia de Carfax, Totem de coste 1
ARMA = 1080            # Kukri, Arma de coste 1
ORO = 1129


def base(seed: int, *, pad: bool = False):
    """Partida limpia, en el turno 5 de P0 y en Vigilia Libre."""
    g = partida_dracula(seed)
    for j in (P0, P1):
        for z in Zone:
            g.state.jugadores[j].zona(z).clear()
    g.state.turno = 5
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False
    if pad:
        # El Castillo es tambien el mazo: sin relleno, mover o robar la ultima
        # carta declararia una derrota por castillo vacio que no se prueba.
        relleno_dracula(g, P0, Zone.CASTILLO, 4, tipo=CardType.ORO)
        relleno_dracula(g, P1, Zone.CASTILLO, 4, tipo=CardType.ORO)
    return g


def hostias(g, jugador: int = P0):
    h = colocar_dracula(g, jugador, HOSTIAS, Zone.RESERVA_ORO)
    g.registrar_habilidades_de(h)
    return h


def perugia(g, jugador: int = P0):
    p = colocar_dracula(g, jugador, PERUGIA, Zone.LINEA_APOYO)
    g.registrar_habilidades_de(p)
    return p


def en_mano(g, jugador: int, n: int) -> list:
    """``n`` Aliados inertes en Mano, en orden de creacion."""
    out = []
    for _ in range(n):
        c = colocar_dracula(g, jugador, ALIADO, Zone.MANO)
        neutralizar_dracula(g, def_de_dracula(ALIADO))
        out.append(c)
    return out


def aliado_en(g, jugador: int, zona: Zone, numero: int = ALIADO):
    c = colocar_dracula(g, jugador, numero, zona)
    neutralizar_dracula(g, def_de_dracula(numero))
    return c


def jugada(g, jugador: int) -> int:
    return g.state.contar_historial(jugador, "este", "jugada",
                                    tipos=("aliado",))


class Hostias1086(PlantillaDracula):
    # --- catalogo -----------------------------------------------------
    def test_c1086_entrada_del_catalogo(self):
        e = self.assert_entrada(HOSTIAS, completo_carta=True)
        d = def_de_dracula(HOSTIAS)
        self.assertIs(d.tipo, CardType.ORO)
        self.assertTrue(d.es_oro_inicial)
        self.assertEqual(
            e["texto"],
            "Oro Inicial. No puede perder su habilidad. Para jugar cartas, "
            "los jugadores deben Barajar una carta de su mano si ya jugó dos "
            "o más cartas del mismo tipo en el turno. Si controlas Eternos, "
            "Faeries o Sacerdotes, los Aliados oponentes deben atacar si "
            "pueden.")
        self.assertEqual([r["prohibe"] for r in e["restricciones"]],
                         ["perder_habilidad", "jugar_mismo_tipo"])
        self.assertEqual(e["restricciones"][1]["n"], 2)
        self.assertEqual(e["restricciones"][1]["escape"],
                         {"accion": "barajar", "desde": "mano", "n": 1})
        self.assertEqual(e["continuas"][0]["ambito"], "aliados_oponentes")
        self.assertEqual(e["continuas"][0]["efectos"],
                         [{"tipo": "debe_atacar"}])

    # --- clausula 1: Oro Inicial --------------------------------------
    def test_c1086_es_oro_inicial(self):
        d = def_de_dracula(HOSTIAS)
        self.assertIs(d.tipo, CardType.ORO)
        self.assertTrue(d.es_oro_inicial)
        self.assertIsNone(d.coste_oro)

    # --- clausula 2: no puede perder su habilidad ---------------------
    def test_c1086_no_puede_perder_su_habilidad(self):
        g = base(126001)
        h = hostias(g)
        self.assertTrue(C.protegida(g, h))
        self.assertEqual(E.perder_habilidad(g, P0, carta=h.uid), [])
        self.assertEqual(len(eventos_dracula(g, "perder_habilidad_denegada")),
                         1)

    # --- clausula 3: peaje de Barajar desde la tercera ----------------
    def test_c1086_la_tercera_del_mismo_tipo_exige_barajar(self):
        g = base(126002)
        hostias(g)
        spare, a1, a2, a3 = en_mano(g, P0, 4)
        jugar_dracula(g, a1)
        self.assertTrue(g.puede_jugar_carta(P0, a2)[0])
        jugar_dracula(g, a2)
        self.assertEqual(spare.zona, Zone.MANO)
        self.assertEqual(len(eventos_dracula(g, "peaje_jugar_mismo_tipo")), 0)
        self.assertTrue(g.puede_jugar_carta(P0, a3)[0])
        jugar_dracula(g, a3)
        self.assertEqual(spare.zona, Zone.CASTILLO)
        self.assertEqual(a3.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(eventos_dracula(g, "peaje_jugar_mismo_tipo")), 1)

    def test_c1086_sin_otra_carta_en_mano_no_puede_jugar_la_tercera(self):
        g = base(126003)
        hostias(g)
        a1, a2, a3 = en_mano(g, P0, 3)
        jugar_dracula(g, a1)
        jugar_dracula(g, a2)
        ok, motivo = g.puede_jugar_carta(P0, a3)
        self.assertFalse(ok)
        self.assertIn("Barajar", motivo)
        with self.assertRaises(GameError):
            jugar_dracula(g, a3)
        self.assertEqual(a3.zona, Zone.MANO)
        self.assertEqual(jugada(g, P0), 2)
        self.assertEqual(len(eventos_dracula(g, "peaje_jugar_mismo_tipo")), 0)

    def test_c1086_la_propia_carta_que_se_juega_no_paga_el_peaje(self):
        # Con solo la tercera carta en Mano no hay con que Barajar: la propia
        # carta que se esta jugando no es una carta legal para el peaje.
        g = base(126004)
        hostias(g)
        a1, a2, a3 = en_mano(g, P0, 3)
        jugar_dracula(g, a1)
        jugar_dracula(g, a2)
        self.assertFalse(g.puede_jugar_carta(P0, a3)[0])

    def test_c1086_el_peaje_aplica_al_oponente(self):
        g = base(126005)
        hostias(g, P0)
        spare, a1, a2, a3 = en_mano(g, P1, 4)
        jugar_dracula(g, a1)
        jugar_dracula(g, a2)
        self.assertTrue(g.puede_jugar_carta(P1, a3)[0])
        jugar_dracula(g, a3)
        self.assertEqual(spare.zona, Zone.CASTILLO)
        self.assertEqual(a3.zona, Zone.LINEA_DEFENSA)

    def test_c1086_no_grava_otro_tipo(self):
        g = base(126006)
        hostias(g)
        spare, a1, a2 = en_mano(g, P0, 3)
        totem = colocar_dracula(g, P0, TOTEM, Zone.MANO)
        neutralizar_dracula(g, def_de_dracula(TOTEM))
        jugar_dracula(g, a1)
        jugar_dracula(g, a2)
        jugar_dracula(g, totem)
        self.assertEqual(spare.zona, Zone.MANO)
        self.assertEqual(totem.zona, Zone.LINEA_APOYO)
        self.assertEqual(len(eventos_dracula(g, "peaje_jugar_mismo_tipo")), 0)

    def test_c1086_dos_copias_cobran_un_solo_peaje(self):
        g = base(126007)
        hostias(g)
        hostias(g)
        spare, a1, a2, a3 = en_mano(g, P0, 4)
        jugar_dracula(g, a1)
        jugar_dracula(g, a2)
        self.assertTrue(g.puede_jugar_carta(P0, a3)[0])
        jugar_dracula(g, a3)
        self.assertEqual(spare.zona, Zone.CASTILLO)
        self.assertEqual(len(eventos_dracula(g, "peaje_jugar_mismo_tipo")), 1)

    # --- clausula 4: los Aliados oponentes deben atacar ---------------
    def test_c1086_obliga_a_atacar_con_eterno_faerie_o_sacerdote(self):
        for i, numero in enumerate((ETERNO, FAERIE, SACERDOTE)):
            g = base(126010 + i)
            hostias(g)
            aliado_en(g, P0, Zone.LINEA_DEFENSA, numero)
            rival = aliado_en(g, P1, Zone.LINEA_DEFENSA)
            g.state.turno_de = g.state.activo = P1
            g.state.inactivo = P0
            self.assertIn(rival.uid,
                          [c.uid for c in g.atacantes_obligados(P1)])

    def test_c1086_sin_esa_raza_no_obliga(self):
        g = base(126020)
        hostias(g)
        rival = aliado_en(g, P1, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        self.assertEqual([c.uid for c in g.atacantes_obligados(P1)], [])
        self.assertIs(rival.zona, Zone.LINEA_DEFENSA)

    def test_c1086_solo_alcanza_a_los_aliados_oponentes(self):
        g = base(126021)
        hostias(g)
        aliado_en(g, P0, Zone.LINEA_DEFENSA, ETERNO)
        propio = aliado_en(g, P0, Zone.LINEA_DEFENSA)
        rival = aliado_en(g, P1, Zone.LINEA_DEFENSA)
        self.assertEqual(C.auras_que_afectan(g, propio), [])
        self.assertTrue(C.auras_que_afectan(g, rival))


class Perugia1126(PlantillaDracula):
    # --- catalogo -----------------------------------------------------
    def test_c1126_entrada_del_catalogo(self):
        e = self.assert_entrada(PERUGIA, completo_carta=True)
        etb = e["programa"][0]
        self.assertEqual(etb["evento"], "etb")
        self.assertEqual(etb["pasos"][0]["v"], "limitar_jugadas_por_tipo")
        self.assertEqual(etb["pasos"][0]["params"],
                         {"n": 1, "duracion": "dos_turnos"})
        salida = e["programa"][1]
        self.assertEqual(salida["evento"], "salida")
        self.assertEqual(salida["cuando"],
                         {"causa": "desterrada", "fuente_tipo": ["aliado"]})
        self.assertTrue(salida["opcional"])
        self.assertEqual(salida["coste"], {"tipo": "oro", "n": 1})
        self.assertEqual(
            [p.get("v") for p in salida["pasos"]],
            [None, "buscar", "buscar", "robar"])

    # --- clausula 1: una carta de cada tipo por turno -----------------
    def test_c1126_etb_limita_a_una_carta_de_cada_tipo(self):
        g = base(126100, pad=True)
        p = colocar_dracula(g, P0, PERUGIA, Zone.MANO)
        jugar_dracula(g, p)
        responder_dracula(g)
        self.assertEqual(g.limite_jugadas_por_tipo(), 1)
        totem2 = colocar_dracula(g, P0, TOTEM, Zone.MANO)
        neutralizar_dracula(g, def_de_dracula(TOTEM))
        self.assertFalse(g.puede_jugar_carta(P0, totem2)[0])
        a1, a2 = en_mano(g, P0, 2)
        self.assertTrue(g.puede_jugar_carta(P0, a1)[0])
        jugar_dracula(g, a1)
        ok, motivo = g.puede_jugar_carta(P0, a2)
        self.assertFalse(ok)
        self.assertIn("cada tipo", motivo)

    def test_c1126_el_limite_alcanza_a_los_dos_jugadores(self):
        g = base(126101, pad=True)
        p = colocar_dracula(g, P0, PERUGIA, Zone.MANO)
        jugar_dracula(g, p)
        responder_dracula(g)
        a1, a2 = en_mano(g, P0, 2)
        jugar_dracula(g, a1)
        self.assertFalse(g.puede_jugar_carta(P0, a2)[0])
        b1, b2 = en_mano(g, P1, 2)
        self.assertTrue(g.puede_jugar_carta(P1, b1)[0])
        jugar_dracula(g, b1)
        self.assertFalse(g.puede_jugar_carta(P1, b2)[0])

    def test_c1126_cuenta_lo_ya_jugado_este_turno_antes_del_etb(self):
        g = base(126102, pad=True)
        a0 = en_mano(g, P0, 1)[0]
        jugar_dracula(g, a0)
        p = colocar_dracula(g, P0, PERUGIA, Zone.MANO)
        jugar_dracula(g, p)
        responder_dracula(g)
        a1 = en_mano(g, P0, 1)[0]
        self.assertEqual(g.limite_jugadas_por_tipo(), 1)
        self.assertFalse(g.puede_jugar_carta(P0, a1)[0])

    def test_c1126_permite_otro_tipo(self):
        g = base(126103, pad=True)
        p = colocar_dracula(g, P0, PERUGIA, Zone.MANO)
        jugar_dracula(g, p)
        responder_dracula(g)
        a = en_mano(g, P0, 1)[0]
        jugar_dracula(g, a)
        arma = colocar_dracula(g, P0, ARMA, Zone.MANO)
        neutralizar_dracula(g, def_de_dracula(ARMA))
        self.assertTrue(g.puede_jugar_carta(P0, arma)[0])
        jugar_dracula(g, arma, objetivo=a.uid)
        self.assertEqual(arma.zona, Zone.LINEA_APOYO)
        arma2 = colocar_dracula(g, P0, 1081, Zone.MANO)
        neutralizar_dracula(g, def_de_dracula(1081))
        self.assertFalse(g.puede_jugar_carta(P0, arma2)[0])

    def test_c1126_el_limite_dura_el_turno_actual_y_el_siguiente(self):
        g = base(126104, pad=True)
        p = colocar_dracula(g, P0, PERUGIA, Zone.MANO)
        jugar_dracula(g, p)
        responder_dracula(g)
        self.assertEqual(g.limite_jugadas_por_tipo(), 1)
        g.state.turno = 6
        self.assertEqual(g.limite_jugadas_por_tipo(), 1)
        g.state.turno = 7
        self.assertIsNone(g.limite_jugadas_por_tipo())

    # --- clausula 2: Desterrado por un Aliado -------------------------
    def _escena_salida(self, seed, *, pad=True):
        g = base(seed, pad=pad)
        p = perugia(g)
        return g, p

    def test_c1126_desterrado_por_aliado_paga_busca_destierra_y_roba(self):
        g, p = self._escena_salida(126200)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        objetivo_p = aliado_en(g, P0, Zone.CASTILLO, ETERNO)
        objetivo_r = aliado_en(g, P1, Zone.CASTILLO, ALIADO)
        atacante = aliado_en(g, P1, Zone.LINEA_DEFENSA)
        mano_antes = len(g.state.jugadores[P0].mano)
        self.assertTrue(g.desterrar(p, fuente=atacante))
        self.assertTrue(g.elecciones)
        responder_dracula(g)
        self.assertIs(objetivo_p.zona, Zone.DESTIERRO)
        self.assertIs(objetivo_r.zona, Zone.DESTIERRO)
        self.assertIn(objetivo_p,
                      list(g.state.jugadores[P0].zona(Zone.DESTIERRO)))
        self.assertIn(objetivo_r,
                      list(g.state.jugadores[P1].zona(Zone.DESTIERRO)))
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 1)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.RESERVA_ORO)), 1)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.ORO_PAGADO)), 1)
        busquedas = eventos_dracula(g, "buscar_resuelto")
        self.assertEqual([b.datos["origen"] for b in busquedas],
                         ["castillo_propio", "castillo_rival"])
        self.assertTrue(all(b.datos.get("completado") for b in busquedas))

    def test_c1126_si_no_es_desterrado_por_un_aliado_no_dispara(self):
        g, p = self._escena_salida(126201)
        g.state.oro_de_prueba(P0)
        objetivo = aliado_en(g, P0, Zone.CASTILLO, ETERNO)
        totem = aliado_en(g, P1, Zone.LINEA_APOYO, TOTEM)
        g.desterrar(p, fuente=totem)
        self.assertFalse(g.elecciones)
        self.assertIs(objetivo.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.RESERVA_ORO)), 1)
        self.assertEqual(eventos_dracula(g, "coste_pagado"), [])

    def test_c1126_sin_oro_no_se_ofrece(self):
        g, p = self._escena_salida(126202)
        objetivo = aliado_en(g, P0, Zone.CASTILLO, ETERNO)
        atacante = aliado_en(g, P1, Zone.LINEA_DEFENSA)
        g.desterrar(p, fuente=atacante)
        self.assertFalse(g.elecciones)
        self.assertIs(objetivo.zona, Zone.CASTILLO)
        self.assertEqual(eventos_dracula(g, "coste_pagado"), [])
        self.assertEqual(eventos_dracula(g, "buscar_resuelto"), [])

    def test_c1126_se_puede_declinar_sin_pagar_ni_mover(self):
        g, p = self._escena_salida(126203)
        g.state.oro_de_prueba(P0)
        objetivo = aliado_en(g, P0, Zone.CASTILLO, ETERNO)
        atacante = aliado_en(g, P1, Zone.LINEA_DEFENSA)
        g.desterrar(p, fuente=atacante)
        self.assertTrue(g.elecciones)
        responder_dracula(g, aceptar=False)
        self.assertIs(objetivo.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.RESERVA_ORO)), 1)
        self.assertEqual(eventos_dracula(g, "coste_pagado"), [])
        self.assertEqual(eventos_dracula(g, "buscar_resuelto"), [])

    def test_c1126_si_un_castillo_no_tiene_aliado_el_otro_si_resuelve(self):
        g, p = self._escena_salida(126204)
        g.state.oro_de_prueba(P0)
        objetivo_p = aliado_en(g, P0, Zone.CASTILLO, ETERNO)
        castillo_rival_antes = len(g.state.jugadores[P1].zona(Zone.CASTILLO))
        atacante = aliado_en(g, P1, Zone.LINEA_DEFENSA)
        g.desterrar(p, fuente=atacante)
        responder_dracula(g)
        self.assertIs(objetivo_p.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)),
                         castillo_rival_antes)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)
        busquedas = eventos_dracula(g, "buscar_resuelto")
        self.assertEqual([b.datos["origen"] for b in busquedas],
                         ["castillo_propio", "castillo_rival"])
        self.assertEqual(busquedas[0].datos["movidas"], [objetivo_p.uid])
        self.assertEqual(busquedas[1].datos["movidas"], [])

    def test_c1126_paga_exactamente_un_oro(self):
        g, p = self._escena_salida(126205)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        aliado_en(g, P0, Zone.CASTILLO, ETERNO)
        atacante = aliado_en(g, P1, Zone.LINEA_DEFENSA)
        g.desterrar(p, fuente=atacante)
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.RESERVA_ORO)), 1)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.ORO_PAGADO)), 1)


if __name__ == "__main__":
    unittest.main()
