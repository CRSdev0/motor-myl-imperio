"""F4 oleada 3: #277 Acabar la esperanza y su reimpresión #293 (Talismán).

Un test por cláusula (``test_cNNN_*``, ver ``plantilla_cartas.py``):

* entrada del catálogo con el texto EXACTO de la base y el diseño compartido
  con la reimpresión #293;
* Exhumar impreso y jugable desde el Cementerio;
* «Si es Anulado, genera un Oro y Roba una carta»;
* convierte un Oro o una carta de coste 3 o menos en una carta del MISMO TIPO
  sin habilidad;
* muestra del tope del Castillo hasta DOS cartas del tipo efectivo de la
  convertida, las pone en la Mano y Baraja el resto;
* el tipo viaja del paso ``convertir`` al ``mostrar`` mediante el marcador
  genérico ``@convertir.tipo`` (sin hardcodear la carta).

Decisión conservadora propia (no ruling oficial): el tipo que filtra el
Mostrar es el tipo EFECTIVO de la copia convertida, fijado en el Paso E. Si la
copia ya era de ese tipo y no tenía habilidad, la conversión es un no-op
(umbral del 0 %) pero el tipo sigue existiendo y el Mostrar se resuelve igual.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardType, PlantillaCartas, TP, Zone, colocar, def_de,
    definicion_libre, eventos, partida,
)

from myl.engine import GameError  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import filtros as F  # noqa: E402
from myl.engine.cards import tiene_exhumar  # noqa: E402
from tests.test_anular import anulador, pasar_ventanas, preparar as prep_anular  # noqa: E402

P0, P1 = 0, 1
ESPERANZA = 277
REIMPRESION = 293


def montar(seed: int, *, castillo=()):
    """Partida determinista en la Vigilia Libre de P0, con Castillo a medida."""
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 2
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    g.state.jugadores[P0].castillo.clear()
    castillo_de(g, P0, castillo)
    return g


def castillo_de(g, jugador, numeros):
    """Castillo con esas cartas (primera = tope); devuelve las copias."""
    p = g.state.jugadores[jugador]
    p.castillo.clear()
    return [colocar(g, jugador, n, Zone.CASTILLO) for n in numeros]


def jugar_talisman(g, carta, *, via_exhumar=False):
    """Juega pagando con Oro VIRTUAL (sin dejar Oros de prueba en la mesa)."""
    j = carta.owner
    g.state.turno_de = g.state.activo = j
    g.state.tp = TP.VIGILIA_LIBRE
    coste = DB.get(carta.def_id).coste_oro or 0
    g.state.generar_oro_virtual(j, coste)
    g.aplicar(Action.jugar(carta.uid, via_exhumar=via_exhumar))


def oros_virtuales(g, jugador=P0):
    return g.state.jugadores[jugador].oro_virtual


def mano_de(g, jugador=P0):
    return list(g.state.jugadores[jugador].mano)


def sin_habilidad(g, inst):
    return F.filtro_por_nombre("sin_habilidad")(
        g.state.definicion_efectiva(inst), F.Contexto())


def numero_de(carta):
    """Número de carta (no ``def_id`` interno) de una copia."""
    return DB.get(carta.def_id).numero


def aliado_con_habilidad(g, coste=2, jugador=P0, zona=Zone.LINEA_DEFENSA):
    """Aliado de coste ``coste`` con una caja de texto inyectada (fixture)."""
    d = definicion_libre(g, CardType.ALIADO, coste=coste,
                         excluir=[ESPERANZA, REIMPRESION])
    g.habilidades[d.id] = {
        "nombre": d.nombre,
        "texto": "Al comienzo de tu Vigilia, Roba una carta.",
        "programa": [{
            "evento": "comienzo_vigilia", "turno": "propio",
            "clave": "fixture:aliado_roba", "op": "secuencia",
            "pasos": [{"v": "robar", "params": {"n": 1}}],
        }],
    }
    return colocar(g, jugador, d.numero, zona)


def oro_en_juego(g, jugador=P0, zona=Zone.RESERVA_ORO):
    # La conversión a «sin habilidad» debe cambiar algo (umbral ECL-007 Q2):
    # un Oro sin texto convertiría en un no-op.
    d = next(x for x in DB.by_type(CardType.ORO)
             if x.habilidad.strip()
             and x.numero not in {def_de(ESPERANZA).numero,
                                  def_de(REIMPRESION).numero})
    return colocar(g, jugador, d.numero, zona)


def resolver_elecciones(g, limite=20):
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        elif e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
        else:
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))
    raise AssertionError("elección sin terminar")


def mostrar_events(g):
    return [e for e in eventos(g, "mostrar_resuelto")
            if e.datos.get("motivo") == "acabar_la_esperanza"]


class AcabarLaEsperanza(PlantillaCartas):
    # ------------------------------------------------------------------
    # Entrada del catálogo
    # ------------------------------------------------------------------
    def test_c277_entrada_del_catalogo(self):
        e = self.assert_entrada(ESPERANZA, completo_carta=True)
        self.assertEqual(e["texto"], def_de(ESPERANZA).habilidad)
        self.assertTrue(e["texto"].startswith("Exhumar."))
        self.assertEqual([p["v"] for p in e["al_ser_anulado"]],
                         ["generar_oro", "robar"])
        self.assertEqual([p["v"] for p in e["resolucion_talisman"]["programa"]],
                         ["convertir", "mostrar"])
        ranura = e["resolucion_talisman"]["objetivos_declaracion"][0]
        self.assertEqual(ranura["filtro"], "oro_o_coste_3_o_menos")
        self.assertEqual(ranura["de"], "cualquiera")
        self.assertIs(ranura["minimo"], 1)
        mostrar = e["resolucion_talisman"]["programa"][1]["params"]
        self.assertEqual(mostrar["n"], 2)
        self.assertIs(mostrar["barajar_resto"], True)
        self.assertEqual(mostrar["tipo_actual"], "@convertir.tipo")

    def test_c293_entrada_del_catalogo_reimpresion(self):
        e = self.assert_entrada(REIMPRESION, completo_carta=True)
        self.assertEqual(e["texto"], def_de(REIMPRESION).habilidad)
        self.assertEqual(e["texto"], def_de(ESPERANZA).habilidad)
        # Misma resolución que el diseño (solo puede cambiar la nota libre).
        diseno = self.assert_entrada(ESPERANZA, completo_carta=True)
        self.assertEqual(e["resolucion_talisman"],
                         diseno["resolucion_talisman"])
        self.assertEqual(e["al_ser_anulado"], diseno["al_ser_anulado"])

    # ------------------------------------------------------------------
    # Exhumar
    # ------------------------------------------------------------------
    def test_c277_exhumar_impreso_y_jugable_desde_el_cementerio(self):
        g = montar(2770, castillo=[163, 234, 56, 227])
        tal = colocar(g, P0, ESPERANZA, Zone.CEMENTERIO)
        self.assertTrue(tiene_exhumar(tal))
        self.assertIn(tal, g.exhumables(P0))
        self.assertNotIn(tal, g.exhumables(P1))
        objetivo = aliado_con_habilidad(g, coste=2)
        jugar_talisman(g, tal, via_exhumar=True)
        resolver_elecciones(g)
        self.assertIs(tal.zona, Zone.DESTIERRO)   # Exhumar: destino tras resolver
        self.assertTrue(sin_habilidad(g, objetivo))

    # ------------------------------------------------------------------
    # «Si es Anulado, genera un Oro y Roba una carta»
    # ------------------------------------------------------------------
    def test_c277_si_es_anulado_genera_un_oro_y_roba_una_carta(self):
        g = prep_anular(2771)
        aliado_con_habilidad(g, coste=2)
        tal = colocar(g, P0, ESPERANZA, Zone.MANO)
        a = anulador(g, P1, pagar=False)
        g.state.generar_oro_virtual(P1, DB.get(a.def_id).coste_oro or 0)
        robos_antes = len([e for e in eventos(g, "robar") if e.jugador == P0])
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.generar_oro_virtual(P0, 1)
        g.aplicar(Action.jugar(tal.uid))
        self.assertTrue(g.elecciones, "falta la ventana de respuesta")
        g.aplicar(Action.jugar(a.uid))
        pasar_ventanas(g)
        self.assertIs(tal.zona, Zone.CEMENTERIO)
        self.assertEqual(oros_virtuales(g, P0), 1)
        robos = [e for e in eventos(g, "robar") if e.jugador == P0]
        self.assertEqual(len(robos), robos_antes + 1)
        # La resolución normal no corre cuando la jugada es Anulada.
        self.assertEqual(eventos(g, "convertir"), [])
        self.assertEqual(mostrar_events(g), [])

    # ------------------------------------------------------------------
    # Conversión: Oro o carta de coste 3 o menos -> mismo tipo sin habilidad
    # ------------------------------------------------------------------
    def test_c277_convierte_un_oro_en_un_oro_sin_habilidad_y_muestra_oros(self):
        g = montar(2772, castillo=[56, 227, 163, 190, 234])
        objetivo = oro_en_juego(g)
        tal = colocar(g, P0, ESPERANZA, Zone.MANO)
        jugar_talisman(g, tal)
        resolver_elecciones(g)
        self.assertIs(g.state.tipo_efectivo(objetivo), CardType.ORO)
        self.assertIs(objetivo.zona, Zone.RESERVA_ORO)
        # Los dos primeros Oros del Castillo van a la Mano; el Aliado y el
        # tercer Oro no son de ese tipo.
        mano = mano_de(g)
        self.assertEqual([numero_de(c) for c in mano],
                         [def_de(227).numero, def_de(190).numero])
        mostrar = mostrar_events(g)
        self.assertEqual(len(mostrar), 1)
        self.assertEqual(mostrar[0].datos["n_reveladas"], 4)  # hasta dos Oros
        self.assertIs(tal.zona, Zone.CEMENTERIO)

    def test_c277_convierte_carta_de_coste_3_y_la_deja_sin_habilidad(self):
        g = montar(2773, castillo=[56, 163, 227, 234])
        objetivo = aliado_con_habilidad(g, coste=3)
        self.assertFalse(sin_habilidad(g, objetivo))
        tal = colocar(g, P0, ESPERANZA, Zone.MANO)
        jugar_talisman(g, tal)
        resolver_elecciones(g)
        self.assertIs(g.state.tipo_efectivo(objetivo), CardType.ALIADO)
        self.assertTrue(sin_habilidad(g, objetivo))
        self.assertTrue(C.silenciada(g, objetivo))
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)  # CP-071: no entra/sale
        # El tipo del Mostrar es Aliado: caen los dos primeros Aliados.
        self.assertEqual(sorted(numero_de(c) for c in mano_de(g)),
                         sorted([def_de(163).numero, def_de(234).numero]))
        self.assertFalse(any(DB.get(c.def_id).tipo is CardType.ORO
                             for c in mano_de(g)))

    def test_c277_una_carta_de_coste_4_no_es_objetivo(self):
        g = montar(2774, castillo=[163, 234, 56])
        valida = aliado_con_habilidad(g, coste=3)
        caro = aliado_con_habilidad(g, coste=4)
        tal = colocar(g, P0, ESPERANZA, Zone.MANO)
        jugar_talisman(g, tal)
        # Solo hay una candidata legal (la de coste 3): no hay elección y la
        # de coste 4 ni siquiera se ofrece.
        self.assertFalse(g.elecciones)
        self.assertTrue(sin_habilidad(g, valida))
        self.assertFalse(sin_habilidad(g, caro))

    def test_c277_usa_el_tipo_efectivo_de_la_carta_convertida(self):
        """Un Talismán convertido en Oro cuenta como Oro para «ese tipo»."""
        from myl.engine.efectos import convertir

        g = montar(2775, castillo=[56, 227, 163, 190, 234])
        talisman = colocar(g, P0, 56, Zone.LINEA_APOYO)
        convertir(g, P0, carta=talisman.uid, a="oro", duracion="permanente",
                  fuente=talisman)
        self.assertIs(g.state.tipo_efectivo(talisman), CardType.ORO)
        tal = colocar(g, P0, ESPERANZA, Zone.MANO)
        jugar_talisman(g, tal)
        resolver_elecciones(g)
        self.assertEqual([numero_de(c) for c in mano_de(g)],
                         [def_de(227).numero, def_de(190).numero])
        # El Talismán del Castillo NO es un Oro: no se muestra por tipo efectivo
        # del objetivo convertido.
        self.assertFalse(any(DB.get(c.def_id).tipo is CardType.TALISMAN
                             for c in mano_de(g)))

    # ------------------------------------------------------------------
    # Mostrar: hasta dos del tipo, a la Mano, y Baraja el resto
    # ------------------------------------------------------------------
    def test_c277_muestra_hasta_dos_del_tipo_y_baraja_el_resto(self):
        g = montar(2776, castillo=[56, 163, 227, 234, 163])
        aliado_con_habilidad(g, coste=2)
        tal = colocar(g, P0, ESPERANZA, Zone.MANO)
        jugar_talisman(g, tal)
        resolver_elecciones(g)
        # Tope: Talismán (no), Aliado, Oro (no), Aliado, Aliado. Se revelan
        # hasta los DOS primeros Aliados; el tercero no se revela.
        reveladas = [e.datos["uid"] for e in eventos(g, "mostrar_carta")]
        self.assertEqual(len(reveladas), 4)
        self.assertEqual(len(mano_de(g)), 2)
        self.assertEqual(sorted(numero_de(c) for c in mano_de(g)),
                         sorted([def_de(163).numero, def_de(234).numero]))
        self.assertEqual(
            len([e for e in eventos(g, "barajar_castillo")
                 if e.datos.get("razon") == "mostrar"]), 1)

    def test_c277_si_solo_hay_una_del_tipo_la_pone_en_la_mano(self):
        g = montar(2777, castillo=[56, 163, 227, 190, 56])
        aliado_con_habilidad(g, coste=2)
        tal = colocar(g, P0, ESPERANZA, Zone.MANO)
        jugar_talisman(g, tal)
        resolver_elecciones(g)
        # El único Aliado del Castillo está tras un Talismán y un Oro: se
        # revelan todas las cartas y solo el Aliado va a la Mano.
        self.assertEqual(len(mano_de(g)), 1)
        self.assertIs(mano_de(g)[0].zona, Zone.MANO)
        self.assertEqual(numero_de(mano_de(g)[0]), def_de(163).numero)
        self.assertEqual(len(eventos(g, "mostrar_carta")), 5)

    def test_c277_sin_objetivo_legal_no_se_puede_jugar(self):
        g = montar(2778, castillo=[163, 234, 56])
        caro = aliado_con_habilidad(g, coste=4)
        tal = colocar(g, P0, ESPERANZA, Zone.MANO)
        self.assertNotIn(Action.jugar(tal.uid), g.acciones_legales(P0))
        with self.assertRaises(GameError):
            jugar_talisman(g, tal)
        self.assertIs(tal.zona, Zone.MANO)
        self.assertFalse(tal.jugandose)
        self.assertFalse(sin_habilidad(g, caro))


if __name__ == "__main__":
    unittest.main(verbosity=2)
