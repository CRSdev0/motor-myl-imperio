"""F4 D.FILTRO/D.COSTE: #062 Quinto Sello y #255 Colmillo de Vampiro.

Un test por cláusula:

* #062: busca un Sello del Castillo a la mano, baraja hasta cinco cartas de los
  Cementerios y juega hasta un Aliado de tu Cementerio reduciendo su coste en un
  Oro hasta un mínimo de 0.
* #255: al comienzo de tu Vigilia, puedes barajar y/o desterrar hasta dos cartas
  de los Cementerios; si controlas Aliados y NO hay Oros en tu Reserva, además Robas
  una; y a tu oponente le cuesta un Oro adicional afectar tus demás Oros o
  Aliados atacantes con efectos de Aliados u Oros.

Interpretación de IA (EDE), no ruling oficial. AMB-107.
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
QUINTO = 62
COLMILLO = 255
SELLO = 169         # Primer Sello
ALIADO = 158        # coste 1
ORO = 212


def montar(seed, activo=P0):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = activo
    g.state.inactivo = 1 - activo
    return g


def elegir_en(g, prefijo, n):
    """Responde la eleccion cuya clave empieza por ``prefijo`` con ``n`` cartas."""
    for _ in range(20):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
            continue
        if e.parametro == "declaracion_disparadores":
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
            continue
        if e.clave.startswith(prefijo):
            k = min(e.maximo, max(e.minimo, n))
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:k])))
            return
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
            continue
        k = min(e.maximo, max(e.minimo, 1))
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:k])))


def resolver(g, limite=10, elegir=1):
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
            continue
        if e.parametro == "declaracion_disparadores":
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
            continue
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
            continue
        n = min(e.maximo, max(e.minimo, elegir))
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:n])))


class QuintoSello062(PlantillaCartas):
    def test_c062_entrada_del_catalogo(self):
        e = self.assert_entrada(QUINTO, completo_carta=True)
        verbos = [p["v"] for p in e["resolucion_talisman"]["programa"]]
        self.assertEqual(verbos, ["buscar", "barajar", "jugar"])
        jugar = e["resolucion_talisman"]["programa"][2]["params"]
        self.assertEqual(jugar["reduccion_coste"],
                         {"cantidad": 0, "minimo": 0, "si_filtro": "aliado",
                          "cantidad_si": 1, "minimo_si": 0})
        self.assertTrue(jugar["opcional"])
        self.assertEqual(e["restricciones"][0]["max_por_turno"], 5)

    def test_c062_busca_un_sello_del_castillo(self):
        g = montar(2401)
        t = colocar(g, P0, QUINTO, Zone.MANO)
        sello = colocar(g, P0, SELLO, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(t.uid))
        resolver(g)
        self.assertIs(sello.zona, Zone.MANO)

    def test_c062_baraja_hasta_cinco_de_los_cementerios(self):
        g = montar(2402)
        t = colocar(g, P0, QUINTO, Zone.MANO)
        for _ in range(6):
            colocar(g, P1, ALIADO, Zone.CEMENTERIO)
        cem = len(g.state.jugadores[P1].cementerio)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(t.uid))
        # La baraja de Cementerio ofrece hasta 5.
        elegidas = next((e for e in g.elecciones
                         if e.clave.startswith("barajar")), None)
        self.assertIsNotNone(elegidas)
        self.assertEqual((elegidas.minimo, elegidas.maximo), (0, 5))
        elegir_en(g, "barajar", 5)
        resolver(g)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), cem - 5)

    def test_c062_juega_un_aliado_del_cementerio_con_descuento(self):
        g = montar(2403)
        t = colocar(g, P0, QUINTO, Zone.MANO)
        aliado = colocar(g, P0, 9, Zone.CEMENTERIO)      # Aliado de coste 2
        for _ in range(2):                               # 1 para el Sello, 1 para el Aliado
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(t.uid))
        # Se declina la baraja para no barajar el Aliado del Cementerio.
        elegir_en(g, "barajar", 0)
        # El dictamen permite cero: la rama de jugar es opcional y se elige.
        elegir_en(g, "jugar", 1)
        resolver(g)
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.state.jugadores[P0].n_oro_total(""), 0)


    def test_c062_puede_no_jugar_ninguna_carta(self):
        # Con un Aliado disponible y Oro de sobra, se puede elegir cero.
        g = montar(2404)
        t = colocar(g, P0, QUINTO, Zone.MANO)
        aliado = colocar(g, P0, 9, Zone.CEMENTERIO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(t.uid))
        elegir_en(g, "barajar", 0)
        elegir_en(g, "jugar", 0)
        resolver(g)
        self.assertIs(aliado.zona, Zone.CEMENTERIO)


class ColmilloDeVampiro255(PlantillaCartas):
    def test_c255_entrada_del_catalogo(self):
        # Mismo programa que su version de Titanes (#4291), resuelta por el
        # usuario (AMB-107).
        e = self.assert_entrada(COLMILLO, completo_carta=True)
        disp = e["programa"][0]
        self.assertEqual(disp["evento"], "comienzo_vigilia")
        self.assertTrue(disp["opcional"])
        tipos = [p.get("v") or p.get("op") for p in disp["pasos"]]
        self.assertEqual(tipos, ["barajar", "desterrar", "si"])

    def test_c255_baraja_hasta_dos_de_los_cementerios(self):
        g = montar(2411)
        c = colocar(g, P0, COLMILLO, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(c)
        for _ in range(3):
            colocar(g, P0, ALIADO, Zone.CEMENTERIO)
        cem = len(g.state.jugadores[P0].cementerio)
        g.state.tp = TP.INICIO_DE_VIGILIA
        g.auto_avanzar()
        elegir_en(g, "barajar", 2)
        resolver(g)
        self.assertEqual(len(g.state.jugadores[P0].cementerio), cem - 2)

    def test_c255_roba_si_no_hay_oros_en_la_reserva(self):
        g = montar(2412)
        # En el Oro Pagado ya no ocupa la Reserva: no hay Oros alli.
        c = colocar(g, P0, COLMILLO, Zone.ORO_PAGADO)
        g.registrar_habilidades_de(c)
        colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        mano = len(g.state.jugadores[P0].mano)
        g.state.tp = TP.INICIO_DE_VIGILIA
        g.auto_avanzar()
        resolver(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 1)

    def test_c255_no_roba_si_hay_un_oro_en_la_reserva(self):
        g = montar(2413)
        c = colocar(g, P0, COLMILLO, Zone.ORO_PAGADO)
        g.registrar_habilidades_de(c)
        colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        colocar(g, P0, ORO, Zone.RESERVA_ORO)
        mano = len(g.state.jugadores[P0].mano)
        g.state.tp = TP.INICIO_DE_VIGILIA
        g.auto_avanzar()
        resolver(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano)

    def test_c255_no_roba_sin_aliados(self):
        g = montar(2414)
        c = colocar(g, P0, COLMILLO, Zone.ORO_PAGADO)
        g.registrar_habilidades_de(c)
        mano = len(g.state.jugadores[P0].mano)
        g.state.tp = TP.INICIO_DE_VIGILIA
        g.auto_avanzar()
        resolver(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano)

    def test_c255_al_oponente_le_cuesta_un_oro_mas_afectar_a_tus_atacantes(self):
        g = montar(2415)
        colocar(g, P0, COLMILLO, Zone.RESERVA_ORO)
        atacante = colocar(g, P0, ALIADO, Zone.LINEA_ATAQUE)
        defensor = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        fuente = colocar(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        # Sin Oro para el recargo no puede afectar al atacante, si al resto.
        self.assertFalse(
            g.puede_ser_afectado(atacante, fuente, registrar=False)[0])
        self.assertTrue(
            g.puede_ser_afectado(defensor, fuente, registrar=False)[0])
        # Jugar Aliados le cuesta lo de siempre.
        en_mano = colocar(g, P1, ALIADO, Zone.MANO)
        self.assertEqual(g.coste_adicional_total(en_mano, P1), 0)
        pago = g.state.oro_de_prueba(P1)
        g.destruir(atacante, fuente=fuente)
        self.assertIs(pago.zona, Zone.ORO_PAGADO)
        self.assertIs(atacante.zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
