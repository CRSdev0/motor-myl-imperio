"""Lote 105 de la edicion Dracula: #1063 AMO DE LAS CADENAS.

Clausulas:
1. No puedes controlar mas copias (limite de ENTRADA).
2. Cuando busques un Aliado, puedes jugarlo desde tu Mano sin pagar su coste.
3. Cuando ataca, puedes elegir un Aliado oponente para que lo bloquee si puede.
4. No puede portar Armas.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, CardType, PlantillaDracula, TP, Zone, activaciones_dracula,
    colocar_dracula, def_de_dracula, eventos_dracula, neutralizar_dracula,
    partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import efectos as E  # noqa: E402

P0, P1 = 0, 1
AMO = 1063
FIXTURE = 1152        # ficha con la busqueda; se neutraliza en estas partidas
ALIADO_R = 1156
ARMA = 1080


def montar(seed, filtro="aliado", con_castillo=True):
    g = partida_dracula(seed)
    d = def_de_dracula(FIXTURE)
    neutralizar_dracula(g, d)
    params = {"n": 1, "origen": "castillo_propio", "destino": "mano",
              "hasta": True}
    if filtro is not None:
        params["filtro"] = filtro
    g.habilidades[d.id] = {"activadas": [{
        "clave": "t:buscar", "texto": "busca", "una_vez_por_turno": True,
        "programa": [{"v": "buscar", "params": params}],
    }]}
    fix = colocar_dracula(g, P0, FIXTURE, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(fix)
    amo = colocar_dracula(g, P0, AMO, Zone.MANO)
    g.registrar_habilidades_de(amo)
    if con_castillo:
        relleno_dracula(g, P0, Zone.CASTILLO, 4)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    return g, fix, amo


def activar_busqueda(g, fix):
    acc = [a for a in activaciones_dracula(g, fix) if a.objetivo is None]
    if not acc:
        raise AssertionError("la busqueda de la ficha no se ofrece")
    g.aplicar(acc[0])


def jugar_amo(g, amo):
    g.state.oro_de_prueba(P0)
    g.aplicar(Action.jugar(amo.uid))


class AmoDeLasCadenas1063(PlantillaDracula):
    def test_c1063_entrada_del_catalogo(self):
        e = self.assert_entrada(AMO, completo_carta=True)
        buscar, ataque = e["programa"]
        self.assertEqual(buscar["evento"], "buscar")
        self.assertEqual(buscar["cuando"],
                         {"jugador": "propio", "tipos": ["aliado"]})
        self.assertEqual(buscar["desde_zonas"], ["Mano"])
        self.assertIs(buscar["opcional"], True)
        self.assertEqual(buscar["condiciones"],
                         [{"tipo": "fuente_en_zona", "zonas": ["mano"]}])
        (paso,) = buscar["pasos"]
        self.assertEqual(paso["v"], "jugar")
        self.assertEqual(paso["params"],
                         {"carta": "fuente", "origen": "mano",
                          "sin_coste": True})
        self.assertEqual(ataque["evento"], "ataque")
        (ranura,) = ataque["objetivos_declaracion"]
        self.assertEqual((ranura["de"], ranura["filtro"]), ("rival", "aliado"))
        self.assertEqual(ataque["pasos"][0]["v"], "elegir_bloqueador")
        self.assertEqual(e["limites"], [{"tipo": "controlar_copias"}])
        (restr,) = e["restricciones"]
        self.assertEqual((restr["objetivo"], restr["prohibe"]),
                         ("propia", "portar_arma"))

    def test_c1063_limite_copias(self):
        g = partida_dracula(1051001)
        colocar_dracula(g, P0, AMO, Zone.LINEA_DEFENSA)
        segunda = colocar_dracula(g, P0, AMO, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertFalse(
            g.puede_entrar_en_juego(segunda, P0, via="jugar")[0])
        self.assertNotIn(Action.jugar(segunda.uid), g.acciones_legales(P0))

    def test_c1063_buscar_aliado_juega_sin_coste(self):
        g, fix, amo = montar(1051002)
        aliado = colocar_dracula(g, P0, 1152, Zone.CASTILLO)
        activar_busqueda(g, fix)
        responder_dracula(g, elegir=[aliado.uid])
        self.assertIs(amo.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(eventos_dracula(g, "jugada_sin_coste"))
        self.assertEqual(len(g.state.jugadores[P0].reserva_oro), 0)
        self.assertIs(aliado.zona, Zone.MANO)

    def test_c1063_buscar_aliado_declinar(self):
        g, fix, amo = montar(1051003)
        aliado = colocar_dracula(g, P0, 1152, Zone.CASTILLO)
        activar_busqueda(g, fix)
        e = g.elecciones[0]
        g.aplicar(Action.elegir_cartas(()))
        responder_dracula(g, elegir=[aliado.uid])
        self.assertIs(amo.zona, Zone.MANO)
        self.assertFalse(eventos_dracula(g, "jugada_sin_coste"))

    def test_c1063_buscar_otro_tipo_no_dispara(self):
        g, fix, amo = montar(1051004, filtro="oro")
        relleno_dracula(g, P0, Zone.CASTILLO, 3, tipo=CardType.ORO)
        activar_busqueda(g, fix)
        responder_dracula(g)
        self.assertIs(amo.zona, Zone.MANO)
        self.assertFalse(eventos_dracula(g, "jugada_sin_coste"))

    def test_c1063_buscar_sin_filtro_no_dispara(self):
        g, fix, amo = montar(1051005, filtro=None)
        activar_busqueda(g, fix)
        responder_dracula(g)
        self.assertIs(amo.zona, Zone.MANO)

    def test_c1063_buscar_del_rival_no_dispara(self):
        g, _fix, amo = montar(1051006)
        res = g.disparar_observadores_busqueda(jugador=P1, es_aliado=True)
        self.assertEqual(res.get("disparadores"), [])
        self.assertIs(amo.zona, Zone.MANO)

    def test_c1063_trigger_sin_cuando_sigue_disparando(self):
        g = partida_dracula(1051007)
        d = def_de_dracula(FIXTURE)
        g.habilidades[d.id] = {"programa": [{
            "evento": "buscar", "clave": "t:buscar_any",
            "op": "secuencia",
            "pasos": [{"v": "robar", "params": {"n": 1}}]}]}
        inst = colocar_dracula(g, P0, FIXTURE, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(inst)
        g._defs_con_disparador_buscar = frozenset(
            set(g._defs_con_disparador_buscar) | {d.id})
        relleno_dracula(g, P0, Zone.CASTILLO, 3)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        res = g.disparar_observadores_busqueda(jugador=P0, es_aliado=False)
        self.assertTrue(res.get("disparadores"))

    def _en_ataque(self, seed, *, imbloqueable=False):
        g, fix, amo = montar(seed)
        jugar_amo(g, amo)
        bloqueador = colocar_dracula(g, P1, ALIADO_R, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.DECLARAR_ATAQUE
        amo.turno_entrada_juego = 0
        if imbloqueable:
            E.conceder_keyword(g, P0, keyword="imbloqueable",
                               carta=amo.uid, duracion="turno")
        g._declarar_ataque([amo.uid])
        return g, amo, bloqueador

    def test_c1063_ataque_obliga_bloqueador(self):
        g, amo, bloqueador = self._en_ataque(1051008)
        responder_dracula(g, elegir=[bloqueador.uid])
        self.assertEqual(g.bloqueos.get(bloqueador.uid), amo.uid)
        self.assertTrue(eventos_dracula(g, "bloqueo_forzado"))

    def test_c1063_ataque_bloqueador_no_puede(self):
        g, amo, bloqueador = self._en_ataque(1051009, imbloqueable=True)
        responder_dracula(g, elegir=[bloqueador.uid])
        self.assertNotIn(bloqueador.uid, g.bloqueos)
        self.assertTrue(eventos_dracula(g, "bloqueo_forzado_omitido"))

    def test_c1063_ataque_declinar(self):
        g, amo, bloqueador = self._en_ataque(1051010)
        e = g.elecciones[0]
        g.aplicar(Action.elegir_cartas(()))
        self.assertNotIn(bloqueador.uid, g.bloqueos)

    def test_c1063_no_puede_portar_armas(self):
        g, fix, amo = montar(1051011)
        jugar_amo(g, amo)
        self.assertIsNotNone(g._prohibicion_portar_arma(amo))
        arma = colocar_dracula(g, P0, ARMA, Zone.MANO)
        g.state.oro_de_prueba(P0)
        with self.assertRaises(Exception):
            g.aplicar(Action.jugar(arma.uid, objetivo=amo.uid))
        self.assertIs(arma.zona, Zone.MANO)

    def test_c1063_restriccion_cesa_al_salir(self):
        g, fix, amo = montar(1051012)
        jugar_amo(g, amo)
        self.assertIsNotNone(g._prohibicion_portar_arma(amo))
        E.destruir(g, P1, carta=amo.uid)
        self.assertIsNone(g._prohibicion_portar_arma(amo))


if __name__ == "__main__":
    unittest.main()
