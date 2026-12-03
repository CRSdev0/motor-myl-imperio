"""F4 lote J: #162 Antipas.

Un test por cláusula:

* «No puede ser Anulado» (inmunidades de carta fijadas en el Paso A);
* «ni su ataque cancelado» (restricción `cancelar_ataque`);
* «Gana 1 de Fuerza por cada tipo de carta en tu Destierro» (tipos distintos);
* «Si tienes cinco tipos de cartas en tu Destierro, gana Furia y hace daño al
  Destierro» (Furia + destino del daño de combate).

Interpretación de IA (EDE), no ruling oficial: AMB-167.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, TP, Zone, colocar, def_de,
    definicion_libre, eventos, partida, relleno,
)
from myl.engine import efectos as E  # noqa: E402

P0, P1 = 0, 1
ANTIPAS = 162
ENOC = 41          # Talismán de coste 1, fixture de anulador


def _anulador(g, dueno=P1):
    """Talismán de respuesta `anular` contra la jugada del rival."""
    t = colocar(g, dueno, ENOC, Zone.MANO)
    g.habilidades[def_de(ENOC).id] = {
        "nombre": "Fixture anulador",
        "resolucion_talisman": {
            "objetivos_declaracion": [
                {"clave": "a", "clase": "jugada_en_curso", "de": "rival"},
            ],
            "programa": [{"v": "anular", "params": {"carta": {"ref": "a"}}}],
            "respuesta": {"categoria": "anular"},
        },
        "completo": False,
        "completo_carta": False,
    }
    g.state.oro_de_prueba(dueno)
    return t


def _jugar(g, carta):
    g.state.turno_de = g.state.activo = carta.owner
    g.state.tp = TP.VIGILIA_LIBRE
    for _ in range(g.db.get(carta.def_id).coste_oro or 0):
        g.state.oro_de_prueba(carta.owner)
    g.aplicar(Action.jugar(carta.uid))


def _en_play(g, n_tipos, excluir=()):
    """Antipas en juego y ``n_tipos`` tipos distintos en su Destierro."""
    antipas = colocar(g, P0, ANTIPAS, Zone.LINEA_DEFENSA)
    tipos = [CardType.ALIADO, CardType.ARMA, CardType.TOTEM,
             CardType.TALISMAN, CardType.ORO]
    for tipo in tipos[:n_tipos]:
        d = definicion_libre(g, tipo, excluir=excluir)
        colocar(g, P0, d.numero, Zone.DESTIERRO)
    return antipas


class Antipas162(PlantillaCartas):
    def test_c162_entrada_del_catalogo(self):
        e = self.assert_entrada(ANTIPAS, completo_carta=True)
        self.assertEqual(e["inmunidades"], ["anular"])
        self.assertEqual(e["restricciones"][0]["prohibe"], "cancelar_ataque")
        self.assertEqual(len(e["continuas"]), 2)

    # -- No puede ser Anulado ------------------------------------------
    def test_c162_no_puede_ser_anulada(self):
        g = partida(7001)
        antipas = colocar(g, P0, ANTIPAS, Zone.MANO)
        anulador = _anulador(g)
        _jugar(g, antipas)
        self.assertNotIn(Action.jugar(anulador.uid), g.acciones_legales(P1))
        marco = g.en_curso[-1] if g.en_curso else None
        if marco is not None:
            self.assertEqual(g.puede_anular_marco(marco), (False, "inmunidad"))
        self.assertIs(antipas.zona, Zone.LINEA_DEFENSA)

    def test_c162_un_aliado_normal_si_puede_ser_anulado(self):
        """Control: el fixture sin inmunidad sí ofrece el anulador."""
        g = partida(7002)
        d = definicion_libre(g, CardType.ALIADO, coste=2)
        aliado = colocar(g, P0, d.numero, Zone.MANO)
        anulador = _anulador(g)
        _jugar(g, aliado)
        acciones = g.acciones_legales(P1)
        self.assertIn(Action.jugar(anulador.uid), acciones)

    # -- Su ataque no puede ser cancelado ------------------------------
    def test_c162_su_ataque_no_puede_cancelarse(self):
        g = partida(7003)
        antipas = _en_play(g, 0)
        antipas.turno_entrada_juego = g.state.turno - 1
        relleno(g, P1, Zone.CASTILLO, 5)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([antipas.uid])
        self.assertEqual(E.cancelar_ataque(g, P1, carta=antipas.uid), [])
        self.assertEqual(list(g.atacantes), [antipas.uid])
        self.assertTrue(eventos(g, "ataque_no_cancelado"))

    # -- Fuerza por tipos distintos en el Destierro --------------------
    def test_c162_fuerza_por_tipos_distintos(self):
        g = partida(7004)
        antipas = _en_play(g, 2)
        self.assertEqual(g.fuerza_efectiva(antipas), 3 + 2)

    def test_c162_dos_cartas_del_mismo_tipo_cuentan_una_vez(self):
        g = partida(7005)
        antipas = colocar(g, P0, ANTIPAS, Zone.LINEA_DEFENSA)
        d = definicion_libre(g, CardType.ALIADO)
        colocar(g, P0, d.numero, Zone.DESTIERRO)
        colocar(g, P0, d.numero, Zone.DESTIERRO)
        self.assertEqual(g.fuerza_efectiva(antipas), 3 + 1)

    def test_c162_sin_cartas_en_destierro_no_gana_fuerza(self):
        g = partida(7006)
        antipas = _en_play(g, 0)
        self.assertEqual(g.fuerza_efectiva(antipas), 3)

    # -- Cinco tipos: Furia y daño al Destierro ------------------------
    def test_c162_cinco_tipos_da_furia_y_dano_al_destierro(self):
        g = partida(7007)
        antipas = _en_play(g, 5)
        self.assertTrue(g.es_con_furia(antipas))
        self.assertEqual(g.destino_dano_combate(antipas), "destierro")

    def test_c162_cuatro_tipos_no_da_furia_ni_dano_al_destierro(self):
        g = partida(7008)
        antipas = _en_play(g, 4)
        self.assertFalse(g.es_con_furia(antipas))
        self.assertEqual(g.destino_dano_combate(antipas), "cementerio")


if __name__ == "__main__":
    unittest.main()
