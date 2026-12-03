"""F4 D.COSTE/D.DANO: #130 Sem.

Un test por cláusula:

* Indestructible (impresa);
* si el OPONENTE controla cuatro o más Aliados, puede jugarse al comienzo del
  Bloqueo costando un Oro menos (la ventana y la condición son requisitos);
* durante el turno en que entra en juego, su daño de combate es cinco.

Interpretación de IA (EDE), no ruling oficial.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida, relleno,
)
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
SEM = 130


def montar(seed=2100, rivales=4):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 12)
    relleno(g, P1, Zone.CASTILLO, 12)
    for _ in range(rivales):
        colocar(g, P1, 158, Zone.LINEA_DEFENSA)
    sem = colocar(g, P0, SEM, Zone.MANO)
    for _ in range(3):
        g.state.oro_de_prueba(P0)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g, sem


class Sem130(PlantillaCartas):
    def test_c130_entrada_del_catalogo(self):
        e = self.assert_entrada(SEM, completo_carta=True)
        self.assertEqual(e["condicion_momentos"],
                         [{"tipo": "controlas_al_menos", "de": "aliado",
                           "n": 4, "jugador": "rival"}])
        self.assertEqual(e["continuas"][0]["efectos"],
                         [{"tipo": "dano_combate_global", "valor": 5}])
        # Incompleta: la condicion del rival debe gatear el permiso de la
        # ventana `bloqueo`, no solo el descuento (AMB-064 solo fija este).
        self.assertTrue(e.get("pendiente"))
        self.assertEqual(e["momentos_jugar"], ["bloqueo"])
        cp = e["coste_propio"][0]
        self.assertEqual(cp["efecto"], "reducir")
        self.assertEqual(cp["n"], 1)
        conds = cp["condicion"]
        self.assertIn({"tipo": "controlas_al_menos", "de": "aliado", "n": 4,
                       "de_quien": "rival"}, conds)
        self.assertIn({"tipo": "en_ventana", "ventana": "bloqueo"}, conds)
        cont = e["continuas"][0]
        self.assertEqual(cont["ambito"], "solo_fuente")
        self.assertEqual(cont["condiciones"],
                         [{"tipo": "fuente_entro_este_turno"}])
        self.assertEqual(cont["efectos"][0],
                         {"tipo": "dano_combate_global", "valor": 5})

    def test_c130_indestructible(self):
        g, sem = montar(2101)
        colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        g.state.mover(sem, Zone.LINEA_DEFENSA, razon="test")
        self.assertTrue(g.es_indestructible(sem))

    def test_c130_descuento_solo_con_cuatro_rivales_y_en_el_bloqueo(self):
        # Dictamen 2026-11-06: con 3 rivales NO se habilita la ventana (el
        # permiso esta condicionado, no solo el descuento).
        g, sem = montar(2102, rivales=3)
        g.state.tp = TP.INICIO_BLOQUEO
        g.auto_avanzar()
        self.assertIsNone(g.state.ventana_fase)
        self.assertNotIn(sem.uid, [a.uid for a in g.acciones_legales(P0)
                                   if a.tipo.name == "JUGAR_CARTA"])

        g2, sem2 = montar(2103, rivales=4)
        # Fuera de la ventana (Vigilia) no hay descuento.
        self.assertEqual(g2.coste_efectivo(sem2, jugador=P0), 2)
        g2.state.tp = TP.INICIO_BLOQUEO
        g2.auto_avanzar()
        self.assertEqual(g2.state.ventana_fase, "bloqueo")
        self.assertEqual(g2.coste_efectivo(sem2, jugador=P0), 1)

    def test_c130_no_cuenta_aliados_rivales_fuera_del_juego(self):
        # Con 3 Aliados rivales en juego y un cuarto en el Castillo no se
        # habilita la ventana: la condicion cuenta solo cartas EN JUEGO.
        g, sem = montar(2107, rivales=3)
        colocar(g, P1, 158, Zone.CASTILLO)
        g.state.tp = TP.INICIO_BLOQUEO
        g.auto_avanzar()
        self.assertIsNone(g.state.ventana_fase)
        self.assertNotIn(sem.uid, [a.uid for a in g.acciones_legales(P0)
                                   if a.tipo.name == "JUGAR_CARTA"])

    def test_c130_se_ofrece_en_la_ventana_de_bloqueo(self):
        g, sem = montar(2104)
        g.state.tp = TP.INICIO_BLOQUEO
        g.auto_avanzar()
        self.assertEqual(g.state.ventana_fase, "bloqueo")
        self.assertIn(sem.uid, [a.uid for a in g.acciones_legales(P0)
                                if a.tipo.name == "JUGAR_CARTA"])

    def _con_sem(self, seed):
        g, sem = montar(seed)
        g.state.mover(sem, Zone.LINEA_DEFENSA, razon="test")
        sem.turno_entrada_juego = g.state.turno
        return g, sem

    def _total(self, g):
        return g._plan_dano_combate(registrar=False)["dano_total"]

    def test_c130_reemplaza_la_instancia_total_por_cinco(self):
        # Tres atacantes de Fuerza 3 sumarian 9: la instancia pasa a 5.
        g, sem = self._con_sem(2105)
        ats = [colocar(g, P0, 158, Zone.LINEA_ATAQUE) for _ in range(3)]
        g.atacantes = [a.uid for a in ats]
        self.assertEqual(self._total(g), 5)

    def test_c130_un_solo_atacante_de_2_pasa_a_5(self):
        g, sem = self._con_sem(2108)
        a = colocar(g, P0, 158, Zone.LINEA_ATAQUE)
        g.atacantes = [a.uid]
        self.assertEqual(g.fuerza_efectiva(a), 3)
        self.assertEqual(self._total(g), 5)

    def test_c130_sin_dano_no_crea_cinco(self):
        g, sem = self._con_sem(2109)
        self.assertEqual(self._total(g), 0)

    def test_c130_tambien_reemplaza_el_ataque_rival(self):
        # Sem es global durante el turno: si ataca el rival, su instancia
        # tambien pasa a 5.
        g, sem = self._con_sem(2110)
        g.state.turno_de = 1
        g.state.activo = 1
        g.state.inactivo = 0
        ats = [colocar(g, P1, 158, Zone.LINEA_ATAQUE) for _ in range(2)]
        g.atacantes = [a.uid for a in ats]
        self.assertEqual(self._total(g), 5)

    def test_c130_con_doble_el_total_sigue_siendo_5(self):
        from myl.engine.cards import EFECTO_DANO_COMBATE, EfectoTemporal

        g, sem = self._con_sem(2111)
        a = colocar(g, P0, 158, Zone.LINEA_ATAQUE)
        a.efectos_temporales.append(EfectoTemporal(
            clave=EFECTO_DANO_COMBATE, fuente=None,
            expiracion="fin_turno", datos={"modo": "doble"}))
        g.atacantes = [a.uid]
        # 2 x 2 = 4 tras el calculo, pero el reemplazo global lo deja en 5.
        self.assertEqual(self._total(g), 5)

    def test_c130_la_fuente_del_dano_es_sem(self):
        g, sem = self._con_sem(2115)
        a = colocar(g, P0, 158, Zone.LINEA_ATAQUE)
        g.atacantes = [a.uid]
        plan = g._plan_dano_combate(registrar=False)
        filas = {f["atacante"]: f["dano"] for f in plan["detalle"]}
        self.assertEqual(filas.get(a.uid), 0)
        self.assertEqual(filas.get(sem.uid), 5)

    def test_c130_dos_instancias_en_el_mismo_turno(self):
        g, sem = self._con_sem(2116)
        a1 = colocar(g, P0, 158, Zone.LINEA_ATAQUE)
        g.atacantes = [a1.uid]
        primera = self._total(g)
        # Segunda instancia del mismo turno: otro ataque/calculo de dano.
        g.atacantes = []
        a2 = colocar(g, P0, 158, Zone.LINEA_ATAQUE)
        g.atacantes = [a2.uid]
        segunda = self._total(g)
        self.assertEqual(primera, 5)
        self.assertEqual(segunda, 5)

    def test_c130_sin_sem_no_reemplaza(self):
        g, sem = montar(2112)
        ats = [colocar(g, P0, 158, Zone.LINEA_ATAQUE) for _ in range(3)]
        g.atacantes = [a.uid for a in ats]
        self.assertEqual(self._total(g), 9)

    def test_c130_anular_prevalece_y_no_crea_cinco(self):
        from myl.engine.cards import EFECTO_DANO_COMBATE, EfectoTemporal

        g, sem = self._con_sem(2113)
        a = colocar(g, P0, 158, Zone.LINEA_ATAQUE)
        a.efectos_temporales.append(EfectoTemporal(
            clave=EFECTO_DANO_COMBATE, fuente=None,
            expiracion="fin_turno", datos={"modo": "anula"}))
        g.atacantes = [a.uid]
        self.assertEqual(self._total(g), 0)

    def test_c130_fuera_del_turno_de_entrada_no_reemplaza(self):
        g, sem = self._con_sem(2114)
        ats = [colocar(g, P0, 158, Zone.LINEA_ATAQUE) for _ in range(3)]
        g.atacantes = [a.uid for a in ats]
        g.state.turno += 1
        self.assertEqual(self._total(g), 9)


if __name__ == "__main__":
    unittest.main()
