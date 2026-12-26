"""F4 D.LIMITE/D.COSTE: #003 Rafael.

Un test por cláusula:

* no puedes poner en juego más de un Rafael por turno;
* si controlas Sacerdotes, puedes jugarlo de tu Destierro con −1 Oro (el
  permiso y el descuento son condicionales, AMB-091);
* al entrar, eliges: Baraja hasta una carta de coste 3 o menos o Roba dos;
* puedes Barajarlo para cancelar una habilidad o hacer que el oponente Bote
  cuatro cartas.

Interpretación de IA (EDE), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, def_de, entrada_de, eventos,
    partida, relleno,
)
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
RAFAEL = 3
SACERDOTE = 88      # Matusalén (Sacerdote sin entrada: no altera la escena)
ALIADO = -1        # relleno inerte coste 1
HEM_HEM = 223       # Oro de coste 0 con activada (la fuente sigue en juego)


def montar(seed=9300, *, sacerdote=True):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    if sacerdote:
        colocar(g, P0, SACERDOTE, Zone.LINEA_DEFENSA)
    return g


def resolver(g, limite=12):
    """Resuelve elecciones y ventanas de respuesta pendientes."""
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
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))


def cerrar_ventanas(g, limite=6):
    """Pasa las ventanas de respuesta (Paso D) sin gastar la elección real."""
    for _ in range(limite):
        if not g.elecciones or g.elecciones[0].tipo.value != "respuesta":
            return
        g.aplicar(Action.no_responder())


class Rafael003(PlantillaCartas):
    # ------------------------------------------------------------------
    # Cláusula 0: ficha del catálogo
    # ------------------------------------------------------------------
    def test_c003_entrada_del_catalogo(self):
        e = self.assert_entrada(RAFAEL, completo_carta=True)
        self.assertEqual(e["limites"],
                         [{"tipo": "poner_en_juego_por_turno", "n": 1}])
        permiso = e["jugable_desde"][0]
        self.assertEqual(permiso["zona"], "destierro")
        self.assertEqual(permiso["condicion"]["tipo"], "controlas_al_menos")
        self.assertEqual(permiso["condicion"]["raza"], "sacerdote")
        coste = e["coste_propio"][0]
        self.assertEqual(coste["efecto"], "reducir")
        self.assertEqual(coste["n"], 1)
        tipos = [c["tipo"] for c in coste["condicion"]]
        self.assertEqual(tipos, ["controlas_al_menos", "fuente_en_zona"])
        disparada = e["programa"][0]
        self.assertEqual(disparada["evento"], "etb")
        modos = disparada["modos_declaracion"]
        self.assertEqual([m["id"] for m in modos], ["barajar", "robar"])
        barajar, robar = modos
        blancos = barajar["objetivos_declaracion"]
        self.assertEqual(len(blancos), 1)
        self.assertEqual((blancos[0]["clase"], blancos[0]["zonas"],
                          blancos[0]["filtro"], blancos[0]["minimo"], blancos[0]["n"]),
                         ("carta", ["en_juego"], "coste_3_o_menos", 0, 1))
        self.assertEqual(robar["pasos"], [{"v": "robar", "params": {"n": 2}}])
        self.assertFalse(robar.get("objetivos_declaracion"))
        activada = e["activadas"][0]
        self.assertEqual(activada["coste"],
                         {"tipo": "accion", "accion": "barajar",
                          "fuente": True})
        self.assertEqual([o["id"] for o in activada["opciones"]],
                         ["cancelar", "botar"])

    # ------------------------------------------------------------------
    # Cláusula 1: un Rafael por turno
    # ------------------------------------------------------------------
    def test_c003_no_pones_en_juego_mas_de_un_rafael_por_turno(self):
        g = montar(9301)
        primero = colocar(g, P0, RAFAEL, Zone.MANO)
        segundo = colocar(g, P0, RAFAEL, Zone.MANO)
        for _ in range(6):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(primero.uid))
        resolver(g)
        self.assertTrue(primero.zona.en_juego)
        self.assertEqual([a for a in g.acciones_legales(P0)
                          if a.uid == segundo.uid], [])

    def test_c003_el_limite_se_levanta_en_el_turno_siguiente(self):
        g = montar(9302)
        primero = colocar(g, P0, RAFAEL, Zone.MANO)
        segundo = colocar(g, P0, RAFAEL, Zone.MANO)
        for _ in range(6):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(primero.uid))
        resolver(g)
        g._avanzar_turno()
        g._avanzar_turno()
        self.assertEqual(g.state.activo, P0)
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertTrue([a for a in g.acciones_legales(P0)
                         if a.uid == segundo.uid])

    # ------------------------------------------------------------------
    # Cláusula 2: permiso y descuento condicionados a los Sacerdotes
    # ------------------------------------------------------------------
    def test_c003_sin_sacerdote_no_se_juega_desde_el_destierro(self):
        g = montar(9303, sacerdote=False)
        r = colocar(g, P0, RAFAEL, Zone.DESTIERRO)
        for _ in range(4):
            g.state.oro_de_prueba(P0)
        self.assertEqual([a for a in g.acciones_legales(P0)
                          if a.uid == r.uid], [])

    def test_c003_con_sacerdote_se_juega_desde_el_destierro_con_descuento(self):
        g = montar(9304)
        r = colocar(g, P0, RAFAEL, Zone.DESTIERRO)
        for _ in range(4):
            g.state.oro_de_prueba(P0)
        self.assertEqual(g.coste_efectivo(r), 1)      # 2 − 1
        ofrecidas = [a for a in g.acciones_legales(P0) if a.uid == r.uid]
        self.assertEqual(len(ofrecidas), 1)
        self.assertTrue(ofrecidas[0].via_destierro)
        g.aplicar(ofrecidas[0])
        resolver(g)
        self.assertTrue(r.zona.en_juego)

    def test_c003_sin_sacerdote_no_hay_descuento_en_la_mano(self):
        g = montar(9305, sacerdote=False)
        r = colocar(g, P0, RAFAEL, Zone.MANO)
        self.assertEqual(g.coste_efectivo(r), 2)

    def test_c003_con_sacerdote_tampoco_hay_descuento_en_la_mano(self):
        # El descuento es por jugarlo de tu Destierro: en la Mano se paga 2.
        g = montar(9306)
        r = colocar(g, P0, RAFAEL, Zone.MANO)
        self.assertEqual(g.coste_efectivo(r), 2)

    # ------------------------------------------------------------------
    # Cláusula 3: ETB modal
    # ------------------------------------------------------------------
    def test_c003_etb_elige_robar_dos(self):
        g = montar(9307)
        g.modo_ventana_respuesta = "siempre"
        r = colocar(g, P0, RAFAEL, Zone.MANO)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        mano = len(g.state.jugadores[P0].mano)
        g.aplicar(Action.jugar(r.uid))
        cerrar_ventanas(g)  # D de jugar el Aliado, no el D de su entrada.
        self.assertEqual(g.quien_decide(), P0)
        self.assertEqual(g.elecciones[0].tipo.value, "opcion")
        self.assertEqual({a.eleccion for a in g.acciones_legales(P0)},
                         {"barajar", "robar"})
        g.aplicar(Action.elegir_opcion("robar"))
        self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
        self.assertEqual(len(g.state.jugadores[P0].mano), mano - 1)
        resolver(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano - 1 + 2)

    def test_c003_etb_elige_barajar_hasta_una_carta_de_coste_3_o_menos(self):
        g = montar(9308)
        g.modo_ventana_respuesta = "siempre"
        r = colocar(g, P0, RAFAEL, Zone.MANO)
        objetivo = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        no_elegido = colocar(g, P1, 162, Zone.LINEA_DEFENSA)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(r.uid))
        cerrar_ventanas(g)
        self.assertEqual(g.elecciones[0].tipo.value, "opcion")
        g.aplicar(Action.elegir_opcion("barajar"))
        e = g.elecciones[0]
        self.assertEqual(e.tipo.value, "cartas")
        self.assertEqual(g.quien_decide(), P0)
        self.assertEqual((e.minimo, e.maximo), (0, 1))
        self.assertIn(objetivo.uid, e.candidatos)
        g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
        marco = g._marco_ambito_actual()
        self.assertEqual([o["uid"] for o in marco.objetivos], [objetivo.uid])
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)
        resolver(g)
        self.assertIs(objetivo.zona, Zone.CASTILLO)
        self.assertIs(no_elegido.zona, Zone.LINEA_DEFENSA)

    def test_c003_etb_puede_barajar_cero(self):
        g = montar(9309)
        r = colocar(g, P0, RAFAEL, Zone.MANO)
        objetivo = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(r.uid))
        g.aplicar(Action.elegir_opcion("barajar"))
        cerrar_ventanas(g)
        g.aplicar(Action.elegir_cartas(()))
        resolver(g)
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)

    # ------------------------------------------------------------------
    # Cláusula 4: activada (barajarlo)
    # ------------------------------------------------------------------
    def test_c003_activada_botar_cuatro_al_oponente(self):
        g = montar(9310)
        r = colocar(g, P0, RAFAEL, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(r)
        antes = len(g.state.jugadores[P1].castillo)
        acts = [a for a in g.acciones_legales(P0)
                if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == r.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        if g.elecciones and g.elecciones[0].tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion("botar"))
        resolver(g)
        self.assertIs(r.zona, Zone.CASTILLO)          # se barajó como coste
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes - 4)

    def test_c003_activada_cancela_una_habilidad(self):
        g = montar(9311)
        r = colocar(g, P0, RAFAEL, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(r)
        hem = colocar(g, P1, HEM_HEM, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(hem)
        aliado = colocar(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        acts = [a for a in g.acciones_legales(P1) if a.uid == hem.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        if g.elecciones:
            g.aplicar(Action.elegir_cartas((aliado.uid,)))
        respuestas = [a for a in g.acciones_legales(P0)
                      if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == r.uid]
        self.assertTrue(respuestas)
        g.aplicar(respuestas[0])
        resolver(g)
        self.assertEqual(len(eventos(g, "habilidad_cancelada")), 1)
        self.assertEqual(eventos(g, "dano_combate_anulado"), [])
        self.assertIs(r.zona, Zone.CASTILLO)


if __name__ == "__main__":
    unittest.main()
