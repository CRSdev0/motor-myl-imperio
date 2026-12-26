"""Lote 59 de la edicion Dracula: #1070 ADIVINA SZGANY.

Clausulas:
1. Al entrar, muestra del tope de tu Castillo hasta dos Totem de distinto
   nombre.
2. Juega uno reduciendo su coste en un Oro, hasta un minimo de 1, y baraja el
   resto; o pon los dos en tu mano.
3. Puedes jugar Totem en Guerra de Talismanes.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula,
    neutralizar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)

P0, P1 = 0, 1
ADIVINA = 1070
TOTEM_1 = 1048          # Abadia de Carfax, coste 1
TOTEM_2 = 1085          # Manicomio, coste 2
TOTEM_2B = 1033         # Castillo Dracula, coste 2


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def entra_adivina(g):
    adivina = colocar_dracula(g, P0, ADIVINA, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(adivina)
    g._registrar_y_disparar_etb(adivina)
    return adivina


def con_oro(g, n):
    for _ in range(n):
        g.state.oro_de_prueba(P0)


def elegir_modo(g, modo):
    opcion = g.elecciones[0]
    assert opcion.tipo.value == "opcion", opcion
    g.aplicar(Action.elegir_opcion(modo))


class AdivinaSzgany1070(PlantillaDracula):
    def test_c1070_entrada_del_catalogo(self):
        e = self.assert_entrada(ADIVINA, completo_carta=True)
        (etb,) = e["programa"]
        modos = etb["modos_declaracion"]
        self.assertEqual([m["id"] for m in modos], ["jugar", "mano"])
        mostrar = modos[0]["pasos"][0]["params"]["requisitos"][0]
        self.assertEqual(mostrar["filtro"], "totem")
        self.assertEqual(mostrar["n"], 2)
        self.assertEqual(mostrar["distinto"], "nombre")
        jugar = modos[0]["pasos"][1]
        self.assertEqual(jugar["v"], "jugar_mostradas")
        self.assertEqual(jugar["params"]["origen"], "castillo")
        self.assertFalse(jugar["params"]["opcional"])
        self.assertEqual(jugar["params"]["reduccion_coste"],
                         {"cantidad": 1, "minimo": 1})
        (continua,) = e["continuas"]
        self.assertEqual(continua["efectos"][0]["tipo"], "permite_jugar")
        self.assertEqual(continua["efectos"][0]["carta_tipo"], "totem")

    def test_c1070_etb_mano_dos_totems_distintos(self):
        g = partida_dracula(1070001)
        t1 = poner(g, P0, TOTEM_1, Zone.CASTILLO)
        t2 = poner(g, P0, TOTEM_2, Zone.CASTILLO)
        relleno_dracula(g, P0, Zone.CASTILLO, 6)
        entra_adivina(g)
        elegir_modo(g, "mano")
        responder_dracula(g)
        self.assertIs(t1.zona, Zone.MANO)
        self.assertIs(t2.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)

    def test_c1070_etb_jugar_elige_uno_y_descuenta(self):
        g = partida_dracula(1070002)
        t1 = poner(g, P0, TOTEM_1, Zone.CASTILLO)   # coste 1
        t2 = poner(g, P0, TOTEM_2, Zone.CASTILLO)   # coste 2
        relleno_dracula(g, P0, Zone.CASTILLO, 6)
        con_oro(g, 2)
        entra_adivina(g)
        elegir_modo(g, "jugar")
        eleccion = g.elecciones[0]
        self.assertEqual(set(eleccion.candidatos), {t1.uid, t2.uid})
        g.aplicar(Action.elegir_cartas((t2.uid,)))
        responder_dracula(g)
        self.assertIs(t2.zona, Zone.LINEA_APOYO)
        self.assertIs(t1.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.RESERVA_ORO)), 1)
        pagos = [e for e in g.state.log.events
                 if e.tipo == "coste_pagado" and e.datos.get("carta") == t2.uid]
        self.assertEqual([e.datos["coste"] for e in pagos], [1])

    def test_c1070_descuento_minimo_uno(self):
        g = partida_dracula(1070003)
        t1 = poner(g, P0, TOTEM_1, Zone.CASTILLO)   # coste 1
        t2 = poner(g, P0, TOTEM_2, Zone.CASTILLO)
        relleno_dracula(g, P0, Zone.CASTILLO, 6)
        con_oro(g, 2)
        entra_adivina(g)
        elegir_modo(g, "jugar")
        g.aplicar(Action.elegir_cartas((t1.uid,)))
        responder_dracula(g)
        self.assertIs(t1.zona, Zone.LINEA_APOYO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.RESERVA_ORO)), 1)
        pagos = [e for e in g.state.log.events
                 if e.tipo == "coste_pagado" and e.datos.get("carta") == t1.uid]
        self.assertEqual([e.datos["coste"] for e in pagos], [1])

    def test_c1070_mano_no_paga_totems(self):
        g = partida_dracula(1070004)
        t1 = poner(g, P0, TOTEM_1, Zone.CASTILLO)
        t2 = poner(g, P0, TOTEM_2, Zone.CASTILLO)
        relleno_dracula(g, P0, Zone.CASTILLO, 6)
        entra_adivina(g)
        elegir_modo(g, "mano")
        responder_dracula(g)
        self.assertIs(t1.zona, Zone.MANO)
        self.assertIs(t2.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.RESERVA_ORO)), 0)
        self.assertEqual(
            [e for e in g.state.log.events if e.tipo == "coste_pagado"], [])

    def test_c1070_solo_un_totem_se_juega(self):
        g = partida_dracula(1070005)
        t1 = poner(g, P0, TOTEM_1, Zone.CASTILLO)
        relleno_dracula(g, P0, Zone.CASTILLO, 6)
        con_oro(g, 1)
        entra_adivina(g)
        elegir_modo(g, "jugar")
        responder_dracula(g)
        self.assertIs(t1.zona, Zone.LINEA_APOYO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.RESERVA_ORO)), 0)

    def test_c1070_dos_totems_mismo_nombre_no_dan_pareja(self):
        g = partida_dracula(1070006)
        t1 = poner(g, P0, TOTEM_1, Zone.CASTILLO)
        t2 = poner(g, P0, TOTEM_1, Zone.CASTILLO)
        relleno_dracula(g, P0, Zone.CASTILLO, 6)
        entra_adivina(g)
        elegir_modo(g, "mano")
        responder_dracula(g)
        self.assertIs(t1.zona, Zone.MANO)
        self.assertIs(t2.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)

    def test_c1070_sin_totems_no_mueve(self):
        g = partida_dracula(1070007)
        relleno_dracula(g, P0, Zone.CASTILLO, 8)
        entra_adivina(g)
        elegir_modo(g, "mano")
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)

    def test_c1070_jugar_sin_oro_no_juega_los_totems(self):
        g = partida_dracula(1070008)
        t1 = poner(g, P0, TOTEM_1, Zone.CASTILLO)
        t2 = poner(g, P0, TOTEM_2, Zone.CASTILLO)
        relleno_dracula(g, P0, Zone.CASTILLO, 6)
        entra_adivina(g)
        elegir_modo(g, "jugar")
        responder_dracula(g)
        self.assertIs(t1.zona, Zone.CASTILLO)
        self.assertIs(t2.zona, Zone.CASTILLO)

    def test_c1070_permite_jugar_totem_en_guerra(self):
        g = partida_dracula(1070009)
        adivina = colocar_dracula(g, P0, ADIVINA, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(adivina)
        totem = poner(g, P0, TOTEM_1, Zone.MANO)
        con_oro(g, 2)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.GUERRA_TALISMANES
        g.state.prioridad = P0
        acciones = [a for a in g.acciones_legales(P0)
                    if a.tipo.name == "JUGAR_CARTA" and a.uid == totem.uid]
        self.assertTrue(acciones)

    def test_c1070_sin_adivina_no_juega_totem_en_guerra(self):
        g = partida_dracula(1070010)
        totem = poner(g, P0, TOTEM_1, Zone.MANO)
        con_oro(g, 2)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.GUERRA_TALISMANES
        g.state.prioridad = P0
        self.assertFalse([a for a in g.acciones_legales(P0)
                          if a.tipo.name == "JUGAR_CARTA"
                          and a.uid == totem.uid])



class AdivinaMostrarNoBusca(unittest.TestCase):
    """Escenas mixtas reales; Mostrar y jugar no es Buscar."""
    def verificar(self, *, hain=False, colapso=False, modo="jugar", jugador=0):
        from myl.engine import ActionType as A
        from plantilla_cartas import colocar as V
        from plantilla_libertadores import colocar_libertadores as L
        from test_cartera_compuestas import escena

        g = escena()
        rival = 1-jugador
        g.state.turno_de = g.state.activo = g.state.prioridad = jugador
        g.state.inactivo = rival
        g.modo_ventana_respuesta = "solo_si_hay_respuesta"
        for j in (jugador, rival):
            for _ in range(4):
                g.state.oro_de_prueba(j)
        adivina = colocar_dracula(g,jugador,1070,Zone.MANO)
        t1 = colocar_dracula(g,jugador,1085,Zone.CASTILLO)
        t2 = colocar_dracula(g,jugador,1033,Zone.CASTILLO)
        castillo = g.state.jugadores[jugador].castillo
        for t in (t2,t1):
            castillo.remove(t)
            castillo.appendleft(t)
        if hain:
            L(g,rival,2209,Zone.CEMENTERIO)
        respuesta = V(g,rival,276,Zone.MANO) if colapso else None
        menu = g.acciones_legales()
        g.aplicar(next(a for a in menu if a.tipo is A.JUGAR_CARTA and a.uid == adivina.uid))
        for _ in range(50):
            if not g.elecciones:
                break
            p = g.elecciones[0]
            ac = g.acciones_legales()
            if respuesta:
                self.assertFalse(any(a.uid == respuesta.uid and a.tipo is A.JUGAR_CARTA for a in ac))
            if p.tipo.value == "respuesta":
                a = next(x for x in ac if x.tipo is A.NO_RESPONDER)
            elif any(x.eleccion == modo for x in ac):
                a = next(x for x in ac if x.eleccion == modo)
            else:
                a = next((x for x in ac if t1.uid in x.uids), ac[0])
            g.aplicar(a)
        else:
            self.fail("No cerro la habilidad")
        e = g.log.events
        self.assertExactlyOneShuffle(e)
        self.assertFalse(any(x.tipo in ("buscar_resuelto","buscar_bloqueado") for x in e))
        if modo == "jugar":
            self.assertIs(t1.zona, Zone.LINEA_APOYO)
            self.assertIs(t2.zona, Zone.CASTILLO)
            self.assertEqual([x.datos["coste"] for x in e if x.tipo == "coste_pagado" and x.datos.get("carta") == t1.uid], [1])
        else:
            self.assertIs(t1.zona, Zone.MANO)
            self.assertIs(t2.zona, Zone.MANO)
            self.assertFalse(any(x.tipo == "coste_pagado" and x.datos.get("carta") in (t1.uid,t2.uid) for x in e))
        if respuesta:
            self.assertIs(respuesta.zona, Zone.MANO)

    def assertExactlyOneShuffle(self, eventos):
        self.assertEqual(sum(e.tipo == "barajar_castillo" for e in eventos),1)

    def test_jugar_una_bajo_hain(self):
        self.verificar(hain=True)

    def test_no_ofrece_colapso_tras_mostrar_ambos_asientos(self):
        for j in (0,1):
            with self.subTest(j=j):
                self.verificar(colapso=True,jugador=j)

    def test_hain_y_colapso_preservan_rama_mano(self):
        self.verificar(hain=True,colapso=True,modo="mano")

if __name__ == "__main__":
    unittest.main()
