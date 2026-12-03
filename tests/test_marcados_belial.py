"""F4 D.REST/D.KWTEMP: #157 Los Marcados y #238 Brujas de Belial.

Un test por cláusula:

* #157: al entrar, puedes subir hasta un Aliado y un Arma de tu Cementerio a tu
  mano; puedes Desterrarlo (en juego o de tu Cementerio) para que tu oponente no
  pueda declarar más de dos Aliados bloqueadores este turno.
* #238: un Aliado de coste 2 o menos gana Indestructible, debe atacar este turno
  y no puede ser convertido ni cambiar de controlador hasta tu próximo turno;
  desde el Cementerio puede desterrarse pagando un Oro para Anular un Talismán
  de coste 1.

Interpretación de IA (EDE), no ruling oficial. AMB-103 / AMB-104.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida, relleno,
)

from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import estado_temporal  # noqa: E402
from myl.engine.game import GameError  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
MARCADOS = 157
BELIAL = 238
ALIADO = -1        # relleno inerte coste 1
ALIADO_CARO = 1     # Miguel, coste 3
ARMA = 264          # Lanza de Exorcista (Arma de coste 2)
TALISMAN_C1 = 106   # Cuarto Sello, coste 1


def montar(seed=2200, activo=P0):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = activo
    g.state.inactivo = 1 - activo
    return g


def resolver(g, limite=10):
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
        g.aplicar(Action.elegir_cartas(
            tuple(e.candidatos[:max(e.minimo, 0)])))


class LosMarcados157(PlantillaCartas):
    def test_c157_entrada_del_catalogo(self):
        e = self.assert_entrada(MARCADOS, completo_carta=True)
        etb = e["programa"][0]
        self.assertEqual(etb["evento"], "etb")
        claves = [a["clave"] for a in e["activadas"]]
        self.assertIn("activada:marcados_desterrarse_limitar_bloqueadores",
                      claves)
        zonas = [a.get("zona") for a in e["activadas"]]
        self.assertIn("cementerio", zonas)

    def test_c157_etb_sube_aliado_y_arma_del_cementerio(self):
        g = montar(2201)
        m = colocar(g, P0, MARCADOS, Zone.MANO)
        aliado = colocar(g, P1, ALIADO, Zone.CEMENTERIO)
        arma = colocar(g, P1, ARMA, Zone.CEMENTERIO)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(m.uid))
        # ?hasta un Aliado y un Arma?: cada ranura se declara (0 o 1).
        for _ in range(4):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            if e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "opcion":
                g.aplicar(Action.elegir_opcion(e.opciones[0]))
            else:
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:1])))
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertIs(arma.zona, Zone.MANO)

    def test_c157_etb_es_opcional(self):
        g = montar(2202)
        m = colocar(g, P0, MARCADOS, Zone.MANO)
        aliado = colocar(g, P1, ALIADO, Zone.CEMENTERIO)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(m.uid))
        # Declina la disparada opcional.
        g.aplicar(Action.elegir_cartas(()))
        resolver(g)
        self.assertIs(aliado.zona, Zone.CEMENTERIO)

    def test_c157_activada_desde_el_juego_topa_bloqueadores(self):
        g = montar(2203)
        m = colocar(g, P0, MARCADOS, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(m)
        acts = [a for a in g.acciones_legales(P0) if a.uid == m.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        resolver(g)
        self.assertIs(m.zona, Zone.DESTIERRO)          # coste
        self.assertEqual(g.limite_bloqueadores(P1), 2)

    def test_c157_activada_desde_el_cementerio(self):
        g = montar(2204)
        m = colocar(g, P0, MARCADOS, Zone.CEMENTERIO)
        acts = [a for a in g.acciones_legales(P0) if a.uid == m.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        resolver(g)
        self.assertIs(m.zona, Zone.DESTIERRO)
        self.assertEqual(g.limite_bloqueadores(P1), 2)

    def test_c157_el_tope_impide_declarar_un_tercer_bloqueador(self):
        g = montar(2205, activo=P0)
        # Tres bloqueadores posibles en P1 y tres atacantes de P0.
        atacantes = [colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
                     for _ in range(3)]
        bloqueadores = [colocar(g, P1, ALIADO, Zone.LINEA_DEFENSA)
                        for _ in range(3)]
        for inst in atacantes + bloqueadores:
            inst.turno_entrada_juego = g.state.turno - 1
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([c.uid for c in atacantes])
        g.state.tp = TP.DECLARAR_BLOQUEO
        g.conceder_limite_bloqueadores(P1, 2, duracion="turno")
        g._declarar_bloqueo([(bloqueadores[0].uid, atacantes[0].uid),
                             (bloqueadores[1].uid, atacantes[1].uid)])
        with self.assertRaises(GameError):
            g._declarar_bloqueo([(bloqueadores[2].uid, atacantes[2].uid)])

    def test_c157_el_tope_caduca(self):
        g = montar(2206)
        g.conceder_limite_bloqueadores(P1, 2, duracion="turno")
        self.assertEqual(g.limite_bloqueadores(P1), 2)
        g.state.turno += 1
        self.assertIsNone(g.limite_bloqueadores(P1))


class BrujasDeBelial238(PlantillaCartas):
    def test_c238_entrada_del_catalogo(self):
        e = self.assert_entrada(BELIAL, completo_carta=True)
        res = e["resolucion_talisman"]
        ranura = res["objetivos_declaracion"][0]
        self.assertEqual(ranura["filtro"], "aliado_coste_2_o_menos")
        verbos = [p["v"] for p in res["programa"]]
        self.assertEqual(verbos, ["convertir", "conceder_estado",
                                  "conceder_estado"])
        act = e["activadas"][0]
        self.assertEqual(act["zona"], "cementerio")
        self.assertEqual(act["coste"],
                         {"tipo": "accion", "accion": "desterrar",
                          "fuente": True, "oro": 1})
        self.assertEqual(act["respuesta"], {"categoria": "anular"})

    def test_c238_gana_indestructible_y_debe_atacar(self):
        g = montar(2211, activo=P1)
        b = colocar(g, P1, BELIAL, Zone.MANO)
        objetivo = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P1)
        g.aplicar(Action.jugar(b.uid))
        resolver(g)
        self.assertTrue(g.es_indestructible(objetivo))
        self.assertTrue(estado_temporal(objetivo, "debe_atacar"))

    def test_c238_no_puede_cambiar_de_controlador_ni_ser_convertido(self):
        g = montar(2212, activo=P1)
        b = colocar(g, P1, BELIAL, Zone.MANO)
        objetivo = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P1)
        g.aplicar(Action.jugar(b.uid))
        resolver(g)
        self.assertTrue(g.prohibe_ganar_control(objetivo, P1)[0])
        self.assertTrue(C.prohibido_por_verbo(g, objetivo, "ser_convertido"))

    def test_c238_no_se_ofrece_sin_aliado_de_coste_2_o_menos(self):
        g = montar(2213, activo=P1)
        b = colocar(g, P1, BELIAL, Zone.MANO)
        colocar(g, P0, ALIADO_CARO, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P1)
        self.assertEqual([a for a in g.acciones_legales(P1)
                          if a.uid == b.uid], [])

    def test_c238_anula_un_talisman_de_coste_1_desde_el_cementerio(self):
        g = montar(2214, activo=P0)
        b = colocar(g, P1, BELIAL, Zone.CEMENTERIO)
        talisman = colocar(g, P0, TALISMAN_C1, Zone.MANO)
        g.state.oro_de_prueba(P0)
        # P1 paga el Oro del coste desde su Reserva.
        g.state.oro_de_prueba(P1)
        g.aplicar(Action.jugar(talisman.uid))
        respuestas = [a for a in g.acciones_legales(P1) if a.uid == b.uid]
        self.assertTrue(respuestas)
        g.aplicar(respuestas[0])
        resolver(g)
        self.assertIs(b.zona, Zone.DESTIERRO)
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertEqual(len([e for e in g.state.log.events
                              if e.tipo == "jugada_anulada"]), 1)


if __name__ == "__main__":
    unittest.main()
