"""Lote 89 de la edicion Dracula: #1074 REGRESA LUCY.

Clausulas:
1. Puedes jugarlo al comienzo de cualquier Fase.
2. Elige uno o mas Aliados para que ataquen o bloqueen este turno si pueden.
3. Destruye una carta de coste 2 o menos.

El "a que Aliados bloquean" se apoya en la cobertura forzada del motor
(`debe_bloquear`): los Aliados marcados deben cubrir atacantes legales.
Ver `DRACULA_DECISIONES.md`, lote 89.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula,
    jugar_dracula, neutralizar_dracula, partida_dracula, responder_dracula,
)
from myl.engine.cards import estado_temporal  # noqa: E402

P0, P1 = 0, 1
LUCY = 1074
ALIADO_1 = 1050     # coste 1
ALIADO_2 = 1152     # coste 2
ALIADO_3 = 1001     # coste 3
ATACANTE = 1043     # Aliado para atacar


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def montar(seed):
    g = partida_dracula(seed)
    lucy = colocar_dracula(g, P0, LUCY, Zone.MANO)
    g.registrar_habilidades_de(lucy)
    return g, lucy


class RegresaLucy1074(PlantillaDracula):
    def test_c1074_entrada_del_catalogo(self):
        e = self.assert_entrada(LUCY, completo_carta=True)
        self.assertEqual(e["resolucion_talisman"]["momentos"],
                         ["cualquier_fase", "bloqueo_defensor"])
        resolucion = e["resolucion_talisman"]
        self.assertEqual(resolucion["elige"], 1)
        modos = {m["id"]: m for m in resolucion["modos_declaracion"]}
        self.assertEqual(set(modos), {"ataque_bloqueo", "destruir"})
        (ranura,) = modos["ataque_bloqueo"]["objetivos_declaracion"]
        self.assertEqual(ranura["filtro"], "aliado")
        self.assertEqual(ranura["zonas"], ["linea_defensa"])
        self.assertEqual(ranura["minimo"], 1)
        estados = [p["params"]["estado"]
                   for p in modos["ataque_bloqueo"]["programa"]]
        self.assertEqual(estados, ["debe_atacar", "debe_bloquear"])
        (ranura_d,) = modos["destruir"]["objetivos_declaracion"]
        self.assertEqual(ranura_d["filtro"], "coste_2_o_menos")
        self.assertEqual(modos["destruir"]["programa"][0]["v"], "destruir")

    def test_c1074_modo_ataque_bloqueo_marca_los_aliados(self):
        g, lucy = montar(1074001)
        aliado = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        jugar_dracula(g, lucy)
        responder_dracula(g, opcion="ataque_bloqueo", elegir=[aliado.uid])
        self.assertTrue(estado_temporal(aliado, "debe_atacar"))
        self.assertTrue(estado_temporal(aliado, "debe_bloquear"))
        self.assertIs(lucy.zona, Zone.CEMENTERIO)

    def test_c1074_modo_ataque_bloqueo_fuerza_el_bloqueo(self):
        g, lucy = montar(1074002)
        bloqueador = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        jugar_dracula(g, lucy)
        responder_dracula(g, opcion="ataque_bloqueo",
                          elegir=[bloqueador.uid])
        atacante = poner(g, P1, ATACANTE, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([atacante.uid])
        g.state.tp = TP.DECLARAR_BLOQUEO
        ofrecidas = [a for a in g.acciones_legales(P0)
                     if a.tipo.name == "DECLARAR_BLOQUEO"]
        self.assertTrue(ofrecidas)
        self.assertTrue(all(
            any(bloq == bloqueador.uid for bloq, _atq in a.pares)
            for a in ofrecidas))
        g._declarar_bloqueo([(bloqueador.uid, atacante.uid)])
        self.assertEqual(g.bloqueos, {bloqueador.uid: atacante.uid})

    def test_c1074_modo_ataque_bloqueo_obliga_a_atacar(self):
        g, lucy = montar(1074003)
        atacante = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        atacante.turno_entrada_juego = 0
        jugar_dracula(g, lucy)
        responder_dracula(g, opcion="ataque_bloqueo", elegir=[atacante.uid])
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.DECLARAR_ATAQUE
        self.assertIn(atacante, g.atacantes_obligados(P0))

    def test_c1074_modo_destruir_carta_de_coste_2_o_menos(self):
        g, lucy = montar(1074004)
        victima = poner(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        jugar_dracula(g, lucy)
        responder_dracula(g, opcion="destruir", elegir=[victima.uid])
        self.assertIs(victima.zona, Zone.CEMENTERIO)

    def test_c1074_modo_destruir_no_alcanza_coste_3(self):
        g, lucy = montar(1074005)
        caro = poner(g, P1, ALIADO_3, Zone.LINEA_DEFENSA)
        jugar_dracula(g, lucy)
        responder_dracula(g, opcion="destruir")
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)

    def test_c1074_dos_aliados_elegidos(self):
        g, lucy = montar(1074008)
        uno = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        otro = poner(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        jugar_dracula(g, lucy)
        responder_dracula(g, opcion="ataque_bloqueo",
                          elegir=[uno.uid, otro.uid])
        for carta in (uno, otro):
            self.assertTrue(estado_temporal(carta, "debe_atacar"))
            self.assertTrue(estado_temporal(carta, "debe_bloquear"))

    def test_c1074_momento_cualquier_fase(self):
        g, lucy = montar(1074006)
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.turno_de = g.state.activo = P0
        g.state.oro_de_prueba(P0)
        self.assertTrue(g._ventana_talisman(0, frozenset({"cualquier_fase"})))
        self.assertTrue(g.puede_jugar_carta(0, lucy)[0])


if __name__ == "__main__":
    unittest.main()
