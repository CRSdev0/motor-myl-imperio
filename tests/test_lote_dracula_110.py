"""Lote 110 de la edicion Dracula: #1085 MANICOMIO.

Clausulas:
1. Una vez en tu turno, muestra cartas del tope del Castillo hasta un Aliado
   de coste 2 o menos y lo pone en la Mano.
2. Mientras este en juego, al JUGAR un Aliado de coste 2 o menos se lanza 1d6;
   con impar esa entrada no dispara el ETB propio.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, activaciones_dracula, activar_dracula,
    colocar_dracula, def_de_dracula, eventos_dracula, jugar_dracula,
    neutralizar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import efectos as E  # noqa: E402
from myl.engine.cards import CardType  # noqa: E402
from myl.engine.rng import Rng  # noqa: E402

P0, P1 = 0, 1
MANI = 1085


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def def_limpia(g, tipo, coste=None, excluir=()):
    usadas = {c.def_id for p in g.state.jugadores for z in Zone
              for c in p.zona(z)} | {def_de_id(g, x) for x in excluir}
    for d in g.db.by_type(tipo):
        if d.id in usadas:
            continue
        if coste is not None and d.coste_oro != coste:
            continue
        return d
    raise AssertionError(f"sin definicion limpia de {tipo} coste {coste}")


def def_de_id(g, numero):
    return def_de_dracula(numero).id


def proximo_dado(g, caras=6):
    """Lee el proximo 1dN sin consumir el RNG de la partida."""
    probe = Rng()
    probe.setstate(g.rng.getstate())
    return probe.dice(caras)


def forzar_paridad(g, paridad, caras=6):
    objetivo = 1 if paridad == "impar" else 0
    for _ in range(300):
        if proximo_dado(g, caras) % 2 == objetivo:
            return
        g.rng.dice(caras)
    raise AssertionError("no se encontro la paridad pedida")


def con_etb_fixture(g, d):
    """Sustituye la caja de texto de ``d`` por un ETB observable (Roba 1)."""
    g.habilidades[d.id] = {
        "nombre": d.nombre,
        "programa": [{
            "evento": "etb", "clave": "fixture:etb_roba_110",
            "op": "secuencia",
            "pasos": [{"v": "robar", "params": {"n": 1}}],
        }],
    }


def montar(seed, con_mani=True, coste_aliado=2):
    g = partida_dracula(seed)
    mani = None
    if con_mani:
        mani = colocar_dracula(g, P0, MANI, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(mani)
    d = def_limpia(g, CardType.ALIADO, coste_aliado, excluir=(MANI,))
    aliado = colocar_dracula(g, P0, d.numero, Zone.MANO)
    con_etb_fixture(g, d)
    relleno_dracula(g, P0, Zone.CASTILLO, 8, excluir=(d.numero, MANI))
    relleno_dracula(g, P1, Zone.CASTILLO, 8)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    return g, mani, aliado


def tirar_dados(g):
    return eventos_dracula(g, "tirar_dados")


class Manicomio1085(PlantillaDracula):
    # ------------------------------------------------------------------
    # Catalogo
    # ------------------------------------------------------------------
    def test_c1085_entrada_del_catalogo(self):
        e = self.assert_entrada(MANI, completo_carta=True)
        (act,) = e["activadas"]
        self.assertTrue(act["una_vez_por_turno"])
        params = act["programa"][0]["params"]
        self.assertEqual(params["objetivo"], "castillo")
        self.assertEqual(params["de"], "propio")
        self.assertEqual(params["requisitos"],
                         [{"filtro": "aliado_coste_2_o_menos",
                           "destino": "mano"}])
        (cont,) = e["continuas"]
        self.assertEqual(cont["ambito"], "aliados_todos")
        self.assertEqual(cont["filtro"],
                         {"tipo": "aliado", "coste_max": 2})
        self.assertEqual(cont["efectos"],
                         [{"tipo": "dado_sin_etb", "caras": 6,
                           "paridad": "impar"}])

    # ------------------------------------------------------------------
    # Clausula 1: mostrar
    # ------------------------------------------------------------------
    def test_c1085_activada_muestra_hasta_aliado_coste_2(self):
        g = partida_dracula(108501)
        mani = colocar_dracula(g, P0, MANI, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(mani)
        valido = colocar_dracula(g, P0, 1042, Zone.CASTILLO)   # Aliado 2
        caro = colocar_dracula(g, P0, 1005, Zone.CASTILLO)     # Aliado 3
        neutralizar_dracula(g, def_de_dracula(1005))
        poner(g, P0, 1014, Zone.CASTILLO)                      # Oro (tope)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        activar_dracula(g, mani)
        self.assertIs(valido.zona, Zone.MANO)
        self.assertIs(caro.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 2)

    def test_c1085_activada_sin_aliado_coste_2_no_mueve(self):
        g = partida_dracula(108502)
        mani = colocar_dracula(g, P0, MANI, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(mani)
        # Un Aliado de coste 3 y dos Oros: ninguno es objetivo valido.
        for n in (1005, 1014, 1019):
            poner(g, P0, n, Zone.CASTILLO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        activar_dracula(g, mani)
        self.assertEqual(g.state.jugadores[P0].mano, [])
        self.assertEqual(len(g.state.jugadores[P0].castillo), 3)

    def test_c1085_activada_castillo_vacio_no_rompe(self):
        g = partida_dracula(108503)
        mani = colocar_dracula(g, P0, MANI, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(mani)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        activar_dracula(g, mani)
        self.assertEqual(g.state.jugadores[P0].mano, [])

    def test_c1085_activada_una_vez_por_turno(self):
        g = partida_dracula(108504)
        mani = colocar_dracula(g, P0, MANI, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(mani)
        relleno_dracula(g, P0, Zone.CASTILLO, 4, excluir=(MANI,))
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        self.assertEqual(len(activaciones_dracula(g, mani, P0)), 1)
        activar_dracula(g, mani)
        self.assertEqual(activaciones_dracula(g, mani, P0), [])
        g.state.turno += 1
        self.assertEqual(len(activaciones_dracula(g, mani, P0)), 1)

    def test_c1085_activada_no_se_ofrece_en_turno_rival(self):
        g = partida_dracula(108505)
        mani = colocar_dracula(g, P0, MANI, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(mani)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        self.assertEqual(activaciones_dracula(g, mani, P0), [])

    # ------------------------------------------------------------------
    # Clausula 2: dado y ETB
    # ------------------------------------------------------------------
    def test_c1085_jugar_aliado_coste_2_con_impar_no_dispara_etb(self):
        g, mani, aliado = montar(108511)
        forzar_paridad(g, "impar")
        antes = len(g.state.jugadores[P0].mano)
        jugar_dracula(g, aliado)
        responder_dracula(g)
        (tirada,) = tirar_dados(g)
        self.assertEqual(tirada.datos["dados"][0] % 2, 1)
        self.assertEqual(tirada.datos["motivo"], "manicomio_entrada")
        # Jugada (-1) y ETB suprimido: la Mano baja exactamente 1.
        self.assertEqual(len(g.state.jugadores[P0].mano), antes - 1)
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)

    def test_c1085_jugar_aliado_coste_2_con_par_dispara_etb(self):
        g, mani, aliado = montar(108512)
        forzar_paridad(g, "par")
        antes = len(g.state.jugadores[P0].mano)
        jugar_dracula(g, aliado)
        responder_dracula(g)
        (tirada,) = tirar_dados(g)
        self.assertEqual(tirada.datos["dados"][0] % 2, 0)
        # Jugada (-1) y ETB Roba 1 (+1).
        self.assertEqual(len(g.state.jugadores[P0].mano), antes)

    def test_c1085_sin_manicomio_no_lanza_dado(self):
        g, mani, aliado = montar(108513, con_mani=False)
        antes = len(g.state.jugadores[P0].mano)
        jugar_dracula(g, aliado)
        responder_dracula(g)
        self.assertEqual(tirar_dados(g), [])
        self.assertEqual(len(g.state.jugadores[P0].mano), antes)

    def test_c1085_aliado_coste_3_no_lanza_dado(self):
        g, mani, aliado = montar(108514, coste_aliado=3)
        jugar_dracula(g, aliado)
        responder_dracula(g)
        self.assertEqual(tirar_dados(g), [])

    def test_c1085_totem_coste_2_no_lanza_dado(self):
        g = partida_dracula(108515)
        mani = colocar_dracula(g, P0, MANI, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(mani)
        d = def_limpia(g, CardType.TOTEM, 2, excluir=(MANI,))
        totem = colocar_dracula(g, P0, d.numero, Zone.MANO)
        neutralizar_dracula(g, d)
        relleno_dracula(g, P0, Zone.CASTILLO, 6, excluir=(d.numero, MANI))
        jugar_dracula(g, totem)
        responder_dracula(g)
        self.assertEqual(tirar_dados(g), [])

    def test_c1085_poner_en_juego_no_lanza_dado(self):
        g, mani, aliado = montar(108516)
        antes = len(g.state.jugadores[P0].mano)
        jugar = E.poner_en_juego(g, P0, carta=aliado.uid, desde="mano")
        responder_dracula(g)
        self.assertEqual(tirar_dados(g), [])
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        # El ETB propio se dispara con normalidad.
        self.assertEqual(len(g.state.jugadores[P0].mano), antes)

    def test_c1085_el_controlador_del_efecto_lanza_para_el_aliado_rival(self):
        g = partida_dracula(108517)
        mani = colocar_dracula(g, P0, MANI, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(mani)
        d = def_limpia(g, CardType.ALIADO, 2, excluir=(MANI,))
        aliado = colocar_dracula(g, P1, d.numero, Zone.MANO)
        con_etb_fixture(g, d)
        relleno_dracula(g, P0, Zone.CASTILLO, 4, excluir=(MANI,))
        relleno_dracula(g, P1, Zone.CASTILLO, 4, excluir=(d.numero,))
        forzar_paridad(g, "impar")
        jugar_dracula(g, aliado)
        responder_dracula(g)
        (tirada,) = tirar_dados(g)
        # FAQ Temporada Drácula (26/10/2026), Manicomio: dueño del efecto.
        self.assertEqual(tirada.jugador, P0)
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)

    def test_c1085_dos_copias_una_sola_tirada(self):
        g = partida_dracula(108518)
        for _ in range(2):
            m = colocar_dracula(g, P0, MANI, Zone.LINEA_APOYO)
            g.registrar_habilidades_de(m)
        d = def_limpia(g, CardType.ALIADO, 2, excluir=(MANI,))
        aliado = colocar_dracula(g, P0, d.numero, Zone.MANO)
        neutralizar_dracula(g, d)
        relleno_dracula(g, P0, Zone.CASTILLO, 4, excluir=(d.numero, MANI))
        forzar_paridad(g, "par")
        jugar_dracula(g, aliado)
        responder_dracula(g)
        self.assertEqual(len(tirar_dados(g)), 1)

    def test_c1085_la_regla_cesa_al_salir_manicomio(self):
        g, mani, aliado = montar(108519)
        E.destruir(g, P1, carta=mani.uid)
        responder_dracula(g)
        self.assertIs(mani.zona, Zone.CEMENTERIO)
        jugar_dracula(g, aliado)
        responder_dracula(g)
        self.assertEqual(tirar_dados(g), [])


if __name__ == "__main__":
    unittest.main()
