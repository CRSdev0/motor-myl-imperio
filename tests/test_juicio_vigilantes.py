"""F4 D.REST/D.COSTE: #037 Juicio de Vigilantes.

Un test por cláusula:

* si es Anulado, genera un Oro por el turno;
* Baraja hasta una carta que no sea Oro;
* busca una carta de tu Castillo y la pone en tu mano;
* tus Aliados ganan 2 de Fuerza permanentemente;
* hasta tu próximo turno, al oponente le cuesta un Oro adicional afectar a tus
  Aliados (AMB-078: una vez por jugada/activación con objetivo declarado).

Interpretación de IA (EDE), no ruling oficial.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, Zone, colocar, def_de, partida,
    relleno,
)
from test_anular import (  # noqa: E402
    P0, P1, anulador, oros, pasar_ventanas, poner, preparar,
)
from test_cartas_oleada3_fuerza import activaciones  # noqa: E402

JUICIO = 37
ALIADO = 32
NO_ORO = 24          # Talismán (no es Oro)
ORO = 227
TITAN = 164


def montar(seed=3500):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def jugar_juicio(g, *, barajar=None, buscar=None):
    t = colocar(g, P0, JUICIO, Zone.MANO)
    for _ in range(2):
        g.state.oro_de_prueba(P0)
    g.aplicar(Action.jugar(t.uid))
    # El objetivo de «Baraja hasta una carta» se declara al jugarlo (Paso A).
    if g.elecciones and g.elecciones[0].clave.startswith("talisman_objetivo"):
        g.aplicar(Action.elegir_cartas(
            () if barajar is None else (barajar.uid,)))
    if g.elecciones and g.elecciones[0].clave.startswith("buscar"):
        g.aplicar(Action.elegir_cartas(
            () if buscar is None else (buscar.uid,)))
    return t


def talisman_que_afecta_aliado(g, jugador):
    """Talismán fixture que hace objetivo a un Aliado rival."""
    t = colocar(g, jugador, NO_ORO, Zone.MANO)
    g.habilidades[t.def_id] = {
        "nombre": "fixture objetivo aliado", "texto": "x",
        "resolucion_talisman": {
            "objetivos_declaracion": [{
                "clave": "a", "clase": "carta", "zonas": ["en_juego"],
                "de": "rival", "filtro": "aliado", "n": 1, "minimo": 1}],
            "programa": [{"v": "barajar", "params": {"carta": {"ref": "a"}}}],
        },
    }
    return t


class JuicioDeVigilantes037(PlantillaCartas):
    def test_c037_entrada_del_catalogo(self):
        e = self.assert_entrada(JUICIO, completo_carta=True)
        self.assertEqual([p["v"] for p in e["al_ser_anulado"]],
                         ["generar_oro"])
        programa = e["resolucion_talisman"]["programa"]
        self.assertEqual([p["v"] for p in programa],
                         ["barajar", "buscar", "modificar_fuerza",
                          "recargo_afectar"])
        ranura = e["resolucion_talisman"]["objetivos_declaracion"][0]
        self.assertEqual(ranura["filtro"], "no_oro")
        self.assertEqual((ranura["minimo"], ranura["n"]), (0, 1))   # «hasta»
        self.assertEqual(programa[2]["params"]["n"], 2)
        self.assertEqual(programa[2]["params"]["duracion"], "permanente")
        self.assertEqual(programa[3]["params"]["duracion"], "proximo_turno")

    def test_c037_si_es_anulado_genera_un_oro(self):
        g = preparar(3501)
        t = poner(g, def_de(JUICIO), P0, Zone.MANO)
        oros(g, P0, 2)
        a = anulador(g, P1)
        g.aplicar(Action.jugar(t.uid))
        g.aplicar(Action.jugar(a.uid))
        pasar_ventanas(g)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)
        # El programa normal no se ejecuta al ser Anulado.
        self.assertTrue(all(
            c.zona is Zone.CEMENTERIO
            for c in g.state.jugadores[P1].linea_defensa))

    def test_c037_baraja_hasta_una_carta_que_no_sea_oro(self):
        g = montar(3502)
        carta = colocar(g, P0, NO_ORO, Zone.LINEA_DEFENSA)
        oro = colocar(g, P0, ORO, Zone.RESERVA_ORO)
        jugar_juicio(g, barajar=carta)
        self.assertIs(carta.zona, Zone.CASTILLO)
        # El Oro puede haber pagado el coste (Oro Pagado): sigue EN JUEGO.
        self.assertTrue(oro.zona.en_juego)

    def test_c037_busca_una_carta_del_castillo_a_la_mano(self):
        g = montar(3503)
        buscada = colocar(g, P0, TITAN, Zone.CASTILLO)
        jugar_juicio(g, buscar=buscada)
        self.assertIs(buscada.zona, Zone.MANO)

    def test_c037_tus_aliados_ganan_2_de_fuerza_permanente(self):
        g = montar(3504)
        propio = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        rival = colocar(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        base_p = g.db.get(propio.def_id).fuerza
        base_r = g.db.get(rival.def_id).fuerza
        jugar_juicio(g)
        self.assertEqual(g.fuerza_efectiva(propio), base_p + 2)
        self.assertEqual(g.fuerza_efectiva(rival), base_r)
        g.state.expirar_efectos_fin_turno()
        self.assertEqual(g.fuerza_efectiva(propio), base_p + 2)

    def test_c037_el_rival_paga_un_oro_extra_por_afectar_a_tu_aliado(self):
        g = montar(3505)
        aliado = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        jugar_juicio(g)
        t = talisman_que_afecta_aliado(g, P1)
        for _ in range(3):
            g.state.oro_de_prueba(P1)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.aplicar(Action.jugar(t.uid))
        if g.elecciones:
            g.aplicar(Action.elegir_cartas((aliado.uid,)))
        pagos = [e for e in g.state.log.events
                 if e.tipo == "coste_pagado" and e.datos.get("carta") == t.uid]
        self.assertEqual(pagos[-1].datos["coste"], 3)

    def test_c037_sin_afectar_a_tus_aliados_no_hay_recargo(self):
        g = montar(3506)
        colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        jugar_juicio(g)
        otro = colocar(g, P1, NO_ORO, Zone.MANO)
        for _ in range(4):
            g.state.oro_de_prueba(P1)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        self.assertEqual(g.coste_efectivo(otro, jugador=P1), 2)

    def test_c037_el_recargo_no_alcanza_a_los_hechizos_propios(self):
        g = montar(3507)
        aliado = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        jugar_juicio(g)
        t = talisman_que_afecta_aliado(g, P0)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        self.assertEqual(
            g.coste_efectivo(t, jugador=P0, objetivos=(aliado.uid,)), 2)

    def test_c037_el_recargo_caduca_en_tu_proximo_turno(self):
        g = montar(3508)
        aliado = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        jugar_juicio(g)
        self.assertEqual(g.recargo_por_afectar(P1, (aliado.uid,)), 1)
        g.state.turno = 2
        g._concluir_efectos_de_turno()
        self.assertEqual(g.recargo_por_afectar(P1, (aliado.uid,)), 0)
    def test_c037_el_recargo_tambien_se_cobra_en_activadas(self):
        g = montar(3509)
        aliado = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        jugar_juicio(g)
        usados = {c.def_id for j in g.state.jugadores for c in j.todas()}
        d = next(d for d in g.db.all()
                 if d.tipo is CardType.ALIADO and d.id not in usados)
        fuente = colocar(g, P1, d.numero, Zone.LINEA_DEFENSA)
        g.habilidades[d.id] = {
            "nombre": "fixture activada", "texto": "x",
            "activadas": [{
                "clave": "fx:act", "una_vez_por_turno": False,
                "coste": {"tipo": "oro", "n": 1},
                "objetivos_declaracion": [{
                    "clave": "a", "clase": "carta", "zonas": ["en_juego"],
                    "de": "rival", "filtro": "aliado", "n": 1,
                    "minimo": 1}],
                "programa": [{"v": "modificar_fuerza", "params": {
                    "carta": {"ref": "a"}, "n": 1, "signo": "gana",
                    "duracion": "turno"}}],
            }],
        }
        g.registrar_habilidades_de(fuente)
        for _ in range(2):
            g.state.oro_de_prueba(P1)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        acc = activaciones(g, fuente, P1)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        if g.elecciones:
            g.aplicar(Action.elegir_cartas((aliado.uid,)))
        pagos = [e for e in g.state.log.events
                 if e.tipo == "coste_pagado" and e.datos.get("carta") == fuente.uid]
        self.assertEqual(pagos[-1].datos["coste"], 2)



    def _activada_sin_coste(self, g, aliado):
        """Instala en P1 una activada SIN coste que hace objetivo a ``aliado``."""
        usados = {c.def_id for j in g.state.jugadores for c in j.todas()}
        d = next(d for d in g.db.all()
                 if d.tipo is CardType.ALIADO and d.id not in usados)
        fuente = colocar(g, P1, d.numero, Zone.LINEA_DEFENSA)
        g.habilidades[d.id] = {
            "nombre": "fixture activada gratuita", "texto": "x",
            "activadas": [{
                "clave": "fx:gratis", "una_vez_por_turno": False,
                "objetivos_declaracion": [{
                    "clave": "a", "clase": "carta", "zonas": ["en_juego"],
                    "de": "rival", "filtro": "aliado", "n": 1, "minimo": 1}],
                "programa": [{"v": "modificar_fuerza", "params": {
                    "carta": {"ref": "a"}, "n": 1, "signo": "gana",
                    "duracion": "turno"}}],
            }],
        }
        g.registrar_habilidades_de(fuente)
        return fuente

    def test_c037_el_recargo_se_cobra_en_una_activada_sin_coste(self):
        g = montar(3510)
        aliado = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        fuente = self._activada_sin_coste(g, aliado)
        jugar_juicio(g)
        self.assertEqual(g.recargo_por_afectar(P1, (aliado.uid,)), 1)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        for _ in range(3):
            g.state.oro_de_prueba(P1)
        acc = activaciones(g, fuente, P1)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        if g.elecciones:
            g.aplicar(Action.elegir_cartas((aliado.uid,)))
        pagos = [e for e in g.state.log.events
                 if e.tipo == "coste_pagado"
                 and e.datos.get("carta") == fuente.uid]
        self.assertTrue(pagos)
        self.assertEqual(pagos[-1].datos["coste"], 1)

    def test_c037_sin_oro_la_activada_gratuita_no_se_ofrece(self):
        g = montar(3511)
        aliado = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        fuente = self._activada_sin_coste(g, aliado)
        jugar_juicio(g)
        self.assertEqual(g.recargo_por_afectar(P1, (aliado.uid,)), 1)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        # Sin Oro no se puede pagar el recargo: la accion no se ofrece.
        self.assertEqual(activaciones(g, fuente, P1), [])



    def test_c037_la_activada_gratuita_pregunta_objetivo_y_luego_cobra(self):
        g = montar(3512)
        aliados = [colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
                   for _ in range(2)]
        fuente = self._activada_sin_coste(g, aliados[0])
        jugar_juicio(g)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        for _ in range(2):
            g.state.oro_de_prueba(P1)
        acc = activaciones(g, fuente, P1)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        # El Paso A pregunta el objetivo antes de cobrar el recargo.
        self.assertTrue(g.elecciones)
        self.assertEqual(len(g.elecciones[0].candidatos), 2)
        g.aplicar(Action.elegir_cartas((aliados[0].uid,)))
        pagos = [e for e in g.state.log.events
                 if e.tipo == "coste_pagado"
                 and e.datos.get("carta") == fuente.uid]
        self.assertTrue(pagos)
        self.assertEqual(pagos[-1].datos["coste"], 1)


if __name__ == "__main__":
    unittest.main()
