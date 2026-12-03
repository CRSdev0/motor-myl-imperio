"""F4 D.RESP/D.TRIGMOV: #199 Voces de Hielo.

Un test por cláusula:

* Puedes pagar un Oro para subirlo de tu Cementerio a tu mano;
* al resolver, elige Destruir una carta de coste 2 o menos **o** un Tótem de
  coste 2 o menos (AMB-095: «Anula un Tótem» fuera de respuesta se resuelve
  como sacarlo del juego);
* Baraja hasta tres cartas de tu Cementerio en tu Castillo.

Interpretación de IA (EDE), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, eventos, partida, relleno,
)

P0, P1 = 0, 1
VOCES = 199
BARATO = 158        # coste 1
TOTEM = 64          # El Abismo, Tótem de coste 2
TOTEM_CARO = 144    # Magog, Tótem de coste 3
ORO = 212           # Oro


def montar(seed=9700):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def resolver(g, limite=12):
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
            continue
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
            continue
        if e.tipo.value == "orden":
            libres = [u for u in e.candidatos if u not in e.eleccion_uids]
            g.aplicar(Action.elegir_orden(libres[0]))
            continue
        elegidas = (tuple(e.eleccion_uids) if e.eleccion_uids
                    else tuple(e.candidatos[:e.minimo]))
        g.aplicar(Action.elegir_cartas(elegidas))


def cerrar_ventanas(g, limite=6):
    for _ in range(limite):
        if not g.elecciones or g.elecciones[0].tipo.value != "respuesta":
            return
        g.aplicar(Action.no_responder())


def hasta_barajar(g, limite=8):
    """Avanza hasta la eleccion de Barajar (resuelve el objetivo si lo pide)."""
    for _ in range(limite):
        if not g.elecciones:
            return None
        e = g.elecciones[0]
        if e.clave.startswith("barajar:"):
            return e
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        elif e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
        else:
            g.aplicar(Action.elegir_cartas(
                tuple(e.eleccion_uids) or tuple(e.candidatos[:e.minimo])))
    return g.elecciones[0] if g.elecciones else None


def lanzar(g, modo=None):
    """Juega Voces de Hielo; elige ``modo`` si el motor pide la eleccion."""
    t = colocar(g, P0, VOCES, Zone.MANO)
    g.state.oro_de_prueba(P0)
    g.aplicar(Action.jugar(t.uid))
    cerrar_ventanas(g)
    if g.elecciones and g.elecciones[0].tipo.value == "opcion":
        opciones = g.elecciones[0].opciones
        elegido = modo if modo in opciones else opciones[0]
        g.aplicar(Action.elegir_opcion(elegido))
    return t


class VocesDeHielo199(PlantillaCartas):
    def test_c199_entrada_del_catalogo(self):
        # Pendiente de decisi?n del usuario (AMB-095 sin canonizar): el modo
        # ?Anula un T?tem? destruye un T?tem en juego, no anula una jugada.
        e = self.assert_entrada(VOCES, completo_carta=True)
        self.assertTrue(e.get("pendiente"))
        res = e["resolucion_talisman"]
        self.assertEqual(res["elige"], 1)
        self.assertEqual([m["id"] for m in res["modos_declaracion"]],
                         ["destruir", "totem"])
        # ECL-005 Q13: ?Anula un Totem? es un modo de RESPUESTA, no Destruir.
        self.assertEqual(res["modos_declaracion"][1]["respuesta"],
                         {"categoria": "anular", "evento": "jugar_carta",
                          "filtro": "totem_coste_2_o_menos"})
        self.assertNotIn("objetivos_declaracion",
                         res["modos_declaracion"][1])
        activada = e["activadas"][0]
        self.assertEqual(activada["zona"], "cementerio")
        self.assertEqual(activada["coste"], {"tipo": "oro", "n": 1})
        self.assertEqual(activada["programa"][0]["v"], "subir")
        self.assertTrue(activada["programa"][0]["params"]["fuente_propia"])

    # ------------------------------------------------------------------
    # Cláusula 1: subirlo del Cementerio pagando un Oro
    # ------------------------------------------------------------------
    def test_c199_desde_el_cementerio_paga_un_oro_y_sube_a_la_mano(self):
        g = montar(9701)
        t = colocar(g, P0, VOCES, Zone.CEMENTERIO)
        g.state.oro_de_prueba(P0)
        acts = [a for a in g.acciones_legales(P0)
                if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == t.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        resolver(g)
        self.assertIs(t.zona, Zone.MANO)
        self.assertEqual(g.state.jugadores[P0].n_oro_total(""), 0)

    def test_c199_sin_oro_no_se_ofrece(self):
        g = montar(9702)
        t = colocar(g, P0, VOCES, Zone.CEMENTERIO)
        self.assertEqual([a for a in g.acciones_legales(P0)
                          if a.uid == t.uid], [])

    # ------------------------------------------------------------------
    # Cláusula 2a: Destruye una carta de coste 2 o menos
    # ------------------------------------------------------------------
    def test_c199_destruye_una_carta_de_coste_2_o_menos(self):
        g = montar(9703)
        victima = colocar(g, P1, BARATO, Zone.LINEA_DEFENSA)
        caro = colocar(g, P1, 1, Zone.LINEA_DEFENSA)     # Miguel, coste 3
        lanzar(g, "destruir")
        resolver(g)
        self.assertIs(victima.zona, Zone.CEMENTERIO)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)

    # ------------------------------------------------------------------
    # Cláusula 2b: el modo Tótem
    # ------------------------------------------------------------------
    def test_c199_anula_la_jugada_de_un_totem_de_coste_2_o_menos(self):
        g = montar(9704)
        g.modo_ventana_respuesta = "siempre"
        totem = colocar(g, P0, TOTEM, Zone.MANO)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        voces = colocar(g, P1, VOCES, Zone.MANO)
        g.state.oro_de_prueba(P1)
        g.aplicar(Action.jugar(totem.uid))
        self.assertTrue(g.elecciones)
        marco = g.en_curso[-1]
        acc = [a for a in g.respuestas_legales(P1, marco)
               if a.uid == voces.uid]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        resolver(g)
        self.assertIs(totem.zona, Zone.CEMENTERIO)
        self.assertTrue(eventos(g, "jugada_anulada"))

    def test_c199_sin_objetivo_legal_no_se_juega(self):
        g = montar(9705)
        colocar(g, P1, TOTEM_CARO, Zone.LINEA_DEFENSA)   # Tótem de coste 3
        caro = colocar(g, P1, 1, Zone.LINEA_DEFENSA)     # Aliado de coste 3
        t = colocar(g, P0, VOCES, Zone.MANO)
        g.state.oro_de_prueba(P0)
        self.assertEqual([a for a in g.acciones_legales(P0) if a.uid == t.uid],
                         [])
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)

    # ------------------------------------------------------------------
    # Cláusula 3: Baraja hasta tres del Cementerio
    # ------------------------------------------------------------------
    def test_c199_baraja_hasta_tres_cartas_del_cementerio(self):
        g = montar(9706)
        colocar(g, P1, BARATO, Zone.LINEA_DEFENSA)
        for _ in range(4):
            colocar(g, P0, ORO, Zone.CEMENTERIO)
        lanzar(g, "destruir")
        e = hasta_barajar(g)
        self.assertEqual(e.clave, "barajar:0:cementerio:propio")
        self.assertEqual((e.minimo, e.maximo), (0, 3))
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:3])))
        resolver(g)
        # 1 (la propia Voces de Hielo al resolverse) + 1 (la que no se barajo)
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 2)

    def test_c199_puede_barajar_cero(self):
        g = montar(9707)
        colocar(g, P1, BARATO, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar(g, P0, ORO, Zone.CEMENTERIO)
        lanzar(g, "destruir")
        e = hasta_barajar(g)
        self.assertEqual(e.clave, "barajar:0:cementerio:propio")
        g.aplicar(Action.elegir_cartas(()))
        resolver(g)
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 4)


if __name__ == "__main__":
    unittest.main()
